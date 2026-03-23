# データベース設計

aiseed hub の PostgreSQL データベーススキーマ。

---

## ER 図

```
makers ─────────┬──< products
                ├──< events
                ├──< blog_posts
                ├──< notifications
                ├──< sites ──── followers
                ├──< site_builds ──── followers
                ├──< site_images
                │
                └──< follows >──── followers

pageviews (独立、site_id で makers と論理的に関連)
```

---

## テーブル定義

### makers

作り手（aiseed web creator でサイトを作った事業者・個人）。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `maker_id` | TEXT | PK | サイト識別子（例: `awa-farm`） |
| `site_url` | TEXT | NOT NULL, UNIQUE | サイト URL |
| `site_token` | TEXT | NOT NULL | Bearer トークン（bcrypt ハッシュ保存） |
| `name` | TEXT | NOT NULL | 表示名 |
| `description` | TEXT | | 説明文 |
| `avatar_url` | TEXT | | アバター画像 URL |
| `region` | TEXT | | 地域（例: `徳島県名西郡`） |
| `category` | TEXT | | 業種（例: `農業`） |
| `language` | TEXT | DEFAULT 'ja' | 言語コード |
| `listing` | BOOLEAN | DEFAULT FALSE | hub の「発見」に掲載するか |
| `created_at` | TIMESTAMPTZ | DEFAULT now() | 登録日時 |
| `updated_at` | TIMESTAMPTZ | DEFAULT now() | 更新日時 |

### products

作り手の商品。`POST /makers/sync` で一括同期。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `id` | SERIAL | PK | 内部 ID |
| `maker_id` | TEXT | FK → makers, CASCADE | 作り手 ID |
| `product_id` | TEXT | UNIQUE(maker_id, product_id) | 商品識別子（例: `ninjin`） |
| `name` | TEXT | NOT NULL | 商品名 |
| `description` | TEXT | | 説明 |
| `price` | TEXT | | 価格表示 |
| `season` | TEXT | | 旬の時期 |
| `thumbnail` | TEXT | | サムネイル URL |
| `sort_order` | INT | DEFAULT 0 | 表示順 |

### events

作り手のイベント。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `id` | SERIAL | PK | 内部 ID |
| `maker_id` | TEXT | FK → makers, CASCADE | 作り手 ID |
| `title` | TEXT | NOT NULL | イベント名 |
| `description` | TEXT | | 説明 |
| `event_date` | DATE | | 開催日 |
| `url` | TEXT | | 詳細ページ URL |
| `thumbnail` | TEXT | | サムネイル URL |
| `created_at` | TIMESTAMPTZ | DEFAULT now() | 登録日時 |

### blog_posts

作り手のブログ記事。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `id` | SERIAL | PK | 内部 ID |
| `maker_id` | TEXT | FK → makers, CASCADE | 作り手 ID |
| `title` | TEXT | NOT NULL | 記事タイトル |
| `excerpt` | TEXT | | 抜粋 |
| `url` | TEXT | NOT NULL | 記事 URL |
| `thumbnail` | TEXT | | サムネイル URL |
| `published_at` | TIMESTAMPTZ | NOT NULL | 公開日時 |
| `created_at` | TIMESTAMPTZ | DEFAULT now() | 登録日時 |

### followers

hub アプリで作り手をフォローした人。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `follower_id` | TEXT | PK | ユーザー ID（例: `u_abc123`） |
| `auth_provider` | TEXT | NOT NULL | `google` / `apple` |
| `auth_sub` | TEXT | NOT NULL, UNIQUE | IdP の subject claim |
| `display_name` | TEXT | | 表示名 |
| `avatar_url` | TEXT | | アバター URL |
| `device_token` | TEXT | | プッシュ通知用デバイストークン（iOS: APNs / Android: FCM） |
| `os_type` | TEXT | | `ios` / `android` |
| `created_at` | TIMESTAMPTZ | DEFAULT now() | 登録日時 |

**プライバシー:** フォロワーの個人情報（メールアドレス等）は作り手に公開しない。作り手が見れるのは「フォロワー数」のみ。

**プッシュ通知:** `os_type` に基づいてサーバーが配信先を振り分ける。iOS は APNs HTTP/2、Android は FCM HTTP v1 API に直接送信。

### follows

フォロー関係（多対多）。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `follower_id` | TEXT | PK, FK → followers, CASCADE | フォロワー ID |
| `maker_id` | TEXT | PK, FK → makers, CASCADE | 作り手 ID |
| `created_at` | TIMESTAMPTZ | DEFAULT now() | フォロー日時 |

### pageviews

アクセスログ。時系列データ。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `id` | BIGSERIAL | PK | 内部 ID |
| `site_id` | TEXT | NOT NULL | 作り手 ID（makers.maker_id と論理的に関連） |
| `page` | TEXT | NOT NULL | ページパス |
| `source` | TEXT | | リファラー種別（`qr` / `direct` / `search` / `sns`） |
| `product` | TEXT | | QR 商品パラメータ |
| `screen_w` | INT | | 画面幅 px |
| `created_at` | TIMESTAMPTZ | DEFAULT now() | 記録日時 |

**インデックス:** `idx_pageviews_site (site_id, created_at DESC)`

**スケーリング:**
- TimescaleDB を使う場合: `SELECT create_hypertable('pageviews', 'created_at');`
- 通常の PostgreSQL: 月次パーティションで対応

**プライバシー:** IP アドレスカラムは存在しない。個人を追跡しない。

### sites

スマホ体験版で作成されたサイト。1 フォロワーにつき 1 サイトまで。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `maker_id` | TEXT | PK, FK → makers, CASCADE | 作り手 ID（= サイト ID） |
| `follower_id` | TEXT | FK → followers, CASCADE, NOT NULL | 作成者 |
| `template` | TEXT | NOT NULL | テンプレート ID（例: `organic-farming`） |
| `style` | TEXT | NOT NULL | スタイル ID（例: `natural`） |
| `color_theme` | TEXT | NOT NULL | カラーテーマ ID（例: `earth`） |
| `site_data` | JSONB | NOT NULL | サイトデータ全体 |
| `site_url` | TEXT | | 公開 URL |
| `created_at` | TIMESTAMPTZ | DEFAULT now() | 作成日時 |
| `updated_at` | TIMESTAMPTZ | DEFAULT now() | 更新日時 |

### site_builds

サイトビルドの履歴。非同期ビルドの状態管理に使用。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `build_id` | TEXT | PK | ビルド ID（例: `build_abc123`） |
| `maker_id` | TEXT | FK → makers, CASCADE, NOT NULL | 作り手 ID |
| `follower_id` | TEXT | FK → followers, CASCADE, NOT NULL | リクエスト元ユーザー |
| `status` | TEXT | NOT NULL, DEFAULT 'building' | `building` / `complete` / `failed` |
| `site_url` | TEXT | | 完了時の公開 URL |
| `pages` | JSONB | | 生成されたページ一覧（例: `["index.html", "products.html"]`） |
| `error` | TEXT | | 失敗時のエラーメッセージ |
| `created_at` | TIMESTAMPTZ | DEFAULT now() | リクエスト日時 |
| `completed_at` | TIMESTAMPTZ | | 完了日時 |

### site_images

アップロードされた画像。WebP 変換・リサイズ済み。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `image_id` | TEXT | PK | 画像 ID（例: `img_abc123`） |
| `maker_id` | TEXT | FK → makers, CASCADE, NOT NULL | 作り手 ID |
| `purpose` | TEXT | NOT NULL | 用途: `hero` / `gallery` / `item` |
| `url` | TEXT | NOT NULL | 画像 URL |
| `width` | INT | | 幅 px |
| `height` | INT | | 高さ px |
| `created_at` | TIMESTAMPTZ | DEFAULT now() | アップロード日時 |

### notifications

送信済みの通知記録。

| カラム | 型 | 制約 | 説明 |
|---|---|---|---|
| `id` | SERIAL | PK | 内部 ID |
| `maker_id` | TEXT | FK → makers, CASCADE | 送信元の作り手 ID |
| `title` | TEXT | NOT NULL | 通知タイトル |
| `body` | TEXT | | 通知本文 |
| `url` | TEXT | | リンク先 URL |
| `thumbnail` | TEXT | | サムネイル URL |
| `sent_at` | TIMESTAMPTZ | DEFAULT now() | 送信日時 |

---

## インデックス

| テーブル | インデックス | 目的 |
|---|---|---|
| `pageviews` | `idx_pageviews_site (site_id, created_at DESC)` | 作り手別の解析クエリ高速化 |
| `makers` | `site_url` (UNIQUE) | URL での検索 |
| `products` | `(maker_id, product_id)` (UNIQUE) | 同期時の重複防止 |
| `followers` | `auth_sub` (UNIQUE) | IdP での検索 |

---

## 初期セットアップ

```bash
createdb aiseed_hub
psql aiseed_hub < server/schema.sql
```

## マイグレーション（Alembic）

```bash
cd server
alembic revision --autogenerate -m "description"
alembic upgrade head
```
