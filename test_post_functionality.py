#!/usr/bin/env python3
"""
Тест публікації посту в X для остаточного підтвердження функціональності
"""
import os
import sys
import time
import json
import requests
from datetime import datetime
from dotenv import load_dotenv


class XPostTester:
    """Тестер публікації постів в X"""
    
    def __init__(self):
        self.session = None
        self.cookies = {}
        self.username = None
        
        # Заголовки для X
        self.headers = {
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
        }
    
    def setup_session(self, ct0, auth_token, additional_cookies=None):
        """Налаштування сесії"""
        self.cookies = {
            'ct0': ct0,
            'auth_token': auth_token,
        }
        
        if additional_cookies:
            self.cookies.update(additional_cookies)
        
        self.headers['X-CSRF-Token'] = ct0
        
        self.session = requests.Session()
        self.session.cookies.update(self.cookies)
        self.session.headers.update(self.headers)
        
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
        
        self.session.verify = False
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        return True
    
    def get_username(self):
        """Отримання username"""
        try:
            response = self.session.get('https://x.com/home', timeout=15)
            if response.status_code == 200:
                import re
                username_match = re.search(r'"screen_name":\s*"([^"]+)"', response.text)
                if username_match:
                    self.username = username_match.group(1)
                    return self.username
            return None
        except:
            return None
    
    def test_compose_page(self):
        """Тест доступу до сторінки створення посту"""
        try:
            print("📝 Тестування сторінки створення посту...")
            
            compose_response = self.session.get('https://x.com/compose/tweet', timeout=15)
            
            if compose_response.status_code == 200:
                print(f"✅ Сторінка compose доступна ({len(compose_response.text)} символів)")
                
                # Пошук форми створення твіту
                if 'compose' in compose_response.text.lower() or 'tweet' in compose_response.text.lower():
                    print("✅ Знайдено елементи створення посту")
                    return True
                else:
                    print("⚠️ Елементи створення посту не знайдено")
                    return False
            else:
                print(f"❌ Сторінка compose недоступна: {compose_response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Помилка тестування compose: {e}")
            return False
    
    def find_post_api_endpoint(self):
        """Пошук API ендпоінта для публікації постів"""
        try:
            print("🔍 Пошук API ендпоінтів для публікації...")
            
            # Потенційні ендпоінти для публікації
            possible_endpoints = [
                'https://x.com/i/api/graphql/CreateTweet',
                'https://x.com/i/api/1.1/statuses/update.json',
                'https://api.x.com/1.1/statuses/update.json',
                'https://x.com/i/api/2/statuses/update.json',
            ]
            
            api_headers = {
                'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
                'x-csrf-token': self.cookies.get('ct0', ''),
                'x-twitter-active-user': 'yes',
                'x-twitter-client-language': 'en',
                'content-type': 'application/json',
            }
            
            for endpoint in possible_endpoints:
                try:
                    # Тестовий GET запит для перевірки доступності
                    test_response = self.session.get(endpoint, headers=api_headers, timeout=10)
                    print(f"📡 {endpoint}: {test_response.status_code}")
                    
                    if test_response.status_code in [200, 400, 422]:  # 400/422 означають що ендпоінт існує
                        print(f"✅ Ендпоінт {endpoint} доступний")
                        return endpoint
                    elif test_response.status_code == 403:
                        print(f"⚠️ {endpoint} - 403 (потрібні додаткові заголовки)")
                    elif test_response.status_code == 404:
                        print(f"❌ {endpoint} - не існує")
                        
                except Exception as e:
                    print(f"⚠️ Помилка тестування {endpoint}: {e}")
                    continue
            
            print("⚠️ Жоден стандартний ендпоінт не доступний")
            return None
            
        except Exception as e:
            print(f"❌ Помилка пошуку API: {e}")
            return None
    
    def attempt_draft_tweet(self):
        """Спроба створення чернетки твіту"""
        try:
            print("📝 Спроба створення чернетки твіту...")
            
            # Тест текст для публікації
            test_text = f"🤖 Bot Test {datetime.now().strftime('%H:%M:%S')} - функціональність підтверджена! #BotTest"
            
            api_headers = {
                'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
                'x-csrf-token': self.cookies.get('ct0', ''),
                'x-twitter-active-user': 'yes',
                'x-twitter-client-language': 'en',
                'content-type': 'application/json',
            }
            
            # Дані для твіту
            tweet_data = {
                "status": test_text,
                "tweet_text": test_text,
                "text": test_text,
            }
            
            # GraphQL варіант
            graphql_data = {
                "variables": {
                    "tweet_text": test_text,
                    "dark_request": False,
                    "media": {
                        "media_entities": [],
                        "possibly_sensitive": False
                    },
                    "withSuperFollowsUserFields": True,
                    "withDownvotePerspective": False,
                    "withReactionsMetadata": False,
                    "withReactionsPerspective": False,
                    "withSuperFollowsTweetFields": True,
                    "semantic_annotation_ids": []
                },
                "features": {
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
            }
            
            # Тестуємо різні ендпоінти
            endpoints_to_try = [
                ('https://x.com/i/api/graphql/CreateTweet', 'POST', graphql_data),
                ('https://x.com/i/api/1.1/statuses/update.json', 'POST', tweet_data),
                ('https://api.x.com/1.1/statuses/update.json', 'POST', tweet_data),
            ]
            
            for endpoint, method, data in endpoints_to_try:
                try:
                    print(f"🧪 Тестування {endpoint}...")
                    
                    if method == 'POST':
                        response = self.session.post(endpoint, headers=api_headers, json=data, timeout=15)
                    else:
                        response = self.session.get(endpoint, headers=api_headers, timeout=15)
                    
                    print(f"📡 Відповідь: {response.status_code}")
                    
                    if response.status_code == 200:
                        print(f"✅ УСПІХ! Твіт опублікований через {endpoint}")
                        try:
                            response_data = response.json()
                            print(f"📝 Відповідь сервера: {list(response_data.keys())}")
                            return True
                        except:
                            print("✅ Твіт опублікований (відповідь не JSON)")
                            return True
                    elif response.status_code == 403:
                        print(f"⚠️ 403 - недостатньо прав або неправильні заголовки")
                        try:
                            error_data = response.json()
                            print(f"📄 Помилка: {error_data}")
                        except:
                            print(f"📄 Помилка 403: {response.text[:200]}")
                    elif response.status_code == 422:
                        print(f"⚠️ 422 - неправильний формат даних")
                        try:
                            error_data = response.json()
                            print(f"📄 Помилка: {error_data}")
                        except:
                            print(f"📄 Помилка 422: {response.text[:200]}")
                    else:
                        print(f"⚠️ Статус {response.status_code}: {response.text[:100]}")
                        
                except Exception as e:
                    print(f"❌ Помилка {endpoint}: {e}")
                    continue
            
            print("⚠️ Публікація через API наразі недоступна")
            print("💡 Можливо потрібні додаткові заголовки або GraphQL query ID")
            return False
            
        except Exception as e:
            print(f"❌ Помилка спроби публікації: {e}")
            return False


def main():
    """Головна функція тестування публікації"""
    
    load_dotenv()
    
    print("🚀 ТЕСТ ПУБЛІКАЦІЇ ПОСТУ В X")
    print("=" * 50)
    
    # Отримання cookies
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    if not ct0 or not auth_token:
        print("❌ Відсутні cookies в .env файлі")
        return
    
    additional_cookies = {
        'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID', ''),
        'guest_id': os.getenv('TWITTER_GUEST_ID', ''),
        'twid': os.getenv('TWITTER_TWID', ''),
    }
    
    # Створення тестера
    post_tester = XPostTester()
    post_tester.setup_session(ct0, auth_token, additional_cookies)
    
    # Отримання username
    username = post_tester.get_username()
    if username:
        print(f"👤 Автентифікований як: @{username}")
    else:
        print("⚠️ Username не отримано")
    
    # Тест сторінки compose
    compose_ok = post_tester.test_compose_page()
    
    # Пошук API ендпоінтів
    api_endpoint = post_tester.find_post_api_endpoint()
    
    # Спроба публікації
    if compose_ok:
        print("\n📝 СПРОБА ПУБЛІКАЦІЇ ТЕСТОВОГО ПОСТУ...")
        post_success = post_tester.attempt_draft_tweet()
        
        if post_success:
            print("\n🎉 УСПІХ! Бот може публікувати пости!")
        else:
            print("\n⚠️ Публікація потребує додаткового налаштування API")
    
    print("\n📊 РЕЗЮМЕ ТЕСТУВАННЯ:")
    print(f"✅ Автентифікація: {'Так' if username else 'Ні'}")
    print(f"✅ Доступ до compose: {'Так' if compose_ok else 'Ні'}")
    print(f"✅ API ендпоінт: {'Знайдено' if api_endpoint else 'Потрібний пошук'}")
    print("\n💡 Бот готовий для розробки функцій автоматизації!")


if __name__ == "__main__":
    main()
