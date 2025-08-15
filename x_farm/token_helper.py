#!/usr/bin/env python3
"""
Помічник для роботи з токенами X Farm
"""
import os
import sys
import json
import requests
from datetime import datetime

# Додаємо поточну папку в sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_tokens(auth_token, ct0, proxy=None):
    """Тестує валідність токенів"""
    
    headers = {
        'authorization': auth_token,
        'x-csrf-token': ct0,
        'content-type': 'application/json',
        'x-twitter-auth-type': 'OAuth2Session',
        'x-twitter-client-language': 'en',
        'x-twitter-active-user': 'yes',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    cookies = {
        'ct0': ct0,
        'auth_token': auth_token.replace('Bearer ', '') if auth_token.startswith('Bearer ') else auth_token
    }
    
    # Простий тест - отримати інформацію про себе
    test_url = "https://x.com/i/api/1.1/account/verify_credentials.json"
    
    try:
        response = requests.get(
            test_url,
            headers=headers,
            cookies=cookies,
            proxies=proxy,
            timeout=10
        )
        
        print(f"📊 Статус відповіді: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            username = data.get('screen_name', 'Невідомо')
            print(f"✅ Токени працюють! Користувач: @{username}")
            return True
        else:
            print(f"❌ Токени не працюють. Код: {response.status_code}")
            print(f"📄 Відповідь: {response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"❌ Помилка тестування: {e}")
        return False

def create_account_interactive():
    """Інтерактивне створення акаунта"""
    
    print("🔧 СТВОРЕННЯ НОВОГО АКАУНТА")
    print("=" * 40)
    
    # Введення даних
    name = input("📝 Назва акаунта: ").strip()
    if not name:
        name = f"account_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        print(f"🔄 Використовуємо автоназву: {name}")
    
    print("\n📋 Введіть токени:")
    print("💡 Як отримати:")
    print("   1. Відкрийте X.com у браузері")
    print("   2. Натисніть F12 → Network")  
    print("   3. Знайдіть запит до X.com")
    print("   4. Копіюйте authorization і x-csrf-token")
    print()
    
    auth_token = input("🔑 Auth Token (Bearer ...): ").strip()
    if not auth_token.startswith('Bearer '):
        auth_token = f"Bearer {auth_token}"
    
    ct0 = input("🔐 CT0 Token: ").strip()
    
    # Проксі (опціонально)
    print("\n🌐 Проксі (опціонально):")
    use_proxy = input("Використовувати проксі? (y/n): ").lower().startswith('y')
    
    proxy = None
    if use_proxy:
        proxy_url = input("🔗 Проксі (http://user:pass@host:port): ").strip()
        if proxy_url:
            proxy = {
                'http': proxy_url,
                'https': proxy_url
            }
    
    # Тестування токенів
    print("\n🧪 ТЕСТУВАННЯ ТОКЕНІВ...")
    if test_tokens(auth_token, ct0, proxy):
        # Створення файлу акаунта
        account_data = {
            "name": name,
            "auth_token": auth_token,
            "ct0": ct0,
            "settings": {
                "active": True,
                "max_actions_per_hour": 30,
                "delays": {
                    "min": 10,
                    "max": 30
                }
            },
            "created": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat()
        }
        
        if proxy:
            account_data["proxy"] = proxy
        
        # Збереження файлу
        accounts_dir = "accounts"
        os.makedirs(accounts_dir, exist_ok=True)
        
        account_file = os.path.join(accounts_dir, f"{name}.json")
        
        with open(account_file, 'w', encoding='utf-8') as f:
            json.dump(account_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Акаунт збережено: {account_file}")
        return True
    else:
        print("❌ Токени не працюють. Акаунт не створено.")
        return False

def list_accounts():
    """Показує всі акаунти"""
    
    print("👤 СПИСОК АКАУНТІВ")
    print("=" * 30)
    
    accounts_dir = "accounts"
    if not os.path.exists(accounts_dir):
        print("📁 Папка accounts/ не знайдена")
        return
    
    account_files = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
    
    if not account_files:
        print("❌ Акаунти не знайдені")
        return
    
    for i, account_file in enumerate(account_files, 1):
        try:
            with open(os.path.join(accounts_dir, account_file), 'r', encoding='utf-8') as f:
                account_data = json.load(f)
            
            name = account_data.get('name', account_file)
            active = account_data.get('settings', {}).get('active', True)
            has_proxy = bool(account_data.get('proxy'))
            created = account_data.get('created', 'Невідомо')
            
            status = "🟢 Активний" if active else "🔴 Неактивний"
            proxy_status = "✅ Є проксі" if has_proxy else "❌ Без проксі"
            
            print(f"{i}. 📝 {name}")
            print(f"   {status} | {proxy_status}")
            print(f"   📅 Створено: {created[:10]}")
            print()
            
        except Exception as e:
            print(f"{i}. ❌ {account_file}: Помилка - {e}")

def test_account(account_name):
    """Тестує конкретний акаунт"""
    
    account_file = f"accounts/{account_name}.json"
    
    if not os.path.exists(account_file):
        print(f"❌ Акаунт {account_name} не знайдено")
        return
    
    try:
        with open(account_file, 'r', encoding='utf-8') as f:
            account_data = json.load(f)
        
        print(f"🧪 ТЕСТУВАННЯ: {account_name}")
        print("=" * 40)
        
        auth_token = account_data.get('auth_token')
        ct0 = account_data.get('ct0')
        proxy = account_data.get('proxy')
        
        if test_tokens(auth_token, ct0, proxy):
            print("✅ Акаунт працює!")
        else:
            print("❌ Акаунт не працює!")
            
    except Exception as e:
        print(f"❌ Помилка: {e}")

def main():
    """Головне меню"""
    
    while True:
        print("\n🚀 X FARM - ПОМІЧНИК ТОКЕНІВ")
        print("=" * 40)
        print("1. 📝 Створити новий акаунт")
        print("2. 👤 Показати всі акаунти") 
        print("3. 🧪 Тестувати акаунт")
        print("4. ❌ Вийти")
        print()
        
        choice = input("Оберіть опцію (1-4): ").strip()
        
        if choice == '1':
            create_account_interactive()
        elif choice == '2':
            list_accounts()
        elif choice == '3':
            list_accounts()
            account_name = input("\n📝 Введіть назву акаунта: ").strip()
            if account_name:
                test_account(account_name)
        elif choice == '4':
            print("👋 До побачення!")
            break
        else:
            print("❌ Невірний вибір!")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Програма завершена користувачем")
    except Exception as e:
        print(f"\n❌ Загальна помилка: {e}")
