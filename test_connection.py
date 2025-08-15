#!/usr/bin/env python3
"""
Простий тест інтернет з'єднання
"""

import asyncio
import aiohttp
import os
from dotenv import load_dotenv

async def simple_connection_test():
    """Простий тест з'єднання"""
    
    load_dotenv()
    
    print("🔍 ПРОСТИЙ ТЕСТ З'ЄДНАННЯ")
    print("=" * 40)
    
    # Проксі налаштування
    proxy_host = os.getenv('PROXY_HOST')
    proxy_port = os.getenv('PROXY_PORT')
    proxy_username = os.getenv('PROXY_USERNAME')
    proxy_password = os.getenv('PROXY_PASSWORD')
    
    if proxy_host:
        proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
        print(f"🌐 Використовуємо проксі: {proxy_host}:{proxy_port}")
    else:
        proxy_url = None
        print("🌐 Без проксі")
    
    print()
    
    try:
        # Простий connector
        connector = aiohttp.TCPConnector(ssl=False)
        timeout = aiohttp.ClientTimeout(total=30)
        
        async with aiohttp.ClientSession(
            connector=connector,
            timeout=timeout
        ) as session:
            
            # Тест 1: HTTP сайт
            print("1️⃣ Тест: HTTP з'єднання")
            try:
                async with session.get(
                    'http://httpbin.org/ip',
                    proxy=proxy_url
                ) as response:
                    print(f"   📊 Статус: {response.status}")
                    if response.status == 200:
                        text = await response.text()
                        print(f"   ✅ УСПІХ! IP: {text}")
                    else:
                        print(f"   ❌ Помилка: {response.status}")
            except Exception as e:
                print(f"   💥 Виняток: {e}")
            
            print()
            
            # Тест 2: HTTPS сайт
            print("2️⃣ Тест: HTTPS з'єднання")
            try:
                async with session.get(
                    'https://httpbin.org/ip',
                    proxy=proxy_url,
                    ssl=False
                ) as response:
                    print(f"   📊 Статус: {response.status}")
                    if response.status == 200:
                        text = await response.text()
                        print(f"   ✅ УСПІХ! IP: {text}")
                    else:
                        print(f"   ❌ Помилка: {response.status}")
            except Exception as e:
                print(f"   💥 Виняток: {e}")
            
            print()
            
            # Тест 3: X.com без cookies
            print("3️⃣ Тест: X.com без автентифікації")
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
                
                async with session.get(
                    'https://x.com/',
                    headers=headers,
                    proxy=proxy_url,
                    ssl=False
                ) as response:
                    print(f"   📊 Статус: {response.status}")
                    if response.status == 200:
                        text = await response.text()
                        print(f"   ✅ УСПІХ! X.com доступний (розмір: {len(text)} символів)")
                        if 'Log in' in text:
                            print("   🔓 Сторінка входу завантажена")
                    else:
                        print(f"   ❌ Помилка: {response.status}")
            except Exception as e:
                print(f"   💥 Виняток: {e}")
                
    except Exception as e:
        print(f"💥 Загальна помилка: {e}")

if __name__ == "__main__":
    asyncio.run(simple_connection_test())
