# CNJP Translator - 中日双方向AI翻訳システム

中日・日中の双方向翻訳をAIで行うWebアプリケーションです。
DeepSeek APIまたはOllamaローカルモデルをサポートしています。

## 機能一覧

- 中文→日本語 / 日本語→中文 の双方向翻訳
- 言語自動認識（手動切り替えも可能）
- 翻訳スタイル選択（ビジネス敬語・自然な口語・簡潔な直訳）
- 翻訳履歴の保存・検索・再利用
- 術語ライブラリ（カスタム訳語の強制使用）
- 複数AIモデルの管理・切り替え
- DeepSeek API / Ollama（ローカル）/ OpenAI互換API 対応

## 必要環境

- Python 3.11 以上
- Node.js 20 以上
- npm

## クイックスタート

### 1. バックエンドのセットアップ

```bash
cd backend

# 仮想環境の作成と有効化
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存パッケージのインストール
pip install -r requirements.txt

# 設定ファイルのコピー
cp .env.example .env
```

`.env` ファイルを編集してAPIキーを設定します：

```env
# DeepSeek APIを使用する場合
AI_PROVIDER=deepseek
DEEPSEEK_API_KEY=your-api-key-here

# Ollamaを使用する場合（別途Ollamaをインストール・起動が必要）
AI_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5:7b
```

### 2. バックエンドの起動

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

APIドキュメント: http://localhost:8000/docs

### 3. フロントエンドのセットアップと起動

```bash
cd frontend
npm install
npm run dev
```

ブラウザで http://localhost:5173 を開きます。

## モデル設定

アプリ起動後、「モデル設定」ページでAIモデルを追加してください。

### DeepSeek APIの設定例

- 表示名: DeepSeek Chat
- プロバイダ: DeepSeek
- APIエンドポイント: https://api.deepseek.com
- APIキー: sk-xxxx（DeepSeekプラットフォームで取得）
- モデルID: deepseek-chat

### Ollamaの設定例（ローカル実行）

```bash
# Ollamaのインストール後、モデルを取得
ollama pull qwen2.5:7b
```

- 表示名: Qwen2.5 7B (Local)
- プロバイダ: Ollama (ローカル)
- APIエンドポイント: http://localhost:11434
- APIキー: 不要
- モデルID: qwen2.5:7b

## Dockerで起動する場合

```bash
# .envファイルを作成してAPIキーを設定
cp backend/.env.example backend/.env
# .envを編集してAPIキーを入力

# Docker Composeで起動
docker compose up --build
```

ブラウザで http://localhost を開きます。

## プロジェクト構造

```
Translator CNJP/
├── backend/              # FastAPI バックエンド
│   ├── app/
│   │   ├── main.py       # アプリエントリーポイント
│   │   ├── config.py     # 設定管理
│   │   ├── models.py     # データベースモデル
│   │   ├── schemas.py    # Pydanticスキーマ
│   │   ├── routers/      # APIルーター
│   │   └── services/     # ビジネスロジック
│   ├── requirements.txt
│   └── .env.example
├── frontend/             # Vue 3 フロントエンド
│   ├── src/
│   │   ├── views/        # ページコンポーネント
│   │   ├── api/          # APIクライアント
│   │   └── router/       # ルーティング
│   └── package.json
└── docker-compose.yml
```
