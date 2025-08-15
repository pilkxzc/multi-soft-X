#!/usr/bin/env python3
"""
Тест з використанням requests замість aiohttp
"""

import requests
import os
from dotenv import load_dotenv

def test_with_requests():
    """Тест з requests бібліотекою"""
    
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print("🔍 ТЕСТ З REQUESTS БІБЛІОТЕКОЮ")
    print("=" * 50)
    print(f"🍪 CT0: {ct0[:30]}... ({len(ct0)} символів)")
    print(f"🍪 AUTH_TOKEN: {auth_token[:30]}... ({len(auth_token)} символів)")
    print()
    
    # Проксі налаштування
    proxy_host = os.getenv('PROXY_HOST')
    proxy_port = os.getenv('PROXY_PORT')
    proxy_username = os.getenv('PROXY_USERNAME')
    proxy_password = os.getenv('PROXY_PASSWORD')
    
    proxies = {
        'http': f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}",
        'https': f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
    }
    
    print(f"🌐 Проксі: {proxy_host}:{proxy_port}")
    print()
    
    # Cookies
    cookies = {
        'auth_token': auth_token,
        'ct0': ct0,
    }
    
    # Додаткові cookies
    twid = os.getenv('TWITTER_TWID')
    if twid:
        cookies['twid'] = twid
    
    # Заголовки
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'uk-UA,uk;q=0.9,en;q=0.8,ru;q=0.7',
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
    
    # Тест 1: Простий запит до X.com
    print("1️⃣ Тест: X.com через requests з проксі")
    try:
        response = requests.get(
            'https://x.com/',
            headers=headers,
            cookies=cookies,
            proxies=proxies,
            verify=False,  # Без SSL верифікації
            timeout=30,
            allow_redirects=True
        )
        
        print(f"   📊 Статус: {response.status_code}")
        print(f"   🌍 URL: {response.url}")
        print(f"   📏 Розмір: {len(response.text)} символів")
        
        if response.status_code == 200:
            print("   ✅ УСПІХ! X.com доступний!")
            
            # Перевірка автентифікації
            if 'data-testid="SideNav_AccountSwitcher_Button"' in response.text:
                print("   🎉 АВТЕНТИФІКАЦІЯ ПРАЦЮЄ! Ви увійшли!")
            elif '"screen_name"' in response.text:
                print("   👤 Знайдено дані користувача!")
            elif 'HomeTimeline' in response.text:
                print("   🏠 Знайдено домашню стрічку!")
            elif 'Log in' in response.text or 'Sign up' in response.text:
                print("   🔓 Потрібно увійти (знайдено кнопки входу)")
            else:
                print("   ❓ Невизначений стан автентифікації")
                
            # Додаткові перевірки
            if 'application/json' in response.headers.get('content-type', ''):
                print("   📄 JSON відповідь")
            elif 'text/html' in response.headers.get('content-type', ''):
                print("   📄 HTML сторінка")
                
        else:
            print(f"   ❌ Помилка: {response.status_code}")
            print(f"   📄 Відповідь: {response.text[:200]}")
            
    except requests.exceptions.ProxyError as e:
        print(f"   🌐 Помилка проксі: {e}")
    except requests.exceptions.SSLError as e:
        print(f"   🔒 Помилка SSL: {e}")
    except requests.exceptions.ConnectionError as e:
        print(f"   🔌 Помилка з'єднання: {e}")
    except requests.exceptions.Timeout as e:
        print(f"   ⏰ Тайм-аут: {e}")
    except Exception as e:
        print(f"   💥 Загальна помилка: {e}")
    
    print()
    
    # Тест 2: Без проксі
    print("2️⃣ Тест: X.com без проксі")
    try:
        response = requests.get(
            'https://x.com/',
            headers=headers,
            cookies=cookies,
            verify=False,
            timeout=30,
            allow_redirects=True
        )
        
        print(f"   📊 Статус: {response.status_code}")
        print(f"   📏 Розмір: {len(response.text)} символів")
        
        if response.status_code == 200:
            print("   ✅ УСПІХ! Прямий доступ працює!")
            
            if 'data-testid="SideNav_AccountSwitcher_Button"' in response.text:
                print("   🎉 АВТЕНТИФІКАЦІЯ ПРАЦЮЄ!")
            elif 'Log in' in response.text:
                print("   🔓 Потрібно увійти")
        else:
            print(f"   ❌ Помилка: {response.status_code}")
            
    except Exception as e:
        print(f"   💥 Помилка: {e}")
    
    print()
    
    # Тест 3: API запит
    print("3️⃣ Тест: Twitter API запит")
    try:
        api_headers = headers.copy()
        api_headers.update({
            'Accept': 'application/json, text/plain, */*',
            'Referer': 'https://x.com/',
            'X-Twitter-Active-User': 'yes',
            'X-CSRF-Token': ct0
        })
        
        response = requests.get(
            'https://x.com/i/api/1.1/account/verify_credentials.json',
            headers=api_headers,
            cookies=cookies,
            proxies=proxies,
            verify=False,
            timeout=30
        )
        
        print(f"   📊 Статус: {response.status_code}")
        
        if response.status_code == 200:
            print("   ✅ API ПРАЦЮЄ!")
            try:
                import json
                data = response.json()
                print(f"   👤 Користувач: @{data.get('screen_name', 'unknown')}")
                print(f"   🆔 ID: {data.get('id_str', 'unknown')}")
            except:
                print(f"   📄 Відповідь: {response.text[:200]}")
        else:
            print(f"   ❌ API помилка: {response.status_code}")
            print(f"   📄 Відповідь: {response.text[:200]}")
            
    except Exception as e:
        print(f"   💥 API помилка: {e}")

if __name__ == "__main__":
    test_with_requests()
