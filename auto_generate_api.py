#!/usr/bin/env python3
"""
Автоматичне витягування API заголовків через аналіз наявної сесії
"""
import os
import json
import time
import requests
from datetime import datetime
from dotenv import load_dotenv

class SimpleAPIExtractor:
    """Спрощене витягування API заголовків"""
    
    def __init__(self):
        self.session = None
        self.query_id = "mGOM24dT4fPg08ByvrpP2A"  # Отримано від користувача
        
    def setup_session(self):
        """Налаштування сесії з cookies"""
        
        load_dotenv()
        
        self.session = requests.Session()
        
        # Cookies
        ct0 = os.getenv('TWITTER_CT0')
        auth_token = os.getenv('TWITTER_AUTH_TOKEN')
        
        cookies = {
            'ct0': ct0,
            'auth_token': auth_token,
            'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID', ''),
            'guest_id': os.getenv('TWITTER_GUEST_ID', ''),
            'twid': os.getenv('TWITTER_TWID', ''),
        }
        
        self.session.cookies.update(cookies)
        
        # Заголовки
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': '*/*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Referer': 'https://x.com/compose/tweet',
            'Origin': 'https://x.com',
            'X-CSRF-Token': ct0,
        }
        
        self.session.headers.update(headers)
        
        # Проксі
        proxy_host = os.getenv('PROXY_HOST')
        proxy_port = os.getenv('PROXY_PORT')
        proxy_username = os.getenv('PROXY_USERNAME')
        proxy_password = os.getenv('PROXY_PASSWORD')
        
        if proxy_host and proxy_port:
            if proxy_username and proxy_password:
                proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
            else:
                proxy_url = f"http://{proxy_host}:{proxy_port}"
            
            self.session.proxies.update({
                'http': proxy_url,
                'https': proxy_url
            })
            print(f"🔄 Проксі: {proxy_host}:{proxy_port}")
        
        self.session.verify = False
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        print("✅ Сесія налаштована")
        return True
    
    def analyze_compose_page(self):
        """Аналіз сторінки compose для витягування даних"""
        
        try:
            print("📄 Аналіз сторінки compose...")
            
            response = self.session.get('https://x.com/compose/tweet', timeout=15)
            
            if response.status_code != 200:
                print(f"❌ Помилка завантаження compose: {response.status_code}")
                return None
            
            html = response.text
            print(f"📄 Отримано HTML: {len(html)} символів")
            
            # Пошук JavaScript змінних та конфігурацій
            import re
            
            # Пошук authorization token
            auth_patterns = [
                r'"authorization":\s*"([^"]+)"',
                r'authorization:\s*["\']([^"\']+)["\']',
                r'Bearer\s+([A-Za-z0-9%_-]+)',
            ]
            
            auth_token = None
            for pattern in auth_patterns:
                matches = re.findall(pattern, html)
                for match in matches:
                    if len(match) > 50:  # Bearer токени довгі
                        auth_token = match if match.startswith('Bearer') else f'Bearer {match}'
                        break
                if auth_token:
                    break
            
            # Пошук client transaction ID паттернів
            transaction_patterns = [
                r'"client-transaction-id":\s*"([^"]+)"',
                r'transactionId["\']:\s*["\']([^"\']+)["\']',
                r'"transaction_id":\s*"([^"]+)"',
            ]
            
            transaction_id = None
            for pattern in transaction_patterns:
                matches = re.findall(pattern, html)
                if matches:
                    transaction_id = matches[0]
                    break
            
            # Якщо не знайдено, генеруємо
            if not transaction_id:
                import uuid
                transaction_id = str(uuid.uuid4())
            
            return {
                'authorization': auth_token,
                'transaction_id': transaction_id
            }
            
        except Exception as e:
            print(f"❌ Помилка аналізу compose: {e}")
            return None
    
    def create_api_config(self, compose_data=None):
        """Створення API конфігурації на основі аналізу"""
        
        load_dotenv()
        
        # Базові заголовки
        headers = {
            "authorization": "Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA",
            "x-csrf-token": os.getenv('TWITTER_CT0'),
            "x-twitter-auth-type": "OAuth2Session",
            "x-twitter-client-language": "en",
            "x-twitter-active-user": "yes",
            "content-type": "application/json",
            "referer": "https://x.com/compose/tweet",
            "origin": "https://x.com",
            "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "accept": "*/*",
            "accept-language": "en-US,en;q=0.9",
            "accept-encoding": "gzip, deflate, br",
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
        }
        
        # Додавання даних з аналізу
        if compose_data:
            if compose_data.get('authorization'):
                headers['authorization'] = compose_data['authorization']
            if compose_data.get('transaction_id'):
                headers['x-client-transaction-id'] = compose_data['transaction_id']
        else:
            # Генерація transaction ID
            import uuid
            headers['x-client-transaction-id'] = str(uuid.uuid4())
        
        # Стандартні змінні для твіту
        variables_template = {
            "tweet_text": "ТЕКСТ_БУДЕ_ЗАМІНЕНО",
            "dark_request": False,
            "media": {
                "media_entities": [],
                "possibly_sensitive": False
            },
            "semantic_annotation_ids": []
        }
        
        # Стандартні features для X API
        features = {
            "tweetypie_unmention_optimization_enabled": True,
            "responsive_web_edit_tweet_api_enabled": True,
            "graphql_is_translatable_rweb_tweet_is_translatable_enabled": True,
            "view_counts_everywhere_api_enabled": True,
            "longform_notetweets_consumption_enabled": True,
            "responsive_web_twitter_article_tweet_consumption_enabled": False,
            "tweet_awards_web_tipping_enabled": False,
            "freedom_of_speech_not_reach_fetch_enabled": True,
            "standardized_nudges_misinfo": True,
            "tweet_with_visibility_results_prefer_gql_limited_actions_policy_enabled": True,
            "longform_notetweets_rich_text_read_enabled": True,
            "longform_notetweets_inline_media_enabled": True,
            "responsive_web_graphql_exclude_directive_enabled": True,
            "verified_phone_label_enabled": False,
            "responsive_web_media_download_video_enabled": False,
            "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False,
            "responsive_web_graphql_timeline_navigation_enabled": True,
            "responsive_web_enhance_cards_enabled": False
        }
        
        # Створення конфігурації
        api_config = {
            "queryId": self.query_id,
            "url": f"https://x.com/i/api/graphql/{self.query_id}/CreateTweet",
            "headers": headers,
            "variables_template": variables_template,
            "features": features,
            "created": datetime.now().isoformat(),
            "method": "auto_generated",
            "note": "Автоматично згенерована конфігурація на основі стандартних X API параметрів"
        }
        
        return api_config
    
    def test_api_config(self, api_config):
        """Тест створеної API конфігурації"""
        
        print("🧪 Тестування API конфігурації...")
        
        test_text = f"🤖 Auto API Test {datetime.now().strftime('%H:%M:%S')} - тестування автогенерації! #BotTest"
        
        # Підготовка даних
        variables = api_config['variables_template'].copy()
        variables['tweet_text'] = test_text
        
        payload = {
            'variables': variables,
            'features': api_config['features']
        }
        
        url = api_config['url']
        headers = api_config['headers']
        
        try:
            response = self.session.post(url, headers=headers, json=payload, timeout=30)
            
            print(f"📡 Статус: {response.status_code}")
            
            if response.status_code == 200:
                print("🎉 УСПІХ! API конфігурація працює!")
                try:
                    response_data = response.json()
                    print("📊 Твіт опублікований автоматично!")
                    return True
                except:
                    print("✅ Твіт опублікований (відповідь не JSON)")
                    return True
            else:
                print(f"⚠️ Статус {response.status_code}: потрібно налаштування")
                try:
                    error_data = response.json()
                    print(f"📄 Помилка: {error_data}")
                except:
                    print(f"📄 Відповідь: {response.text[:200]}")
                return False
                
        except Exception as e:
            print(f"❌ Помилка тестування: {e}")
            return False
    
    def run_auto_extraction(self):
        """Запуск автоматичного витягування"""
        
        print("🚀 АВТОМАТИЧНЕ СТВОРЕННЯ API КОНФІГУРАЦІЇ")
        print("=" * 55)
        
        # Налаштування сесії
        if not self.setup_session():
            return False
        
        # Аналіз сторінки compose
        print("\n📄 Аналіз сторінки compose...")
        compose_data = self.analyze_compose_page()
        
        if compose_data:
            print("✅ Дані з compose отримано")
            if compose_data.get('authorization'):
                print(f"🔑 Authorization знайдено: {compose_data['authorization'][:50]}...")
            if compose_data.get('transaction_id'):
                print(f"🆔 Transaction ID: {compose_data['transaction_id']}")
        else:
            print("⚠️ Використання стандартних параметрів")
        
        # Створення API конфігурації
        print("\n🔧 Створення API конфігурації...")
        api_config = self.create_api_config(compose_data)
        
        # Збереження конфігурації
        with open('api_headers.json', 'w', encoding='utf-8') as f:
            json.dump(api_config, f, indent=2, ensure_ascii=False)
        
        print("✅ API конфігурація збережена в api_headers.json")
        print(f"🆔 Query ID: {api_config['queryId']}")
        print(f"🔧 Заголовків: {len(api_config['headers'])}")
        
        # Тестування конфігурації
        print("\n🧪 Тестування API...")
        test_success = self.test_api_config(api_config)
        
        if test_success:
            print("\n🎉 ГОТОВО! Автоматична конфігурація працює!")
            print("🚀 Бот готовий до автоматичної публікації постів!")
        else:
            print("\n⚠️ Конфігурація створена, але потребує налаштування")
            print("💡 Спробуйте отримати реальні заголовки з браузера")
        
        return True

def main():
    """Головна функція"""
    
    extractor = SimpleAPIExtractor()
    
    try:
        extractor.run_auto_extraction()
        
        print("\n🎯 НАСТУПНІ КРОКИ:")
        print("1. Перевірте api_headers.json")
        print("2. Запустіть: python test_api_posting.py")
        print("3. Якщо не працює - отримайте реальні заголовки з браузера")
        
    except Exception as e:
        print(f"\n❌ Помилка: {e}")

if __name__ == "__main__":
    main()
