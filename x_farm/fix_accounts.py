#!/usr/bin/env python3
"""
Виправлення проблем з акаунтами X Farm
"""
import os
import json

def fix_demo_account():
    """Видаляє некоректний демо-акаунт"""
    
    demo_file = "accounts/demo_account.json"
    
    if os.path.exists(demo_file):
        print("🗑️ Видалення некоректного demo_account...")
        os.remove(demo_file)
        print("✅ demo_account.json видалено")
    else:
        print("ℹ️ demo_account.json не знайдено")

def create_example_account():
    """Створює приклад акаунта з інструкціями"""
    
    example_account = {
        "name": "example_account",
        "auth_token": "Bearer YOUR_AUTH_TOKEN_HERE",
        "ct0": "YOUR_CT0_TOKEN_HERE",
        "proxy": {
            "http": "http://username:password@proxy_host:port",
            "https": "http://username:password@proxy_host:port"
        },
        "settings": {
            "active": False,
            "max_actions_per_hour": 30,
            "delays": {
                "min": 10,
                "max": 30
            }
        },
        "instructions": {
            "how_to_get_tokens": [
                "1. Відкрийте X.com у браузері",
                "2. Увійдіть в акаунт",
                "3. Натисніть F12 для відкриття Developer Tools",
                "4. Перейдіть на вкладку Network",
                "5. Знайдіть будь-який запит до twitter.com або x.com",
                "6. В Headers знайдіть:",
                "   - authorization: Bearer ... (це auth_token)",
                "   - x-csrf-token: ... (це ct0)"
            ],
            "how_to_activate": [
                "1. Замініть YOUR_AUTH_TOKEN_HERE на реальний токен",
                "2. Замініть YOUR_CT0_TOKEN_HERE на реальний ct0",
                "3. Налаштуйте проксі (або видаліть секцію proxy)",
                "4. Змініть active на true",
                "5. Перейменуйте файл на ім'я вашого акаунта"
            ]
        }
    }
    
    os.makedirs("accounts", exist_ok=True)
    
    with open("accounts/example_account.json", 'w', encoding='utf-8') as f:
        json.dump(example_account, f, indent=2, ensure_ascii=False)
    
    print("✅ Створено example_account.json з інструкціями")

def main():
    print("🔧 ВИПРАВЛЕННЯ X FARM")
    print("=" * 30)
    
    # Виправляємо демо-акаунт
    fix_demo_account()
    
    # Створюємо приклад
    create_example_account()
    
    print("\n💡 РЕКОМЕНДАЦІЇ:")
    print("1. Використовуйте token_helper.py для створення нових акаунтів")
    print("2. Або вручну відредагуйте example_account.json")
    print("3. Потім запустіть: python x_farm.py")
    
    print("\n📋 ШВИДКИЙ СТАРТ:")
    print("python token_helper.py  # Інтерактивне створення акаунта")

if __name__ == "__main__":
    main()
