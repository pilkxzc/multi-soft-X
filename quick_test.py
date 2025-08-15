#!/usr/bin/env python3
"""
Швидкий тест автоматично створеної API конфігурації
"""
import os
import json
import time
import requests
from datetime import datetime
from dotenv import load_dotenv

def quick_api_test():
    """Швидкий тест API конфігурації"""
    
    print("⚡ ШВИДКИЙ ТЕСТ API")
    print("=" * 30)
    
    # Завантаження конфігурації
    if not os.path.exists('api_headers.json'):
        print("❌ Файл api_headers.json не знайдено!")
        print("💡 Запустіть: python auto_generate_api.py")
        return
    
    with open('api_headers.json', 'r', encoding='utf-8') as f:
        api_config = json.load(f)
    
    print(f"✅ Конфігурація: {api_config.get('method', 'невідомо')}")
    
    # Налаштування сесії
    load_dotenv()
    session = requests.Session()
    
    # Cookies
    cookies = {
        'ct0': os.getenv('TWITTER_CT0'),
        'auth_token': os.getenv('TWITTER_AUTH_TOKEN'),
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
    
    # Тест
    test_text = f"🤖 Швидкий тест {datetime.now().strftime('%H:%M')} - бот працює! 🚀"
    
    variables = api_config['variables_template'].copy()
    variables['tweet_text'] = test_text
    
    payload = {
        'variables': variables,
        'features': api_config['features']
    }
    
    print(f"📝 Текст: {test_text}")
    
    try:
        response = session.post(
            api_config['url'], 
            headers=api_config['headers'], 
            json=payload, 
            timeout=30
        )
        
        print(f"📡 Статус: {response.status_code}")
        
        if response.status_code == 200:
            print("🎉 УСПІХ! API працює!")
            try:
                data = response.json()
                if 'data' in data:
                    print("✅ Твіт опублікований автоматично!")
            except:
                pass
        elif response.status_code == 403:
            print("⚠️ 403 - потрібні реальні заголовки з DevTools")
        else:
            print(f"⚠️ Статус {response.status_code} - потрібне налаштування")
            
    except Exception as e:
        print(f"❌ Помилка: {e}")

if __name__ == "__main__":
    quick_api_test()
