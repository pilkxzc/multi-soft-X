#!/usr/bin/env python3
"""
Test Twitter Cookie Authentication
Тестування cookie автентифікації Twitter
"""

import os
import sys
import asyncio
from pathlib import Path

# Додавання src до Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from dotenv import load_dotenv
load_dotenv()

async def test_cookies():
    """Тестування Twitter cookies"""
    
    print("🍪 Тестувальник Twitter Cookie Authentication")
    print("=" * 50)
    
    # Перевірка наявності cookies
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    if not ct0:
        print("❌ TWITTER_CT0 не знайдено в .env файлі")
        return False
    
    if not auth_token:
        print("❌ TWITTER_AUTH_TOKEN не знайдено в .env файлі")
        return False
    
    print(f"✅ TWITTER_CT0: {ct0[:20]}...")
    print(f"✅ TWITTER_AUTH_TOKEN: {auth_token[:20]}...")
    print()
    
    try:
        from src.auth.cookie_auth import CookieAuth
        
        # Створення екземпляра cookie auth
        cookie_auth = CookieAuth()
        
        print("🔧 Встановлення cookies...")
        await cookie_auth.set_cookies(ct0, auth_token)
        
        print("🌐 Створення сесії...")
        await cookie_auth.create_session()
        
        print("🔍 Перевірка автентифікації...")
        auth_success = await cookie_auth.verify_authentication()
        
        if auth_success:
            username = cookie_auth.get_username()
            user_id = cookie_auth.get_user_id()
            
            print("✅ Cookie автентифікація успішна!")
            print(f"👤 Користувач: @{username}")
            print(f"🆔 User ID: {user_id}")
            
            # Розширені тести X ендпоінтів
            print("\n🧪 Розширені тести X ендпоінтів...")
            
            # Тест Live Pipeline
            print("📡 Тестування Live Pipeline...")
            pipeline_success = await cookie_auth.test_live_pipeline()
            if pipeline_success:
                print("✅ Live Pipeline працює")
            else:
                print("⚠️ Live Pipeline недоступний")
            
            # Тест отримання інформації користувача
            print("📄 Тестування User Info...")
            user_info = await cookie_auth.get_user_info()
            
            if user_info:
                print("✅ User Info API успішний")
                print(f"📊 Followers: {user_info.get('followers_count', 'N/A')}")
                print(f"📊 Following: {user_info.get('friends_count', 'N/A')}")
                print(f"📊 Tweets: {user_info.get('statuses_count', 'N/A')}")
                print(f"✅ Profile: {user_info.get('name', 'N/A')} (@{user_info.get('screen_name', 'N/A')})")
            else:
                print("⚠️ Не вдалося отримати додаткову інформацію")
            
            await cookie_auth.close_session()
            return True
        else:
            print("❌ Cookie автентифікація провалилася")
            print("\n💡 Можливі причини:")
            print("   - Cookies застарілі")
            print("   - Змінився пароль аккаунта")
            print("   - Twitter анулював сесію")
            print("   - Заблокований аккаунт")
            
            await cookie_auth.close_session()
            return False
            
    except Exception as e:
        print(f"❌ Помилка тестування: {e}")
        return False

async def main():
    success = await test_cookies()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 Cookies працюють відмінно!")
        print("🚀 Бот готовий до запуску: python run.py --start")
    else:
        print("❌ Проблеми з cookies")
        print("📖 Інструкція: TWITTER_COOKIE_SETUP.md")
        print("🔧 Отримайте нові cookies та оновіть .env файл")

if __name__ == "__main__":
    asyncio.run(main())
