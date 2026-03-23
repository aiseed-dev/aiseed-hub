# API リファレンス

aiseed hub API の全エンドポイント仕様です。

- **ベース URL**: `https://hub.aiseed.jp/api/v1`
- **レスポンス形式**: JSON
- **文字コード**: UTF-8

---

## 認証

### サイトトークン（作り手向け）

aiseed web creator から発行されるトークン。

```
Authorization: Bearer st_xxxxxxxxxxxxxxxx
```

### セッショントークン（フォロワー向け）

サインイン成功時に発行されるトークン。

```
Authorization: Bearer ses_xxxxxxxxxxxxxxxx
```

---

## 公開エンドポイント

### `GET /ping`

接続テスト。

**レスポンス:**
```json
{
  "ok": true,
  "message": "pong"
}
```

---

### `POST /auth/signin`

Google / Apple ID トークンでサインイン。初回は自動的にアカウント作成。

**リクエスト:**
```json
{
  "provider": "google",
  "id_token": "eyJhbGciOiJSUzI1NiIs..."
}
```

| フィールド | 型 | 必須 | 説明 |
|---|---|---|---|
| `provider` | string | ○ | `google` または `apple` |
| `id_token` | string | ○ | IdP から取得した ID トークン |

**レスポンス:**
```json
{
  "ok": true,
  "user": {
    "follower_id": "u_abc123",
    "display_name": "田中",
    "is_new": true
  },
  "session_token": "ses_..."
}
```

---

### `POST /analytics/collect`

個別サイトの a.js からアクセス解析ビーコンを受信。

**リクエスト:**
```json
{
  "s": "awa-farm",
  "p": "/",
  "r": "qr",
  "pr": "ninjin",
  "t": 1711100000,
  "w": 390
}
```

| フィールド | 型 | 必須 | 説明 |
|---|---|---|---|
| `s` | string | ○ | サイト ID |
| `p` | string | ○ | ページパス |
| `r` | string | | リファラー種別 (`qr` / `direct` / `search` / `sns` / `referral`) |
| `pr` | string | | 商品パラメータ（QR 経由時） |
| `t` | int | | タイムスタンプ（epoch 秒） |
| `w` | int | | 画面幅 px |

**レスポンス:** `204 No Content`

**CORS:** 全 origin を許可。

---

### `GET /makers`

hub に掲載中の作り手一覧。

**クエリパラメータ:**

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `region` | string | — | 地域で絞り込み |
| `category` | string | — | 業種で絞り込み |
| `limit` | int | 20 | 取得件数 |

**レスポンス:**
```json
[
  {
    "maker_id": "awa-farm",
    "name": "阿波自然農園",
    "description": "自然農法で育てた野菜を直売しています",
    "avatar_url": "https://...",
    "region": "徳島県名西郡",
    "category": "農業",
    "site_url": "https://awa-farm.pages.dev"
  }
]
```

---

### `GET /makers/{maker_id}`

作り手の公開プロフィール。

**レスポンス:**
```json
{
  "maker_id": "awa-farm",
  "name": "阿波自然農園",
  "description": "自然農法で育てた野菜を直売しています",
  "avatar_url": "https://...",
  "region": "徳島県名西郡",
  "category": "農業",
  "site_url": "https://awa-farm.pages.dev",
  "follower_count": 42,
  "products": [
    {
      "id": "ninjin",
      "name": "黒田五寸人参",
      "description": "在来種。甘みが強い",
      "price": "¥400/袋",
      "season": "6月〜9月",
      "thumbnail": "https://..."
    }
  ]
}
```

---

### `GET /discover`

作り手を発見する。

**クエリパラメータ:**

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `region` | string | — | 地域 |
| `category` | string | — | 業種 |
| `sort` | string | `recent` | `recent`（新着順）/ `popular`（人気順） |
| `limit` | int | 20 | 取得件数（最大 50） |

---

## 作り手向けエンドポイント

認証: `Authorization: Bearer {site_token}`

### `POST /makers/sync`

デプロイ時にサイトデータを hub に同期。

**リクエスト:**
```json
{
  "site": {
    "url": "https://awa-farm.pages.dev",
    "name": "阿波自然農園",
    "description": "自然農法で育てた野菜を直売しています",
    "region": "徳島県名西郡",
    "category": "農業",
    "language": "ja"
  },
  "products": [
    {
      "id": "ninjin",
      "name": "黒田五寸人参",
      "description": "在来種。甘みが強い",
      "price": "¥400/袋",
      "season": "6月〜9月",
      "thumbnail": "https://..."
    }
  ],
  "events": [],
  "blog": []
}
```

**レスポンス:**
```json
{
  "ok": true,
  "maker_id": "awa-farm",
  "synced": { "products": 5, "events": 3, "blog": 2 }
}
```

---

### `GET /analytics/{maker_id}/summary`

アクセス解析サマリー。

**クエリパラメータ:**

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `period` | string | `30d` | 集計期間（例: `7d`, `30d`, `90d`） |

**レスポンス:**
```json
{
  "period": "30d",
  "total_views": 1234,
  "by_source": {
    "qr": 312,
    "direct": 89,
    "search": 45,
    "sns": 10
  },
  "by_product": [
    { "product": "ninjin", "views": 180 },
    { "product": "tomato", "views": 95 }
  ],
  "by_page": [
    { "page": "/", "views": 500 },
    { "page": "/products.html", "views": 300 }
  ],
  "by_day": [
    { "date": "2026-03-20", "views": 42 },
    { "date": "2026-03-21", "views": 38 }
  ],
  "device": {
    "mobile": 380,
    "desktop": 76
  }
}
```

---

### `GET /analytics/{maker_id}/realtime`

リアルタイムのアクセス状況（直近 30 分）。

**レスポンス:**
```json
{
  "active_visitors": 3,
  "recent_views": [
    { "page": "/", "source": "qr", "product": "ninjin", "ago": "2m" },
    { "page": "/products.html", "source": "direct", "ago": "5m" }
  ]
}
```

---

### `GET /makers/{maker_id}/followers`

フォロワー統計（個人情報なし）。

**レスポンス:**
```json
{
  "total": 42,
  "recent_7d": 5,
  "recent_30d": 18
}
```

---

### `POST /makers/{maker_id}/notify`

フォロワーにプッシュ通知を送信。

**リクエスト:**
```json
{
  "title": "春野菜セットの販売を始めました",
  "body": "トマト、きゅうり、ナスの詰め合わせ。今週末まで送料無料。",
  "url": "https://awa-farm.pages.dev/buy.html",
  "thumbnail": "https://..."
}
```

**レスポンス:**
```json
{
  "ok": true,
  "sent": 42
}
```

---

### `GET /qr/{maker_id}`

QR コード画像を生成。QR の URL は hub ではなく個別サイトを指す。

**クエリパラメータ:**

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `p` | string | — | 商品 ID |
| `size` | int | 512 | 画像サイズ px（64〜2048） |
| `format` | string | `png` | `png` / `svg` |

**レスポンス:** 画像バイナリ（`image/png` または `image/svg+xml`）

**QR コードの中身の例:**
```
https://awa-farm.pages.dev/?ref=qr&p=ninjin
```

---

## フォロワー向けエンドポイント

認証: `Authorization: Bearer {session_token}`

### `POST /follow/{maker_id}`

作り手をフォロー。

**レスポンス:**
```json
{ "ok": true }
```

---

### `DELETE /follow/{maker_id}`

フォロー解除。

**レスポンス:**
```json
{ "ok": true }
```

---

### `GET /feed`

フォロー中の作り手の新着情報。

**クエリパラメータ:**

| パラメータ | 型 | デフォルト | 説明 |
|---|---|---|---|
| `limit` | int | 20 | 取得件数（最大 50） |
| `before` | datetime | — | カーソルページネーション |

**レスポンス:**
```json
{
  "items": [
    {
      "type": "blog",
      "maker": { "id": "awa-farm", "name": "阿波自然農園", "avatar": "..." },
      "title": "春野菜の植え付けが始まりました",
      "excerpt": "今年も春野菜のシーズンが到来しました。",
      "url": "https://awa-farm.pages.dev/blog/spring-planting.html",
      "thumbnail": "...",
      "published_at": "2026-03-20T10:00:00Z"
    },
    {
      "type": "event",
      "maker": { "id": "awa-farm", "name": "阿波自然農園", "avatar": "..." },
      "title": "いちご狩り体験",
      "date": "2026-04-05",
      "url": "https://awa-farm.pages.dev/events/strawberry-picking.html",
      "published_at": "2026-03-18T09:00:00Z"
    }
  ]
}
```

---

## エラーレスポンス

全 API で統一した形式。

```json
{
  "ok": false,
  "error": {
    "code": "INVALID_TOKEN",
    "message": "サイトトークンが無効です"
  }
}
```

| HTTP | code | 説明 |
|---|---|---|
| 400 | `INVALID_REQUEST` | リクエスト形式が不正 |
| 401 | `INVALID_TOKEN` | トークンが無効・期限切れ |
| 401 | `AUTH_REQUIRED` | 認証ヘッダーがない |
| 403 | `FORBIDDEN` | 権限がない |
| 404 | `NOT_FOUND` | リソースが存在しない |
| 429 | `RATE_LIMITED` | レート制限超過 |
| 500 | `INTERNAL_ERROR` | サーバー内部エラー |

---

## レート制限

| エンドポイント | 制限 |
|---|---|
| `POST /analytics/collect` | IP あたり 60 req/min |
| `POST /auth/signin` | IP あたり 10 req/min |
| `POST /makers/{id}/notify` | maker あたり 10 req/day |
| その他 GET | トークンあたり 120 req/min |

429 レスポンスに `Retry-After` ヘッダーを含む。
