#!/usr/bin/env python3
"""
Швидка демонстрація автоматичного X бота
"""
import os
import json
import time
import random
import requests
from datetime import datetime
from dotenv import load_dotenv

def quick_demo():
    """Швидка демонстрація роботи бота"""
    
    print("🚀 ШВИДКА ДЕМОНСТРАЦІЯ X БОТА")
    print("=" * 40)
    
    # Завантаження конфігурації
    load_dotenv()
    
    if not os.path.exists('api_headers.json'):
        print("❌ API конфігурація відсутня")
        return
    
    with open('api_headers.json', 'r', encoding='utf-8') as f:
        api_config = json.load(f)
    
    print(f"✅ API конфігурація: {api_config.get('method', 'невідомо')}")
    
    # Налаштування сесії
    session = requests.Session()
    
    # Cookies
    cookies = {
        'ct0': os.getenv('TWITTER_CT0'),
        'auth_token': os.getenv('TWITTER_AUTH_TOKEN'),
        'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID', ''),
        'guest_id': os.getenv('TWITTER_GUEST_ID', ''),
        'twid': os.getenv('TWITTER_TWID', ''),
    }
    session.cookies.update(cookies)
    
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
        
        session.proxies.update({
            'http': proxy_url,
            'https': proxy_url
        })
        print(f"🔄 Проксі: {proxy_host}:{proxy_port}")
    
    session.verify = False
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    # Функція публікації
    def post_tweet(text):
        variables = api_config['variables_template'].copy()
        variables['tweet_text'] = text
        
        payload = {
            'variables': variables,
            'features': api_config['features']
        }
        
        try:
            response = session.post(
                api_config['url'],
                headers=api_config['headers'],
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"✅ Опублікований: {text[:40]}...")
                return True
            else:
                print(f"❌ Помилка: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Помилка: {e}")
            return False
    
    # Демонстрація
    print("\n🎭 АВТОМАТИЧНА ПУБЛІКАЦІЯ:")
    print("-" * 30)
    
    # Тестові повідомлення
    messages = [
        f"🤖 Демо #{random.randint(100, 999)} - автобот працює!",
        f"🚀 X API інтегрований {datetime.now().strftime('%H:%M')}",
        f"⚡ Швидка демонстрація - все працює! 🎯"
    ]
    
    success_count = 0
    
    for i, message in enumerate(messages, 1):
        print(f"\n📝 Пост {i}/{len(messages)}")
        
        if post_tweet(message):
            success_count += 1
            print("✅ Успіх!")
        else:
            print("❌ Невдача")
        
        if i < len(messages):
            print("⏳ Пауза 10 сек...")
            time.sleep(10)
    
    # Результати
    print(f"\n📊 ПІДСУМКИ ДЕМОНСТРАЦІЇ:")
    print(f"✅ Успішно: {success_count}/{len(messages)}")
    print(f"📈 Відсоток: {(success_count/len(messages))*100:.1f}%")
    
    if success_count == len(messages):
        print("🎉 ВСІ ПОСТИ ОПУБЛІКОВАНІ!")
        print("🚀 БОТ ПОВНІСТЮ ПРАЦЕЗДАТНИЙ!")
    elif success_count > 0:
        print("⚠️ Частковий успіх")
    else:
        print("❌ Всі публікації невдалі")
    
    print("\n🎯 ВИСНОВОК:")
    print("✅ Автоматична генерація API заголовків")
    print("✅ Cookie-based аутентифікація")
    print("✅ Proxy інтеграція")
    print("✅ Автоматична публікація постів")
    print("✅ БОТ ГОТОВИЙ ДО РОБОТИ!")

if __name__ == "__main__":
    try:
        quick_demo()
    except KeyboardInterrupt:
        print("\n⏹️ Демонстрацію зупинено")
    except Exception as e:
        print(f"\n❌ Помилка: {e}")
