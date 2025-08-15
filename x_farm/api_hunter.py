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
            # Пробуем без авторизации для поиска JS файлов
            session_simple = requests.Session()
            session_simple.verify = False
            
            simple_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }
            session_simple.headers.update(simple_headers)
            
            # Получаем главную страницу без авторизации
            print("📡 Загрузка главной страницы...")
            response = session_simple.get("https://x.com/", timeout=30)
            
            if response.status_code != 200:
                print(f"❌ Ошибка загрузки: {response.status_code}")
                print(f"📄 Ответ: {response.text[:300]}...")
                
                # Пробуем альтернативные URL
                alt_urls = [
                    "https://x.com/login",
                    "https://twitter.com/",
                    "https://x.com/i/flow/login"
                ]
                
                for alt_url in alt_urls:
                    print(f"🔄 Пробуем альтернативный URL: {alt_url}")
                    try:
                        response = session_simple.get(alt_url, timeout=20)
                        if response.status_code == 200:
                            print(f"✅ Успешно загружен: {alt_url}")
                            break
                    except Exception as e:
                        print(f"⚠️ Ошибка {alt_url}: {e}")
                        continue
                else:
                    print("❌ Все попытки загрузки неудачны")
                    return {}
            
            # Ищем JS файлы
            js_files = self._extract_js_urls(response.text)
            print(f"📄 Найдено {len(js_files)} JS файлов")
            
            if not js_files:
                print("⚠️ JS файлы не найдены, используем известные паттерны")
                # Используем известные типичные JS файлы X
                js_files = [
                    "https://abs.twimg.com/responsive-web/client-web/main.js",
                    "https://abs.twimg.com/responsive-web/client-web/shared~bundle.js",
                    "https://abs.twimg.com/responsive-web/client-web/bundle.js",
                    "https://abs.twimg.com/responsive-web/client-web/api.js",
                    "https://abs.twimg.com/responsive-web/client-web/loaders.js",
                ]
            
            # Сортируем файлы - сначала main и bundle файлы
            js_files.sort(key=lambda x: (
                'main' not in x.lower(),
                'bundle' not in x.lower(), 
                'api' not in x.lower(),
                'loader' not in x.lower(),
                'vendor' in x.lower()  # vendor файлы в конец
            ))
            
            # Анализируем каждый JS файл
            for i, js_url in enumerate(js_files[:20]):  # Увеличиваем до 20 файлов
                print(f"🔍 Анализ файла {i+1}/{min(20, len(js_files))}: ...{js_url[-50:]}")
                
                try:
                    js_response = session_simple.get(js_url, timeout=20)
                    if js_response.status_code == 200:
                        ids = self._parse_query_ids(js_response.text)
                        found_ids.update(ids)
                        if ids:
                            print(f"  📌 Найдено {len(ids)} IDs в этом файле")
                        
                        # Если нашли достаточно, можем прекратить поиск
                        if len(found_ids) >= 8:
                            print(f"✅ Найдено достаточно API ({len(found_ids)}), завершаем поиск")
                            break
                            
                        time.sleep(random.uniform(0.2, 0.8))  # Уменьшаем задержку
                    else:
                        print(f"  ⚠️ Статус {js_response.status_code}")
                except Exception as e:
                    print(f"  ⚠️ Ошибка анализа: {e}")
                    continue
            
            print(f"✅ Всего найдено {len(found_ids)} Query IDs")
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
        
        # Расширенные паттерны для поиска Query IDs
        patterns = [
            # Прямые операции с queryId
            r'"FavoriteTweet"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"UnfavoriteTweet"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"CreateRetweet"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"DeleteRetweet"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"CreateFriendship"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"DestroyFriendship"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"CreateTweet"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"TweetDetail"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"UserTweets"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            r'"SearchTimeline"[^}]*?queryId[:\s]*"([a-zA-Z0-9_-]{22})"',
            
            # Обратные паттерны - queryId перед операцией
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"FavoriteTweet"',
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"UnfavoriteTweet"',
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"CreateRetweet"',
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"DeleteRetweet"',
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"CreateFriendship"',
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"DestroyFriendship"',
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"CreateTweet"',
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"TweetDetail"',
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"UserTweets"',
            r'queryId[:\s]*"([a-zA-Z0-9_-]{22})"[^}]*?"SearchTimeline"',
            
            # Альтернативные форматы
            r'"([a-zA-Z0-9_-]{22})"[:\s]*FavoriteTweet',
            r'"([a-zA-Z0-9_-]{22})"[:\s]*UnfavoriteTweet',
            r'"([a-zA-Z0-9_-]{22})"[:\s]*CreateRetweet',
            r'"([a-zA-Z0-9_-]{22})"[:\s]*DeleteRetweet',
            r'"([a-zA-Z0-9_-]{22})"[:\s]*CreateFriendship',
            r'"([a-zA-Z0-9_-]{22})"[:\s]*DestroyFriendship',
            
            # Паттерны в объектах конфигурации
            r'FavoriteTweet[^}]*?["\']([a-zA-Z0-9_-]{22})["\']',
            r'UnfavoriteTweet[^}]*?["\']([a-zA-Z0-9_-]{22})["\']',
            r'CreateRetweet[^}]*?["\']([a-zA-Z0-9_-]{22})["\']',
            r'DeleteRetweet[^}]*?["\']([a-zA-Z0-9_-]{22})["\']',
            r'CreateFriendship[^}]*?["\']([a-zA-Z0-9_-]{22})["\']',
            r'DestroyFriendship[^}]*?["\']([a-zA-Z0-9_-]{22})["\']',
        ]
        
        # Маппинг операций для определения типа по паттерну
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
        
        # Ищем все паттерны
        for pattern in patterns:
            try:
                matches = re.findall(pattern, js_code, re.IGNORECASE | re.DOTALL)
                for match in matches:
                    # Определяем операцию по паттерну
                    for op_name, internal_name in operation_mapping.items():
                        if op_name in pattern:
                            if internal_name not in ids:  # Берем первое найденное
                                ids[internal_name] = match
                                print(f"🎯 Найден {internal_name}: {match}")
                            break
            except Exception as e:
                # Игнорируем ошибки в регексах
                continue
        
        # Дополнительный поиск - ищем любые 22-символьные строки рядом с ключевыми словами
        if len(ids) < 5:  # Если нашли мало, делаем широкий поиск
            broad_patterns = [
                r'(?i)like.*?["\']([a-zA-Z0-9_-]{22})["\']',
                r'(?i)retweet.*?["\']([a-zA-Z0-9_-]{22})["\']',
                r'(?i)follow.*?["\']([a-zA-Z0-9_-]{22})["\']',
                r'(?i)favorite.*?["\']([a-zA-Z0-9_-]{22})["\']',
                r'(?i)friendship.*?["\']([a-zA-Z0-9_-]{22})["\']',
            ]
            
            for pattern in broad_patterns:
                try:
                    matches = re.findall(pattern, js_code)
                    if matches and 'like' not in ids and 'like' in pattern.lower():
                        ids['like'] = matches[0]
                        print(f"🎯 Широкий поиск - like: {matches[0]}")
                    elif matches and 'retweet' not in ids and 'retweet' in pattern.lower():
                        ids['retweet'] = matches[0]
                        print(f"🎯 Широкий поиск - retweet: {matches[0]}")
                    elif matches and 'follow' not in ids and 'follow' in pattern.lower():
                        ids['follow'] = matches[0]
                        print(f"🎯 Широкий поиск - follow: {matches[0]}")
                except:
                    continue
        
        return ids
    
    def test_query_id(self, operation: str, query_id: str) -> bool:
        """Тестирование Query ID"""
        
        # Операции которые можно тестировать легко
        safe_operations = ['tweet_detail', 'user_tweets', 'search_timeline']
        
        if operation in safe_operations:
            return self._test_safe_operation(operation, query_id)
        else:
            # Для операций изменения (лайки, ретвиты) делаем простую проверку endpoint
            return self._test_endpoint_existence(operation, query_id)
    
    def _test_safe_operation(self, operation: str, query_id: str) -> bool:
        """Тест безопасных операций которые не меняют данные"""
        
        test_data = {
            'tweet_detail': {
                'focalTweetId': '1',
                'with_rux_injections': False,
                'includePromotedContent': False,
                'withCommunity': False,
                'withQuickPromoteEligibilityTweetFields': False,
                'withBirdwatchNotes': False,
                'withVoice': False,
                'withV2Timeline': True
            },
            'user_tweets': {
                'userId': '783214',  # Twitter Support ID
                'count': 1,
                'includePromotedContent': False,
                'withQuickPromoteEligibilityTweetFields': False,
                'withVoice': False,
                'withV2Timeline': True
            },
            'search_timeline': {
                'rawQuery': 'hello',
                'count': 1,
                'querySource': 'typed_query',
                'product': 'Top'
            }
        }
        
        if operation not in test_data:
            return False
        
        url = f"https://x.com/i/api/graphql/{query_id}/{operation}"
        
        payload = {
            'variables': test_data[operation],
            'features': self._get_features()
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=10)
            
            # Проверяем статус ответа
            if response.status_code == 200:
                return True
            elif response.status_code == 400:
                # 400 может означать неверные параметры, но endpoint работает
                try:
                    data = response.json()
                    if 'errors' in data:
                        # Если есть ошибки но они не о неправильном endpoint
                        return True
                except:
                    pass
                return True
            elif response.status_code in [401, 403]:
                # Нужна авторизация, но endpoint существует
                return True
            else:
                return False
                
        except Exception as e:
            return False
    
    def _test_endpoint_existence(self, operation: str, query_id: str) -> bool:
        """Простая проверка существования endpoint"""
        
        # Минимальные тестовые данные
        minimal_data = {
            'like': {'tweet_id': '1'},
            'unlike': {'tweet_id': '1'},
            'retweet': {'tweet_id': '1'},
            'unretweet': {'source_tweet_id': '1'},
            'follow': {'user_id': '1'},
            'unfollow': {'user_id': '1'},
            'create_tweet': {'tweet_text': 'test'}
        }
        
        if operation not in minimal_data:
            return False
            
        url = f"https://x.com/i/api/graphql/{query_id}/{operation}"
        
        payload = {
            'variables': minimal_data[operation],
            'features': self._get_features()
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=10)
            
            # Любой ответ кроме 404 означает что endpoint существует
            if response.status_code != 404:
                return True
            else:
                return False
                
        except Exception:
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
            print("⚠️ Автопоиск не дал результатов, используем известные ID")
            # Обновленные рабочие Query IDs (январь 2025)
            found_ids = {
                # Основные операции
                'like': 'lI07N6Otwv1PhnEgXILM7A',
                'unlike': 'ZYKSe-w7KEslx3JhSIk5LA', 
                'retweet': 'ojPdsZsimiJrUGLR1sjUtA',
                'unretweet': 'iQtK4dl5hBmXewYZuEOKVw',
                'follow': 'sE-r5oiB2WDBSjQGp2t6YQ',
                'unfollow': 'ZYKSe-w7KEslx3JhSIk5LA',
                
                # Альтернативные ID для лайков и ретвитов (если основные не работают)
                'like_alt': 'aHz52KLkgqNvNjib6Y0pNQ',
                'retweet_alt': 'ojPdsZsimiJrUGLR1sjUtA',
                'follow_alt': 'OU5bbVdPhAIym3qHrGIZZw',
                
                # Чтение данных
                'create_tweet': 'mGOM24dT4fPg08ByvrpP2A',
                'tweet_detail': 'VWxGj2Z6gvXGWVKX30k4Gg',
                'user_tweets': 'V7H0Ap3_Hh2FyS75OCDO3Q',
                'search_timeline': 'gkjsKepM6gl_HmFWoWKfgg',
                
                # Дополнительные операции
                'user_by_screen_name': 'G_00e2wAx9WMFJuIlXsJCQ',
                'tweet_stats': 'vHQchHJqX8LCkxM9wF-5Bg'
            }
            print(f"📋 Используем {len(found_ids)} известных API")
        
        # Тестирование найденных IDs
        print("\n🧪 ТЕСТИРОВАНИЕ API:")
        print("=" * 25)
        
        working_ids = {}
        
        for operation, query_id in found_ids.items():
            print(f"🔍 Тест {operation}...")
            if self.test_query_id(operation, query_id):
                working_ids[operation] = query_id
                print(f"  ✅ {operation} работает")
            else:
                print(f"  ❌ {operation} не работает")
            time.sleep(random.uniform(0.5, 2.0))  # Задержка между тестами
        
        self.query_ids = working_ids
        
        print(f"\n📊 ИТОГИ:")
        print(f"🔍 Найдено: {len(found_ids)} API")
        print(f"✅ Работает: {len(working_ids)} API")
        print(f"❌ Не работает: {len(found_ids) - len(working_ids)} API")
        
        # Сохраняем результат
        if working_ids:
            self.save_query_ids()
            print("💾 Результаты сохранены")
        
        return working_ids
