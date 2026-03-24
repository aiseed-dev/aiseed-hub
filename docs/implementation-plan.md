# 実装方針

設計書と実コードの差分分析に基づく実装計画。

---

## 現状の問題点一覧

### 🔴 CRITICAL（機能が動かない / 設計と矛盾）

| # | 状態 | 問題 | ファイル |
|---|------|------|---------|
| C1 | ✅ 解決済 | **APNs / FCM サービスが存在しない** | `server/app/services/apns_service.py`, `fcm_service.py` |
| C2 | ✅ 解決済 | **followers テーブルのスキーマ不一致** | `server/schema.sql`, `server/app/models/follower.py` |
| C3 | ✅ 解決済 | **デバイストークン登録 API がない** | `server/app/routes/auth.py` |
| C4 | ✅ 解決済 | **firebase-admin が requirements に残っている** | `server/requirements.txt` |
| C5 | ✅ 解決済 | **Flutter に Riverpod が残っている** | hub/ で再構築済 |
| C6 | ✅ 解決済 | **pubspec.yaml の依存が設計と矛盾** | hub/ で再構築済 |

### 🟡 MEDIUM（セキュリティ・不完全な実装）

| # | 状態 | 問題 | ファイル |
|---|------|------|---------|
| M1 | ✅ 解決済 | **Apple ID トークンの署名検証なし** | `server/app/services/auth_service.py` |
| M2 | ✅ 解決済 | **セッショントークンの TTL 未チェック** | JWT の exp クレームで検証済 |
| M3 | ✅ 解決済 | **Maker 認証が全件走査** | トークン形式 `st_{maker_id}_*` で O(1) |
| M4 | ✅ 解決済 | **Rate limiting 未適用** | analytics, auth, notify に適用済 |
| M5 | ✅ 解決済 | **APNs / FCM の環境変数が config.py にない** | `server/app/config.py` |
| M6 | ✅ 解決済 | **API レスポンス形式が不統一** | 全エンドポイント `{"ok": true}` 統一 |
| M7 | ✅ 解決済 | **Flutter に通知サービスがない** | `hub/lib/services/push_service.dart` |
| M8 | ✅ 解決済 | **Flutter にローカル DB がない** | `hub/lib/services/database_service.dart` |
| M9 | ✅ 解決済 | **認証状態の永続化なし** | sqflite でセッション保存 |

### 🟢 LOW（未実装だが後回し可）

| # | 状態 | 問題 | ファイル |
|---|------|------|---------|
| L1 | ✅ 解決済 | **Apple Sign-In 未実装** | `hub/lib/services/auth_service.dart` |
| L2 | ✅ 解決済 | **画面が全てプレースホルダー** | hub/ で API 連携済 |
| L3 | ✅ 解決済 | **フォローボタンが TODO** | `hub/lib/screens/maker_profile_screen.dart` |
| L4 | ✅ 解決済 | **テストがほぼゼロ** | ping, auth, discover, makers, follow, analytics |
| L5 | ✅ 解決済 | **go_router 宣言済み未使用** | hub/ には含まれない |
| L6 | ✅ 解決済 | **cached_network_image 宣言済み未使用** | `hub/pubspec.yaml` から削除 |
| L7 | 🔲 未着手 | **Alembic マイグレーションが空** | `server/alembic/versions/` |
| L8 | ✅ 解決済 | **analytics の unique_visitors 未実装** | a.js で vid 送信、サーバーで集計 |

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
