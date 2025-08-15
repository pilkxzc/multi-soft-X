#!/usr/bin/env python3
"""
Тестувальник лайків для X Farm
"""

import json
import os
from x_api import XApi
import re

def extract_tweet_id(tweet_input: str) -> str:
    """Витягнути ID твіта з URL або повернути як є якщо це вже ID"""
    if not tweet_input:
        return ""
    
    # Якщо це вже число - повертаємо як є
    if tweet_input.isdigit():
        return tweet_input
    
    # Якщо це URL - витягуємо ID
    # Паттерни для різних форматів URL
    patterns = [
        r'https?://(?:www\.)?(?:twitter\.com|x\.com)/\w+/status/(\d+)',
        r'/status/(\d+)',
        r'(\d+)$'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, tweet_input)
        if match:
            return match.group(1)
    
    return ""

def test_like():
    """Тестування лайків"""
    
    # Завантажуємо дані акаунта
    accounts_dir = "data/accounts"
    if not os.path.exists(accounts_dir):
        print("❌ Папка accounts не знайдена")
        print("💡 Створіть акаунт через farm_controller.py або update_tokens.py")
        return
        
    accounts = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
    if not accounts:
        print("❌ Акаунти не знайдені")
        print("💡 Створіть акаунт через farm_controller.py")
        return
        
    account_file = os.path.join(accounts_dir, accounts[0])
    print(f"🔍 Використовую акаунт: {accounts[0]}")
    
    try:
        with open(account_file, 'r', encoding='utf-8') as f:
            account_data = json.load(f)
    except Exception as e:
        print(f"❌ Помилка завантаження акаунта: {e}")
        return
    
    # Перевіряємо наявність токенів
    if not account_data.get('auth_token') or not account_data.get('ct0'):
        print("❌ Відсутні токени в акаунті")
        print("💡 Оновіть токени через: python update_tokens.py")
        return
    
    if account_data.get('auth_token') == "ВСТАВТЕ_ВАШ_AUTH_TOKEN_СЮДИ":
        print("❌ Потрібно вставити реальні токени")
        print("💡 Запустіть: python update_tokens.py")
        return
    
    # Створюємо API клієнт
    api = XApi(account_data)
    
    # Тестовый твіт ID
    test_tweet_input = input("🐦 Введіть ID твіта або URL для тесту: ").strip()
    if not test_tweet_input:
        test_tweet_input = "1955765507778601006"  # За замовчуванням
    
    # Витягуємо ID з URL якщо потрібно
    test_tweet_id = extract_tweet_id(test_tweet_input)
    if not test_tweet_id:
        print("❌ Невірний формат твіта")
        return
    
    print(f"\n🧪 ТЕСТУВАННЯ ЛАЙКУ")
    print(f"📝 ID твіта: {test_tweet_id}")
    print(f"👤 Акаунт: {account_data.get('name', 'Невідомий')}")
    print("=" * 40)
    
    # Спроба лайку
    print("🚀 Спроба поставити лайк...")
    result = api.like_tweet(test_tweet_id)
    
    if result:
        print("✅ Лайк успішно поставлено!")
        
        # Перевіряємо чи можемо прибрати лайк
        print("\n🔄 Тестування прибирання лайку...")
        unlike_result = api.unlike_tweet(test_tweet_id)
        if unlike_result:
            print("✅ Лайк успішно прибрано!")
        else:
            print("❌ Не вдалося прибрати лайк")
    else:
        print("❌ Лайк не поставлено")
        
        # Перевіряємо деталі твіта
        print("\n🔍 Перевірка деталей твіта...")
        details = api.get_tweet_details(test_tweet_id)
        if details:
            print("✅ Твіт існує та доступний")
        else:
            print("❌ Твіт недоступний або не існує")

if __name__ == "__main__":
    test_like()
