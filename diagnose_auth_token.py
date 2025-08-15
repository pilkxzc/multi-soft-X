#!/usr/bin/env python3
"""
Діагностика проблеми з auth_token
"""

import asyncio
import os
import aiohttp
from dotenv import load_dotenv

async def diagnose_auth_token_issue():
    """Діагностика проблеми з відсутністю auth_token"""
    print("🔍 Діагностика проблеми з auth_token")
    print("=" * 50)
    
    # Завантаження .env
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print(f"🍪 CT0: {'✅ Присутній' if ct0 else '❌ Відсутній'}")
    print(f"🍪 AUTH_TOKEN: {'✅ Присутній' if auth_token else '❌ ВІДСУТНІЙ!'}")
    
    if ct0:
        print(f"   CT0 довжина: {len(ct0)} символів")
        print(f"   CT0 початок: {ct0[:20]}...")
    
    if auth_token:
        print(f"   AUTH_TOKEN довжина: {len(auth_token)} символів")
        print(f"   AUTH_TOKEN початок: {auth_token[:20]}...")
    else:
        print("🚨 ПРОБЛЕМА: auth_token відсутній!")
        print()
        print("💡 РІШЕННЯ:")
        print("1. Перейдіть на https://x.com")
        print("2. ПОВНІСТЮ увійдіть в аккаунт")
        print("3. F12 → Console → вставте:")
        print("   console.log(document.cookie);")
        print("4. Знайдіть auth_token в повному списку cookies")
        print("5. Якщо auth_token відсутній:")
        print("   - Вийдіть з аккаунта")
        print("   - Очистіть кеш браузера")
        print("   - Увійдіть знову")
        return False
    
    print("\n🧪 Тестування з поточними cookies...")
    
    # Тест тільки з ct0 (без auth_token для порівняння)
    jar_ct0_only = aiohttp.CookieJar()
    jar_ct0_only.update_cookies({'ct0': ct0})
    
    # Тест з обома cookies (якщо auth_token присутній)
    jar_both = aiohttp.CookieJar()
    jar_both.update_cookies({
        'ct0': ct0,
        'auth_token': auth_token
    })
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'x-csrf-token': ct0,
        'x-twitter-active-user': 'yes',
        'Referer': 'https://x.com/',
        'Origin': 'https://x.com'
    }
    
    # Тест API ендпоінта
    test_url = 'https://x.com/i/api/1.1/jot/ces/p2'
    
    print(f"\n🔬 Тестування ендпоінта: {test_url}")
    
    # Тест 1: Тільки ct0
    print("\n1️⃣ Тест з ТІЛЬКИ ct0 cookie:")
    try:
        async with aiohttp.ClientSession(cookie_jar=jar_ct0_only) as session:
            async with session.get(test_url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as response:
                print(f"   Статус: {response.status}")
                if response.status != 200:
                    error_text = await response.text()
                    print(f"   Помилка: {error_text[:100]}")
    except Exception as e:
        print(f"   Виняток: {e}")
    
    # Тест 2: ct0 + auth_token (якщо є)
    if auth_token:
        print("\n2️⃣ Тест з ct0 + auth_token:")
        try:
            async with aiohttp.ClientSession(cookie_jar=jar_both) as session:
                async with session.get(test_url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    print(f"   Статус: {response.status}")
                    if response.status == 200:
                        print("   ✅ УСПІХ! auth_token робить різницю!")
                        return True
                    else:
                        error_text = await response.text()
                        print(f"   Помилка: {error_text[:100]}")
        except Exception as e:
            print(f"   Виняток: {e}")
    
    # Додаткові поради
    print("\n" + "=" * 50)
    print("📋 ПОРАДИ ДЛЯ ОТРИМАННЯ auth_token:")
    print("=" * 50)
    print("1. Переконайтесь що ви ПОВНІСТЮ увійшли в X")
    print("2. Перевірте чи з'являється ваш профіль у правому верхньому куті")
    print("3. Спробуйте перезавантажити сторінку після входу")
    print("4. Використайте приватне вікно браузера")
    print("5. Спробуйте інший браузер (Chrome, Firefox, Edge)")
    print("6. Очистіть кеш і cookies, потім увійдіть знову")
    
    print("\n🔧 АЛЬТЕРНАТИВНІ СПОСОБИ:")
    print("• Використайте Selenium для автоматичного входу")
    print("• Експортуйте cookies через розширення браузера")
    print("• Перевірте чи не блокує антивірус cookies")
    
    return False

if __name__ == "__main__":
    success = asyncio.run(diagnose_auth_token_issue())
    print(f"\n🏁 Результат: {'✅ Готово до роботи' if success else '❌ Потрібен auth_token'}")
