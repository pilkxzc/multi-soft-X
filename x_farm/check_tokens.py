#!/usr/bin/env python3
"""
Перевірка токенів та доступу до X API
"""

import json
import os
import requests
from urllib3.exceptions import InsecureRequestWarning
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)

def check_account_tokens():
    """Перевірити токени акаунта"""
    
    accounts_dir = "data/accounts"
    if not os.path.exists(accounts_dir):
        print("❌ Папка accounts не знайдена")
        return
        
    accounts = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
    if not accounts:
        print("❌ Акаунти не знайдені")
        return
        
    for account_file in accounts:
        print(f"\n🔍 Перевірка: {account_file}")
        print("=" * 40)
        
        try:
            with open(os.path.join(accounts_dir, account_file), 'r', encoding='utf-8') as f:
                account_data = json.load(f)
        except Exception as e:
            print(f"❌ Помилка завантаження: {e}")
            continue
            
        # Перевіряємо наявність обов'язкових полів
        required_fields = ['auth_token', 'ct0']
        missing_fields = [field for field in required_fields if not account_data.get(field)]
        
        if missing_fields:
            print(f"❌ Відсутні поля: {', '.join(missing_fields)}")
            continue
            
        print("✅ Основні поля присутні")
        
        # Тестуємо з'єднання
        session = requests.Session()
        session.verify = False
        
        # Cookies
        cookies = {
            'ct0': account_data['ct0'],
            'auth_token': account_data['auth_token'],
        }
        session.cookies.update(cookies)
        
        # Заголовки
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'X-CSRF-Token': account_data['ct0'],
            'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
            'x-twitter-auth-type': 'OAuth2Session',
        }
        session.headers.update(headers)
        
        # Тестовий запит - отримуємо інформацію про користувача
        try:
            url = "https://x.com/i/api/1.1/account/verify_credentials.json"
            response = session.get(url, timeout=10)
            
            print(f"🌐 Статус відповіді: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    user_data = response.json()
                    print(f"✅ Успішна авторизація!")
                    print(f"👤 Користувач: {user_data.get('screen_name', 'Невідомий')}")
                    print(f"📝 Ім'я: {user_data.get('name', 'Невідомо')}")
                except:
                    print("⚠️ Відповідь отримано, але без JSON")
            elif response.status_code == 401:
                print("❌ Неавторизований - токени недійсні")
            elif response.status_code == 403:
                print("❌ Доступ заборонено")
            else:
                print(f"⚠️ Неочікуваний статус: {response.text[:200]}")
                
        except Exception as e:
            print(f"❌ Помилка з'єднання: {e}")

if __name__ == "__main__":
    check_account_tokens()
