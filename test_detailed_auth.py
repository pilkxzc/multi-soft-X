#!/usr/bin/env python3
"""
Детальна перевірка автентифікації X з отриманням профілю та постів
"""
import os
import sys
import time
import json
import requests
from dotenv import load_dotenv


class DetailedXAuth:
    """Детальна автентифікація з перевіркою профілю та постів"""
    
    def __init__(self):
        self.session = None
        self.cookies = {}
        self.authenticated = False
        self.username = None
        self.user_id = None
        self.display_name = None
        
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
            'Referer': 'https://x.com/',
            'Origin': 'https://x.com',
        }
    
    def setup_session(self, ct0, auth_token, additional_cookies=None):
        """Налаштування сесії з cookies"""
        self.cookies = {
            'ct0': ct0,
            'auth_token': auth_token,
        }
        
        if additional_cookies:
            self.cookies.update(additional_cookies)
        
        # Додаємо CSRF токен до заголовків
        self.headers['X-CSRF-Token'] = ct0
        
        # Створення сесії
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
            print(f"🔄 Проксі: {proxy_host}:{proxy_port}")
        
        # Вимкнення SSL верифікації
        self.session.verify = False
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        return True
    
    def get_user_profile_data(self):
        """Отримання даних профілю користувача з HTML"""
        try:
            print("🔍 Пошук даних профілю в HTML...")
            
            # Запит домашньої сторінки
            response = self.session.get('https://x.com/home', timeout=15)
            
            if response.status_code != 200:
                print(f"❌ Помилка завантаження домашньої сторінки: {response.status_code}")
                return False
            
            html_content = response.text
            print(f"📄 Отримано HTML: {len(html_content)} символів")
            
            # Пошук різних патернів профілю
            import re
            
            # Паттерн 1: JSON дані в script тегах
            script_pattern = r'<script[^>]*>.*?"viewer":\s*({[^}]+})[^<]*</script>'
            script_matches = re.findall(script_pattern, html_content, re.DOTALL)
            
            for match in script_matches:
                try:
                    viewer_data = json.loads(match)
                    if 'screen_name' in viewer_data:
                        self.username = viewer_data['screen_name']
                        self.user_id = viewer_data.get('id_str', viewer_data.get('id'))
                        self.display_name = viewer_data.get('name')
                        print(f"✅ Знайдено в viewer JSON: @{self.username}")
                        return True
                except:
                    continue
            
            # Паттерн 2: Пошук screen_name в JavaScript
            username_patterns = [
                r'"screen_name":\s*"([^"]+)"',
                r'screenName.*?["\']([a-zA-Z0-9_]+)["\']',
                r'@([a-zA-Z0-9_]+)',
            ]
            
            for pattern in username_patterns:
                matches = re.findall(pattern, html_content)
                for match in matches:
                    if len(match) > 2 and not match.isdigit():  # Фільтруємо короткі та числові
                        self.username = match
                        print(f"✅ Знайдено username патерном: @{self.username}")
                        break
                if self.username:
                    break
            
            # Паттерн 3: Пошук user ID
            id_patterns = [
                r'"id_str":\s*"(\d+)"',
                r'"userId":\s*"(\d+)"',
                r'current_user_id["\']:\s*["\'](\d+)["\']',
            ]
            
            for pattern in id_patterns:
                matches = re.findall(pattern, html_content)
                if matches:
                    self.user_id = matches[0]
                    print(f"✅ Знайдено user ID: {self.user_id}")
                    break
            
            # Паттерн 4: Пошук display name
            name_patterns = [
                r'"name":\s*"([^"]+)"',
                r'displayName["\']:\s*["\']([^"\']+)["\']',
            ]
            
            for pattern in name_patterns:
                matches = re.findall(pattern, html_content)
                for match in matches:
                    if len(match) > 2 and not match.startswith('http'):
                        self.display_name = match
                        print(f"✅ Знайдено display name: {self.display_name}")
                        break
                if self.display_name:
                    break
            
            if self.username or self.user_id:
                self.authenticated = True
                return True
            else:
                print("❌ Не вдалося знайти дані профілю")
                return False
                
        except Exception as e:
            print(f"❌ Помилка отримання профілю: {e}")
            return False
    
    def try_api_profile(self):
        """Спроба отримати профіль через API"""
        try:
            print("🔧 Спроба отримання профілю через API...")
            
            api_headers = {
                'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
                'x-csrf-token': self.cookies.get('ct0', ''),
                'x-twitter-active-user': 'yes',
                'x-twitter-client-language': 'en',
                'content-type': 'application/json',
            }
            
            # API ендпоінти для профілю
            api_endpoints = [
                'https://api.x.com/1.1/account/verify_credentials.json',
                'https://x.com/i/api/1.1/account/settings.json',
                'https://x.com/i/api/graphql/me',
            ]
            
            for endpoint in api_endpoints:
                try:
                    response = self.session.get(endpoint, headers=api_headers, timeout=10)
                    print(f"📡 API {endpoint}: {response.status_code}")
                    
                    if response.status_code == 200:
                        try:
                            data = response.json()
                            
                            # Різні структури відповідей
                            if 'screen_name' in data:
                                self.username = data['screen_name']
                                self.user_id = data.get('id_str', str(data.get('id', '')))
                                self.display_name = data.get('name')
                                print(f"✅ API профіль: @{self.username} ({self.display_name})")
                                return True
                            elif 'data' in data and 'viewer' in data['data']:
                                viewer = data['data']['viewer']
                                self.username = viewer.get('screen_name')
                                self.user_id = viewer.get('rest_id')
                                self.display_name = viewer.get('legacy', {}).get('name')
                                if self.username:
                                    print(f"✅ GraphQL профіль: @{self.username}")
                                    return True
                                    
                        except json.JSONDecodeError:
                            print(f"⚠️ API відповідь не JSON для {endpoint}")
                            continue
                    elif response.status_code == 403:
                        print(f"⚠️ API 403 для {endpoint} - потрібні інші заголовки")
                    elif response.status_code == 401:
                        print(f"⚠️ API 401 для {endpoint} - проблема автентифікації")
                        
                except Exception as e:
                    print(f"⚠️ Помилка API {endpoint}: {e}")
                    continue
            
            return False
            
        except Exception as e:
            print(f"❌ Помилка API профілю: {e}")
            return False
    
    def get_recent_posts(self):
        """Отримання останніх постів"""
        try:
            print("\n📝 Пошук останніх постів...")
            
            if not self.username:
                print("❌ Username невідомий, не можемо знайти пости")
                return []
            
            # Спроба 1: Через профільну сторінку
            profile_url = f"https://x.com/{self.username}"
            response = self.session.get(profile_url, timeout=15)
            
            if response.status_code == 200:
                html = response.text
                print(f"📄 Профільна сторінка: {len(html)} символів")
                
                # Пошук постів в HTML
                import re
                
                # Паттерни для пошуку тексту постів
                tweet_patterns = [
                    r'"full_text":\s*"([^"]+)"',
                    r'"text":\s*"([^"]+)"',
                    r'data-testid="tweetText"[^>]*>([^<]+)<',
                ]
                
                found_posts = []
                
                for pattern in tweet_patterns:
                    matches = re.findall(pattern, html, re.DOTALL)
                    for match in matches[:5]:  # Тільки перші 5
                        # Очищення тексту
                        clean_text = match.replace('\\n', ' ').replace('\\t', ' ').strip()
                        if len(clean_text) > 10 and clean_text not in found_posts:
                            found_posts.append(clean_text)
                
                if found_posts:
                    print(f"✅ Знайдено {len(found_posts)} постів:")
                    for i, post in enumerate(found_posts[:3], 1):
                        print(f"   {i}. {post[:100]}...")
                    return found_posts
                else:
                    print("⚠️ Пости не знайдені в HTML")
            else:
                print(f"❌ Помилка завантаження профілю: {response.status_code}")
            
            # Спроба 2: Через API timeline
            print("🔧 Спроба отримання через API timeline...")
            
            api_headers = {
                'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
                'x-csrf-token': self.cookies.get('ct0', ''),
                'x-twitter-active-user': 'yes',
                'x-twitter-client-language': 'en',
            }
            
            # Timeline API
            timeline_url = "https://x.com/i/api/graphql/timeline"
            timeline_response = self.session.get(timeline_url, headers=api_headers, timeout=10)
            
            print(f"📡 Timeline API: {timeline_response.status_code}")
            
            if timeline_response.status_code == 200:
                try:
                    timeline_data = timeline_response.json()
                    print("✅ Timeline API працює, але структура складна")
                except:
                    print("⚠️ Timeline відповідь не JSON")
            
            return []
            
        except Exception as e:
            print(f"❌ Помилка отримання постів: {e}")
            return []
    
    def detailed_auth_test(self):
        """Детальний тест автентифікації"""
        print("🔍 ДЕТАЛЬНА ПЕРЕВІРКА АВТЕНТИФІКАЦІЇ X")
        print("=" * 50)
        
        # 1. Перевірка cookies
        print(f"🍪 Cookies: ct0={len(self.cookies.get('ct0', ''))} символів, auth_token={len(self.cookies.get('auth_token', ''))} символів")
        
        # 2. Отримання профілю з HTML
        if self.get_user_profile_data():
            print(f"✅ Профіль з HTML: @{self.username} (ID: {self.user_id})")
            if self.display_name:
                print(f"   Ім'я: {self.display_name}")
        else:
            print("⚠️ Профіль з HTML не отримано")
        
        # 3. Спроба API профілю
        if not self.username:
            self.try_api_profile()
        
        # 4. Остаточна перевірка
        if self.username:
            print(f"\n🎉 АВТЕНТИФІКАЦІЯ ПІДТВЕРДЖЕНА!")
            print(f"   Username: @{self.username}")
            print(f"   User ID: {self.user_id}")
            print(f"   Display Name: {self.display_name}")
            
            # 5. Отримання постів
            posts = self.get_recent_posts()
            
            return True
        else:
            print("\n❌ АВТЕНТИФІКАЦІЯ НЕ ПІДТВЕРДЖЕНА")
            return False


def main():
    """Головна функція тестування"""
    
    # Завантаження змінних з .env
    load_dotenv()
    
    print("🚀 ДЕТАЛЬНА ПЕРЕВІРКА X BOT АВТЕНТИФІКАЦІЇ")
    print("=" * 60)
    
    # Отримання cookies
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    if not ct0 or not auth_token:
        print("❌ Відсутні cookies в .env файлі")
        return
    
    # Додаткові cookies
    additional_cookies = {
        'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID', ''),
        'guest_id': os.getenv('TWITTER_GUEST_ID', ''),
        'twid': os.getenv('TWITTER_TWID', ''),
    }
    
    # Створення тестера
    auth_tester = DetailedXAuth()
    auth_tester.setup_session(ct0, auth_token, additional_cookies)
    
    # Виконання детального тесту
    success = auth_tester.detailed_auth_test()
    
    if success:
        print("\n🎯 ВИСНОВОК: Бот успішно автентифікований і готовий до роботи!")
    else:
        print("\n⚠️ ВИСНОВОК: Потрібне додаткове налаштування автентифікації")


if __name__ == "__main__":
    main()
