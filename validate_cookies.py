#!/usr/bin/env python3
"""
Валідатор формату X Cookies
"""

import os
from dotenv import load_dotenv

def validate_cookies():
    """Валідація формату cookies"""
    print("🔍 Валідатор формату X Cookies")
    print("=" * 50)
    
    load_dotenv()
    
    # Критерії для правильних cookies
    criteria = {
        'ct0': {
            'min_length': 140,
            'max_length': 200,
            'required': True,
            'description': 'CSRF токен'
        },
        'auth_token': {
            'min_length': 80,  # Зменшуємо мінімум для гнучкості
            'max_length': 200,
            'required': True,
            'description': 'Токен автентифікації'
        },
        'twid': {
            'min_length': 20,
            'max_length': 100,
            'required': False,
            'description': 'Twitter ID'
        },
        'personalization_id': {
            'min_length': 20,
            'max_length': 100,
            'required': False,
            'description': 'ID персоналізації'
        }
    }
    
    cookies = {
        'ct0': os.getenv('TWITTER_CT0'),
        'auth_token': os.getenv('TWITTER_AUTH_TOKEN'),
        'twid': os.getenv('TWITTER_TWID'),
        'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID'),
    }
    
    all_valid = True
    
    for cookie_name, cookie_value in cookies.items():
        criteria_info = criteria[cookie_name]
        
        print(f"\n🍪 {cookie_name} ({criteria_info['description']}):")
        
        if not cookie_value:
            if criteria_info['required']:
                print(f"   ❌ ВІДСУТНІЙ (обов'язковий!)")
                all_valid = False
            else:
                print(f"   ⚠️ Відсутній (рекомендується)")
            continue
        
        length = len(cookie_value)
        min_len = criteria_info['min_length']
        max_len = criteria_info['max_length']
        
        print(f"   📏 Довжина: {length} символів")
        print(f"   📄 Початок: {cookie_value[:20]}...")
        
        if length < min_len:
            print(f"   ❌ ЗАНАДТО КОРОТКИЙ! (мінімум {min_len})")
            all_valid = False
        elif length > max_len:
            print(f"   ⚠️ Дуже довгий (максимум {max_len})")
        else:
            print(f"   ✅ Правильна довжина ({min_len}-{max_len})")
    
    print("\n" + "=" * 50)
    print("📊 РЕЗУЛЬТАТ ВАЛІДАЦІЇ:")
    print("=" * 50)
    
    if all_valid:
        print("✅ ВСІ cookies мають правильний формат!")
        print("🚀 Можна тестувати автентифікацію")
        print("\nЗапустіть: python test_cookies.py")
    else:
        print("❌ Знайдені проблеми з cookies!")
        print("\n🔧 ЩО РОБИТИ:")
        print("1. Перейдіть на https://x.com")
        print("2. ПОВНІСТЮ вийдіть та увійдіть знову")
        print("3. Експортуйте нові cookies:")
        print("   F12 → Console → вставте:")
        print("""
const cookies = document.cookie.split(';').reduce((acc, cookie) => {
    const [name, value] = cookie.trim().split('=');
    acc[name] = value;
    return acc;
}, {});

console.log('=== СКОПІЮЙТЕ В .env ФАЙЛ ===');
console.log('TWITTER_CT0=' + (cookies.ct0 || 'ВІДСУТНІЙ'));
console.log('TWITTER_AUTH_TOKEN=' + (cookies.auth_token || 'ВІДСУТНІЙ'));
console.log('TWITTER_TWID=' + (cookies.twid || 'ВІДСУТНІЙ'));
console.log('TWITTER_PERSONALIZATION_ID=' + (cookies.personalization_id || 'ВІДСУТНІЙ'));
        """)
        print("4. Оновіть .env файл новими значеннями")
        print("5. Запустіть цей скрипт знову")
    
    return all_valid

if __name__ == "__main__":
    validate_cookies()
