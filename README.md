# Life RPG

日々の行動を記録し、現実での活動をRPGの成長として可視化するWebアプリケーションです。

学習・運動・仕事・家事・読書・創作・語学・趣味など、さまざまな活動に使った時間を記録し、その積み重ねをゲーム内の成長へ反映します。

**「現実での行動が、そのままゲームの成長につながる」**

というコンセプトで開発しています。

---

## Concept

誰にとっても、1日は24時間しかありません。

その限られた時間を何に使うかによって、身につく能力や経験、そして将来は少しずつ変わっていきます。

大きな変化も、実際には毎日の小さな行動の積み重ねから生まれます。

Life RPGでは、その積み重ねを目に見える形にするため、活動をストップウォッチで記録します。

「やった・やらなかった」だけではなく、**自分の24時間のうち、何にどれだけの時間を使ったのか**を記録することで、日々の時間の使い方を意識できるようにしています。

そして、積み重ねた時間に応じてゲーム内の自分自身も成長していきます。

現実の自分だけでは気づきにくい小さな変化を、レベルやステータスをはじめとしたゲーム内の成長を通して可視化することで、

**「毎日の行動によって、自分自身の能力も少しずつ変わっている」**

ということを実感できるアプリを目指しています。

---

## Features

### Activity Tracking

* ストップウォッチによる活動時間の計測
* 活動カテゴリーの作成・編集・削除
* 活動履歴の保存
* 日別・カテゴリー別の活動時間集計

### RPG Progression

記録した活動内容や積み重ねた時間に応じて、ゲーム内のさまざまな要素が成長します。

現在は主に以下の成長要素を実装しています。

* Level
* STR - 筋力
* INT - 知力
* SKL - 技術力
* CRE - 創造力
* WIL - 意志力

また、一定の条件を満たすことで実績や職業を獲得できます。

今後は装備・スキルなどのシステムも追加し、現実でのさまざまな行動がゲーム内の成長につながる仕組みへ拡張していく予定です。

### Data Visualization

活動記録や成長データをグラフなどで可視化します。

* カテゴリー別累計活動時間
* 日別活動時間
* ステータス・レベルの表示
* 活動履歴の確認

### Authentication

* ユーザー登録
* ログイン / ログアウト
* セッション認証
* ユーザーごとの活動・成長データ管理
* 管理者権限

### Admin

管理画面から、RPGシステムを構成するマスターデータを管理できます。

* カテゴリー
* ステータス
* ステータス成長ルール
* 実績
* 職業
* 職業獲得条件

CSVによるデータインポートにも対応しています。

---

## Tech Stack

### Frontend

* React
* TypeScript
* Vite
* React Router
* Chart.js
* CSS

### Backend

* Python
* Flask
* Gunicorn

### Database

* PostgreSQL
* psycopg

### Testing / Development

* Python unittest
* Playwright
* ESLint
* Ruff
* Docker / Docker Compose
* GitHub Actions

---

## Architecture

```text
Browser
   │
   ▼
React + TypeScript
   │
   │ REST API
   ▼
Flask
   │
   ▼
PostgreSQL
```

フロントエンドとバックエンドを分離し、ReactからFlask APIを通してデータを取得・更新する構成にしています。

開発環境ではDocker Composeを利用し、

```text
frontend
flask
postgres
```

の3コンテナでアプリケーションを起動できます。

本番環境用のDocker構成も分離しています。

---

## Testing

Backendでは処理の責務に応じてテストを分けています。

```text
backend/tests/
├── routes/
├── queries/
└── integration/
```

FrontendではPlaywrightを使用し、実際のユーザー操作を想定したE2Eテストを実装しています。

主なE2Eテスト：

* ユーザー登録 / ログイン
* ストップウォッチの開始・停止
* 活動記録の保存
* 保存結果の画面反映

GitHub Actionsにより、push / pull request時にバックエンドテストを自動実行しています。

---

## Project Structure

```text
.
├── frontend/
│   └── src/
│       ├── pages/
│       ├── styles/
│       └── types/
│
├── backend/
│   └── tests/
│       ├── routes/
│       ├── queries/
│       └── integration/
│
├── .github/
│   └── workflows/
│
├── Dockerfile
├── compose.dev.yaml
└── compose.prod.yaml
```

---

## Local Development

Docker Composeを使用して開発環境を起動できます。

```bash
docker compose -f compose.dev.yaml up
```

Frontend:

```text
http://localhost:5173
```

Backend API:

```text
http://localhost:8000
```

---

## Future Plans

Life RPGを、単なる活動記録アプリではなく、現実での継続的な行動がゲーム世界のさまざまな変化につながるシステムへ発展させていく予定です。

* 装備システム
* スキルシステム
* クエストシステム
* RPG要素の拡張
* UI / コンポーネント設計の改善
* テスト・CIの拡張
* 本番環境へのデプロイ
