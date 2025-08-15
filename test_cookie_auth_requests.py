#!/usr/bin/env python3
"""
Тест нового cookie_auth.py з requests бібліотекою
"""
import os
import sys
from dotenv import load_dotenv

# Додавання src папки до path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

# Прямий імпорт cookie_auth модуля
sys.path.append(os.path.join(os.path.dirname(__file__), 'src', 'auth'))
from cookie_auth import CookieAuth

def test_cookie_auth():
    """Тестування cookie аутентифікації з requests"""
    
    # Завантаження змінних з .env
    load_dotenv()
    
    print("🔧 Тестування Cookie Authentication з requests...")
    
    # Створення екземпляра CookieAuth
    auth = CookieAuth()
    
    # Отримання cookies з .env
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print(f"CT0: {ct0[:20]}... (довжина: {len(ct0)})")
    print(f"AUTH_TOKEN: {auth_token[:10]}... (довжина: {len(auth_token)})")
    
    # Додаткові cookies
    additional_cookies = {
        'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID', ''),
        'guest_id': os.getenv('TWITTER_GUEST_ID', ''),
    }
    
    # Встановлення cookies
    print("\n🍪 Встановлення cookies...")
    success = auth.set_cookies(ct0, auth_token, additional_cookies)
    if not success:
        print("❌ Помилка встановлення cookies")
        return
    
    # Створення сесії
    print("\n🌐 Створення HTTP сесії...")
    session_success = auth.create_session()
    if not session_success:
        print("❌ Помилка створення сесії")
        return
    
    print("✅ Сесія створена успішно")
    
    # Перевірка автентифікації
    print("\n🔐 Перевірка автентифікації...")
    auth_success = auth.verify_authentication()
    
    if auth_success:
        print("✅ Автентифікація успішна!")
        print(f"Username: {auth.get_username()}")
        print(f"User ID: {auth.get_user_id()}")
        
        # Тест live pipeline
        print("\n🚀 Тестування live pipeline...")
        pipeline_success = auth.test_live_pipeline()
        if pipeline_success:
            print("✅ Live pipeline працює")
        else:
            print("⚠️ Live pipeline не працює (це нормально)")
        
        # Отримання інформації користувача
        print("\n👤 Отримання інформації користувача...")
        user_info = auth.get_user_info()
        if user_info:
            print(f"✅ Користувач: @{user_info.get('screen_name', 'unknown')}")
            print(f"ID: {user_info.get('id_str', 'unknown')}")
        else:
            print("⚠️ Не вдалося отримати інформацію користувача")
    else:
        print("❌ Автентифікація провалилась")
    
    # Закриття сесії
    auth.close_session()
    print("\n✅ Тест завершено")

if __name__ == "__main__":
    test_cookie_auth()
