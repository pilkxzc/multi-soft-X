#!/usr/bin/env python3
"""
Детальний дебаг X/Twitter cookie автентифікації
"""

import asyncio
import os
import aiohttp
import json
from dotenv import load_dotenv

async def comprehensive_debug():
    """Всесторонній дебаг X cookie автентифікації"""
    print("🔍 Всесторонній дебаг X Cookie Authentication")
    print("=" * 60)
    
    # Завантаження .env
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print(f"🍪 CT0: {ct0[:30]}..." if ct0 else "❌ Немає CT0")
    print(f"🍪 AUTH_TOKEN: {auth_token[:30]}..." if auth_token else "❌ Немає AUTH_TOKEN")
    
    if not ct0 or not auth_token:
        print("❌ Відсутні необхідні cookies")
        return
    
    # Створення сесії без проксі для простоти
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
        'Referer': 'https://x.com/',
        'Origin': 'https://x.com',
        'x-csrf-token': ct0,
        'x-twitter-active-user': 'yes',
        'x-twitter-auth-type': 'OAuth2Session',
        'x-twitter-client-language': 'en',
        'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
    }
    
    print("\n🌐 Тестування без проксі...")
    
    # Список ендпоінтів для тестування
    endpoints = [
        {
            'name': 'X Home Page',
            'url': 'https://x.com/',
            'method': 'GET',
            'expect_json': False
        },
        {
            'name': 'X Home Feed',
            'url': 'https://x.com/home',
            'method': 'GET',
            'expect_json': False
        },
        {
            'name': 'Badge Count API',
            'url': 'https://x.com/i/api/2/badge_count/badge_count.json?supports_ntab_urt=1',
            'method': 'GET',
            'expect_json': True
        },
        {
            'name': 'Jot CES API (новий)',
            'url': 'https://x.com/i/api/1.1/jot/ces/p2',
            'method': 'GET',
            'expect_json': True
        },
        {
            'name': 'Fleets/Spaces API',
            'url': 'https://x.com/i/api/fleets/v1/fleetline?only_spaces=true',
            'method': 'GET',
            'expect_json': True
        },
        {
            'name': 'X Public API - Verify Credentials',
            'url': 'https://api.x.com/1.1/account/verify_credentials.json',
            'method': 'GET',
            'expect_json': True
        },
        {
            'name': 'X Internal Settings',
            'url': 'https://x.com/i/api/1.1/account/settings.json',
            'method': 'GET',
            'expect_json': True
        },
        {
            'name': 'X Settings Page',
            'url': 'https://x.com/settings/account',
            'method': 'GET',
            'expect_json': False
        }
    ]
    
    async with aiohttp.ClientSession(cookie_jar=jar) as session:
        results = []
        
        for endpoint in endpoints:
            print(f"\n🧪 Тестування: {endpoint['name']}")
            print(f"   URL: {endpoint['url']}")
            
            try:
                async with session.request(
                    endpoint['method'], 
                    endpoint['url'], 
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=15)
                ) as response:
                    
                    print(f"   📊 Статус: {response.status}")
                    print(f"   📋 Заголовки відповіді: {dict(list(response.headers.items())[:5])}")
                    
                    # Аналіз відповіді
                    if endpoint['expect_json'] and response.status == 200:
                        try:
                            data = await response.json()
                            print(f"   ✅ JSON відповідь: {str(data)[:100]}...")
                            
                            # Перевірка специфічних полів
                            if 'screen_name' in str(data):
                                print(f"   🎯 Знайдено screen_name!")
                            if 'id' in str(data) or 'id_str' in str(data):
                                print(f"   🎯 Знайдено user ID!")
                            
                            results.append({
                                'endpoint': endpoint['name'],
                                'status': response.status,
                                'success': True,
                                'has_user_data': 'screen_name' in str(data)
                            })
                            
                        except json.JSONDecodeError:
                            text = await response.text()
                            print(f"   ⚠️ Не JSON відповідь: {text[:100]}...")
                            results.append({
                                'endpoint': endpoint['name'],
                                'status': response.status,
                                'success': False,
                                'error': 'Not JSON'
                            })
                    
                    elif not endpoint['expect_json'] and response.status == 200:
                        text = await response.text()
                        print(f"   📄 HTML розмір: {len(text)} символів")
                        
                        # Пошук ознак автентифікації в HTML
                        auth_indicators = [
                            '"viewer":', '"me":', 'isLoggedIn',
                            'current_user_id', 'authenticatedUser',
                            '"screen_name":', '"id_str":',
                            'data-current-user-id', 'logged-in'
                        ]
                        
                        found = []
                        for indicator in auth_indicators:
                            if indicator in text:
                                found.append(indicator)
                        
                        if found:
                            print(f"   🎯 Знайдені ознаки автентифікації: {found[:3]}")
                            results.append({
                                'endpoint': endpoint['name'],
                                'status': response.status,
                                'success': True,
                                'auth_indicators': found
                            })
                        else:
                            print(f"   ❌ Ознак автентифікації не знайдено")
                            results.append({
                                'endpoint': endpoint['name'],
                                'status': response.status,
                                'success': False,
                                'error': 'No auth indicators'
                            })
                    
                    else:
                        # Помилка
                        error_text = await response.text()
                        print(f"   ❌ Помилка: {error_text[:200]}")
                        results.append({
                            'endpoint': endpoint['name'],
                            'status': response.status,
                            'success': False,
                            'error': error_text[:100]
                        })
                        
            except Exception as e:
                print(f"   💥 Виняток: {e}")
                results.append({
                    'endpoint': endpoint['name'],
                    'status': 'Exception',
                    'success': False,
                    'error': str(e)
                })
        
        # Підсумок результатів
        print("\n" + "=" * 60)
        print("📊 ПІДСУМОК РЕЗУЛЬТАТІВ:")
        print("=" * 60)
        
        successful = [r for r in results if r['success']]
        failed = [r for r in results if not r['success']]
        
        if successful:
            print(f"✅ Успішні ендпоінти ({len(successful)}):")
            for result in successful:
                print(f"   • {result['endpoint']} (статус: {result['status']})")
        
        if failed:
            print(f"\n❌ Неуспішні ендпоінти ({len(failed)}):")
            for result in failed:
                print(f"   • {result['endpoint']} (статус: {result['status']}) - {result.get('error', 'Unknown error')}")
        
        # Висновок
        print(f"\n🏁 ВИСНОВОК:")
        if len(successful) >= len(failed):
            print("✅ Cookies скоріше за все працюють!")
            print("🔧 Можливо потрібно налаштувати логіку автентифікації")
        else:
            print("❌ Cookies скоріше за все не працюють")
            print("🔄 Спробуйте отримати нові cookies")

if __name__ == "__main__":
    asyncio.run(comprehensive_debug())
