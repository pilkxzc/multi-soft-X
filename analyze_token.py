#!/usr/bin/env python3
"""
Діагностика auth_token з DevTools
Перевіряємо формат і довжину токену
"""

import os
from dotenv import load_dotenv

def analyze_auth_token():
    """Аналіз auth_token з .env файлу"""
    
    load_dotenv()
    
    print("🔍 АНАЛІЗ AUTH_TOKEN З DEVTOOLS")
    print("=" * 50)
    
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    ct0 = os.getenv('TWITTER_CT0')
    
    print(f"🍪 CT0 токен:")
    print(f"   Довжина: {len(ct0)} символів")
    print(f"   Початок: {ct0[:50]}...")
    print(f"   Статус: {'✅ НОРМАЛЬНА' if len(ct0) >= 140 else '❌ КОРОТКА'}")
    print()
    
    print(f"🍪 AUTH_TOKEN:")
    print(f"   Довжина: {len(auth_token)} символів")
    print(f"   Повний токен: {auth_token}")
    print(f"   Формат: {'✅ СПРАВЖНІЙ' if len(auth_token) >= 80 else '❌ КОРОТКИЙ'}")
    print()
    
    # Аналіз формату
    if len(auth_token) == 40:
        print("⚠️  УВАГА: Токен має 40 символів")
        print("   Це може бути:")
        print("   • Частина довшого токену")
        print("   • Session ID замість auth_token")
        print("   • Неповний токен")
        print()
        print("💡 РЕКОМЕНДАЦІЇ:")
        print("   1. В DevTools перевірте що ви копіюєте саме 'auth_token'")
        print("   2. Переконайтеся що копіюєте ВЕСЬ токен (може бути довгий)")
        print("   3. Перевірте чи немає інших токенів з схожими назвами")
    
    elif auth_token.startswith('AAAAAAAAAA'):
        print("ℹ️  Це стандартний Bearer токен X")
        print("   Може не працювати для cookie автентифікації")
    
    else:
        print("✅ Формат виглядає правильно")
    
    print()
    print("🔍 ЩО ШУКАТИ В DEVTOOLS:")
    print("=" * 30)
    print("F12 → Application → Cookies → https://x.com")
    print()
    print("Шукайте cookie з назвою 'auth_token':")
    print("• Повинен бути довгий (80+ символів)")
    print("• Зазвичай містить цифри та літери")
    print("• Може мати HttpOnly прапорець")
    print()
    print("Також перевірте:")
    print("• 'session_token' (якщо є)")
    print("• 'oauth_token' (якщо є)")
    print("• 'x-access-token' (якщо є)")

if __name__ == "__main__":
    analyze_auth_token()
