#!/usr/bin/env python3
"""
Тест різних підходів до X.com
"""

import asyncio
import aiohttp
import ssl
import os
from dotenv import load_dotenv

async def test_x_workarounds():
    """Тестуємо різні способи підключення до X"""
    
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print("🔍 ТЕСТ ОБХОДУ БЛОКУВАНЬ X.COM")
    print("=" * 50)
    
    # Проксі
    proxy_host = os.getenv('PROXY_HOST')
    proxy_port = os.getenv('PROXY_PORT')
    proxy_username = os.getenv('PROXY_USERNAME')
    proxy_password = os.getenv('PROXY_PASSWORD')
    proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
    
    # Cookies
    cookies = {
        'auth_token': auth_token,
        'ct0': ct0,
    }
    
    # Тест 1: Без SSL верифікації
    print("1️⃣ Тест: X.com без SSL верифікації")
    try:
        # Створюємо SSL контекст який приймає все
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE
        
        connector = aiohttp.TCPConnector(ssl=ssl_context)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            cookies=cookies
        ) as session:
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate, br',
                'DNT': '1',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1'
            }
            
            async with session.get(
                'https://x.com/',
                headers=headers,
                proxy=proxy_url
            ) as response:
                print(f"   📊 Статус: {response.status}")
                if response.status == 200:
                    text = await response.text()
                    print(f"   ✅ УСПІХ! Розмір: {len(text)} символів")
                    
                    # Перевірка автентифікації
                    if 'data-testid="SideNav_AccountSwitcher_Button"' in text:
                        print("   🎉 ВИ УВІЙШЛИ! Знайдено кнопку аккаунта!")
                    elif '"screen_name"' in text:
                        print("   👤 Знайдено дані користувача!")
                    elif 'Log in' in text:
                        print("   🔓 Сторінка входу (не увійшли)")
                    else:
                        print("   ❓ Невизначений стан")
                        
                elif response.status in [403, 429]:
                    print(f"   🚫 X блокує запит: {response.status}")
                else:
                    text = await response.text()
                    print(f"   ❌ Помилка: {response.status}")
                    print(f"   📄 Відповідь: {text[:200]}")
                    
    except Exception as e:
        print(f"   💥 Виняток: {e}")
    
    print()
    
    # Тест 2: Через мобільну версію
    print("2️⃣ Тест: Мобільна версія (mobile.x.com)")
    try:
        connector = aiohttp.TCPConnector(ssl=False)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            cookies=cookies
        ) as session:
            
            mobile_headers = {
                'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'Accept-Encoding': 'gzip, deflate',
                'DNT': '1',
                'Connection': 'keep-alive'
            }
            
            async with session.get(
                'https://mobile.x.com/',
                headers=mobile_headers,
                proxy=proxy_url,
                ssl=False
            ) as response:
                print(f"   📊 Статус: {response.status}")
                if response.status == 200:
                    text = await response.text()
                    print(f"   ✅ УСПІХ! Мобільна версія працює!")
                    print(f"   📱 Розмір: {len(text)} символів")
                else:
                    print(f"   ❌ Помилка: {response.status}")
                    
    except Exception as e:
        print(f"   💥 Виняток: {e}")
    
    print()
    
    # Тест 3: Через старий домен twitter.com
    print("3️⃣ Тест: Старий домен (twitter.com)")
    try:
        connector = aiohttp.TCPConnector(ssl=False)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            cookies=cookies
        ) as session:
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.9',
                'DNT': '1'
            }
            
            async with session.get(
                'https://twitter.com/',
                headers=headers,
                proxy=proxy_url,
                ssl=False
            ) as response:
                print(f"   📊 Статус: {response.status}")
                if response.status in [301, 302, 308]:
                    print(f"   🔄 Перенаправлення на X.com")
                elif response.status == 200:
                    text = await response.text()
                    print(f"   ✅ Twitter.com працює! Розмір: {len(text)}")
                else:
                    print(f"   ❌ Помилка: {response.status}")
                    
    except Exception as e:
        print(f"   💥 Виняток: {e}")
    
    print()
    
    # Тест 4: Без проксі (прямо)
    print("4️⃣ Тест: Без проксі (прямо)")
    try:
        connector = aiohttp.TCPConnector(ssl=False)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(
            connector=connector,
            timeout=timeout,
            cookies=cookies
        ) as session:
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
            }
            
            async with session.get(
                'https://x.com/',
                headers=headers,
                ssl=False
            ) as response:
                print(f"   📊 Статус: {response.status}")
                if response.status == 200:
                    text = await response.text()
                    print(f"   ✅ УСПІХ! Прямий доступ працює!")
                    print(f"   🌍 Розмір: {len(text)} символів")
                    
                    # Перевірка автентифікації
                    if 'data-testid="SideNav_AccountSwitcher_Button"' in text:
                        print("   🎉 АВТЕНТИФІКАЦІЯ ПРАЦЮЄ!")
                    elif 'Log in' in text:
                        print("   🔓 Потрібно увійти")
                        
                else:
                    print(f"   ❌ Помилка: {response.status}")
                    
    except Exception as e:
        print(f"   💥 Виняток: {e}")

if __name__ == "__main__":
    asyncio.run(test_x_workarounds())
