#!/usr/bin/env python3
"""
Детальний дебаг cookies для Twitter бота
"""

import asyncio
import os
import aiohttp
from dotenv import load_dotenv

async def debug_cookies():
    """Детальна діагностика cookies"""
    print("🔍 Детальна діагностика cookies...")
    
    # Завантаження .env
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print(f"CT0: {ct0[:20]}..." if ct0 else "❌ Немає CT0")
    print(f"AUTH_TOKEN: {auth_token[:20]}..." if auth_token else "❌ Немає AUTH_TOKEN")
    
    if not ct0 or not auth_token:
        print("❌ Відсутні необхідні cookies")
        return
    
    # Створення сесії
    jar = aiohttp.CookieJar()
    jar.update_cookies({
        'ct0': ct0,
        'auth_token': auth_token
    })
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'x-csrf-token': ct0,
    }
    
    # Проксі
    proxy_enabled = os.getenv('PROXY_ENABLED', 'false').lower() == 'true'
    proxy_url = None
    
    if proxy_enabled:
        proxy_host = os.getenv('PROXY_HOST')
        proxy_port = os.getenv('PROXY_PORT')
        proxy_username = os.getenv('PROXY_USERNAME')
        proxy_password = os.getenv('PROXY_PASSWORD')
        
        if proxy_host and proxy_port:
            if proxy_username and proxy_password:
                proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
            else:
                proxy_url = f"http://{proxy_host}:{proxy_port}"
        
        print(f"🌐 Проксі: {proxy_url[:30]}..." if proxy_url else "❌ Проксі не налаштований")
    
    async with aiohttp.ClientSession(cookie_jar=jar, headers=headers) as session:
        
        # Тест 1: Простий запит до Twitter
        print("\n🧪 Тест 1: Головна сторінка Twitter")
        try:
            kwargs = {}
            if proxy_url:
                kwargs['proxy'] = proxy_url
            
            async with session.get('https://twitter.com/', **kwargs) as response:
                print(f"   Статус: {response.status}")
                print(f"   Заголовки: {dict(response.headers)}")
                
                if response.status == 200:
                    text = await response.text()
                    print(f"   Розмір відповіді: {len(text)} символів")
                    
                    # Пошук ознак автентифікації
                    auth_indicators = [
                        '"screen_name"', '"user_id"', '"id_str"',
                        'data-current-user-id', 'logged-in',
                        '"me":', '"profile"'
                    ]
                    
                    found_indicators = []
                    for indicator in auth_indicators:
                        if indicator in text:
                            found_indicators.append(indicator)
                    
                    if found_indicators:
                        print(f"   ✅ Знайдені ознаки автентифікації: {found_indicators}")
                    else:
                        print("   ❌ Ознак автентифікації не знайдено")
                        
                        # Пошук ознак помилок
                        error_indicators = [
                            'suspended', 'locked', 'login',
                            'sign-in', 'authenticate'
                        ]
                        
                        found_errors = []
                        for error in error_indicators:
                            if error in text.lower():
                                found_errors.append(error)
                        
                        if found_errors:
                            print(f"   ⚠️ Знайдені ознаки проблем: {found_errors}")
                else:
                    error_text = await response.text()
                    print(f"   ❌ Помилка: {error_text[:200]}")
                    
        except Exception as e:
            print(f"   ❌ Виняток: {e}")
        
        # Тест 2: API запит
        print("\n🧪 Тест 2: Twitter API v1.1")
        try:
            api_headers = headers.copy()
            api_headers.update({
                'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
                'x-twitter-active-user': 'yes',
                'Content-Type': 'application/json'
            })
            
            kwargs = {'headers': api_headers}
            if proxy_url:
                kwargs['proxy'] = proxy_url
            
            async with session.get('https://api.twitter.com/1.1/account/verify_credentials.json', **kwargs) as response:
                print(f"   Статус: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    print(f"   ✅ Успішно! Користувач: @{data.get('screen_name', 'невідомо')}")
                    print(f"   ID: {data.get('id_str', 'невідомо')}")
                else:
                    error_text = await response.text()
                    print(f"   ❌ Помилка: {error_text[:200]}")
                    
        except Exception as e:
            print(f"   ❌ Виняток: {e}")
        
        # Тест 3: API v2
        print("\n🧪 Тест 3: Twitter API v2")
        try:
            kwargs = {'headers': api_headers}
            if proxy_url:
                kwargs['proxy'] = proxy_url
            
            async with session.get('https://api.twitter.com/2/users/me', **kwargs) as response:
                print(f"   Статус: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    if 'data' in data:
                        user_data = data['data']
                        print(f"   ✅ Успішно! Користувач: @{user_data.get('username', 'невідомо')}")
                        print(f"   ID: {user_data.get('id', 'невідомо')}")
                    else:
                        print(f"   ⚠️ Відповідь без даних: {data}")
                else:
                    error_text = await response.text()
                    print(f"   ❌ Помилка: {error_text[:200]}")
                    
        except Exception as e:
            print(f"   ❌ Виняток: {e}")

if __name__ == "__main__":
    asyncio.run(debug_cookies())
