#!/usr/bin/env python3
"""
Test Proxy Configuration
Тестування конфігурації проксі
"""

import os
import sys
import asyncio
import aiohttp
from pathlib import Path

# Додавання src до Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from dotenv import load_dotenv
load_dotenv()

async def test_proxy():
    """Тестування проксі з .env файлу"""
    
    proxy_host = os.getenv('PROXY_HOST')
    proxy_port = os.getenv('PROXY_PORT')
    proxy_username = os.getenv('PROXY_USERNAME')
    proxy_password = os.getenv('PROXY_PASSWORD')
    
    if not proxy_host or not proxy_port:
        print("❌ Проксі не налаштований в .env файлі")
        return False
    
    print(f"🔍 Тестування проксі: {proxy_host}:{proxy_port}")
    
    # Формування URL проксі
    if proxy_username and proxy_password:
        proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
    else:
        proxy_url = f"http://{proxy_host}:{proxy_port}"
    
    try:
        timeout = aiohttp.ClientTimeout(total=10)
        
        async with aiohttp.ClientSession(timeout=timeout) as session:
            # Тест без проксі
            print("📡 Тестування без проксі...")
            async with session.get('https://httpbin.org/ip') as response:
                if response.status == 200:
                    data = await response.json()
                    original_ip = data.get('origin', 'Unknown')
                    print(f"🌐 Ваш IP без проксі: {original_ip}")
                else:
                    print("❌ Не вдалося отримати IP без проксі")
                    return False
            
            # Тест з проксі
            print("🔄 Тестування з проксі...")
            connector = aiohttp.TCPConnector()
            
            async with aiohttp.ClientSession(
                connector=connector,
                timeout=timeout
            ) as proxy_session:
                async with proxy_session.get(
                    'https://httpbin.org/ip',
                    proxy=proxy_url
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        proxy_ip = data.get('origin', 'Unknown')
                        print(f"🌐 IP через проксі: {proxy_ip}")
                        
                        if proxy_ip != original_ip:
                            print("✅ Проксі працює правильно! IP змінився.")
                            return True
                        else:
                            print("⚠️ Проксі може не працювати - IP не змінився")
                            return False
                    else:
                        print(f"❌ Помилка підключення через проксі: {response.status}")
                        return False
    
    except aiohttp.ClientError as e:
        print(f"❌ Помилка підключення: {e}")
        return False
    except Exception as e:
        print(f"❌ Невідома помилка: {e}")
        return False

async def main():
    print("🔧 Тестувальник проксі для Twitter Bot Advanced")
    print("=" * 50)
    
    success = await test_proxy()
    
    print("=" * 50)
    if success:
        print("🎉 Проксі налаштований правильно!")
    else:
        print("❌ Проблеми з налаштуванням проксі")
        print("\n💡 Перевірте:")
        print("   - Правильність IP та порту")
        print("   - Логін та пароль")
        print("   - Чи працює проксі сервер")

if __name__ == "__main__":
    asyncio.run(main())
