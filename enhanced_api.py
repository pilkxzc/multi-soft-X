#!/usr/bin/env python3
"""
Покращена автоматична генерація API конфігурації з повним набором features
"""
import os
import json
import time
import requests
from datetime import datetime
from dotenv import load_dotenv

class EnhancedAPIExtractor:
    """Покращене витягування API заголовків"""
    
    def __init__(self):
        self.session = None
        self.query_id = "mGOM24dT4fPg08ByvrpP2A"
        
    def setup_session(self):
        """Налаштування сесії"""
        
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
    
    def get_full_features(self):
        """Повний набір features для X API"""
        
        return {
            # Базові features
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
            "responsive_web_enhance_cards_enabled": False,
            
            # Додаткові features з помилки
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
            
            # Додаткові стандартні features
            "blue_business_profile_image_shape_enabled": True,
            "responsive_web_home_pinned_timelines_enabled": True,
            "responsive_web_twitter_blue_verified_badge_is_enabled": True,
            "responsive_web_twitter_article_data_v2_enabled": True,
            "creator_subscriptions_tweet_preview_api_enabled": True,
            "responsive_web_unified_cards_enabled": True,
            "vibe_api_enabled": True,
            "responsive_web_text_conversations_enabled": False,
            "responsive_web_twitter_article_notes_tab_enabled": False,
            "spaces_2022_h2_spaces_communities": True,
            "spaces_2022_h2_clipping": True,
            "creator_subscriptions_subscription_count_enabled": True,
            "responsive_web_graphql_exclude_directive_enabled": True,
            "tweet_with_visibility_results_prefer_gql_limited_actions_policy_enabled": True,
            "rweb_video_timestamps_enabled": True,
            "super_follow_badge_privacy_enabled": False,
            "super_follow_exclusive_tweet_notifications_enabled": False,
            "super_follow_tweet_api_enabled": False,
            "super_follow_user_api_enabled": False,
            "android_graphql_skip_api_media_color_palette": False,
            "creator_subscriptions_enabled": False,
            "super_follow_enabled": False,
            "responsive_web_birdwatch_note_limit_enabled": True,
            "responsive_web_birdwatch_consumption_enabled": True
        }
    
    def create_enhanced_config(self):
        """Створення покращеної API конфігурації"""
        
        load_dotenv()
        
        # Заголовки з додатковими параметрами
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
            "sec-ch-ua": '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            "sec-ch-ua-mobile": "?0",
            "sec-ch-ua-platform": '"Windows"',
            "x-client-uuid": f"x-client-uuid-{int(time.time())}",
            "x-twitter-client-version": "Twitter-TweetDeck-Web-App",
        }
        
        # Генерація transaction ID
        import uuid
        headers['x-client-transaction-id'] = str(uuid.uuid4())
        
        # Змінні для твіту
        variables_template = {
            "tweet_text": "ТЕКСТ_БУДЕ_ЗАМІНЕНО",
            "dark_request": False,
            "media": {
                "media_entities": [],
                "possibly_sensitive": False
            },
            "semantic_annotation_ids": [],
            "batch_compose": "BatchSubsequent"
        }
        
        # Повний набір features
        features = self.get_full_features()
        
        # Створення конфігурації
        api_config = {
            "queryId": self.query_id,
            "url": f"https://x.com/i/api/graphql/{self.query_id}/CreateTweet",
            "headers": headers,
            "variables_template": variables_template,
            "features": features,
            "created": datetime.now().isoformat(),
            "method": "enhanced_auto_generated",
            "note": "Покращена автогенерація з повним набором features",
            "features_count": len(features)
        }
        
        return api_config
    
    def test_enhanced_config(self, api_config):
        """Тест покращеної конфігурації"""
        
        print("🧪 Тестування покращеної конфігурації...")
        
        test_text = f"🚀 Enhanced API Test {datetime.now().strftime('%H:%M:%S')} - повна конфігурація! 🔥"
        
        variables = api_config['variables_template'].copy()
        variables['tweet_text'] = test_text
        
        payload = {
            'variables': variables,
            'features': api_config['features']
        }
        
        try:
            response = self.session.post(
                api_config['url'], 
                headers=api_config['headers'], 
                json=payload, 
                timeout=30
            )
            
            print(f"📡 Статус: {response.status_code}")
            
            if response.status_code == 200:
                print("🎉 УСПІХ! Покращена конфігурація працює!")
                try:
                    response_data = response.json()
                    print("✅ Твіт опублікований!")
                    return True
                except:
                    print("✅ Твіт опублікований (відповідь не JSON)")
                    return True
            else:
                print(f"⚠️ Статус {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"📄 Помилка: {error_data}")
                except:
                    print(f"📄 Відповідь: {response.text[:200]}")
                return False
                
        except Exception as e:
            print(f"❌ Помилка тестування: {e}")
            return False
    
    def run_enhanced_extraction(self):
        """Запуск покращеного витягування"""
        
        print("🚀 ПОКРАЩЕНА ГЕНЕРАЦІЯ API КОНФІГУРАЦІЇ")
        print("=" * 55)
        
        # Налаштування сесії
        if not self.setup_session():
            return False
        
        # Створення покращеної конфігурації
        print("\n🔧 Створення покращеної конфігурації...")
        api_config = self.create_enhanced_config()
        
        print(f"✅ Features: {api_config['features_count']}")
        print(f"🔧 Заголовків: {len(api_config['headers'])}")
        
        # Збереження конфігурації
        with open('api_headers.json', 'w', encoding='utf-8') as f:
            json.dump(api_config, f, indent=2, ensure_ascii=False)
        
        print("✅ Покращена конфігурація збережена")
        
        # Тестування
        print("\n🧪 Тестування...")
        test_success = self.test_enhanced_config(api_config)
        
        if test_success:
            print("\n🎉 ГОТОВО! Покращена конфігурація працює!")
            print("🚀 Бот готовий до повноцінної роботи!")
        else:
            print("\n⚠️ Покращена конфігурація створена")
            print("💡 Можливо потрібні додаткові налаштування")
        
        return True

def main():
    """Головна функція"""
    
    extractor = EnhancedAPIExtractor()
    
    try:
        extractor.run_enhanced_extraction()
        
        print("\n🎯 РЕЗУЛЬТАТ:")
        print("✅ api_headers.json - покращена конфігурація")
        print("🚀 Запустіть: python quick_test.py")
        
    except Exception as e:
        print(f"\n❌ Помилка: {e}")

if __name__ == "__main__":
    main()
