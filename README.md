# aiseed

> [!WARNING]
> **このプロジェクトは廃止されました（2026-12-08）。**
> 今後の開発・保守・サポートは行いません。リポジトリは参照用としてのみ残しています。
> サーバー（hub.aiseed.jp）・アプリの提供も終了します。
> 必要な部分（公開した記録への QR、人を追わない閲覧の数え方）は [seed](https://github.com/aiseed-dev/seed) に引き継ぎました（seed の `docs/設計書.md` §5.35）。

**AI と一緒に作る、はじめてのホームページ**

ものづくりの人には、すでに「もの」がある。
それをスマホで撮れば、AI が一緒にホームページを作ってくれる。
QR コードで、お客さんと繋がることができる。

**ものがある → 撮る → AI と一緒にサイトができる → QR で繋がる → 起業**

## 概要

```
  物理世界のもの        aiseed hub アプリ       デジタル世界
  ─────────────        ──────────────────     ──────────
  手作り野菜            📷 撮影               ホームページ
  焼きたてパン     →    🤖 AI と一緒に作る →   QR コード
  陶芸作品              📱 スマホで完結        アクセス解析
```

### 原則

- **AI と一緒に作る** — 写真を撮るだけで AI がサイトを生成。デザインや文章の知識は不要
- **QR は個別サイトへ直接** — hub を経由せず、サイトに直接アクセス
- **個人を追跡しない** — Cookie 不使用・IP 保存なしの軽量解析
- **作り手は無料** — スマホだけで起業できる

## リポジトリ構成

```
aiseed-hub/
├── server/          # Python (FastAPI) API サーバー
├── app/             # Flutter モバイルアプリ (iOS / Android)
├── analytics/       # a.js アクセス解析スクリプト
├── deploy/          # nginx / systemd 設定
└── docs/            # 設計書
```

## クイックスタート

#### 1. データベース

```bash
# PostgreSQL を起動済みの前提
createdb aiseed_hub
psql aiseed_hub < server/schema.sql
```

#### 2. API サーバー

```bash
cd server
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # 環境変数を編集
uvicorn app.main:app --reload --port 8080
```

サーバーが起動したら http://localhost:8080/docs で OpenAPI ドキュメントを確認できます。

#### 3. アクセス解析スクリプト

```bash
cd analytics
npm install
npm run build          # dist/a.js に出力
npm run size           # gzip サイズ確認（< 2KB 目標）
```

#### 4. Flutter アプリ

```bash
cd app
flutter pub get
flutter run
```

## API エンドポイント一覧

### 公開（認証不要）

| メソッド | パス | 説明 |
|---|---|---|
| `GET` | `/api/v1/ping` | 接続テスト |
| `GET` | `/api/v1/makers` | 作り手一覧 |
| `GET` | `/api/v1/makers/{id}` | 作り手プロフィール |
| `GET` | `/api/v1/discover` | 作り手を発見 |
| `POST` | `/api/v1/analytics/collect` | アクセス解析ビーコン受信 |
| `POST` | `/api/v1/auth/signin` | Google / Apple サインイン |

### 作り手向け（サイトトークン認証）

| メソッド | パス | 説明 |
|---|---|---|
| `POST` | `/api/v1/makers/sync` | サイトデータ同期 |
| `GET` | `/api/v1/analytics/{id}/summary` | アクセス解析サマリー |
| `GET` | `/api/v1/analytics/{id}/realtime` | リアルタイム解析 |
| `GET` | `/api/v1/makers/{id}/followers` | フォロワー統計 |
| `POST` | `/api/v1/makers/{id}/notify` | フォロワーに通知 |
| `GET` | `/api/v1/qr/{id}` | QR コード画像生成 |

### フォロワー向け（セッショントークン認証）

| メソッド | パス | 説明 |
|---|---|---|
| `POST` | `/api/v1/follow/{id}` | フォロー |
| `DELETE` | `/api/v1/follow/{id}` | フォロー解除 |
| `GET` | `/api/v1/feed` | フィード |

### サイトビルダー（セッショントークン認証）

| メソッド | パス | 説明 |
|---|---|---|
| `GET` | `/api/v1/sites/templates` | テンプレート一覧 |
| `POST` | `/api/v1/sites/build` | サイト生成（非同期） |
| `GET` | `/api/v1/sites/builds/{build_id}` | ビルド状態確認 |
| `POST` | `/api/v1/sites/images/upload` | 画像アップロード |
| `GET` | `/api/v1/sites/{maker_id}/data` | サイトデータ取得 |
| `PUT` | `/api/v1/sites/{maker_id}` | サイト更新（非同期） |
| `DELETE` | `/api/v1/sites/{maker_id}` | サイト削除 |
| `GET` | `/api/v1/sites/{maker_id}/export` | PC 版エクスポート |

## 技術スタック

| コンポーネント | 技術 |
|---|---|
| API サーバー | Python 3.12 + FastAPI + SQLAlchemy (async) |
| データベース | PostgreSQL 16 |
| DB マイグレーション | Alembic |
| モバイルアプリ | Flutter (Dart) + Riverpod |
| 認証 | Google Sign-In / Apple Sign-In |
| プッシュ通知 | Firebase Cloud Messaging (FCM) |
| サイト生成 AI | Claude API (Anthropic) |
| サイトホスティング | nginx 静的配信（自宅サーバー / VPS） |
| 画像処理 | Pillow (WebP 変換、リサイズ、EXIF 除去) |
| アクセス解析 | a.js (< 2KB, Cookie 不使用) |
| QR コード | qrcode (Python) |
| リバースプロキシ | nginx |
| CDN / DDoS 対策 | Cloudflare（前面のみ） |

## 環境変数

`server/.env.example` を `server/.env` にコピーして編集してください。

| 変数 | 説明 |
|---|---|
| `DATABASE_URL` | PostgreSQL 接続文字列 |
| `GOOGLE_CLIENT_ID` | Google OAuth クライアント ID |
| `APPLE_TEAM_ID` / `APPLE_KEY_ID` | Apple Sign-In 設定 |
| `SESSION_SECRET` | セッショントークン署名用シークレット |
| `SITE_TOKEN_SECRET` | サイトトークン生成用シークレット |
| `FCM_SERVICE_ACCOUNT_PATH` | FCM サービスアカウント JSON パス |
| `ANTHROPIC_API_KEY` | Claude API キー（サイト生成用） |
| `SITES_DIR` | サイト公開ディレクトリ（nginx で静的配信） |
| `SITES_BASE_URL` | サイトの公開 URL |
| `UPLOADS_DIR` | 画像保存ディレクトリ |

詳細は [server/.env.example](server/.env.example) を参照。

## テスト

```bash
cd server
pytest
```

## デプロイ

### systemd

```bash
sudo cp deploy/aiseed-hub.service /etc/systemd/system/
sudo systemctl enable aiseed-hub
sudo systemctl start aiseed-hub
```

### nginx

```bash
sudo cp deploy/nginx.conf /etc/nginx/sites-available/hub.aiseed.jp
sudo ln -s /etc/nginx/sites-available/hub.aiseed.jp /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
```

### Cloudflare（前面のみ）

Cloudflare は CDN / DDoS 対策 / SSL 終端として前面に配置。
サイトのホスティングやストレージには使わない。

## ドキュメント

- [設計書](docs/aiseed-hub.md) — コンセプト・API 仕様・DB スキーマ・画面構成
- [API リファレンス](docs/api-reference.md) — 全エンドポイントの詳細
- [開発ガイド](docs/development.md) — 開発環境・コーディング規約・テスト
- [サイトビルダー仕様](docs/mobile-site-builder.md) — スマホ体験版サイトビルダー
- [PC 版 web cowork 仕様概要](docs/spec-summary.md) — デスクトップ版の概要
- [実装方針](docs/implementation-plan.md) — フェーズ別の実装計画

## ライセンス

[GNU Affero General Public License v3.0](LICENSE)（AGPL-3.0-or-later）
