"""Site builder: Claude HTML generation + Cloudflare Pages deploy."""

import json
import logging
import secrets
from datetime import datetime, timezone
from pathlib import Path

import anthropic
import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models.site import Site, SiteBuild, SiteImage

logger = logging.getLogger(__name__)

PROMPTS_DIR = Path(__file__).parent.parent.parent / "prompts"
SITES_BASE_URL = "https://sites.aiseed.jp"


def generate_build_id() -> str:
    return f"build_{secrets.token_hex(8)}"


def _load_prompt(template: str, style: str) -> tuple[str, str]:
    """Load system and style prompts for the given template/style combo."""
    template_dir = PROMPTS_DIR / template
    system_path = template_dir / "system.md"
    style_path = template_dir / f"{style}.md"

    system_prompt = system_path.read_text(encoding="utf-8") if system_path.exists() else ""
    style_prompt = style_path.read_text(encoding="utf-8") if style_path.exists() else ""
    return system_prompt, style_prompt


async def _get_image_urls(db: AsyncSession, maker_id: str, image_ids: list[str]) -> list[str]:
    """Resolve image IDs to URLs."""
    if not image_ids:
        return []
    result = await db.execute(
        select(SiteImage.url).where(
            SiteImage.maker_id == maker_id,
            SiteImage.image_id.in_(image_ids),
        )
    )
    return [row[0] for row in result.all()]


async def generate_site_html(
    template: str,
    style: str,
    color_theme: str,
    site_data: dict,
    image_urls: list[str],
) -> dict[str, str]:
    """Call Claude API to generate HTML pages.

    Returns dict of {filename: html_content}.
    """
    system_prompt, style_prompt = _load_prompt(template, style)

    user_message = f"""以下のサイトデータから HTML ページを生成してください。

## サイトデータ
```json
{json.dumps(site_data, ensure_ascii=False, indent=2)}
```

## スタイル指示
{style_prompt}

## カラーテーマ
{color_theme}

## 画像 URL
{json.dumps(image_urls, ensure_ascii=False)}

## 出力形式
各ページを以下の JSON 形式で出力してください。HTML は完全な standalone ファイルとして生成してください。
レスポンシブ対応（モバイルファースト）。CSS はインラインで含めてください。

```json
{{
  "pages": [
    {{"filename": "index.html", "html": "<!DOCTYPE html>..."}},
    {{"filename": "products.html", "html": "<!DOCTYPE html>..."}},
    {{"filename": "about.html", "html": "<!DOCTYPE html>..."}}
  ]
}}
```
"""

    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

    response = await client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=16000,
        system=system_prompt or "あなたはプロのウェブデザイナーです。美しくレスポンシブなHTMLサイトを生成してください。",
        messages=[{"role": "user", "content": user_message}],
    )

    # Parse response — extract JSON from Claude's output
    text = response.content[0].text
    json_start = text.find("{")
    json_end = text.rfind("}") + 1
    if json_start == -1 or json_end == 0:
        raise ValueError("Claude response did not contain valid JSON")

    result = json.loads(text[json_start:json_end])
    return {page["filename"]: page["html"] for page in result["pages"]}


def _inject_analytics(html: str, maker_id: str) -> str:
    """Inject a.js analytics script before </body>."""
    script = f'<script src="https://hub.aiseed.jp/a.js" data-site="{maker_id}" defer></script>'
    return html.replace("</body>", f"{script}\n</body>")


def _generate_feed_json(site_data: dict, maker_id: str) -> str:
    """Generate feed.json for hub integration."""
    items = []
    for item in site_data.get("items", []):
        items.append({
            "type": "product",
            "name": item.get("name", ""),
            "price": item.get("price", ""),
            "url": f"{SITES_BASE_URL}/{maker_id}/products.html",
        })

    feed = {
        "_aiseed": {"version": "1.0", "generator": "aiseed-hub-app"},
        "site": {
            "url": f"{SITES_BASE_URL}/{maker_id}/",
            "name": site_data.get("basic", {}).get("name", ""),
            "description": site_data.get("basic", {}).get("description", ""),
        },
        "items": items,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    return json.dumps(feed, ensure_ascii=False, indent=2)


async def deploy_to_cloudflare(maker_id: str, files: dict[str, str]) -> str:
    """Deploy files to Cloudflare Pages via Direct Upload API.

    All sites share a single Pages project with path-based routing.
    Returns the site URL.
    """
    # Upload each file under /{maker_id}/ prefix
    form_data = []
    for filename, content in files.items():
        path = f"/{maker_id}/{filename}"
        form_data.append(("files", (path, content.encode("utf-8"), "text/html")))

    async with httpx.AsyncClient(timeout=60.0) as client:
        # Create deployment via Direct Upload
        response = await client.post(
            f"https://api.cloudflare.com/client/v4/accounts/{settings.cf_account_id}/pages/projects/{settings.cf_pages_project}/deployments",
            headers={"Authorization": f"Bearer {settings.cf_api_token}"},
            files=form_data,
        )
        response.raise_for_status()

    return f"{SITES_BASE_URL}/{maker_id}/"


async def run_build(
    db: AsyncSession,
    build_id: str,
    maker_id: str,
    follower_id: str,
    template: str,
    style: str,
    color_theme: str,
    site_data: dict,
    image_ids: list[str],
) -> None:
    """Execute the full build pipeline (called as background task).

    1. Generate HTML via Claude
    2. Inject a.js + generate feed.json
    3. Deploy to CF Pages
    4. Update DB records
    5. Send push notification
    """
    try:
        # Resolve image URLs
        image_urls = await _get_image_urls(db, maker_id, image_ids)

        # Generate HTML
        pages = await generate_site_html(template, style, color_theme, site_data, image_urls)

        # Inject analytics into all HTML pages
        for filename in pages:
            pages[filename] = _inject_analytics(pages[filename], maker_id)

        # Add feed.json
        pages["feed.json"] = _generate_feed_json(site_data, maker_id)

        # Deploy to Cloudflare Pages
        site_url = await deploy_to_cloudflare(maker_id, pages)

        # Update build record
        build = await db.get(SiteBuild, build_id)
        if build:
            build.status = "complete"
            build.site_url = site_url
            build.pages = list(pages.keys())
            build.completed_at = datetime.now(timezone.utc)

        # Update or create site record
        site = await db.get(Site, maker_id)
        if site:
            site.template = template
            site.style = style
            site.color_theme = color_theme
            site.site_data = site_data
            site.site_url = site_url
        else:
            site = Site(
                maker_id=maker_id,
                follower_id=follower_id,
                template=template,
                style=style,
                color_theme=color_theme,
                site_data=site_data,
                site_url=site_url,
            )
            db.add(site)

        await db.commit()

        # Send push notification to the user
        from app.services.notification_service import _send_push_to_follower
        await _send_push_to_follower(
            db,
            follower_id,
            "site_build_complete",
            {"build_id": build_id, "site_url": site_url, "pages": list(pages.keys())},
        )

        logger.info("Build %s completed: %s", build_id, site_url)

    except Exception as e:
        logger.exception("Build %s failed", build_id)

        build = await db.get(SiteBuild, build_id)
        if build:
            build.status = "failed"
            build.error = str(e)
            build.completed_at = datetime.now(timezone.utc)
        await db.commit()

        # Send failure push
        from app.services.notification_service import _send_push_to_follower
        await _send_push_to_follower(
            db,
            follower_id,
            "site_build_failed",
            {"build_id": build_id, "error": "生成に失敗しました。もう一度お試しください。"},
        )
