# 開発ガイド

aiseed hub の開発環境セットアップとコーディング規約。

---

## 前提条件

| ツール | バージョン |
|---|---|
| Python | >= 3.12 |
| PostgreSQL | >= 16 |
| Node.js | >= 20 |
| Flutter | >= 3.22 |
| Dart | >= 3.3 |

---

## 開発環境セットアップ

### 1. リポジトリをクローン

```bash
git clone https://github.com/aiseed-dev/aiseed-hub.git
cd aiseed-hub
```

### 2. データベース

```bash
# PostgreSQL が起動している前提
createdb aiseed_hub
psql aiseed_hub < server/schema.sql
```

または Docker で:

```bash
docker compose up -d db
```

### 3. API サーバー

```bash
cd server
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# .env を編集（DATABASE_URL など）
```

**起動:**

```bash
uvicorn app.main:app --reload --port 8080
```

- API: http://localhost:8080/api/v1/ping
- OpenAPI ドキュメント: http://localhost:8080/docs
- ReDoc: http://localhost:8080/redoc

### 4. アクセス解析スクリプト

```bash
cd analytics
npm install
npm run build    # src/a.js → dist/a.js (minified)
npm run size     # gzip サイズ確認
```

### 5. Flutter アプリ

```bash
cd app
flutter pub get
flutter run
```

### 6. Docker で一括起動

```bash
docker compose up -d
```

| サービス | ポート | 説明 |
|---|---|---|
| `db` | 5432 | PostgreSQL |
| `server` | 8080 | API サーバー |
| `analytics` | 8081 | a.js 配信（nginx） |

---

## プロジェクト構成

### server/ — API サーバー

```
server/
├── app/
│   ├── main.py              # FastAPI アプリ（ルーターマウント、CORS、lifespan）
│   ├── config.py            # pydantic-settings で環境変数読み込み
│   ├── database.py          # SQLAlchemy async engine / session
│   ├── models/              # SQLAlchemy ORM モデル
│   │   ├── base.py          # DeclarativeBase
│   │   ├── maker.py         # makers テーブル
│   │   ├── product.py       # products テーブル
│   │   ├── event.py         # events テーブル
│   │   ├── blog_post.py     # blog_posts テーブル
│   │   ├── follower.py      # followers テーブル
│   │   ├── follow.py        # follows テーブル
│   │   ├── pageview.py      # pageviews テーブル（時系列）
│   │   ├── notification.py  # notifications テーブル
│   │   └── site.py          # sites, site_builds, site_images テーブル
│   ├── routes/              # API ルーター
│   │   ├── analytics.py     # POST /analytics/collect, GET summary/realtime
│   │   ├── auth.py          # POST /auth/signin
│   │   ├── makers.py        # GET/POST makers, sync
│   │   ├── follow.py        # POST/DELETE /follow/{id}
│   │   ├── feed.py          # GET /feed
│   │   ├── discover.py      # GET /discover
│   │   ├── qr.py            # GET /qr/{id}
│   │   ├── notify.py        # POST /makers/{id}/notify
│   │   ├── ping.py          # GET /ping
│   │   └── site_builder.py  # サイトビルダー（テンプレート・ビルド・画像アップロード）
│   ├── services/            # ビジネスロジック
│   │   ├── auth_service.py
│   │   ├── analytics_service.py
│   │   ├── notification_service.py  # 振り分けロジック
│   │   ├── apns_service.py          # APNs HTTP/2 送信
│   │   ├── fcm_service.py           # FCM HTTP v1 API 送信
│   │   ├── image_service.py         # 画像処理（WebP 変換・リサイズ・EXIF 除去）
│   │   └── site_builder_service.py  # Claude HTML 生成 + ローカルファイル公開
│   └── middleware/
│       └── auth.py          # Bearer トークン検証
├── prompts/                 # テンプレート別 Claude プロンプト
│   ├── organic-farming/     #   system.md + natural.md, modern.md, retro.md
│   ├── natural-farming/     #   system.md + wabi.md, satoyama.md, earth.md
│   └── cafe/                #   system.md + warm.md, minimal.md, retro.md
├── schema.sql               # 生 SQL スキーマ
├── alembic/                 # DB マイグレーション
├── tests/                   # pytest テスト
├── requirements.txt
├── Dockerfile
└── .env.example
```

### app/ — Flutter モバイルアプリ

```
app/lib/
├── main.dart                # エントリポイント、BottomNavigationBar
├── models/
│   ├── maker.dart           # Maker / Product モデル
│   ├── follower.dart        # Follower モデル
│   ├── feed_item.dart       # FeedItem / FeedMaker モデル
│   ├── site_template.dart   # SiteTemplate モデル
│   └── site_build.dart      # SiteBuild モデル
├── screens/
│   ├── home_screen.dart     # ホーム（フィード）
│   ├── discover_screen.dart # 発見
│   ├── create_screen.dart   # 作る（サイトビルダー入口）
│   ├── notifications_screen.dart
│   ├── settings_screen.dart
│   ├── maker_profile_screen.dart
│   └── site_builder/        # サイトビルダーフロー
│       ├── template_select_screen.dart  # テンプレート選択
│       ├── basic_info_screen.dart       # 基本情報入力
│       ├── photo_screen.dart            # 写真追加
│       ├── design_screen.dart           # デザイン選択
│       ├── building_screen.dart         # 生成中
│       └── complete_screen.dart         # 完成
├── services/
│   ├── api_client.dart      # Dio ベースの API クライアント
│   ├── auth_service.dart    # Google Sign-In
│   ├── database_service.dart  # SQLite（sqflite）ローカル DB
│   └── push_service.dart    # プッシュ通知（APNs / FCM）
└── widgets/
    ├── maker_card.dart      # 作り手カード
    └── feed_item_card.dart  # フィードアイテムカード
```

### analytics/ — a.js

```
analytics/
├── src/a.js       # ソース（読みやすい版）
├── dist/a.js      # minified（ビルド成果物）
└── package.json   # terser でのビルドスクリプト
```

---

## データベース

### スキーマ

11 テーブル構成:

| テーブル | 説明 |
|---|---|
| `makers` | 作り手（サイト運営者） |
| `products` | 商品 |
| `events` | イベント |
| `blog_posts` | ブログ記事 |
| `followers` | フォロワー（アプリユーザー） |
| `follows` | フォロー関係（多対多） |
| `pageviews` | アクセスログ（時系列） |
| `notifications` | 送信済み通知 |
| `sites` | 体験版で作成されたサイト |
| `site_builds` | ビルド履歴・状態管理 |
| `site_images` | アップロード画像 |

### マイグレーション

初期セットアップには `schema.sql` を使用:

```bash
psql aiseed_hub < server/schema.sql
```

以降のスキーマ変更は Alembic で管理:

```bash
cd server

# マイグレーション生成
alembic revision --autogenerate -m "add column"

# マイグレーション実行
alembic upgrade head

# ロールバック
alembic downgrade -1
```

---

## テスト

```bash
cd server
pytest                # 全テスト
pytest -v             # 詳細表示
pytest tests/test_ping.py  # 個別テスト
```

---

## コーディング規約

### Python (server/)

- Python 3.12+ の型ヒントを使用（`str | None` 形式）
- async/await を使用（同期 I/O は禁止）
- Pydantic モデルでリクエスト/レスポンスを型定義
- SQLAlchemy 2.0 スタイル（`select()` 文）

### Dart (app/)

- 状態管理は `StatefulWidget` + `setState`（自己完結型 Widget）
- Riverpod・Provider 等の状態管理ライブラリは使わない
- コード生成やアノテーション等の糖衣構文は使わない
- ローカル DB は `sqflite` で SQLite を直接操作（Drift は使わない）
- プッシュ通知は iOS: APNs ネイティブ / Android: FCM（`firebase_messaging` は iOS では使わない）
- モデルクラスに `fromJson` ファクトリを実装
- 画面は `screens/`、再利用可能な UI は `widgets/` に配置

### JavaScript (analytics/)

- a.js は 2KB 以下を維持
- Cookie・個人追跡は一切使わない
- `navigator.sendBeacon()` を優先使用

---

## デプロイ

### 本番環境（Linux サーバー）

1. **サーバー起動** — systemd で永続化

```bash
sudo cp deploy/aiseed-hub.service /etc/systemd/system/
sudo systemctl enable --now aiseed-hub
```

2. **nginx 設定** — リバースプロキシ + 静的サイト配信

```bash
sudo cp deploy/nginx.conf /etc/nginx/sites-available/hub.aiseed.jp
sudo ln -s /etc/nginx/sites-available/hub.aiseed.jp /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

3. **Cloudflare（前面）** — CDN / DDoS 対策 / SSL 終端

Cloudflare はリバースプロキシとして前面に配置するのみ。
サイトのホスティングやストレージには使わない。

- Cloudflare DNS でドメインを管理（プロキシモード: オン）
- SSL モード: Full (Strict)
- オリジンサーバーの IP を隠蔽
- キャッシュで静的ファイルの配信を高速化

### Docker

```bash
docker compose up -d --build
```

---

## セキュリティ

- サイトトークンは bcrypt ハッシュで DB 保存
- セッショントークンは `ses_` + ランダム hex、TTL 90 日
- アクセス解析で IP アドレスは保存しない（レート制限のメモリ上での判定のみ）
- `a.js` は Cookie を使わない → バナー表示不要
- CORS は `POST /analytics/collect` で全 origin 許可（ビーコン用）
- プッシュ通知: APNs (.p8 Token-based) / FCM (サービスアカウント JSON) で直接送信
