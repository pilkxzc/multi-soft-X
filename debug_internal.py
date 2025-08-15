#!/usr/bin/env python3
"""
Новий дебаг із внутрішніми ендпоінтами Twitter
"""

import asyncio
import os
import aiohttp
from dotenv import load_dotenv

async def debug_internal_endpoints():
    """Діагностика з внутрішніми ендпоінтами Twitter"""
    print("🔍 Тестування внутрішніх ендпоінтів Twitter...")
    
    # Завантаження .env
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print(f"CT0: {ct0[:20]}..." if ct0 else "❌ Немає CT0")
    print(f"AUTH_TOKEN: {auth_token[:20]}..." if auth_token else "❌ Немає AUTH_TOKEN")
    
    if not ct0 or not auth_token:
        print("❌ Відсутні необхідні cookies")
        return
    
    # Створення сесії БЕЗ проксі для тестування
    jar = aiohttp.CookieJar()
    jar.update_cookies({
        'ct0': ct0,
        'auth_token': auth_token
    })
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Referer': 'https://twitter.com/',
        'Origin': 'https://twitter.com',
        'x-csrf-token': ct0,
        'x-twitter-active-user': 'yes',
        'x-twitter-auth-type': 'OAuth2Session',
        'x-twitter-client-language': 'en',
    }
    
    print("🌐 Тестування БЕЗ проксі...")
    
    async with aiohttp.ClientSession(cookie_jar=jar, headers=headers) as session:
        
        # Тест 1: Внутрішній ендпоінт для перевірки аккаунта
        print("\n🧪 Тест 1: Внутрішній ендпоінт користувача")
        try:
            async with session.get('https://twitter.com/i/api/1.1/account/settings.json') as response:
                print(f"   Статус: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    print(f"   ✅ Успішно! Користувач: @{data.get('screen_name', 'невідомо')}")
                    return True
                else:
                    error_text = await response.text()
                    print(f"   ❌ Помилка: {error_text[:200]}")
                    
        except Exception as e:
            print(f"   ❌ Виняток: {e}")
        
        # Тест 2: Спрощений запит до головної
        print("\n🧪 Тест 2: Спрощений запит до головної")
        try:
            simple_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            }
            
            async with session.get('https://twitter.com/home', headers=simple_headers) as response:
                print(f"   Статус: {response.status}")
                
                if response.status == 200:
                    text = await response.text()
                    print(f"   Розмір відповіді: {len(text)} символів")
                    
                    # Пошук ознак автентифікації у JavaScript
                    js_indicators = [
                        '"viewer":', '"me":', 'isLoggedIn',
                        'current_user_id', 'authenticatedUser'
                    ]
                    
                    found = []
                    for indicator in js_indicators:
                        if indicator in text:
                            found.append(indicator)
                    
                    if found:
                        print(f"   ✅ JavaScript ознаки автентифікації: {found}")
                        return True
                    else:
                        print("   ❌ JavaScript ознак автентифікації не знайдено")
                else:
                    error_text = await response.text()
                    print(f"   ❌ Помилка: {error_text[:200]}")
                    
        except Exception as e:
            print(f"   ❌ Виняток: {e}")
        
        # Тест 3: GraphQL запит
        print("\n🧪 Тест 3: GraphQL запит")
        try:
            graphql_headers = headers.copy()
            graphql_headers['content-type'] = 'application/json'
            
            # Простий GraphQL запит для отримання інформації про користувача
            graphql_query = {
                "queryId": "7mjxD3-C6BxitPMVQ6w0-Q",
                "variables": {}
            }
            
            async with session.post('https://twitter.com/i/api/graphql/7mjxD3-C6BxitPMVQ6w0-Q/Viewer', 
                                   json=graphql_query, headers=graphql_headers) as response:
                print(f"   Статус: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    print(f"   ✅ GraphQL працює! Дані: {str(data)[:100]}...")
                    return True
                else:
                    error_text = await response.text()
                    print(f"   ❌ GraphQL помилка: {error_text[:200]}")
                    
        except Exception as e:
            print(f"   ❌ GraphQL виняток: {e}")
    
    return False

if __name__ == "__main__":
    success = asyncio.run(debug_internal_endpoints())
    print(f"\n{'✅' if success else '❌'} Результат тестування: {'Успіх' if success else 'Невдача'}")
