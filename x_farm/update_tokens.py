#!/usr/bin/env python3
"""
Інструмент для швидкого оновлення токенів акаунта
"""

import json
import os

def update_tokens():
    """Оновити токени акаунта"""
    
    accounts_dir = "data/accounts"
    if not os.path.exists(accounts_dir):
        print("❌ Папка accounts не знайдена")
        return
        
    accounts = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
    if not accounts:
        print("❌ Акаунти не знайдені")
        return
        
    print("📁 Доступні акаунти:")
    for i, account in enumerate(accounts, 1):
        print(f"{i}. {account}")
    
    try:
        choice = int(input("\nОберіть акаунт (номер): ")) - 1
        if choice < 0 or choice >= len(accounts):
            print("❌ Невірний номер")
            return
    except ValueError:
        print("❌ Введіть число")
        return
        
    account_file = os.path.join(accounts_dir, accounts[choice])
    
    try:
        with open(account_file, 'r', encoding='utf-8') as f:
            account_data = json.load(f)
    except Exception as e:
        print(f"❌ Помилка завантаження: {e}")
        return
    
    print(f"\n✏️ ОНОВЛЕННЯ ТОКЕНІВ: {accounts[choice]}")
    print("=" * 50)
    print("🔍 Як отримати токени:")
    print("1. Відкрийте x.com в браузері")
    print("2. Натисніть F12 (Developer Tools)")
    print("3. Перейдіть на вкладку Application/Storage")
    print("4. У Cookies знайдіть auth_token та ct0")
    print()
    
    # Показуємо поточні токени (частково)
    current_auth = account_data.get('auth_token', '')
    current_ct0 = account_data.get('ct0', '')
    
    if current_auth:
        print(f"🔑 Поточний auth_token: {current_auth[:20]}...{current_auth[-10:]}")
    if current_ct0:
        print(f"🔐 Поточний ct0: {current_ct0[:20]}...{current_ct0[-10:]}")
    
    print("\n📝 Введіть нові токени (Enter = залишити без змін):")
    
    # Введення нових токенів
    new_auth = input("🔑 Новий auth_token: ").strip()
    if new_auth:
        account_data['auth_token'] = new_auth
        print("✅ auth_token оновлено")
    
    new_ct0 = input("🔐 Новий ct0: ").strip()
    if new_ct0:
        account_data['ct0'] = new_ct0
        print("✅ ct0 оновлено")
    
    # Оновлюємо час зміни
    from datetime import datetime
    account_data['last_updated'] = datetime.now().isoformat()
    
    # Зберігаємо
    try:
        with open(account_file, 'w', encoding='utf-8') as f:
            json.dump(account_data, f, indent=2, ensure_ascii=False)
        print("✅ Акаунт збережено!")
    except Exception as e:
        print(f"❌ Помилка збереження: {e}")

if __name__ == "__main__":
    update_tokens()
