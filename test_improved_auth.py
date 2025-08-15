#!/usr/bin/env python3
"""
Покращений тест з правильними CSRF заголовками
"""

import asyncio
import aiohttp
import os
from dotenv import load_dotenv

async def test_improved_auth():
    """Тест з покращеними CSRF заголовками"""
    
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print("🔍 ПОКРАЩЕНИЙ ТЕСТ АВТЕНТИФІКАЦІЇ")
    print("=" * 50)
    print(f"🍪 CT0: {ct0[:30]}... ({len(ct0)} символів)")
    print(f"🍪 AUTH_TOKEN: {auth_token[:30]}... ({len(auth_token)} символів)")
    print()
    
    # Cookies для сесії
    cookies = {
        'auth_token': auth_token,
        'ct0': ct0,
    }
    
    # Додаємо інші cookies якщо є
    twid = os.getenv('TWITTER_TWID')
    personalization_id = os.getenv('TWITTER_PERSONALIZATION_ID')
    guest_id = os.getenv('TWITTER_GUEST_ID')
    
    if twid:
        cookies['twid'] = twid
    if personalization_id:
        cookies['personalization_id'] = personalization_id
    if guest_id:
        cookies['guest_id'] = guest_id
    
    print("🧪 ТЕСТУЄМО З ПОКРАЩЕНИМИ ЗАГОЛОВКАМИ...")
    print()
    
    connector = aiohttp.TCPConnector(ssl=False)
    timeout = aiohttp.ClientTimeout(total=30)
    
    async with aiohttp.ClientSession(
        cookies=cookies,
        connector=connector,
        timeout=timeout
    ) as session:
        
        # Тест 1: Простий запит до головної
        print("1️⃣ Тест: Головна сторінка (як браузер)")
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
                'Accept-Language': 'uk-UA,uk;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Cache-Control': 'max-age=0'
            }
            
            async with session.get('https://x.com/', headers=headers) as response:
                print(f"   📊 Статус: {response.status}")
                if response.status == 200:
                    text = await response.text()
                    print("   ✅ УСПІХ! Сторінка завантажена!")
                    
                    # Перевіряємо ознаки автентифікації
                    if 'data-testid="SideNav_AccountSwitcher_Button"' in text:
                        print("   👤 Знайдено кнопку перемикання аккаунтів - ВИ УВІЙШЛИ!")
                    elif '"screen_name"' in text:
                        print("   🎯 Знайдено дані користувача - ВИ УВІЙШЛИ!")
                    elif 'HomeTimeline' in text:
                        print("   🏠 Знайдено домашню стрічку - ВИ УВІЙШЛИ!")
                    elif 'Log in' in text or 'Sign up' in text:
                        print("   ❌ Знайдено кнопки входу - НЕ УВІЙШЛИ")
                    else:
                        print("   ❓ Невизначений стан автентифікації")
                        # Шукаємо інші ознаки
                        if 'tweet' in text.lower():
                            print("   📝 Знайдено згадки твітів")
                        if 'timeline' in text.lower():
                            print("   📅 Знайдено згадки стрічки")
                else:
                    text = await response.text()
                    print(f"   ❌ Помилка: {response.status}")
                    print(f"   📄 Початок відповіді: {text[:200]}")
        except Exception as e:
            print(f"   💥 Виняток: {e}")
        
        print()
        
        # Тест 2: API з правильними заголовками
        print("2️⃣ Тест: Twitter API з session cookies")
        try:
            api_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
                'Accept': 'application/json, text/plain, */*',
                'Accept-Language': 'uk-UA,uk;q=0.9,en;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Referer': 'https://x.com/',
                'Origin': 'https://x.com',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Sec-Fetch-Dest': 'empty',
                'Sec-Fetch-Mode': 'cors',
                'Sec-Fetch-Site': 'same-origin',
                'X-Requested-With': 'XMLHttpRequest',
                'X-Twitter-Active-User': 'yes',
                'X-Twitter-Client-Language': 'uk'
            }
            
            # Простий API endpoint
            async with session.get(
                'https://x.com/i/api/1.1/guest/activate.json',
                headers=api_headers
            ) as response:
                print(f"   📊 Статус: {response.status}")
                text = await response.text()
                if response.status == 200:
                    print("   ✅ УСПІХ! API відповів позитивно!")
                    print(f"   📄 Відповідь: {text[:100]}...")
                else:
                    print(f"   ❌ Помилка: {text[:200]}")
        except Exception as e:
            print(f"   💥 Виняток: {e}")
        
        print()
        
        # Тест 3: Перевірка cookies після запитів
        print("3️⃣ Тест: Стан cookies після запитів")
        try:
            # Отримуємо всі cookies з сесії
            all_cookies = session.cookie_jar._cookies
            print(f"   🍪 Всього cookies в сесії: {len(all_cookies)}")
            
            for domain, cookies_dict in all_cookies.items():
                print(f"   🌐 Домен: {domain}")
                for path, path_cookies in cookies_dict.items():
                    for name, cookie in path_cookies.items():
                        print(f"      └── {name}: {str(cookie.value)[:20]}...")
                        
        except Exception as e:
            print(f"   💥 Помилка перевірки cookies: {e}")

if __name__ == "__main__":
    asyncio.run(test_improved_auth())
