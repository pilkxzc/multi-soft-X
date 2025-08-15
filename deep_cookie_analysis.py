#!/usr/bin/env python3
"""
Поглиблена діагностика всіх X cookies
"""

import asyncio
import os
import aiohttp
from dotenv import load_dotenv

async def deep_cookie_analysis():
    """Поглиблений аналіз cookies та їх формату"""
    print("🔬 Поглиблена діагностика X Cookies")
    print("=" * 60)
    
    # Завантаження .env
    load_dotenv()
    
    # Отримання всіх можливих cookies
    cookies_to_check = {
        'ct0': os.getenv('TWITTER_CT0'),
        'auth_token': os.getenv('TWITTER_AUTH_TOKEN'),
        'twid': os.getenv('TWITTER_TWID'),
        'kdt': os.getenv('TWITTER_KDT'),
        'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID'),
        'guest_id': os.getenv('TWITTER_GUEST_ID'),
    }
    
    print("📋 Аналіз поточних cookies:")
    present_cookies = {}
    
    for name, value in cookies_to_check.items():
        if value:
            present_cookies[name] = value
            print(f"✅ {name}: {len(value)} символів ({value[:20]}...)")
        else:
            print(f"❌ {name}: відсутній")
    
    if not present_cookies:
        print("❌ Жодних cookies не знайдено!")
        return False
    
    print(f"\n📊 Знайдено {len(present_cookies)} cookies")
    
    # Аналіз формату cookies
    print("\n🔍 Аналіз формату cookies:")
    
    # Перевірка ct0
    if 'ct0' in present_cookies:
        ct0 = present_cookies['ct0']
        if len(ct0) == 160:
            print("✅ ct0: правильна довжина (160 символів)")
        else:
            print(f"⚠️ ct0: незвичайна довжина ({len(ct0)} символів, очікується 160)")
    
    # Перевірка auth_token
    if 'auth_token' in present_cookies:
        auth_token = present_cookies['auth_token']
        if len(auth_token) == 40:
            print("⚠️ auth_token: коротка довжина (40 символів)")
            print("   Можливо це старий формат або неповний токен")
        elif len(auth_token) > 100:
            print("✅ auth_token: довга довжина (ймовірно правильний)")
        else:
            print(f"❓ auth_token: незвичайна довжина ({len(auth_token)} символів)")
    
    # Тестування різних комбінацій cookies
    print("\n🧪 Тестування різних комбінацій cookies:")
    
    test_url = 'https://x.com/i/api/1.1/jot/ces/p2'
    
    # Комбінації для тестування
    test_combinations = [
        ('Тільки ct0', {'ct0': present_cookies.get('ct0')}),
        ('ct0 + auth_token', {k: v for k, v in present_cookies.items() if k in ['ct0', 'auth_token']}),
    ]
    
    # Додаємо комбінації з додатковими cookies якщо є
    if len(present_cookies) > 2:
        test_combinations.append(('Всі доступні cookies', present_cookies))
    
    results = []
    
    for combo_name, combo_cookies in test_combinations:
        if not combo_cookies or not all(combo_cookies.values()):
            continue
            
        print(f"\n🔬 Тест: {combo_name}")
        print(f"   Cookies: {list(combo_cookies.keys())}")
        
        jar = aiohttp.CookieJar()
        for name, value in combo_cookies.items():
            if value:
                jar.update_cookies({name: value})
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': 'https://x.com/',
            'Origin': 'https://x.com',
        }
        
        # Додаємо CSRF токен якщо є ct0
        if 'ct0' in combo_cookies:
            headers['x-csrf-token'] = combo_cookies['ct0']
        
        try:
            async with aiohttp.ClientSession(cookie_jar=jar) as session:
                async with session.get(test_url, headers=headers, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    print(f"   📊 Статус: {response.status}")
                    
                    if response.status == 200:
                        print("   ✅ УСПІХ!")
                        data = await response.text()
                        print(f"   📄 Відповідь: {data[:100]}...")
                        results.append((combo_name, True, response.status))
                    elif response.status == 204:
                        print("   ✅ УСПІХ (No Content)!")
                        results.append((combo_name, True, response.status))
                    elif response.status == 401:
                        print("   ❌ Unauthorized - неправильна автентифікація")
                        results.append((combo_name, False, "401 - Auth fail"))
                    elif response.status == 403:
                        print("   ❌ Forbidden - доступ заборонений")
                        error_text = await response.text()
                        print(f"   📝 Деталі: {error_text[:100]}")
                        results.append((combo_name, False, "403 - Forbidden"))
                    else:
                        error_text = await response.text()
                        print(f"   ❓ Статус {response.status}: {error_text[:100]}")
                        results.append((combo_name, False, f"{response.status} - Unknown"))
                        
        except Exception as e:
            print(f"   💥 Помилка: {e}")
            results.append((combo_name, False, f"Exception: {e}"))
    
    # Підсумок та рекомендації
    print("\n" + "=" * 60)
    print("📊 ПІДСУМОК ТЕСТУВАННЯ:")
    print("=" * 60)
    
    successful_tests = [r for r in results if r[1]]
    failed_tests = [r for r in results if not r[1]]
    
    if successful_tests:
        print("✅ Успішні комбінації:")
        for test_name, _, status in successful_tests:
            print(f"   • {test_name} - {status}")
    
    if failed_tests:
        print("\n❌ Неуспішні комбінації:")
        for test_name, _, error in failed_tests:
            print(f"   • {test_name} - {error}")
    
    print("\n🔧 РЕКОМЕНДАЦІЇ:")
    
    if not successful_tests:
        print("❌ Жодна комбінація не працює. Рекомендації:")
        print("1. 🔄 Отримайте НОВІ cookies з браузера")
        print("2. 🌐 Переконайтесь що ви увійшли на x.com")
        print("3. 🧹 Очистіть кеш браузера та увійдіть знову")
        print("4. 🔍 Експортуйте ВСІ cookies (не тільки ct0 та auth_token)")
        print("5. 🛠 Спробуйте інший браузер або приватний режим")
        
        print("\n📋 Додаткові cookies які можуть знадобитись:")
        additional_cookies = ['twid', 'kdt', 'personalization_id', 'guest_id', 'dnt', 'eu_cn']
        for cookie in additional_cookies:
            print(f"   • {cookie}")
    else:
        print("✅ Є робочі комбінації! Можна продовжувати роботу.")
    
    return len(successful_tests) > 0

if __name__ == "__main__":
    success = asyncio.run(deep_cookie_analysis())
    print(f"\n🏁 Фінальний результат: {'✅ Готово' if success else '❌ Потрібні нові cookies'}")
