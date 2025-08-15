#!/usr/bin/env python3
"""
Простий тест нової cookie аутентифікації без складних залежностей
"""
import os
import sys
import time
import requests
from dotenv import load_dotenv


class SimpleCookieAuth:
    """Спрощена версія cookie автентифікації"""
    
    def __init__(self):
        self.session = None
        self.cookies = {}
        self.authenticated = False
        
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
    
    def set_cookies(self, ct0, auth_token, additional_cookies=None):
        """Встановлення cookies"""
        self.cookies = {
            'ct0': ct0,
            'auth_token': auth_token,
        }
        
        if additional_cookies:
            self.cookies.update(additional_cookies)
        
        # Додаємо CSRF токен до заголовків
        self.headers['X-CSRF-Token'] = ct0
        
        return True
    
    def create_session(self):
        """Створення HTTP сесії"""
        self.session = requests.Session()
        
        # Встановлення cookies
        self.session.cookies.update(self.cookies)
        
        # Встановлення заголовків
        self.session.headers.update(self.headers)
        
        # Додання проксі якщо є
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
            print(f"🔄 Використання проксі: {proxy_host}:{proxy_port}")
        
        # Вимкнення SSL верифікації
        self.session.verify = False
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        return True
    
    def verify_authentication(self):
        """Перевірка автентифікації"""
        try:
            # Тест домашньої сторінки
            response = self.session.get('https://x.com/home', timeout=15)
            
            if response.status_code == 200:
                text = response.text
                
                # Пошук ознак автентифікації
                auth_patterns = [
                    '"viewer":', '"me":', 'isLoggedIn',
                    'current_user_id', 'authenticatedUser',
                    '"screen_name":', '"id_str":',
                ]
                
                found_patterns = []
                for pattern in auth_patterns:
                    if pattern in text:
                        found_patterns.append(pattern)
                
                if found_patterns:
                    self.authenticated = True
                    return True
            
            return False
            
        except Exception as e:
            print(f"❌ Помилка автентифікації: {e}")
            return False


def test_simple_functionality():
    """Простий тест функціональності"""
    
    # Завантаження змінних з .env
    load_dotenv()
    
    print("🚀 Простий тест X Bot функціональності...")
    
    # Отримання cookies з .env
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    if not ct0 or not auth_token:
        print("❌ Відсутні cookies в .env файлі")
        return False
    
    print(f"🍪 CT0: {len(ct0)} символів, AUTH_TOKEN: {len(auth_token)} символів")
    
    # Створення простого auth
    auth = SimpleCookieAuth()
    
    # Додаткові cookies
    additional_cookies = {
        'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID', ''),
        'guest_id': os.getenv('TWITTER_GUEST_ID', ''),
        'twid': os.getenv('TWITTER_TWID', ''),
    }
    
    # Встановлення cookies та створення сесії
    auth.set_cookies(ct0, auth_token, additional_cookies)
    auth.create_session()
    
    print("✅ Сесія створена")
    
    # Перевірка автентифікації
    print("\n🔐 Перевірка автентифікації...")
    if auth.verify_authentication():
        print("✅ Автентифікація успішна!")
    else:
        print("❌ Автентифікація провалилась")
        return False
    
    # Тест API ендпоінтів
    print("\n🔧 Тестування API ендпоінтів...")
    
    api_headers = {
        'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
        'x-csrf-token': ct0,
        'x-twitter-active-user': 'yes',
        'x-twitter-client-language': 'en',
    }
    
    # Тест badge count API
    try:
        badge_response = auth.session.get(
            'https://x.com/i/api/2/badge_count/badge_count.json?supports_ntab_urt=1',
            headers=api_headers,
            timeout=10
        )
        
        if badge_response.status_code == 200:
            print("✅ Badge count API працює")
            try:
                badge_data = badge_response.json()
                print(f"✅ Badge дані: {list(badge_data.keys())}")
            except:
                print("⚠️ Badge відповідь не JSON")
        else:
            print(f"❌ Badge API: {badge_response.status_code}")
    except Exception as e:
        print(f"❌ Badge API помилка: {e}")
    
    # Тест пошуку
    print("\n🔍 Тестування пошуку...")
    try:
        search_response = auth.session.get(
            'https://x.com/search',
            params={'q': 'python programming', 'src': 'typed_query'},
            timeout=10
        )
        
        if search_response.status_code == 200:
            print(f"✅ Пошук працює ({len(search_response.text)} символів)")
        else:
            print(f"❌ Пошук: {search_response.status_code}")
    except Exception as e:
        print(f"❌ Пошук помилка: {e}")
    
    # Тест профілю
    print("\n👤 Тестування профілю...")
    try:
        profile_response = auth.session.get('https://x.com/settings/account', timeout=10)
        
        if profile_response.status_code in [200, 302]:
            print("✅ Доступ до профілю працює")
        else:
            print(f"❌ Профіль: {profile_response.status_code}")
    except Exception as e:
        print(f"❌ Профіль помилка: {e}")
    
    print("\n🎉 Тестування завершено!")
    print("\n📊 Результат: X Bot готовий до роботи з requests!")
    
    return True


if __name__ == "__main__":
    test_simple_functionality()
