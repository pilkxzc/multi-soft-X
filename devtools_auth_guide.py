#!/usr/bin/env python3
"""
Інструкції для отримання auth_token з X через DevTools
Оскільки auth_token тепер захищений HttpOnly прапорцем
"""

def show_devtools_instructions():
    """Показати інструкції для отримання auth_token через DevTools"""
    
    print("🔍 ОТРИМАННЯ AUTH_TOKEN З X ЧЕРЕЗ DEVTOOLS")
    print("=" * 60)
    print()
    print("🚨 ВАЖЛИВО: X/Twitter тепер захищає auth_token HttpOnly прапорцем!")
    print("   JavaScript НЕ МОЖЕ його прочитати з міркувань безпеки.")
    print()
    print("✅ ПРАВИЛЬНИЙ СПОСІБ:")
    print()
    print("1️⃣  Увійдіть на https://x.com у браузері")
    print("2️⃣  Натисніть F12 (відкриється DevTools)")
    print("3️⃣  Перейдіть на вкладку 'Application'")
    print("4️⃣  В лівій панелі:")
    print("    └── Storage")
    print("        └── Cookies")
    print("            └── https://x.com")
    print("5️⃣  Знайдіть у списку cookie з назвою 'auth_token'")
    print("6️⃣  Скопіюйте його Value (100+ символів)")
    print()
    print("📋 ПРИМІТКИ:")
    print("• CT0 токен можна отримати через JavaScript консоль")
    print("• AUTH_TOKEN доступний ТІЛЬКИ через DevTools")
    print("• Це нормальна поведінка для захисту від XSS")
    print()
    print("🔧 ПІСЛЯ ОТРИМАННЯ:")
    print("Додайте до .env файлу:")
    print("TWITTER_CT0=ваш_ct0_токен")
    print("TWITTER_AUTH_TOKEN=ваш_auth_token_з_devtools")
    print()

def check_env_tokens():
    """Перевірити чи встановлені токени в .env"""
    from dotenv import load_dotenv
    import os
    
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print("📊 ПЕРЕВІРКА ПОТОЧНИХ ТОКЕНІВ:")
    print("=" * 40)
    
    if ct0:
        print(f"✅ CT0: Встановлено ({len(ct0)} символів)")
        if len(ct0) < 140:
            print("   ⚠️  Здається занадто коротким")
    else:
        print("❌ CT0: Не встановлено")
    
    if auth_token:
        print(f"✅ AUTH_TOKEN: Встановлено ({len(auth_token)} символів)")
        if len(auth_token) < 80:
            print("   ⚠️  Здається занадто коротким")
        if auth_token.startswith('AAAAAAAAAAAAAAAA'):
            print("   ℹ️  Це стандартний Bearer токен X")
    else:
        print("❌ AUTH_TOKEN: Не встановлено")
    
    print()
    
    if ct0 and auth_token:
        print("🎉 Обидва токени встановлені! Можна тестувати.")
        return True
    else:
        print("🔧 Потрібно отримати відсутні токени через DevTools.")
        return False

if __name__ == "__main__":
    show_devtools_instructions()
    print()
    check_env_tokens()
