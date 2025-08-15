#!/usr/bin/env python3
"""
X Farm API клієнт для взаємодії з X API через requests
"""
import requests
import json
import time
import random
import uuid
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import urllib3

# Відключаємо попередження SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def extract_tweet_id(tweet_input: str) -> str:
    """Витягнути ID твіта з URL або повернути як є якщо це вже ID"""
    if not tweet_input:
        return ""
    
    # Якщо це вже число - повертаємо як є
    if tweet_input.isdigit():
        return tweet_input
    
    # Якщо це URL - витягуємо ID
    patterns = [
        r'https?://(?:www\.)?(?:twitter\.com|x\.com)/\w+/status/(\d+)',
        r'/status/(\d+)',
        r'(\d+)$'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, tweet_input)
        if match:
            return match.group(1)
    
    return ""

class XApi:
    """Клієнт для роботи з X API через requests"""
    
    def __init__(self, account_data: Dict):
        """
        Ініціалізація клієнта
        
        Args:
            account_data: Словник з даними акаунта {
                'ct0': 'csrf_token',
                'auth_token': 'auth_token', 
                'proxy': {'host': '...', 'port': '...', 'username': '...', 'password': '...'}
            }
        """
        self.account_data = account_data
        self.session = requests.Session()
        self.setup_session()
        
        # GraphQL Query IDs для різних дій
        self.query_ids = {
            'like': 'lI07N6Otwv1PhnEgXILM7A',
            'unlike': 'ZYKSe-w7KEslx3JhSIk5LA', 
            'retweet': 'ojPdsZsimiJrUGLR1sjUtA',
            'unretweet': 'iQtK4dl5hBmXewYZuEOKVw',
            'follow': 'sE-r5oiB2WDBSjQGp2t6YQ',
            'unfollow': 'ZYKSe-w7KEslx3JhSIk5LA',
            'create_tweet': 'mGOM24dT4fPg08ByvrpP2A',
            'tweet_detail': 'VWxGj2Z6gvXGWVKX30k4Gg',
            'user_tweets': 'V7H0Ap3_Hh2FyS75OCDO3Q',
            'search_timeline': 'gkjsKepM6gl_HmFWoWKfgg'
        }
        
    def setup_session(self):
        """Налаштування HTTP сесії"""
        
        # Cookies
        cookies = {
            'ct0': self.account_data['ct0'],
            'auth_token': self.account_data['auth_token'],
            'personalization_id': self.account_data.get('personalization_id', ''),
            'guest_id': self.account_data.get('guest_id', ''),
            'twid': self.account_data.get('twid', ''),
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
            'Referer': 'https://x.com/home',
            'Origin': 'https://x.com',
            'X-CSRF-Token': self.account_data['ct0'],
            'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
            'x-twitter-auth-type': 'OAuth2Session',
            'x-twitter-client-language': 'en',
            'x-twitter-active-user': 'yes',
            'content-type': 'application/json',
        }
        self.session.headers.update(headers)
        
        # Проксі
        if 'proxy' in self.account_data:
            proxy_data = self.account_data['proxy']
            if proxy_data.get('username') and proxy_data.get('password'):
                proxy_url = f"http://{proxy_data['username']}:{proxy_data['password']}@{proxy_data['host']}:{proxy_data['port']}"
            else:
                proxy_url = f"http://{proxy_data['host']}:{proxy_data['port']}"
            
            self.session.proxies.update({
                'http': proxy_url,
                'https': proxy_url
            })
        
        self.session.verify = False
        
    def _make_request(self, endpoint: str, query_id: str, variables: Dict, retries: int = 3) -> Tuple[bool, Dict]:
        """
        Базовий метод для виконання запитів до X API
        
        Args:
            endpoint: GraphQL endpoint
            query_id: ID GraphQL запиту
            variables: Змінні для запиту
            retries: Кількість повторних спроб
            
        Returns:
            Tuple[bool, Dict]: (success, response_data)
        """
        
        url = f"https://x.com/i/api/graphql/{query_id}/{endpoint}"
        
        # Додаємо унікальний transaction ID
        self.session.headers['x-client-transaction-id'] = str(uuid.uuid4())
        
        payload = {
            'variables': variables,
            'features': self._get_features()
        }
        
        for attempt in range(retries):
            try:
                response = self.session.post(url, json=payload, timeout=30)
                
                if response.status_code == 200:
                    try:
                        data = response.json()
                        print(f"✅ Успішний запит до {endpoint}")
                        return True, data
                    except:
                        print(f"✅ Запит успішний, але без JSON відповіді")
                        return True, {}
                        
                elif response.status_code == 429:
                    # Rate limit
                    wait_time = 60 + random.randint(0, 60)
                    print(f"⏰ Rate limit, очікування {wait_time} сек...")
                    time.sleep(wait_time)
                    continue
                    
                elif response.status_code == 403:
                    # Заборонено
                    print(f"❌ Доступ заборонено (403) для {endpoint}")
                    print(f"📄 Відповідь: {response.text[:500]}")
                    return False, {'error': 'Forbidden', 'status': 403}
                    
                else:
                    print(f"⚠️ Статус {response.status_code} для {endpoint}")
                    print(f"📄 Відповідь: {response.text[:300]}")
                    if attempt < retries - 1:
                        time.sleep(2 ** attempt)  # Експоненційна затримка
                    
            except Exception as e:
                print(f"❌ Помилка запиту (спроба {attempt + 1}): {e}")
                if attempt < retries - 1:
                    time.sleep(random.randint(5, 15))
        
        return False, {'error': 'Request failed'}
    
    def _get_features(self) -> Dict:
        """Повертає features для X API"""
        return {
            "responsive_web_grok_analysis_button_from_backend": True,
            "responsive_web_grok_share_attachment_enabled": True,
            "payments_enabled": True,
            "c9s_tweet_anatomy_moderator_badge_enabled": True,
            "responsive_web_jetfuel_frame": True,
            "responsive_web_grok_community_note_auto_translation_is_enabled": True,
            "responsive_web_grok_image_annotation_enabled": True,
            "rweb_xchat_enabled": True,
            "premium_content_api_read_enabled": True,
            "responsive_web_grok_analyze_post_followups_enabled": True,
            "articles_preview_enabled": True,
            "responsive_web_grok_analyze_button_fetch_trends_enabled": True,
            "responsive_web_grok_show_grok_translated_post": True,
            "rweb_tipjar_consumption_enabled": True,
            "profile_label_improvements_pcf_label_in_post_enabled": True,
            "responsive_web_grok_imagine_annotation_enabled": True,
            "creator_subscriptions_quote_tweet_preview_enabled": True,
            "communities_web_enable_tweet_community_results_fetch": True,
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
    
    def like_tweet(self, tweet_input: str) -> bool:
        """Лайкнути твіт"""
        # Витягуємо ID твіта
        tweet_id = extract_tweet_id(tweet_input)
        if not tweet_id:
            print(f"❌ Невірний формат твіта: {tweet_input}")
            return False
            
        print(f"🔍 Спроба лайку твіта: {tweet_id}")
        
        variables = {
            "tweet_id": tweet_id
        }
        
        success, data = self._make_request("FavoriteTweet", self.query_ids['like'], variables)
        
        if success:
            print(f"✅ Лайк поставлено: {tweet_id}")
            # Перевіряємо чи є дані про успішність
            if data and 'data' in data:
                favorite_tweet = data.get('data', {}).get('favorite_tweet', {})
                if favorite_tweet:
                    print("✅ Підтверджено: лайк успішно поставлено")
                else:
                    print("⚠️ Лайк відправлено, але підтвердження не отримано")
            return True
        else:
            print(f"❌ Помилка лайку: {tweet_id}")
            if data and 'error' in data:
                print(f"❌ Деталі помилки: {data['error']}")
            return False
    
    def unlike_tweet(self, tweet_input: str) -> bool:
        """Прибрати лайк з твіту"""
        tweet_id = extract_tweet_id(tweet_input)
        if not tweet_id:
            print(f"❌ Невірний формат твіта: {tweet_input}")
            return False
            
        variables = {
            "tweet_id": tweet_id
        }
        
        success, data = self._make_request("UnfavoriteTweet", self.query_ids['unlike'], variables)
        
        if success:
            print(f"➖ Лайк прибрано: {tweet_id}")
            return True
        else:
            print(f"❌ Помилка прибирання лайку: {tweet_id}")
            return False
    
    def retweet(self, tweet_input: str) -> bool:
        """Ретвітнути твіт"""
        tweet_id = extract_tweet_id(tweet_input)
        if not tweet_id:
            print(f"❌ Невірний формат твіта: {tweet_input}")
            return False
            
        variables = {
            "tweet_id": tweet_id,
            "dark_request": False
        }
        
        success, data = self._make_request("CreateRetweet", self.query_ids['retweet'], variables)
        
        if success:
            print(f"🔄 Ретвіт зроблено: {tweet_id}")
            return True
        else:
            print(f"❌ Помилка ретвіту: {tweet_id}")
            return False
    
    def unretweet(self, tweet_id: str) -> bool:
        """Прибрати ретвіт"""
        variables = {
            "source_tweet_id": tweet_id,
            "dark_request": False
        }
        
        success, data = self._make_request("DeleteRetweet", self.query_ids['unretweet'], variables)
        
        if success:
            print(f"🔄 Ретвіт прибрано: {tweet_id}")
            return True
        else:
            print(f"❌ Помилка прибирання ретвіту: {tweet_id}")
            return False
    
    def follow_user(self, user_id: str) -> bool:
        """Підписатися на користувача"""
        variables = {
            "target_user_id": user_id,
            "include_profile_interstitial_type": 1,
            "include_blocking": 1,
            "include_blocked_by": 1,
            "include_followed_by": 1,
            "include_want_retweets": 1,
            "include_mute_edge": 1,
            "include_can_dm": 1,
            "include_can_media_tag": 1,
            "include_ext_has_nft_avatar": 1,
            "skip_status": 1
        }
        
        success, data = self._make_request("CreateFriendship", self.query_ids['follow'], variables)
        
        if success:
            print(f"👤 Підписка оформлена: {user_id}")
            return True
        else:
            print(f"❌ Помилка підписки: {user_id}")
            return False
    
    def unfollow_user(self, user_id: str) -> bool:
        """Відписатися від користувача"""
        variables = {
            "target_user_id": user_id,
            "include_profile_interstitial_type": 1,
            "include_blocking": 1,
            "include_blocked_by": 1,
            "include_followed_by": 1,
            "include_want_retweets": 1,
            "include_mute_edge": 1,
            "include_can_dm": 1,
            "include_can_media_tag": 1,
            "include_ext_has_nft_avatar": 1,
            "skip_status": 1
        }
        
        success, data = self._make_request("DestroyFriendship", self.query_ids['unfollow'], variables)
        
        if success:
            print(f"👤 Відписка виконана: {user_id}")
            return True
        else:
            print(f"❌ Помилка відписки: {user_id}")
            return False
    
    def post_tweet(self, text: str) -> bool:
        """Опублікувати твіт"""
        variables = {
            "tweet_text": text,
            "dark_request": False,
            "media": {
                "media_entities": [],
                "possibly_sensitive": False
            },
            "semantic_annotation_ids": []
        }
        
        success, data = self._make_request("CreateTweet", self.query_ids['create_tweet'], variables)
        
        if success:
            print(f"📝 Твіт опублікований: {text[:50]}...")
            return True
        else:
            print(f"❌ Помилка публікації: {text[:50]}...")
            return False
    
    def get_tweet_details(self, tweet_id: str) -> Optional[Dict]:
        """Отримати деталі твіту"""
        variables = {
            "focalTweetId": tweet_id,
            "with_rux_injections": False,
            "includePromotedContent": True,
            "withCommunity": True,
            "withQuickPromoteEligibilityTweetFields": True,
            "withBirdwatchNotes": True,
            "withVoice": True,
            "withV2Timeline": True
        }
        
        success, data = self._make_request("TweetDetail", self.query_ids['tweet_detail'], variables)
        
        if success:
            return data
        else:
            return None
    
    def search_tweets(self, query: str, count: int = 20) -> List[Dict]:
        """Пошук твітів"""
        variables = {
            "rawQuery": query,
            "count": count,
            "querySource": "typed_query",
            "product": "Top"
        }
        
        success, data = self._make_request("SearchTimeline", self.query_ids['search_timeline'], variables)
        
        if success and 'data' in data:
            tweets = []
            try:
                instructions = data['data']['search_by_raw_query']['search_timeline']['timeline']['instructions']
                for instruction in instructions:
                    if 'entries' in instruction:
                        for entry in instruction['entries']:
                            if 'tweet' in entry.get('content', {}).get('itemContent', {}):
                                tweets.append(entry)
                return tweets
            except:
                pass
        
        return []
    
    def view_tweet(self, tweet_id: str) -> bool:
        """Симуляція перегляду твіту"""
        # Просто робимо запит на деталі твіту
        details = self.get_tweet_details(tweet_id)
        if details:
            print(f"👁️ Перегляд твіту: {tweet_id}")
            return True
        else:
            print(f"❌ Помилка перегляду: {tweet_id}")
            return False
    
    def add_random_delay(self, min_seconds: int = 1, max_seconds: int = 5):
        """Додати випадкову затримку"""
        delay = random.randint(min_seconds, max_seconds)
        time.sleep(delay)
    
    def test_connection(self) -> bool:
        """Тест підключення"""
        try:
            response = self.session.get("https://x.com/home", timeout=30)
            return response.status_code == 200
        except:
            return False
