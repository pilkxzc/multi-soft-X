#!/usr/bin/env python3
"""
Простий тест X Farm без складних залежностей
"""
import os
import sys
import json

# Додаємо поточну папку в sys.path для імпорту модулів
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def simple_farm_test():
    """Простий тест основних функцій ферми"""
    
    print("🚀 ПРОСТИЙ ТЕСТ X FARM")
    print("=" * 35)
    
    # Перевіряємо наявність файлів
    files_to_check = [
        'x_api.py',
        'account_manager.py', 
        'x_farm.py',
        'requirements.txt'
    ]
    
    print("📁 Перевірка файлів:")
    for file in files_to_check:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} - відсутній")
    
    # Перевіряємо папки
    dirs_to_check = ['accounts', 'config', 'logs']
    
    print("\n📂 Перевірка папок:")
    for dir_name in dirs_to_check:
        if os.path.exists(dir_name):
            print(f"✅ {dir_name}/")
        else:
            print(f"❌ {dir_name}/ - відсутня")
            os.makedirs(dir_name, exist_ok=True)
            print(f"📁 Створено {dir_name}/")
    
    # Перевіряємо акаунти
    print("\n🔍 Перевірка акаунтів:")
    accounts_dir = "accounts"
    if os.path.exists(accounts_dir):
        account_files = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
        print(f"📊 Знайдено {len(account_files)} акаунтів:")
        
        for account_file in account_files:
            try:
                with open(os.path.join(accounts_dir, account_file), 'r', encoding='utf-8') as f:
                    account_data = json.load(f)
                    name = account_data.get('name', account_file)
                    active = account_data.get('settings', {}).get('active', True)
                    proxy = "✅" if account_data.get('proxy') else "❌"
                    print(f"  📝 {name}: {'🟢' if active else '🔴'} Active, {proxy} Proxy")
            except Exception as e:
                print(f"  ❌ {account_file}: Помилка - {e}")
    
    # Тест імпорту модулів
    print("\n🔧 Тест імпорту модулів:")
    try:
        print("📦 Імпорт x_api...", end=" ")
        import x_api
        print("✅")
        
        print("📦 Імпорт account_manager...", end=" ")
        import account_manager
        print("✅")
        
        print("📦 Імпорт x_farm...", end=" ")
        import x_farm
        print("✅")
        
    except ImportError as e:
        print(f"❌ Помилка імпорту: {e}")
        return False
    
    # Тест створення об'єктів
    print("\n🏗️ Тест створення об'єктів:")
    try:
        print("👤 Створення AccountManager...", end=" ")
        manager = account_manager.AccountManager()
        print("✅")
        
        print("🚜 Створення XFarm...", end=" ")
        farm = x_farm.XFarm()
        print("✅")
        
    except Exception as e:
        print(f"❌ Помилка створення: {e}")
        return False
    
    # Статистика
    print(f"\n📊 ПІДСУМКИ:")
    print(f"📁 Файли: {len([f for f in files_to_check if os.path.exists(f)])}/{len(files_to_check)}")
    print(f"📂 Папки: {len([d for d in dirs_to_check if os.path.exists(d)])}/{len(dirs_to_check)}")
    
    if os.path.exists("accounts"):
        account_count = len([f for f in os.listdir("accounts") if f.endswith('.json')])
        print(f"👤 Акаунти: {account_count}")
    else:
        print(f"👤 Акаунти: 0")
    
    print("\n🎯 СТАТУС: X FARM ГОТОВА ДО РОБОТИ!")
    print("\n💡 НАСТУПНІ КРОКИ:")
    print("1. Додайте реальні акаунти в папку accounts/")
    print("2. Запустіть: python x_farm.py")
    print("3. Оберіть потрібний режим роботи")
    
    return True

if __name__ == "__main__":
    try:
        simple_farm_test()
    except Exception as e:
        print(f"\n❌ Загальна помилка: {e}")
        print("💡 Перевірте структуру папок та файлів")
