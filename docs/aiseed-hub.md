# aiseed hub 設計書

## コンセプト

ものづくりの人には、すでに **もの** がある。
それをスマホで撮れば、AI と一緒にホームページを作れる。
QR コードを貼れば、お客さんに届く。

**ものがある → 撮る → AI と一緒にサイトができる → QR で届ける**

aiseed は、AI と一緒にホームページを作る流れをスマホ 1 台で完結させるアプリです。

### なぜ「もの」から始まるか

- ものづくりの作り手は、商品・作品・畑・工房という **物理世界の資産** をすでに持っている
- 写真に撮るだけで、AI と一緒にサイトを作れる — 文章やデザインの知識は不要
- QR コードを商品タグや名刺に貼れば、そのまま宣伝になる
- **AI と一緒に作って、写真を撮るだけで起業できる** — それが aiseed の目指す世界

### 仕組み

- **QR コード** → 個別サイトに直接アクセス（hub を経由しない）
- **アクセス解析タグ** → 個別サイトに埋め込み、hub API にビーコン送信
- **hub アプリ** → サイト作成・QR 生成・フォロー・通知に専念

### 2つの役割

```
                        aiseed hub
                            │
                ┌───────────┴───────────┐
                ▼                       ▼
          作り手向け              フォロワー向け
          (maker)                (follower)

      アクセス解析を見る         作り手をフォロー
      フォロワーに通知           新着情報を受け取る
      QR コード生成              近くの作り手を発見
```

### 原則

- **QR は個別サイトへ直接**: hub のランディングページは不要。サイトに直接飛ぶ
- **アクセス解析でつながる**: 個別サイトに埋め込んだタグが hub に情報を送る
- **登録は1タップ**: Google / Apple ID でサインイン。パスワード不要
- **作り手は無料**: aiseed でサイトを作れば hub に無料で掲載される

---

## QR コードとアクセス解析の流れ

```
物理世界                          デジタル世界
──────────                        ──────────
手作り野菜の袋
名刺 / チラシ
商品タグ
    │
    │ QR コードを貼る
    │
    ▼
[QR コード]
    │
    │ スキャン
    │
    ▼
awa-farm.pages.dev/?ref=qr&p=ninjin     ← 個別サイトに直接アクセス
    │
    │  ページに埋め込まれた aiseed analytics タグ:
    │  <script src="https://hub.aiseed.jp/a.js" data-site="awa-farm"></script>
    │
    │  ビーコン送信 ──→  POST hub.aiseed.jp/api/v1/analytics/collect
    │                    {
    │                      site: "awa-farm",
    │                      page: "/",
    │                      ref: "qr",
    │                      product: "ninjin",
    │                      ts: 1711100000
    │                    }
    │
    ▼
hub API に記録
    │
    ▼
作り手が hub アプリで確認:
    「今月 QR から 83人来た」
    「人参の QR が一番人気」
    「日曜日にアクセスが多い」
```

### QR コードの URL

```
https://awa-farm.pages.dev/?ref=qr&p=ninjin

- ref=qr       ... QR コードから来たことを示す
- p=ninjin     ... どの商品の QR から来たか（任意）
```

hub を経由しないので、サイトが直接開く。
シンプルで高速。オフラインの個別サイトとしても完全に機能する。

---

## aiseed analytics タグ

### 個別サイトへの埋め込み

aiseed web cowork のビルド時に、全ページの `</body>` 前に自動挿入:

```html
<script
  src="https://hub.aiseed.jp/a.js"
  data-site="awa-farm"
  defer
></script>
```

### a.js の動作

軽量スクリプト（< 2KB）。以下を hub API に送信:

```
送信するもの:
  - サイトID (data-site)
  - ページパス
  - リファラー種別 (qr / direct / search / sns)
  - 商品パラメータ (?p=xxx)
  - タイムスタンプ
  - 画面サイズ（モバイル/デスクトップ判定用）

送信しないもの:
  - Cookie / ユーザーID
  - IP アドレス（サーバー側で破棄）
  - 個人を特定する情報
```

GA と違い、**個人を追跡しない**。
ページビュー・リファラー・QR 商品別の集計だけ。
Cookie 不要なのでバナー表示も不要。

### hub に掲載しない場合

アクセス解析タグの埋め込みはオプトイン。
「aiseed hub に掲載する」のチェックを外せばタグは挿入されない。

---

## ユーザーモデル

### 作り手 (Maker)

aiseed web cowork でサイトを作った事業者・個人。

```json
{
  "maker_id": "awa-farm",
  "site_url": "https://awa-farm.pages.dev",
  "name": "阿波自然農園",
  "description": "自然農法で育てた野菜を直売しています",
  "avatar": "https://awa-farm.pages.dev/images/avatar.webp",
  "region": "徳島県名西郡",
  "category": "農業",
  "registered_at": "2026-03-01T00:00:00Z",
  "follower_count": 42,
  "products": [...],
  "feed": {...}
}
```

### フォロワー (Follower)

hub アプリで作り手をフォローした人。

```json
{
  "follower_id": "u_abc123",
  "auth_provider": "google",
  "display_name": "田中",
  "avatar_url": "https://...",
  "following": ["awa-farm", "tanaka-design"],
  "created_at": "2026-03-20T00:00:00Z"
}
```

**プライバシー:**
- フォロワーの個人情報（メールアドレス等）は作り手に公開しない
- 作り手が見れるのは「フォロワー数」と「匿名の表示名」のみ
- フォロワーはいつでもフォロー解除・アカウント削除可能

---

## 認証

### フォロワー認証（Google / Apple Sign-In）

hub アプリ内で Google / Apple のネイティブサインインを使用。

```
POST /api/v1/auth/signin
```

```json
{
  "provider": "google",
  "id_token": "eyJhbGciOiJSUzI1NiIs..."
}
```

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

- 初回サインインで自動的にアカウント作成（明示的な「登録」ステップなし）

### 作り手認証（サイトトークン）

aiseed web cowork からのデータ同期に使用。

```
Authorization: Bearer {site_token}
```

---

## API エンドポイント

### アクセス解析

#### `POST /api/v1/analytics/collect`

個別サイトの a.js からビーコンを受信。

**Request:**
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

フィールド名は短縮してペイロードを最小化。

| フィールド | 意味 |
|---|---|
| `s` | サイトID |
| `p` | ページパス |
| `r` | リファラー種別 (qr / direct / search / sns) |
| `pr` | 商品パラメータ（QR 経由時） |
| `t` | タイムスタンプ（epoch秒） |
| `w` | 画面幅 px |

**Response:** `204 No Content`

CORS ヘッダーで全 origin を許可（個別サイトのドメインは多数あるため）。

#### `GET /api/v1/analytics/{maker_id}/summary`

アクセス解析サマリー（作り手向け）。

**Headers:** `Authorization: Bearer {site_token}`

```json
{
  "period": "30d",
  "total_views": 1234,
  "unique_visitors": 456,
  "by_source": {
    "qr": 312,
    "direct": 89,
    "search": 45,
    "sns": 10
  },
  "by_product": [
    { "product": "ninjin", "views": 180 },
    { "product": "tomato", "views": 95 },
    { "product": null, "views": 37 }
  ],
  "by_page": [
    { "page": "/", "views": 500 },
    { "page": "/products.html", "views": 300 },
    { "page": "/blog/spring.html", "views": 120 }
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

#### `GET /api/v1/analytics/{maker_id}/realtime`

リアルタイムのアクセス状況（直近30分）。

```json
{
  "active_visitors": 3,
  "recent_views": [
    { "page": "/", "source": "qr", "product": "ninjin", "ago": "2m" },
    { "page": "/products.html", "source": "direct", "ago": "5m" }
  ]
}
```

### 作り手向け

#### `POST /api/v1/sites/sync`

デプロイ時にサイトデータを同期する。

**Request:**
```json
{
  "_aiseed": {
    "version": "1.0",
    "generated": "2026-04-01T10:00:00+09:00",
    "generator": "aiseed-web-creator"
  },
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
      "description": "在来種。甘みが強く、丸かじりがおすすめ",
      "price": "¥400/袋",
      "season": "6月〜9月",
      "thumbnail": "https://awa-farm.pages.dev/images/ninjin.webp"
    }
  ],
  "events": [...],
  "blog": [...],
  "business": {
    "name": "阿波自然農園",
    "address": "徳島県名西郡神山町...",
    "hours": "9:00〜17:00"
  }
}
```

**Response:**
```json
{
  "ok": true,
  "maker_id": "awa-farm",
  "synced": { "products": 5, "events": 3, "blog": 2 }
}
```

#### `GET /api/v1/makers/{maker_id}/followers`

フォロワー統計（個人情報なし）。

```json
{
  "total": 42,
  "recent_7d": 5,
  "recent_30d": 18
}
```

#### `POST /api/v1/makers/{maker_id}/notify`

フォロワーにプッシュ通知を送る。

```json
{
  "title": "春野菜セットの販売を始めました",
  "body": "トマト、きゅうり、ナスの詰め合わせ。今週末まで送料無料。",
  "url": "https://awa-farm.pages.dev/buy.html",
  "thumbnail": "https://awa-farm.pages.dev/images/spring-set.webp"
}
```

#### `GET /api/v1/qr/{maker_id}`

QR コード画像を生成して返す。

| パラメータ | 型 | 説明 |
|---|---|---|
| `p` | string | 商品ID（任意） |
| `size` | int | 画像サイズ px（デフォルト: 512） |
| `format` | string | `png` / `svg`（デフォルト: png） |

QR コードの中身: `https://awa-farm.pages.dev/?ref=qr&p=ninjin`

**注意:** QR の URL は hub ではなく個別サイトを指す。

### フォロワー向け

#### `POST /api/v1/follow/{maker_id}`

作り手をフォロー。

**Headers:** `Authorization: Bearer {session_token}`

#### `DELETE /api/v1/follow/{maker_id}`

フォロー解除。

#### `GET /api/v1/feed`

フォロー中の作り手の新着情報。

**Headers:** `Authorization: Bearer {session_token}`

| パラメータ | 型 | 説明 |
|---|---|---|
| `limit` | int | 取得件数（デフォルト: 20） |
| `before` | datetime | カーソルページネーション |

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
      "url": "https://awa-farm.pages.dev/events/strawberry-picking.html"
    }
  ]
}
```

#### `GET /api/v1/discover`

作り手を発見する。

| パラメータ | 型 | 説明 |
|---|---|---|
| `region` | string | 地域 |
| `category` | string | 業種 |
| `sort` | string | `recent` / `popular` |
| `limit` | int | 取得件数 |

### 公開（認証不要）

#### `GET /api/v1/makers`

登録作り手の一覧。

#### `GET /api/v1/makers/{maker_id}`

作り手の公開プロフィール。

#### `GET /api/v1/ping`

接続テスト。

---

## Flutter アプリの画面構成

### フォロワー向け画面

```
┌─ BottomNavigationBar ────────────────┐
│                                       │
│  [ホーム]  [発見]  [通知]  [設定]       │
│                                       │
└───────────────────────────────────────┘

ホーム（フィード）:
  フォロー中の作り手の新着情報
  ブログ更新、イベント、お知らせ
  タップ → 個別サイトをアプリ内ブラウザで開く

発見:
  地域・業種で作り手を検索
  おすすめの作り手

通知:
  フォロー中の作り手からのお知らせ

設定:
  アカウント、通知設定、フォロー管理
```

### 作り手プロフィール画面（アプリ内）

```
┌─────────────────────────┐
│  ← 戻る                  │
│                          │
│  🌿 阿波自然農園          │
│  徳島県名西郡             │
│  自然農法で育てた         │
│  野菜を直売しています     │
│                          │
│  [★ フォローする]         │
│                          │
│  ── 商品 ──              │
│  📦 黒田五寸人参         │
│  📦 有機トマト           │
│                          │
│  ── 最近の投稿 ──        │
│  📝 春野菜の植え付け...  │
│                          │
│  🌐 サイトを見る →       │
└─────────────────────────┘
```

### 作り手向け画面（hub アプリ内の管理モード）

作り手として登録すると、アプリ内に管理タブが追加される。

```
┌─────────────────────────┐
│  📊 アクセス解析          │
│                          │
│  今月のアクセス            │
│  ┌────────────────────┐  │
│  │  1,234 PV          │  │
│  │  456 人             │  │
│  │  QR 経由 312 人     │  │
│  └────────────────────┘  │
│                          │
│  QR 商品別               │
│  🥕 人参    180 回       │
│  🍅 トマト   95 回       │
│  🍆 ナス     37 回       │
│                          │
│  日別推移                │
│  ▁▂▃▅▇▆▄▃▅▇█▆          │
│                          │
│  ── フォロワー ──        │
│  42人 (+5 今週)          │
│                          │
│  ── お知らせ配信 ──      │
│  [+ 新しいお知らせ]       │
│                          │
│  ── QR コード ──         │
│  [プロフィール QR]        │
│  [商品別 QR を生成]       │
└─────────────────────────┘
```

---

## aiseed web cowork との連携

### hub 機能は全て選択制

作り手はデプロイタブで hub の各機能を個別にオン/オフできる。

```
┌─ デプロイタブ ─────────────────────────┐
│                                         │
│  aiseed hub 連携                        │
│                                         │
│  ☐ hub に掲載する                       │
│    hub アプリの「発見」に表示される       │
│                                         │
│  ☐ アクセス解析を有効にする              │
│    サイトに解析タグを埋め込み、           │
│    hub アプリで PV・QR 経由数を確認       │
│                                         │
│  ☐ フォローバナーを表示する              │
│    サイトに「hub でフォロー」バナーを      │
│    表示し、アプリへ誘導する              │
│                                         │
└─────────────────────────────────────────┘
```

それぞれ独立しているので、好きな組み合わせで使える:

| 掲載 | 解析 | バナー | ユースケース |
|:---:|:---:|:---:|---|
| ON | ON | ON | フル活用。hub で見つけてもらい、サイトのアクセスも把握 |
| OFF | ON | OFF | hub には載せたくないが、自分のアクセス解析だけ欲しい |
| ON | OFF | OFF | hub に載せるが、解析は不要 |
| OFF | OFF | OFF | hub を一切使わない（デフォルト） |

### site_data.json の設定

```json
{
  "hub": {
    "maker_id": "awa-farm",
    "site_token": "st_...",
    "listing": false,
    "analytics": false,
    "follow_banner": false
  }
}
```

| キー | デフォルト | 説明 |
|---|---|---|
| `listing` | false | hub アプリの「発見」に掲載する |
| `analytics` | false | アクセス解析タグ (a.js) を埋め込む |
| `follow_banner` | false | 「hub でフォロー」バナーを表示する |

### アクセス解析タグの挿入

`analytics: true` の場合、ビルド時に全 HTML の `</body>` 前に:

```html
<script src="https://hub.aiseed.jp/a.js" data-site="awa-farm" defer></script>
```

### フォローバナーの挿入

`follow_banner: true` の場合、ビルド時に全ページのフッター付近に:

```html
<div class="aiseed-follow-banner">
  <p>この作り手をフォローして新着情報を受け取る</p>
  <a href="https://hub.aiseed.jp/app/follow/awa-farm">aiseed hub でフォロー</a>
</div>
```

リンク先の動作:
- アプリあり → アプリが開いてフォロー画面（Universal Links / App Links）
- アプリなし → ストアページへリダイレクト

バナーのデザインはテンプレートに合わせて CSS を調整。
非表示にしたいページがあれば、ページ単位で `no_follow_banner: true` も可能。

### デプロイ時の同期

`listing: true` の場合、デプロイ完了後に `POST /api/v1/sites/sync` を呼び、
サイト情報・商品・イベント・ブログを hub に同期。
hub アプリの「発見」や「フィード」に反映される。

### QR コード生成

データタブの各商品に「QR コード」ボタンを追加:

1. 商品の `id` を使って URL を組み立て
2. QR コード画像を生成（qrcode ライブラリ）
3. PNG ダウンロード or 印刷用 PDF 出力

```
URL: https://awa-farm.pages.dev/?ref=qr&p=ninjin
```

QR コードは hub の設定に関係なく常に使える（単なるサイト URL なので）。

---

## 技術スタック

### モバイルアプリ（Flutter）

| レイヤー | 技術 | 説明 |
|---|---|---|
| フレームワーク | Flutter (Dart) | iOS / Android 両対応 |
| 状態管理 | StatefulWidget + setState | 自己完結型 Widget。糖衣構文は使わない |
| 認証 | google_sign_in + sign_in_with_apple | ネイティブサインイン |
| HTTP | dio | API クライアント |
| プッシュ通知 | iOS: APNs ネイティブ / Android: FCM | ハイブリッド配信（詳細は後述） |
| ローカルDB | sqflite (SQLite 直接操作) | オフラインキャッシュ。ORM は使わない |
| チャート | fl_chart | アクセス解析の可視化 |

### サーバー（Linux）

| レイヤー | 技術 | 説明 |
|---|---|---|
| 言語 | Python (FastAPI) | Claude Code での開発効率を重視 |
| データベース | PostgreSQL | メインDB |
| 時系列データ | TimescaleDB or テーブルパーティション | アクセスログの効率的な格納 |
| 認証検証 | Google/Apple ID トークン検証 | JWT ライブラリ |
| プッシュ通知 | APNs HTTP/2 + FCM HTTP v1 API | 直接 API コール。SDK 不要 |
| QR コード生成 | qrcode (Python) | API で動的生成 |
| リバースプロキシ | nginx or Caddy | HTTPS 終端 |
| プロセス管理 | systemd | 永続化 |
| OS | Ubuntu LTS | 安定 |

### アクセス解析スクリプト（a.js）

| 項目 | 仕様 |
|---|---|
| サイズ | < 2KB (gzip) |
| Cookie | 使わない |
| 個人追跡 | しない |
| CORS | 全 origin 許可 |
| 送信方式 | navigator.sendBeacon() （ページ離脱時も確実に送信） |

### リポジトリ構成（案）

```
aiseed-hub/
├── app/                    # Flutter モバイルアプリ
│   ├── lib/
│   │   ├── models/         # データモデル
│   │   ├── services/       # API クライアント、認証
│   │   ├── screens/        # 画面
│   │   ├── widgets/        # 共通ウィジェット
│   │   └── main.dart
│   ├── android/
│   ├── ios/
│   └── pubspec.yaml
│
├── server/                 # Linux サーバー API
│   ├── routes/             # API エンドポイント
│   ├── models/             # DB モデル
│   ├── services/           # ビジネスロジック
│   └── main.dart (or main.py)
│
├── analytics/              # アクセス解析
│   └── a.js               # 個別サイトに埋め込むスクリプト
│
├── shared/                 # 型定義共有（Dart の場合）
│   └── lib/models/
│
└── deploy/
    ├── nginx.conf
    └── aiseed-hub.service
```

---

## 料金体系（案）

### 基本方針

**作り手もフォロワーも全機能無料。** 収益は広告のみ。

個人で起業した人にお金のハードルを作らない。
hub が成長してユーザーが増えれば、広告価値も上がる。

### 無料（全ユーザー）

- hub 掲載・検索
- QR コード生成
- フォロワー管理
- アクセス解析（無制限）
- お知らせ配信（無制限）
- データ API（連携パートナー向け）

### 無料に含まれるもの

- おすすめ枠（「発見」タブで hub が自動的にピックアップ）

おすすめ枠は hub 側のアルゴリズムで選出。新着・アクティブな作り手を自動的に紹介する。

### 有料：プロモーション

作り手が自分をもっと広めたい時に使う。

| プラン | 月額（案） | 内容 |
|---|---|---|
| **フィードプロモ** | ¥2,000 | フォロワー以外のフィードにも自分の投稿を表示。新規フォロワー獲得向け |
| **地域スポンサー** | 要相談 | 地域検索時に上位表示。自治体・観光協会も利用可 |

フィードに表示される形式は通常の作り手の投稿と同じ。
「プロモーション」ラベルが付く以外は普通のカードと同じ見た目。

作り手が自分のお金で自分を宣伝する仕組みなので、
外部の広告主の広告は入らない。

---

## feed.json 仕様

ビルド時に `output/feed.json` として自動生成。
サイト単体でも第三者が直接取得できる公開フィード。

```
https://awa-farm.pages.dev/feed.json
```

hub はこのフィードを定期取得することでも同期可能（pull 型）。
`POST /api/v1/sites/sync` は push 型の同期。

---

## データベーススキーマ

### makers テーブル

```sql
CREATE TABLE makers (
  maker_id    TEXT PRIMARY KEY,         -- "awa-farm"
  site_url    TEXT NOT NULL UNIQUE,
  site_token  TEXT NOT NULL,            -- Bearer トークン（bcrypt ハッシュ保存）
  name        TEXT NOT NULL,
  description TEXT,
  avatar_url  TEXT,
  region      TEXT,
  category    TEXT,
  language    TEXT DEFAULT 'ja',
  listing     BOOLEAN DEFAULT FALSE,    -- hub の「発見」に掲載するか
  created_at  TIMESTAMPTZ DEFAULT now(),
  updated_at  TIMESTAMPTZ DEFAULT now()
);
```

### products テーブル

```sql
CREATE TABLE products (
  id          SERIAL PRIMARY KEY,
  maker_id    TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  product_id  TEXT NOT NULL,            -- "ninjin"
  name        TEXT NOT NULL,
  description TEXT,
  price       TEXT,
  season      TEXT,
  thumbnail   TEXT,
  sort_order  INT DEFAULT 0,
  UNIQUE(maker_id, product_id)
);
```

### events テーブル

```sql
CREATE TABLE events (
  id          SERIAL PRIMARY KEY,
  maker_id    TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  title       TEXT NOT NULL,
  description TEXT,
  event_date  DATE,
  url         TEXT,
  thumbnail   TEXT,
  created_at  TIMESTAMPTZ DEFAULT now()
);
```

### blog_posts テーブル

```sql
CREATE TABLE blog_posts (
  id           SERIAL PRIMARY KEY,
  maker_id     TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  title        TEXT NOT NULL,
  excerpt      TEXT,
  url          TEXT NOT NULL,
  thumbnail    TEXT,
  published_at TIMESTAMPTZ NOT NULL,
  created_at   TIMESTAMPTZ DEFAULT now()
);
```

### followers テーブル

```sql
CREATE TABLE followers (
  follower_id   TEXT PRIMARY KEY,       -- "u_abc123"
  auth_provider TEXT NOT NULL,          -- "google" / "apple"
  auth_sub      TEXT NOT NULL UNIQUE,   -- IdP の subject claim
  display_name  TEXT,
  avatar_url    TEXT,
  device_token  TEXT,                   -- プッシュ通知用デバイストークン
  os_type       TEXT,                   -- "ios" / "android"
  created_at    TIMESTAMPTZ DEFAULT now()
);
```

### follows テーブル

```sql
CREATE TABLE follows (
  follower_id TEXT REFERENCES followers(follower_id) ON DELETE CASCADE,
  maker_id    TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  created_at  TIMESTAMPTZ DEFAULT now(),
  PRIMARY KEY (follower_id, maker_id)
);
```

### pageviews テーブル（時系列）

```sql
CREATE TABLE pageviews (
  id         BIGSERIAL,
  site_id    TEXT NOT NULL,             -- maker_id
  page       TEXT NOT NULL,
  source     TEXT,                      -- qr / direct / search / sns
  product    TEXT,                      -- QR 商品パラメータ
  screen_w   INT,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- TimescaleDB を使う場合
SELECT create_hypertable('pageviews', 'created_at');

-- 通常の PostgreSQL の場合はパーティションで代替
CREATE INDEX idx_pageviews_site ON pageviews(site_id, created_at DESC);
```

### notifications テーブル

```sql
CREATE TABLE notifications (
  id          SERIAL PRIMARY KEY,
  maker_id    TEXT REFERENCES makers(maker_id) ON DELETE CASCADE,
  title       TEXT NOT NULL,
  body        TEXT,
  url         TEXT,
  thumbnail   TEXT,
  sent_at     TIMESTAMPTZ DEFAULT now()
);
```

---

## エラーレスポンス形式

全 API で統一したエラー形式を使う。

```json
{
  "ok": false,
  "error": {
    "code": "INVALID_TOKEN",
    "message": "サイトトークンが無効です"
  }
}
```

### エラーコード一覧

| HTTP | code | 説明 |
|---|---|---|
| 400 | `INVALID_REQUEST` | リクエスト形式が不正 |
| 401 | `INVALID_TOKEN` | トークンが無効・期限切れ |
| 401 | `AUTH_REQUIRED` | 認証ヘッダーがない |
| 403 | `FORBIDDEN` | 権限がない（他人の maker_id へのアクセス等） |
| 404 | `NOT_FOUND` | リソースが存在しない |
| 429 | `RATE_LIMITED` | レート制限超過 |
| 500 | `INTERNAL_ERROR` | サーバー内部エラー |

---

## レート制限

| エンドポイント | 制限 |
|---|---|
| `POST /analytics/collect` | IP あたり 60 req/min（ビーコンなので緩め） |
| `POST /auth/signin` | IP あたり 10 req/min |
| `POST /makers/{id}/notify` | maker あたり 10 req/day |
| その他 GET | トークンあたり 120 req/min |

429 レスポンスに `Retry-After` ヘッダーを含める。

---

## 環境変数

```env
# サーバー設定
PORT=8080
HOST=0.0.0.0
DATABASE_URL=postgresql://aiseed:password@localhost:5432/aiseed_hub

# 認証
GOOGLE_CLIENT_ID=xxxx.apps.googleusercontent.com
APPLE_TEAM_ID=XXXXXXXXXX
APPLE_KEY_ID=XXXXXXXXXX
APPLE_PRIVATE_KEY_PATH=/etc/aiseed/apple_auth_key.p8

# セッション
SESSION_SECRET=<random-32-bytes-hex>
SESSION_TTL_DAYS=90

# プッシュ通知（APNs）
APNS_KEY_PATH=/etc/aiseed/apns_auth_key.p8
APNS_KEY_ID=XXXXXXXXXX
APNS_TEAM_ID=XXXXXXXXXX
APNS_BUNDLE_ID=jp.aiseed.hub

# プッシュ通知（FCM）
FCM_SERVICE_ACCOUNT_PATH=/etc/aiseed/fcm-service-account.json
FCM_PROJECT_ID=aiseed-hub

# サイトトークン生成
SITE_TOKEN_SECRET=<random-32-bytes-hex>

# CORS
CORS_ALLOW_ORIGIN=*
```

---

## 開発環境セットアップ

### 前提条件

- Dart SDK >= 3.3 または Python >= 3.11
- PostgreSQL >= 16
- Node.js >= 20（a.js のビルド用）
- Flutter >= 3.22（モバイルアプリ）

### ローカル起動

```bash
# DB 作成
createdb aiseed_hub
psql aiseed_hub < server/schema.sql

# サーバー起動
cd server
cp .env.example .env   # 環境変数を編集
dart run               # or: uvicorn main:app --reload

# a.js ビルド
cd analytics
npm run build          # a.js を minify して dist/ に出力

# Flutter アプリ
cd app
flutter pub get
flutter run
```

### Docker（オプション）

```bash
docker compose up -d   # PostgreSQL + サーバー + a.js 配信
```

---

## サーバー言語の選択

### 推奨: Python (FastAPI)

Claude Code での開発効率を考慮し、**Python (FastAPI)** を推奨。

理由:
- Claude Code が最も得意な言語であり、高品質なコードを高速に生成できる
- FastAPI は型ヒント + 自動 OpenAPI ドキュメント生成
- SQLAlchemy + Alembic で DB マイグレーション管理が容易
- asyncpg で PostgreSQL 非同期接続
- 認証ライブラリ（PyJWT, google-auth）が成熟
- プッシュ通知は httpx + PyJWT (APNs) / google-auth (FCM) で直接 API コール

```
server/
├── app/
│   ├── main.py            # FastAPI アプリケーション
│   ├── config.py          # 環境変数読み込み
│   ├── database.py        # DB 接続
│   ├── models/            # SQLAlchemy モデル
│   │   ├── maker.py
│   │   ├── follower.py
│   │   ├── pageview.py
│   │   └── notification.py
│   ├── routes/            # API ルーター
│   │   ├── analytics.py
│   │   ├── auth.py
│   │   ├── makers.py
│   │   ├── follow.py
│   │   ├── feed.py
│   │   ├── discover.py
│   │   ├── qr.py
│   │   └── ping.py
│   ├── services/          # ビジネスロジック
│   │   ├── auth_service.py
│   │   ├── analytics_service.py
│   │   ├── notification_service.py
│   │   ├── apns_service.py    # APNs HTTP/2 送信
│   │   └── fcm_service.py     # FCM HTTP v1 API 送信
│   └── middleware/        # CORS, レート制限, 認証
│       ├── cors.py
│       ├── rate_limit.py
│       └── auth.py
├── alembic/               # DB マイグレーション
├── tests/
├── requirements.txt
├── Dockerfile
└── .env.example
```

---

## セキュリティ

### サイトトークン

- `POST /api/v1/sites/sync` 時に `Authorization: Bearer {site_token}` で認証
- トークンは web cowork の初回登録時に hub API から発行
- DB にはトークンの bcrypt ハッシュのみ保存
- トークン漏洩時は web cowork から再発行可能

### セッショントークン

- フォロワーのサインイン成功時に発行
- `ses_` プレフィックス + ランダム 32 バイト hex
- TTL 90 日。DB に保存し、期限切れは定期的に削除

### IP アドレスの扱い

- `POST /analytics/collect` で受信した IP はログに書かない
- レート制限の判定にのみ使用し、メモリ上で保持（Redis 等）
- pageviews テーブルに IP カラムは存在しない

### HTTPS

- 本番環境では Caddy（自動 Let's Encrypt）で HTTPS 終端
- `a.js` の配信も HTTPS 必須（Mixed Content 防止）

---

## プッシュ通知（ハイブリッド配信）

### アーキテクチャ

サーバーから iOS / Android それぞれのプッシュ基盤に直接 HTTP リクエストを送る。
Firebase Admin SDK は使わない。

```
┌─────────────────┐
│  Flutter App     │
│                  │
│  iOS:  APNs      │── token + os_type ──→ ┌──────────┐
│        デバイス   │                        │ hub API  │
│        トークン   │                        │          │
│                  │                        │ os_type  │
│  Android: FCM    │                        │ で振り分け│
│           トークン│                        │          │
└─────────────────┘                        └────┬─────┘
                                                 │
                                    ┌────────────┴────────────┐
                                    ▼                         ▼
                            ┌──────────┐              ┌──────────┐
                            │  APNs    │              │ FCM v1   │
                            │ HTTP/2   │              │ HTTP API │
                            │ (.p8 JWT)│              │(SA JSON) │
                            └──────────┘              └──────────┘
```

### デバイストークンの取得

| OS | 取得方法 | トークン種別 |
|---|---|---|
| iOS | `UIApplication.shared.registerForRemoteNotifications` (Flutter の `MethodChannel` 経由) | APNs デバイストークン |
| Android | `FirebaseMessaging.instance.getToken()` | FCM 登録トークン |

iOS では `firebase_messaging` を使わず、APNs デバイストークンを直接取得する。

### トークンの保存

サインイン時またはトークン更新時に、`os_type` と `device_token` をペアで API に送信:

```
POST /api/v1/auth/token
Authorization: Bearer {session_token}
```

```json
{
  "os_type": "ios",
  "device_token": "abc123..."
}
```

DB の `followers` テーブルに保存:

```sql
UPDATE followers
SET device_token = $1, os_type = $2
WHERE follower_id = $3;
```

### iOS: APNs HTTP/2 送信

**認証方式:** Token-based (.p8)

- Apple Developer Console で APNs Auth Key (.p8) を1回発行
- 有効期限なし（証明書方式と違い年次更新不要）
- サーバーで JWT を生成し、APNs に HTTP/2 リクエスト

```
POST https://api.push.apple.com/3/device/{device_token}
Headers:
  authorization: bearer {jwt}
  apns-topic: {bundle_id}
  apns-push-type: alert
Body:
  {"aps": {"alert": {"title": "...", "body": "..."}}}
```

**必要な環境変数:**

```env
APNS_KEY_PATH=/etc/aiseed/apns_auth_key.p8
APNS_KEY_ID=XXXXXXXXXX
APNS_TEAM_ID=XXXXXXXXXX
APNS_BUNDLE_ID=jp.aiseed.hub
```

**サーバー実装:** `httpx` (HTTP/2 対応) + `PyJWT` で JWT 生成。追加パッケージ不要。

### Android: FCM HTTP v1 API 送信

**認証方式:** サービスアカウントキー (JSON)

- Firebase コンソールでサービスアカウントキーを発行
- `google-auth` ライブラリでアクセストークンを取得
- FCM HTTP v1 API に POST

```
POST https://fcm.googleapis.com/v1/projects/{project_id}/messages:send
Headers:
  Authorization: Bearer {access_token}
Body:
  {"message": {"token": "...", "notification": {"title": "...", "body": "..."}}}
```

**必要な環境変数:**

```env
FCM_SERVICE_ACCOUNT_PATH=/etc/aiseed/fcm-service-account.json
FCM_PROJECT_ID=aiseed-hub
```

**サーバー実装:** `httpx` + `google-auth`。追加パッケージ不要。

### 送信ロジックの振り分け

```python
for follower in followers:
    if follower.os_type == "ios":
        await send_apns(follower.device_token, title, body)
    elif follower.os_type == "android":
        await send_fcm(follower.device_token, title, body)
```

### サーバー側のファイル構成

```
server/app/services/
├── notification_service.py   # 振り分けロジック
├── apns_service.py           # APNs HTTP/2 送信
└── fcm_service.py            # FCM HTTP v1 API 送信
```

---

## a.js 実装仕様

```javascript
// a.js（minify 前の参考実装）
(function() {
  var d = document.currentScript.dataset;
  var s = d.site;
  if (!s) return;

  var u = new URL(location.href);
  var r = u.searchParams.get('ref') || (document.referrer ? 'referral' : 'direct');
  var p = u.searchParams.get('p') || null;

  var data = {
    s: s,
    p: location.pathname,
    r: r,
    pr: p,
    t: Math.floor(Date.now() / 1000),
    w: screen.width
  };

  var url = 'https://hub.aiseed.jp/api/v1/analytics/collect';
  var body = JSON.stringify(data);

  // sendBeacon が使えれば使う（ページ離脱時も確実）
  if (navigator.sendBeacon) {
    navigator.sendBeacon(url, new Blob([body], { type: 'application/json' }));
  } else {
    fetch(url, { method: 'POST', body: body, keepalive: true });
  }
})();
```

### ビルド

```bash
# analytics/package.json
{
  "scripts": {
    "build": "terser src/a.js -o dist/a.js -c -m",
    "size": "gzip -c dist/a.js | wc -c"
  }
}
```

---

## CLAUDE.md（aiseed-hub リポジトリ用）

リポジトリのルートに置く CLAUDE.md の内容:

```markdown
# aiseed hub

aiseed web cowork で作られたサイトの作り手を応援するプラットフォーム。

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
docs/hub-api.md を参照。API 仕様・DB スキーマ・画面構成の全てが記載されている。

## 原則
- 個人を追跡しない（Cookie なし、IP 保存なし）
- 作り手は無料
- QR コードは個別サイトに直接リンク（hub を経由しない）
```
