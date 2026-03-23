# スマホサイトビルダー 仕様書

## コンセプト

**ものがある → 撮る → AI と一緒にサイトができる → QR で届ける**

ものづくりの人は物理世界に「もの」を持っている。
それをスマホのカメラで撮影するだけで、AI と一緒にホームページを作れる。
QR コードを商品タグや名刺に貼れば、そのまま宣伝になり、起業できる。

```
物理世界のもの
│
│ 📷 スマホで撮影
▼
aiseed アプリ
│
│ 🤖 Claude が HTML 生成 → サーバーに公開
│ 📊 a.js 自動埋め込み
▼
ホームページ公開 + QR コード生成
```

### デスクトップ版との違い

| 項目 | デスクトップ版 (web cowork) | スマホ体験版 (hub アプリ内) |
|------|---|---|
| プラットフォーム | Flet (Python) デスクトップアプリ | Flutter モバイルアプリ (hub 内) |
| サイト生成 | Claude Agent SDK / Jinja2 | サーバー側 Claude バッチ生成 |
| デプロイ先 | ユーザーの CF / SSH / FTP | aiseed サーバー（nginx 静的配信） |
| ドメイン | 任意 | `sites.aiseed.jp/{maker_id}/` |
| テンプレート | JSON でフル定義、自由度高 | プリセットから選ぶだけ、簡易 |
| 画像 | digiKam 連携、WebP 変換 | スマホカメラ撮影 / フォトライブラリ |
| プラグイン | 自由に追加可能 | 固定（ブログのみ等） |
| 料金 | 無料（ユーザーが自分で環境用意） | 無料（aiseed サーバーで運用） |
| hub 連携 | オプトイン（選択制） | 自動（a.js 自動埋め込み） |

---

## ユーザーフロー

### 1. サイト作成開始

```
hub アプリ → 作り手タブ → 「サイトを作る」ボタン
```

作り手として登録済みでない場合は、ここで作り手登録も兼ねる。

### 2. テンプレート選択

```
┌─────────────────────────┐
│  どんなサイトを作る？      │
│                          │
│  🌿 農園・直売所          │
│  🌾 自然農法の暮らし       │
│  ☕ カフェ・飲食店         │
│  🍞 パン・焼き菓子         │
│  🏺 陶芸・クラフト         │
│  🍯 養蜂・ハーブ           │
│  🧵 体験教室・ワークショップ│
│  🏡 民泊・ゲストハウス       │
│                          │
└─────────────────────────┘
```

デスクトップ版のテンプレート JSON をベースに、スマホ向けに簡略化したプリセットを用意。

### 3. 基本情報入力

テンプレートの `data_sections` から、最低限の項目だけを表示。

```
┌─────────────────────────┐
│  基本情報                  │
│                          │
│  名前                     │
│  ┌──────────────────┐    │
│  │ 阿波自然農園       │    │
│  └──────────────────┘    │
│                          │
│  ひとこと紹介              │
│  ┌──────────────────┐    │
│  │ 自然農法で育てた    │    │
│  │ 野菜を直売          │    │
│  └──────────────────┘    │
│                          │
│  地域                     │
│  ┌──────────────────┐    │
│  │ 徳島県名西郡       │    │
│  └──────────────────┘    │
│                          │
│  カテゴリ                  │
│  [農業 ▼]                │
│                          │
│         [次へ →]          │
└─────────────────────────┘
```

### 4. 写真追加

```
┌─────────────────────────┐
│  写真を追加                │
│                          │
│  メイン写真（ヒーロー画像）  │
│  ┌──────┐                │
│  │  📷  │ タップで選択     │
│  │  +   │                │
│  └──────┘                │
│                          │
│  その他の写真（任意）       │
│  ┌──────┐ ┌──────┐       │
│  │  📷  │ │  📷  │       │
│  │  +   │ │  +   │       │
│  └──────┘ └──────┘       │
│                          │
│         [次へ →]          │
└─────────────────────────┘
```

- **カメラ撮影を重視** — ものづくりの現場でそのまま撮影してサイトに使える
- ボトムシートで「カメラで撮影」/「フォトライブラリから選択」を選べる
- メイン写真 1 枚 + ギャラリー写真 最大 20 枚
- 写真の削除・差し替えが可能
- アップロード時に自動で WebP 変換 + リサイズ（max 1600px）+ EXIF 除去
- サーバーのローカルファイルシステムに保存（nginx で配信）

### 5. デザイン選択

```
┌─────────────────────────┐
│  デザインを選ぶ            │
│                          │
│  ┌───────┐ ┌───────┐     │
│  │ ナチュ │ │ モダン │     │
│  │ ラル  │ │       │     │
│  │  ✓   │ │       │     │
│  └───────┘ └───────┘     │
│  ┌───────┐ ┌───────┐     │
│  │ レトロ │ │シンプル│     │
│  │       │ │       │     │
│  └───────┘ └───────┘     │
│                          │
│  カラー                   │
│  🟤 アースカラー  ✓        │
│  🟢 グリーン               │
│  🔵 ブルー                │
│                          │
│      [公開する →]          │
└─────────────────────────┘
```

### 6. 生成リクエスト

```
┌─────────────────────────┐
│                          │
│  サイトを作成しています     │
│                          │
│  完成したら通知で          │
│  お知らせします 🔔         │
│                          │
│  このまま待つことも        │
│  アプリを閉じることも      │
│  できます                 │
│                          │
└─────────────────────────┘
```

Claude バッチ生成 + CF デプロイは非同期。
ユーザーはアプリを閉じても push 通知で完了を知れる。

### 7. 完成（push 通知 → タップで表示）

```
┌─────────────────────────┐
│                          │
│       🎉 公開しました！    │
│                          │
│  https://sites.aiseed.jp │
│    /awa-farm/            │
│                          │
│  [サイトを見る]            │
│  [QR コードを作る]         │
│  [編集する]               │
│  [SNS でシェア]           │
│                          │
└─────────────────────────┘
```

### 生成失敗時

```
┌─────────────────────────┐
│                          │
│  サイトの作成に            │
│  失敗しました              │
│                          │
│  [もう一度試す]            │
│                          │
└─────────────────────────┘
```

---

## サイト生成方式

### サーバーサイド生成

スマホからは直接 Claude を呼ばず、aiseed サーバーが生成を担当。

```
hub アプリ
│
│ POST /api/v1/sites/build
│ { template, data, images }
│
▼
aiseed サーバー
│
│ Claude API（Batch）で HTML 生成
│   site_data + テンプレート指示 → Claude → HTML
│
▼
ローカルファイルシステムに書き出し（nginx で配信）
│
├─ a.js 自動埋め込み（全ページ）
├─ feed.json 自動生成
│
▼
公開 URL を返す
```

**方針: Claude バッチ生成に統一。プレビューなし。**

Jinja2 テンプレートは使わず、生成方式を Claude に一本化する。
プレビューも設けない（テンプレート選択 + スタイル選択の画面で十分イメージできる）。
Anthropic の余剰クォータで当面は無料運用が可能。

利用者が増えて生成コストが無視できなくなった段階では、
有料プランではなく **PC 版 web cowork への移行を推奨** する。
PC 版ではユーザー自身の Claude API キーと自前のサーバーを使うため、
aiseed 側のコストは発生しない。
体験版は「入口」として無料を維持し、本格運用は PC 版に誘導する。

### 生成失敗時

Claude API の一時的なエラー時は、ユーザーに再試行してもらう。
サーバー側でのフォールバック生成は行わない（Jinja2 等の別方式を保守しない）。

### テンプレート指示（プロンプト）

テンプレートごとにスタイル・構成を指示するプロンプトを管理する。

```
aiseed サーバー上のテンプレート指示:
prompts/
├── organic-farming/
│   ├── system.md          # 農園サイト共通の構成指示
│   ├── natural.md         # ナチュラルスタイル指示
│   ├── modern.md          # モダンスタイル指示
│   └── retro.md
├── cafe/
│   ├── system.md
│   ├── warm.md
│   ├── minimal.md
│   └── ...
```

---

## データモデル

### サイトデータ（スマホ版）

デスクトップ版の `site_data.json` の簡易版。

```json
{
  "_aiseed": {
    "version": "1.0",
    "generator": "aiseed-hub-app",
    "template": "organic-farming",
    "style": "natural",
    "color_theme": "earth"
  },
  "basic": {
    "name": "阿波自然農園",
    "description": "自然農法で育てた野菜を直売しています",
    "region": "徳島県名西郡",
    "category": "農業"
  },
  "contact": {
    "address": "徳島県名西郡神山町...",
    "phone": "088-XXX-XXXX",
    "email": "info@awa-farm.example.com",
    "hours": "9:00〜17:00",
    "instagram": "@awa_farm"
  },
  "images": {
    "hero": "hero.webp",
    "gallery": ["img1.webp", "img2.webp"]
  },
  "items": [
    {
      "name": "黒田五寸人参",
      "description": "在来種。甘みが強い",
      "price": "¥400/袋",
      "image": "ninjin.webp"
    }
  ],
  "pages": [
    {"filename": "index.html", "title": "トップページ"},
    {"filename": "products.html", "title": "商品一覧"},
    {"filename": "about.html", "title": "農園について"}
  ]
}
```

### デスクトップ版との互換性

スマホ版で作ったサイトは、デスクトップ版 web cowork でも開けるようにする。

```
スマホで作成 → site_data.json をエクスポート → デスクトップ版でインポート
                                               → フル機能で編集・カスタマイズ
```

これにより「体験版で始めて、本格版に移行」の導線が作れる。

---

## 制約

- **1ユーザーにつき1サイト** まで作成可能
- 2つ目のサイトが必要な場合は PC 版 web cowork への移行を案内

---

## API エンドポイント（追加分）

### `POST /api/v1/sites/build`

サイト生成をリクエストする（非同期）。Claude バッチ生成 + CF デプロイに
20〜60秒かかるため、即座に `build_id` を返し、完了は push 通知で伝える。

**Headers:** `Authorization: Bearer {session_token}`

**Request:**
```json
{
  "maker_id": "awa-farm",
  "template": "organic-farming",
  "style": "natural",
  "color_theme": "earth",
  "data": {
    "basic": { "name": "阿波自然農園", "..." : "..." },
    "contact": { "..." : "..." },
    "items": [...]
  },
  "images": ["image_upload_id_1", "image_upload_id_2"]
}
```

**Response (即座に返す):**
```json
{
  "ok": true,
  "build_id": "build_abc123",
  "status": "building"
}
```

**完了時の push 通知ペイロード:**
```json
{
  "type": "site_build_complete",
  "build_id": "build_abc123",
  "site_url": "https://sites.aiseed.jp/awa-farm/",
  "pages": ["index.html", "products.html", "about.html"]
}
```

**失敗時の push 通知ペイロード:**
```json
{
  "type": "site_build_failed",
  "build_id": "build_abc123",
  "error": "生成に失敗しました。もう一度お試しください。"
}
```

### `GET /api/v1/sites/builds/{build_id}`

ビルド状態を確認する（push 通知が届かなかった場合のポーリング用）。

**Response:**
```json
{
  "build_id": "build_abc123",
  "status": "building" | "complete" | "failed",
  "site_url": "https://sites.aiseed.jp/awa-farm/",
  "error": null
}
```

### `POST /api/v1/sites/images/upload`

画像をアップロードする（ビルド前に個別アップロード）。

**Headers:** `Authorization: Bearer {session_token}`

**Request:** `multipart/form-data`
- `file`: 画像ファイル
- `purpose`: `hero` / `gallery` / `item`

**Response:**
```json
{
  "ok": true,
  "image_id": "img_abc123",
  "url": "https://assets.aiseed.jp/uploads/awa-farm/img_abc123.webp",
  "width": 1600,
  "height": 1200
}
```

サーバー側で自動処理:
- WebP 変換
- リサイズ（max 1600px）
- EXIF 除去（プライバシー）

### `PUT /api/v1/sites/{maker_id}`

既存サイトを更新する（非同期）。毎回 Claude で全ページを再生成する。

**Headers:** `Authorization: Bearer {session_token}`

**Request:** `POST /api/v1/sites/build` と同じ形式

**Response:** `POST /api/v1/sites/build` と同じ（`build_id` を返し、完了は push 通知）

### `GET /api/v1/sites/{maker_id}/data`

サイトのデータを取得する（編集画面のデータ復元用）。

**Response:** site_data.json の内容

### `DELETE /api/v1/sites/{maker_id}`

サイトを削除する。

### `GET /api/v1/templates`

利用可能なテンプレート一覧を取得。

**Response:**
```json
{
  "templates": [
    {
      "id": "organic-farming",
      "name": "農園・直売所",
      "icon": "🌿",
      "description": "自然農法・有機農業の農園サイト",
      "styles": [
        {"id": "natural", "name": "ナチュラル", "preview": "https://..."},
        {"id": "modern", "name": "モダン", "preview": "https://..."}
      ],
      "color_themes": [
        {"id": "earth", "name": "アースカラー"},
        {"id": "green", "name": "グリーン"}
      ],
      "fields": [
        {"key": "name", "label": "農園名", "required": true},
        {"key": "description", "label": "紹介文", "required": true},
        {"key": "region", "label": "地域", "required": true}
      ],
      "item_fields": [
        {"key": "name", "label": "商品名"},
        {"key": "price", "label": "価格"},
        {"key": "description", "label": "説明"}
      ]
    }
  ]
}
```

---

## サイトホスティング（自宅サーバー / VPS）

### ローカルファイルシステム + nginx

体験版サイトは aiseed サーバーのローカルファイルシステムに書き出し、nginx で静的配信する。
クラウドサービスは使わない。

```
/var/www/aiseed-sites/
├── awa-farm/
│   ├── index.html
│   ├── products.html
│   ├── about.html
│   └── feed.json
├── tanaka-pottery/
│   ├── index.html
│   └── ...
└── uploads/
    ├── awa-farm/
    │   ├── img_abc123.webp
    │   └── img_def456.webp
    └── tanaka-pottery/
        └── ...

URL: https://sites.aiseed.jp/awa-farm/
     https://sites.aiseed.jp/tanaka-pottery/
```

nginx で `sites.aiseed.jp` を静的ファイルのルートに設定する。

### a.js 自動埋め込み

ビルド時に全ページの `</body>` 前に自動挿入:

```html
<script src="https://hub.aiseed.jp/a.js" data-site="awa-farm" defer></script>
```

hub 連携は体験版では強制（オプトアウト不可）。
デスクトップ版に移行すれば選択制になる。

### feed.json 自動生成

ビルド時に `output/feed.json` も生成:

```json
{
  "_aiseed": { "version": "1.0", "generator": "aiseed-hub-app" },
  "site": {
    "url": "https://sites.aiseed.jp/awa-farm/",
    "name": "阿波自然農園",
    "description": "自然農法で育てた野菜を直売しています"
  },
  "items": [
    {
      "type": "product",
      "name": "黒田五寸人参",
      "price": "¥400/袋",
      "url": "https://sites.aiseed.jp/awa-farm//products.html"
    }
  ],
  "updated_at": "2026-03-23T10:00:00+09:00"
}
```

---

## スマホ版の画面構成（hub アプリ内）

### BottomNavigationBar への統合

```
既存:
[ホーム]  [発見]  [通知]  [設定]

体験版追加後:
[ホーム]  [発見]  [作る]  [通知]  [設定]
                   ↑
             サイトビルダー
```

### 「作る」タブの画面遷移

```
作るタブ
├── サイト未作成 → 「サイトを作る」CTA
├── サイト作成済み → ダッシュボード
│   ├── サイトプレビュー（サムネイル）
│   ├── 「編集する」ボタン
│   ├── 「QR コード」ボタン
│   ├── アクセス数サマリー
│   └── 「デスクトップ版で本格編集 →」導線
│
└── 編集画面
    ├── 基本情報
    ├── 写真管理
    ├── 商品 / メニュー / 記事
    ├── デザイン変更
    └── 「更新する」ボタン
```

---

## デスクトップ版への移行パス

体験版は「入口」。本格運用は PC 版 web cowork への移行を推奨する。
これにより aiseed 側の生成コスト（Claude API）をユーザー側に移転でき、
体験版の無料を持続可能にする。

### 移行の動機付け

体験版では意図的に機能を絞り、PC 版への移行動機を作る。

| 体験版（スマホ） | PC 版（web cowork） |
|---|---|
| プリセットテンプレートのみ | Claude AI で自由にカスタマイズ |
| 固定ページ構成 | プラグインで自由に拡張 |
| `*.aiseed.jp` サブドメイン | 独自ドメイン対応 |
| aiseed の Claude クォータ消費 | ユーザー自身の API キー使用 |
| hub 連携は強制 | オプトイン/アウト選択可 |
| 画像枚数制限あり | 制限なし |

### 移行フロー

```
スマホ体験版で作成
│
│ 「もっと本格的に編集したい？」
│ 「独自ドメインで公開したい？」
│
▼
デスクトップ版 web cowork をダウンロード
│
│ site_data.json をインポート
│ （QR コード or URL 経由）
│
▼
デスクトップ版で編集
├── 自分の Claude API キーで生成（aiseed のコスト不要）
├── 自分のサーバーにデプロイ
├── プラグイン追加（ブログ、ギャラリー等）
├── SEO 設定
├── 独自ドメイン
└── hub 連携をオプトイン/アウト
```

### エクスポート API

```
GET /api/v1/sites/{maker_id}/export
```

デスクトップ版でインポートできる形式（site_data.json + 画像 zip）をダウンロード。

---

## 既存仕様との関係まとめ

### 再利用するもの

| 既存仕様 | 体験版での使い方 |
|---|---|
| テンプレート JSON (`data_sections`) | 入力フォームの項目定義（簡略化して使用） |
| Claude API | サーバー側バッチ生成で HTML を出力 |
| hub API (`/api/v1/sites/sync`) | ビルド時に自動で hub にデータ同期 |
| a.js アクセス解析 | 全サイトに自動埋め込み |
| feed.json | サイトごとに自動生成 |
| QR コード API (`/api/v1/qr/{maker_id}`) | サイト公開後に QR 生成 |
| Maker / Follower モデル | そのまま使用 |
| nginx 静的配信 | aiseed サーバーでホスティング |

### 体験版で省略するもの

| デスクトップ版の機能 | 体験版での扱い |
|---|---|
| Claude Agent SDK 直接生成 | サーバー側 Claude バッチ生成に置き換え |
| digiKam 連携 | スマホカメラ撮影 / フォトライブラリ（写真重視 UI） |
| プラグインシステム | 固定機能のみ |
| SSH / FTP デプロイ | aiseed サーバーのローカルファイルシステム |
| WordPress テーマ参照 | プリセットスタイルに置き換え |
| SEO 詳細設定 | 自動設定（基本的な OGP 等） |
| 静的ジェネレータモード切替 | 常に Claude バッチ生成 |
| MCP Server | 不要（サーバー側で直接処理） |

---

## 技術的な検討事項

### 画像ストレージ

ローカルファイルシステムに保存。nginx で静的配信する。

```
/var/www/aiseed-sites/uploads/{maker_id}/{image_id}.webp
```

### URL 方式

パスベースを採用: `sites.aiseed.jp/{maker_id}/`

シンプルで管理しやすい。
PC 版に移行すれば独自ドメインを使えるので、体験版の URL の長さは許容範囲。

### ビルド時間

- Claude バッチ生成: **10〜30秒**
- 画像アップロード: ユーザー操作時に事前アップロード済み
- ローカルファイル書き出し: **< 1秒**
- 合計: **10〜30秒**（非同期処理。push 通知で完了を伝える）
