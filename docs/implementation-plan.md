# 実装方針

設計書と実コードの差分分析に基づく実装計画。

---

## 現状の問題点一覧

### 🔴 CRITICAL（機能が動かない / 設計と矛盾）

| # | 問題 | ファイル |
|---|------|---------|
| C1 | **APNs / FCM サービスが存在しない** — 通知は DB 保存のみで送信されない | `server/app/services/notification_service.py` |
| C2 | **followers テーブルのスキーマ不一致** — `fcm_token` のみ。`device_token` + `os_type` が必要 | `server/schema.sql`, `server/app/models/follower.py` |
| C3 | **デバイストークン登録 API がない** — `POST /api/v1/auth/token` が未実装 | `server/app/routes/auth.py` |
| C4 | **firebase-admin が requirements に残っている** — 設計は SDK 不使用 | `server/requirements.txt` |
| C5 | **Flutter に Riverpod が残っている** — ProviderScope でラップされている | `app/lib/main.dart:2,9` |
| C6 | **pubspec.yaml の依存が設計と矛盾** — riverpod, drift, firebase_messaging, build_runner 等 | `app/pubspec.yaml` |

### 🟡 MEDIUM（セキュリティ・不完全な実装）

| # | 問題 | ファイル |
|---|------|---------|
| M1 | **Apple ID トークンの署名検証なし** — `verify_signature: False` で JWT デコード | `server/app/services/auth_service.py:30` |
| M2 | **セッショントークンの TTL 未チェック** — 90 日期限が設定のみで未実装 | `server/app/middleware/auth.py` |
| M3 | **Maker 認証が全件走査** — bcrypt 比較を全 maker に対して O(N) | `server/app/middleware/auth.py:24-28` |
| M4 | **Rate limiting 未適用** — slowapi を import しているが使っていない | `server/app/main.py` |
| M5 | **APNs / FCM の環境変数が config.py にない** | `server/app/config.py`, `.env.example` |
| M6 | **API レスポンス形式が不統一** — 一部は `{"ok": true}` なし | 各 routes |
| M7 | **Flutter に通知サービスがない** — デバイストークン取得・送信の実装なし | `app/lib/services/` |
| M8 | **Flutter にローカル DB がない** — sqflite 実装なし | `app/lib/services/` |
| M9 | **認証状態の永続化なし** — アプリ再起動でログアウト | `app/lib/services/auth_service.dart` |

### 🟢 LOW（未実装だが後回し可）

| # | 問題 | ファイル |
|---|------|---------|
| L1 | **Apple Sign-In 未実装**（Flutter 側） | `app/lib/services/auth_service.dart` |
| L2 | **画面が全てプレースホルダー** — API 連携なし | `app/lib/screens/` 全体 |
| L3 | **フォローボタンが TODO** | `app/lib/screens/maker_profile_screen.dart:62` |
| L4 | **テストがほぼゼロ** — ping のみ | `server/tests/` |
| L5 | **go_router 宣言済み未使用** | `app/pubspec.yaml` |
| L6 | **cached_network_image 宣言済み未使用** | `app/pubspec.yaml` |
| L7 | **Alembic マイグレーションが空** | `server/alembic/versions/` |
| L8 | **analytics の unique_visitors 未実装** | `server/app/services/analytics_service.py` |

---

## 実装フェーズ

### Phase 1: 基盤整備（設計との矛盾を解消）

サーバーとアプリの土台を設計書に合わせる。

#### 1-1. サーバー: DB スキーマ修正

- `schema.sql`: `fcm_token` → `device_token` + `os_type` に変更
- `server/app/models/follower.py`: カラム名変更
- Alembic マイグレーション作成

#### 1-2. サーバー: 環境変数・設定追加

- `config.py` に APNs / FCM の設定項目を追加
- `.env.example` を更新
- `requirements.txt` から `firebase-admin` を削除

#### 1-3. Flutter: 依存関係の整理

- `pubspec.yaml` から削除: flutter_riverpod, riverpod_annotation, riverpod_generator, build_runner, drift, drift_dev, sqlite3_flutter_libs, firebase_messaging, firebase_core
- `pubspec.yaml` に追加: sqflite
- `main.dart` から ProviderScope を削除

---

### Phase 2: プッシュ通知の実装

#### 2-1. サーバー: APNs サービス

`server/app/services/apns_service.py` を新規作成:
- .p8 キーから JWT を生成（PyJWT）
- httpx で APNs HTTP/2 エンドポイントに POST
- トークン無効時のエラーハンドリング

#### 2-2. サーバー: FCM サービス

`server/app/services/fcm_service.py` を新規作成:
- google-auth でサービスアカウントからアクセストークン取得
- httpx で FCM HTTP v1 API に POST

#### 2-3. サーバー: 通知振り分けロジック

`notification_service.py` を書き換え:
- `os_type` で APNs / FCM を振り分け
- バッチ送信（フォロワー全員に並列送信）
- 無効トークンの自動削除

#### 2-4. サーバー: デバイストークン登録 API

`POST /api/v1/auth/token` エンドポイントを追加:
- セッショントークンで認証
- `os_type` + `device_token` を followers テーブルに保存

#### 2-5. Flutter: デバイストークン取得

`app/lib/services/push_service.dart` を新規作成:
- iOS: MethodChannel で APNs デバイストークンを取得
- Android: FirebaseMessaging でFCMトークンを取得
- API にトークンを送信

---

### Phase 3: 認証の強化

#### 3-1. Apple ID トークンの署名検証

- Apple の公開鍵を `https://appleid.apple.com/auth/keys` から取得
- JWT の署名を検証

#### 3-2. セッション管理の改善

- sessions テーブルを追加（token, follower_id, expires_at）
- トークン発行時に DB に保存
- 検証時に TTL チェック
- 期限切れトークンの定期削除

#### 3-3. Maker 認証の効率化

- トークンの先頭数文字をプレフィックスとして DB に保存
- プレフィックスで候補を絞ってから bcrypt 比較（O(1) に近づく）

#### 3-4. Flutter: Apple Sign-In 実装

- `sign_in_with_apple` パッケージで実装
- サインイン画面に Apple ボタン追加

---

### Phase 4: Flutter アプリの機能実装

#### 4-1. ローカル DB（sqflite）

`app/lib/services/database_service.dart`:
- SQLite を直接操作（CREATE TABLE, INSERT, SELECT）
- セッショントークンの永続化
- フィード・作り手データのオフラインキャッシュ

#### 4-2. 画面の API 連携

各画面を StatefulWidget + setState で実装:

| 画面 | 実装内容 |
|------|---------|
| HomeScreen | フィード取得・表示、プルリフレッシュ |
| DiscoverScreen | 地域・業種フィルタ、作り手一覧 |
| MakerProfileScreen | フォローボタン動作、商品・投稿表示 |
| NotificationsScreen | 通知一覧表示 |
| SettingsScreen | ログアウト、フォロー管理 |

#### 4-3. 認証フローの統合

- サインイン画面の実装
- セッショントークンの保存・復元
- 未認証時のリダイレクト

---

### Phase 5: API の品質向上

#### 5-1. レスポンス形式の統一

全エンドポイントで `{"ok": true, ...}` 形式に統一。

#### 5-2. Rate limiting の適用

slowapi で設計書通りのレート制限を実装:
- `POST /analytics/collect`: 60 req/min per IP
- `POST /auth/signin`: 10 req/min per IP
- `POST /makers/{id}/notify`: 10 req/day per maker

#### 5-3. テストの追加

主要エンドポイントのテストを追加:
- 認証（Google / Apple トークン検証）
- 作り手 CRUD
- フォロー / フォロー解除
- フィード取得
- 通知送信
- アクセス解析

---

## 実装順序の理由

```
Phase 1（基盤整備）
    │  設計との矛盾を解消しないと、以降の実装が二度手間になる
    ▼
Phase 2（プッシュ通知）
    │  最も大きな機能欠落。ユーザー体験の核心
    ▼
Phase 3（認証強化）
    │  セキュリティの穴を塞ぐ。Apple Sign-In は iOS 必須
    ▼
Phase 4（Flutter アプリ）
    │  サーバー API が揃った状態でアプリを繋ぐ
    ▼
Phase 5（品質向上）
    │  本番運用に向けた堅牢化
```

---

## 各フェーズの変更ファイル一覧

### Phase 1
```
server/schema.sql                    # device_token + os_type
server/app/models/follower.py        # カラム変更
server/app/config.py                 # APNs/FCM 設定追加
server/.env.example                  # 環境変数追加
server/requirements.txt              # firebase-admin 削除
server/alembic/versions/             # マイグレーション追加
app/pubspec.yaml                     # 依存整理
app/lib/main.dart                    # ProviderScope 削除
```

### Phase 2
```
server/app/services/apns_service.py  # 新規
server/app/services/fcm_service.py   # 新規
server/app/services/notification_service.py  # 書き換え
server/app/routes/auth.py            # デバイストークン API 追加
app/lib/services/push_service.dart   # 新規
app/ios/Runner/                      # APNs MethodChannel 実装
```

### Phase 3
```
server/app/services/auth_service.py  # Apple 署名検証
server/app/middleware/auth.py        # セッション TTL / Maker 認証効率化
server/schema.sql                    # sessions テーブル追加
server/app/models/session.py         # 新規
app/lib/services/auth_service.dart   # Apple Sign-In 追加
```

### Phase 4
```
app/lib/services/database_service.dart  # 新規（sqflite）
app/lib/screens/home_screen.dart        # API 連携
app/lib/screens/discover_screen.dart    # API 連携
app/lib/screens/maker_profile_screen.dart  # フォロー実装
app/lib/screens/notifications_screen.dart  # 通知表示
app/lib/screens/settings_screen.dart    # 設定実装
```

### Phase 5
```
server/app/routes/*.py               # レスポンス形式統一
server/app/main.py                   # rate limiting 適用
server/tests/                        # テスト追加
```
