# Vietnam News Bot

ベトナムのニュースサイトから最新ニュースを取得し、日本語に翻訳・要約した上で、SNSでバズるようなキャッチーな表現に書き換えて、Ayrshare API経由でXに自動投稿するPythonスクリプトです。

## 機能

- ベトナムの主要ニュースサイト（VnExpress、Tuổi Trẻ、Thanh Niên）からRSSフィードを取得
- OpenAI APIを使用した日本語翻訳・要約・キャッチーな表現への書き換え
- Ayrshare APIを使用したXへの自動投稿
- デモテストモード（`--test`引数で投稿せずに結果を表示）

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. 環境変数の設定

`env.example`を`.env`にコピーし、必要なAPIキーを設定してください：

```bash
cp env.example .env
```

`.env`ファイルを編集して、以下のAPIキーを設定：

- `AYRSHARE_API_KEY`: Ayrshare APIキー（X投稿用）
- `OPENAI_API_KEY`: OpenAI APIキー

### 3. APIキーの取得

#### Ayrshare APIキー
1. [Ayrshare](https://www.ayrshare.com/)でアカウントを作成
2. ダッシュボードでAPIキーを取得
3. Xアカウントを連携

#### OpenAI APIキー
1. [OpenAI Platform](https://platform.openai.com/api-keys)でAPIキーを取得

## 使用方法

### 本番モード（Xに投稿）
```bash
python main.py
```

### テストモード（投稿せずに結果を表示）
```bash
python main.py --test
```

## 出力例

テストモードでの出力例：
```
=== 投稿 1 ===
🚨 緊急！ベトナム経済に大きな変化が... #ベトナムニュース
元ニュース: Vietnam's economy shows strong growth in Q3
リンク: https://vnexpress.net/...
--------------------------------------------------

=== 投稿 2 ===
💡 注目！ベトナムの新技術が世界を変える #ベトナムニュース
元ニュース: Vietnam launches new AI initiative
リンク: https://tuoitre.vn/...
--------------------------------------------------
```

## 受け入れ条件

- ✅ プログラム実行時にエラーメッセージが出て停止しない
- ✅ プログラム実行時にAyrshareに連携したXアカウントに3件の新しいツイートが投稿される
- ✅ 投稿されたツイートの本文は全て日本語
- ✅ 投稿された全ツイートの末尾にハッシュタグ「#ベトナムニュース」が付いている
- ✅ デモテストモード（`--test`引数）が正常に動作する

## ログ

実行ログは`vietnam_news_bot.log`ファイルに保存されます。

## トラブルシューティング

### よくあるエラー

1. **APIキーエラー**: `.env`ファイルのAPIキーが正しく設定されているか確認
2. **ネットワークエラー**: インターネット接続とRSSフィードのURLを確認
3. **投稿エラー**: AyrshareでのXアカウント連携を確認

### デバッグ

詳細なログを確認するには：
```bash
tail -f vietnam_news_bot.log
```