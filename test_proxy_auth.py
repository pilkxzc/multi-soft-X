#!/usr/bin/env python3
"""
Тест автентифікації через проксі
"""

import asyncio
import aiohttp
import os
from dotenv import load_dotenv

async def test_with_proxy():
    """Тест з використанням налаштованого проксі"""
    
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    # Проксі налаштування
    proxy_host = os.getenv('PROXY_HOST')
    proxy_port = os.getenv('PROXY_PORT')
    proxy_username = os.getenv('PROXY_USERNAME')
    proxy_password = os.getenv('PROXY_PASSWORD')
    
    print("🔍 ТЕСТ АВТЕНТИФІКАЦІЇ ЧЕРЕЗ ПРОКСІ")
    print("=" * 50)
    print(f"🍪 CT0: {ct0[:30]}... ({len(ct0)} символів)")
    print(f"🍪 AUTH_TOKEN: {auth_token[:30]}... ({len(auth_token)} символів)")
    print(f"🌐 Проксі: {proxy_host}:{proxy_port}")
    print()
    
    # Налаштування проксі
    proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
    
    # Cookies для сесії
    cookies = {
        'auth_token': auth_token,
        'ct0': ct0,
    }
    
    # Додаємо інші cookies
    twid = os.getenv('TWITTER_TWID')
    if twid:
        cookies['twid'] = twid
    
    personalization_id = os.getenv('TWITTER_PERSONALIZATION_ID')
    if personalization_id:
        cookies['personalization_id'] = personalization_id
    
    guest_id = os.getenv('TWITTER_GUEST_ID')
    if guest_id:
        cookies['guest_id'] = guest_id
    
    print("🧪 ТЕСТУЄМО ЧЕРЕЗ ПРОКСІ...")
    print()
    
    # Налаштування з'єднання
    connector = aiohttp.TCPConnector(
        ssl=False,
        limit=100,
        limit_per_host=30,
        ttl_dns_cache=300,
        use_dns_cache=True,
    )
    
    timeout = aiohttp.ClientTimeout(total=60, connect=30)
    
    try:
        async with aiohttp.ClientSession(
            cookies=cookies,
            connector=connector,
            timeout=timeout,
            trust_env=True
        ) as session:
            
            # Тест 1: Простий запит до X через проксі
            print("1️⃣ Тест: Підключення до X через проксі")
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Accept-Encoding': 'gzip, deflate, br',
                    'DNT': '1',
                    'Connection': 'keep-alive',
                    'Upgrade-Insecure-Requests': '1',
                    'Sec-Fetch-Dest': 'document',
                    'Sec-Fetch-Mode': 'navigate',
                    'Sec-Fetch-Site': 'none',
                    'Sec-Fetch-User': '?1'
                }
                
                async with session.get(
                    'https://x.com/',
                    headers=headers,
                    proxy=proxy_url,
                    ssl=False
                ) as response:
                    print(f"   📊 Статус: {response.status}")
                    print(f"   📍 IP: {response.headers.get('cf-connecting-ip', 'Unknown')}")
                    
                    if response.status == 200:
                        text = await response.text()
                        print("   ✅ УСПІХ! Підключення через проксі працює!")
                        
                        # Перевіряємо автентифікацію
                        if 'data-testid="SideNav_AccountSwitcher_Button"' in text:
                            print("   🎉 АВТЕНТИФІКАЦІЯ ПРАЦЮЄ! Ви увійшли в аккаунт!")
                        elif '"screen_name"' in text or 'user' in text.lower():
                            print("   👤 Знайдено дані користувача!")
                        elif 'timeline' in text.lower():
                            print("   📱 Знайдено елементи стрічки!")
                        elif 'Log in' in text or 'Sign up' in text:
                            print("   ❌ Ви не увійшли (знайдено кнопки входу)")
                        else:
                            print("   ❓ Стан автентифікації невизначений")
                            
                        # Додаткові перевірки
                        print(f"   📏 Розмір сторінки: {len(text)} символів")
                        if len(text) > 100000:
                            print("   📄 Сторінка повна (це добре)")
                        else:
                            print("   ⚠️  Сторінка здається неповною")
                    else:
                        text = await response.text()
                        print(f"   ❌ Помилка: {response.status}")
                        print(f"   📄 Відповідь: {text[:200]}...")
                        
            except asyncio.TimeoutError:
                print("   ⏰ Тайм-аут підключення")
            except Exception as e:
                print(f"   💥 Виняток: {e}")
            
            print()
            
            # Тест 2: Простий API через проксі
            print("2️⃣ Тест: API запит через проксі")
            try:
                api_headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Accept': 'application/json, text/plain, */*',
                    'Accept-Language': 'en-US,en;q=0.9',
                    'Referer': 'https://x.com/',
                    'Origin': 'https://x.com',
                    'DNT': '1',
                    'Sec-Fetch-Dest': 'empty',
                    'Sec-Fetch-Mode': 'cors',
                    'Sec-Fetch-Site': 'same-origin',
                    'X-Twitter-Active-User': 'yes'
                }
                
                async with session.get(
                    'https://x.com/manifest.json',  # Простий файл
                    headers=api_headers,
                    proxy=proxy_url,
                    ssl=False
                ) as response:
                    print(f"   📊 Статус: {response.status}")
                    if response.status == 200:
                        text = await response.text()
                        print("   ✅ API запит працює!")
                        print(f"   📄 Відповідь: {text[:100]}...")
                    else:
                        text = await response.text()
                        print(f"   ❌ Помилка: {text[:100]}")
                        
            except Exception as e:
                print(f"   💥 Виняток: {e}")
    
    except Exception as e:
        print(f"💥 Помилка створення сесії: {e}")

if __name__ == "__main__":
    asyncio.run(test_with_proxy())
