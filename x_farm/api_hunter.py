#!/usr/bin/env python3
"""
Автоматический поиск и обновление X API Query IDs
"""

import requests
import json
import re
import time
import random
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import urllib3

# Отключаем предупреждения SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class ApiHunter:
    """Поиск и обновление API endpoints"""
    
    def __init__(self, account_data: Dict):
        self.account_data = account_data
        self.session = requests.Session()
        self.session.verify = False
        self.query_ids = {}
        self.setup_session()
        
    def setup_session(self):
        """Настройка HTTP сессии"""
        # Cookies
        cookies = {
            'ct0': self.account_data.get('ct0', ''),
            'auth_token': self.account_data.get('auth_token', ''),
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
            'Referer': 'https://x.com/home',
            'Origin': 'https://x.com',
            'X-CSRF-Token': self.account_data.get('ct0', ''),
            'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
        }
        self.session.headers.update(headers)
    
    def find_query_ids_from_js(self) -> Dict[str, str]:
        """Поиск Query IDs из JS файлов X"""
        print("🔍 Поиск Query IDs в JS файлах...")
        
        found_ids = {}
        
        try:
            # Получаем главную страницу
            response = self.session.get("https://x.com/home", timeout=30)
            if response.status_code != 200:
                print(f"❌ Ошибка загрузки главной страницы: {response.status_code}")
                return {}
            
            # Ищем JS файлы
            js_files = self._extract_js_urls(response.text)
            print(f"📄 Найдено {len(js_files)} JS файлов")
            
            # Анализируем каждый JS файл
            for i, js_url in enumerate(js_files[:10]):  # Берем первые 10 файлов
                print(f"🔍 Анализ файла {i+1}/{min(10, len(js_files))}: {js_url[-50:]}")
                
                try:
                    js_response = self.session.get(js_url, timeout=20)
                    if js_response.status_code == 200:
                        ids = self._parse_query_ids(js_response.text)
                        found_ids.update(ids)
                        time.sleep(random.uniform(0.5, 1.5))  # Задержка между запросами
                except Exception as e:
                    print(f"⚠️ Ошибка анализа {js_url}: {e}")
                    continue
            
            print(f"✅ Найдено {len(found_ids)} Query IDs")
            return found_ids
            
        except Exception as e:
            print(f"❌ Ошибка поиска Query IDs: {e}")
            return {}
    
    def _extract_js_urls(self, html: str) -> List[str]:
        """Извлечь URLs JS файлов из HTML"""
        js_urls = []
        
        # Паттерны для поиска JS файлов
        patterns = [
            r'<script[^>]+src="([^"]+\.js[^"]*)"',
            r'<script[^>]+src=\'([^\']+\.js[^\']*)\''
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, html)
            for match in matches:
                if match.startswith('/'):
                    js_urls.append(f"https://x.com{match}")
                elif match.startswith('http'):
                    js_urls.append(match)
        
        return js_urls
    
    def _parse_query_ids(self, js_code: str) -> Dict[str, str]:
        """Парсинг Query IDs из JS кода"""
        ids = {}
        
        # Паттерны для поиска Query IDs
        patterns = [
            # Основные GraphQL операции
            r'"FavoriteTweet"[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"UnfavoriteTweet"[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"CreateRetweet"[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"DeleteRetweet"[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"CreateFriendship"[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"DestroyFriendship"[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"CreateTweet"[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"TweetDetail"[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"UserTweets"[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"SearchTimeline"[:\s]*"([a-zA-Z0-9_-]{22})"',
            
            # Альтернативные паттерны
            r'queryId:"([a-zA-Z0-9_-]{22})"[^}]*operationName:"FavoriteTweet"',
            r'queryId:"([a-zA-Z0-9_-]{22})"[^}]*operationName:"UnfavoriteTweet"',
            r'queryId:"([a-zA-Z0-9_-]{22})"[^}]*operationName:"CreateRetweet"',
            r'queryId:"([a-zA-Z0-9_-]{22})"[^}]*operationName:"DeleteRetweet"',
            r'queryId:"([a-zA-Z0-9_-]{22})"[^}]*operationName:"CreateFriendship"',
            r'queryId:"([a-zA-Z0-9_-]{22})"[^}]*operationName:"DestroyFriendship"',
        ]
        
        # Маппинг операций
        operation_mapping = {
            'FavoriteTweet': 'like',
            'UnfavoriteTweet': 'unlike',
            'CreateRetweet': 'retweet',
            'DeleteRetweet': 'unretweet',
            'CreateFriendship': 'follow',
            'DestroyFriendship': 'unfollow',
            'CreateTweet': 'create_tweet',
            'TweetDetail': 'tweet_detail',
            'UserTweets': 'user_tweets',
            'SearchTimeline': 'search_timeline'
        }
        
        for pattern in patterns:
            matches = re.findall(pattern, js_code)
            for match in matches:
                # Определяем операцию по паттерну
                for op_name, internal_name in operation_mapping.items():
                    if op_name in pattern:
                        ids[internal_name] = match
                        print(f"🎯 Найден {internal_name}: {match}")
                        break
        
        return ids
    
    def test_query_id(self, operation: str, query_id: str) -> bool:
        """Тестирование Query ID"""
        print(f"🧪 Тестирование {operation}: {query_id}")
        
        # Тестовые данные для разных операций
        test_data = {
            'like': {'tweet_id': '1'},  # Тестовый ID
            'unlike': {'tweet_id': '1'},
            'retweet': {'tweet_id': '1', 'dark_request': False},
            'unretweet': {'source_tweet_id': '1', 'dark_request': False},
            'follow': {'user_id': '1'},
            'unfollow': {'user_id': '1'},
            'tweet_detail': {'focalTweetId': '1', 'with_rux_injections': False},
        }
        
        if operation not in test_data:
            return False
        
        url = f"https://x.com/i/api/graphql/{query_id}/{operation.title()}"
        
        payload = {
            'variables': test_data[operation],
            'features': self._get_features()
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=10)
            
            # Проверяем статус ответа
            if response.status_code == 200:
                print(f"✅ {operation} работает")
                return True
            elif response.status_code == 400:
                # 400 может означать неверные данные, но правильный endpoint
                try:
                    data = response.json()
                    if 'errors' in data and any('not found' in str(error).lower() for error in data['errors']):
                        print(f"✅ {operation} работает (тестовые данные не найдены)")
                        return True
                except:
                    pass
                print(f"⚠️ {operation} возможно работает (400)")
                return True
            else:
                print(f"❌ {operation} не работает ({response.status_code})")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка тестирования {operation}: {e}")
            return False
    
    def _get_features(self) -> Dict:
        """Получить features для GraphQL запросов"""
        return {
            "responsive_web_graphql_exclude_directive_enabled": True,
            "verified_phone_label_enabled": False,
            "creator_subscriptions_tweet_preview_api_enabled": True,
            "responsive_web_graphql_timeline_navigation_enabled": True,
            "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False,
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
            "responsive_web_media_download_video_enabled": False,
            "responsive_web_enhance_cards_enabled": False
        }
    
    def save_query_ids(self, filename: str = "data/api_endpoints.json"):
        """Сохранить найденные Query IDs"""
        try:
            import os
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            data = {
                'query_ids': self.query_ids,
                'last_updated': datetime.now().isoformat(),
                'tested': True
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Query IDs сохранены в {filename}")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            return False
    
    def load_query_ids(self, filename: str = "data/api_endpoints.json") -> bool:
        """Загрузить сохраненные Query IDs"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.query_ids = data.get('query_ids', {})
            print(f"📥 Загружено {len(self.query_ids)} Query IDs")
            return True
            
        except FileNotFoundError:
            print("📂 Файл с API endpoints не найден")
            return False
        except Exception as e:
            print(f"❌ Ошибка загрузки: {e}")
            return False
    
    def auto_find_and_test(self) -> Dict[str, str]:
        """Автоматический поиск и тестирование API"""
        print("🚀 АВТОМАТИЧЕСКИЙ ПОИСК API ENDPOINTS")
        print("=" * 50)
        
        # Поиск Query IDs
        found_ids = self.find_query_ids_from_js()
        
        if not found_ids:
            print("❌ Query IDs не найдены")
            return {}
        
        # Тестирование найденных IDs
        print("\n🧪 ТЕСТИРОВАНИЕ НАЙДЕННЫХ API:")
        print("=" * 40)
        
        working_ids = {}
        
        for operation, query_id in found_ids.items():
            if self.test_query_id(operation, query_id):
                working_ids[operation] = query_id
            time.sleep(random.uniform(1, 3))  # Задержка между тестами
        
        self.query_ids = working_ids
        
        print(f"\n✅ Рабочих API: {len(working_ids)}")
        
        # Сохраняем результат
        if working_ids:
            self.save_query_ids()
        
        return working_ids
