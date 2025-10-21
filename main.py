#!/usr/bin/env python3
"""
ベトナムニュース自動投稿ボット
ベトナムのニュースサイトから最新ニュースを取得し、日本語に翻訳・要約して
SNSでバズるようなキャッチーな表現に書き換えてXに自動投稿する
"""

import argparse
import feedparser
import openai
import requests
import os
import sys
import logging
from datetime import datetime
from typing import List, Dict, Optional
from dotenv import load_dotenv

# 環境変数を読み込み
load_dotenv()

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('vietnam_news_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class VietnamNewsBot:
    def __init__(self):
        """ベトナムニュースボットの初期化"""
        self.ayrshare_api_key = os.getenv('AYRSHARE_API_KEY')
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        
        # APIキーの検証
        if not self.ayrshare_api_key:
            raise ValueError("AYRSHARE_API_KEYが設定されていません")
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEYが設定されていません")
        
        # OpenAI APIの設定
        openai.api_key = self.openai_api_key
        
        # ベトナムの主要ニュースサイトのRSSフィード
        self.news_feeds = [
            'https://vnexpress.net/rss/tin-moi-nhat.rss',
            'https://tuoitre.vn/rss/tin-moi-nhat.rss',
            'https://thanhnien.vn/rss/tin-moi-nhat.rss'
        ]
        
        # Ayrshare APIのエンドポイント
        self.ayrshare_url = 'https://app.ayrshare.com/api/post'
    
    def fetch_news(self) -> List[Dict]:
        """ベトナムのニュースサイトから最新ニュースを取得"""
        logger.info("ベトナムのニュースを取得中...")
        all_news = []
        
        for feed_url in self.news_feeds:
            try:
                logger.info(f"フィードを取得中: {feed_url}")
                feed = feedparser.parse(feed_url)
                
                if feed.bozo:
                    logger.warning(f"フィードの解析に問題があります: {feed_url}")
                    continue
                
                for entry in feed.entries[:2]:  # 各フィードから最大2件
                    news_item = {
                        'title': entry.get('title', ''),
                        'summary': entry.get('summary', ''),
                        'link': entry.get('link', ''),
                        'published': entry.get('published', ''),
                        'source': feed_url
                    }
                    all_news.append(news_item)
                    
            except Exception as e:
                logger.error(f"フィード取得エラー ({feed_url}): {str(e)}")
                continue
        
        # 最新の3件を選択
        latest_news = all_news[:3]
        logger.info(f"取得したニュース件数: {len(latest_news)}")
        return latest_news
    
    def translate_and_rewrite(self, news_item: Dict) -> str:
        """ニュースを日本語に翻訳し、キャッチーな表現に書き換え"""
        try:
            # プロンプトの作成
            prompt = f"""
以下のベトナムのニュースを日本語に翻訳し、SNSでバズるようなキャッチーで魅力的な表現に書き換えてください。

タイトル: {news_item['title']}
要約: {news_item['summary']}
リンク: {news_item['link']}

要件:
1. 日本語に翻訳する
2. 140文字以内で要約する
3. SNSでバズるようなキャッチーで魅力的な表現にする
4. 末尾に必ず「#ベトナムニュース」を付ける
5. リンクは含めない

出力形式:
翻訳・要約・書き換え後のテキストのみを出力してください。
"""
            
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "あなたはベトナムのニュースを日本語に翻訳し、SNSでバズるようなキャッチーな表現に書き換える専門家です。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=200,
                temperature=0.7
            )
            
            result = response.choices[0].message.content.strip()
            
            # ハッシュタグが含まれていない場合は追加
            if '#ベトナムニュース' not in result:
                result += ' #ベトナムニュース'
            
            logger.info(f"翻訳・書き換え完了: {result[:50]}...")
            return result
            
        except Exception as e:
            logger.error(f"翻訳・書き換えエラー: {str(e)}")
            # エラー時のフォールバック
            fallback_text = f"ベトナムの最新ニュース: {news_item['title'][:100]}... #ベトナムニュース"
            return fallback_text
    
    def post_to_x(self, text: str) -> bool:
        """Ayrshare APIを使用してXに投稿"""
        try:
            headers = {
                'Authorization': f'Bearer {self.ayrshare_api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'post': text,
                'platforms': ['twitter']
            }
            
            response = requests.post(
                self.ayrshare_url,
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                logger.info("Xへの投稿が成功しました")
                return True
            else:
                logger.error(f"Xへの投稿に失敗しました: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"X投稿エラー: {str(e)}")
            return False
    
    def run(self, test_mode: bool = False):
        """メイン実行関数"""
        try:
            logger.info("ベトナムニュースボットを開始します")
            
            # ニュース取得
            news_items = self.fetch_news()
            
            if not news_items:
                logger.error("ニュースを取得できませんでした")
                return False
            
            # 各ニュースを処理
            success_count = 0
            for i, news_item in enumerate(news_items, 1):
                logger.info(f"ニュース {i}/{len(news_items)} を処理中...")
                
                # 翻訳・書き換え
                translated_text = self.translate_and_rewrite(news_item)
                
                if test_mode:
                    # テストモード: ターミナルに表示のみ
                    print(f"\n=== 投稿 {i} ===")
                    print(translated_text)
                    print(f"元ニュース: {news_item['title']}")
                    print(f"リンク: {news_item['link']}")
                    print("-" * 50)
                    success_count += 1
                else:
                    # 本番モード: Xに投稿
                    if self.post_to_x(translated_text):
                        success_count += 1
                        logger.info(f"投稿 {i} が完了しました")
                    else:
                        logger.error(f"投稿 {i} に失敗しました")
            
            logger.info(f"処理完了: {success_count}/{len(news_items)} 件の投稿が成功しました")
            return success_count > 0
            
        except Exception as e:
            logger.error(f"実行エラー: {str(e)}")
            return False

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='ベトナムニュース自動投稿ボット')
    parser.add_argument('--test', action='store_true', help='テストモード（投稿せずに結果を表示）')
    
    args = parser.parse_args()
    
    try:
        bot = VietnamNewsBot()
        success = bot.run(test_mode=args.test)
        
        if success:
            if args.test:
                print("\n✅ テストモードが正常に完了しました")
            else:
                print("\n✅ ベトナムニュースの投稿が完了しました")
            sys.exit(0)
        else:
            print("\n❌ エラーが発生しました")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"致命的なエラー: {str(e)}")
        print(f"\n❌ 致命的なエラー: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
