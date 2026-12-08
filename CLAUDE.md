# aiseed hub

**廃止済み（2026-12-08）。** 新規開発は行わない。参照用のアーカイブ。

AI と一緒に作る、はじめてのホームページ。
ものがある → 撮る → AI と一緒にサイトができる → QR で繋がる → 起業。

## アーキテクチャ

- **server/**: Python (FastAPI) の API サーバー
- **app/**: Flutter モバイルアプリ（iOS / Android）
- **analytics/**: a.js アクセス解析スクリプト

## 開発コマンド

### サーバー
cd server && uvicorn app.main:app --reload --port 8080

### テスト
cd server && pytest

### DB マイグレーション
cd server && alembic upgrade head

### a.js ビルド
cd analytics && npm run build

## 設計書
docs/aiseed-hub.md を参照。API 仕様・DB スキーマ・画面構成の全てが記載されている。

## 原則
- 個人を追跡しない（Cookie なし、IP 保存なし）
- 作り手は無料
- QR コードは個別サイトに直接リンク（hub を経由しない）
