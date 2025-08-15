#!/usr/bin/env python3
"""
Улучшенный тестировщик лайков с проверкой токенов
"""

import json
import os
from x_api import XApi, extract_tweet_id
import re

def check_tokens_format(account_data):
    """Проверить формат токенов"""
    auth_token = account_data.get('auth_token', '')
    ct0 = account_data.get('ct0', '')
    
    print("🔍 ПРОВЕРКА ФОРМАТА ТОКЕНОВ:")
    print("=" * 35)
    
    # Проверка auth_token
    if not auth_token:
        print("❌ auth_token отсутствует")
        return False
    elif len(auth_token) < 40:
        print(f"⚠️ auth_token слишком короткий ({len(auth_token)} символов)")
        print("💡 auth_token должен быть длинной строкой из cookies")
        return False
    else:
        print(f"✅ auth_token: {len(auth_token)} символов")
    
    # Проверка ct0
    if not ct0:
        print("❌ ct0 отсутствует") 
        return False
    elif len(ct0) < 32:
        print(f"⚠️ ct0 слишком короткий ({len(ct0)} символов)")
        print("💡 ct0 должен быть строкой из 32+ символов")
        return False
    else:
        print(f"✅ ct0: {len(ct0)} символов")
    
    return True

def test_connection(api):
    """Тест соединения с X API"""
    print("\n🌐 ТЕСТ СОЕДИНЕНИЯ:")
    print("=" * 25)
    
    try:
        # Простой тест - попытка получить информацию профиля
        import requests
        
        session = api.session
        url = "https://x.com/i/api/1.1/account/verify_credentials.json"
        
        response = session.get(url, timeout=10)
        
        print(f"📡 Статус ответа: {response.status_code}")
        
        if response.status_code == 200:
            try:
                user_data = response.json()
                username = user_data.get('screen_name', 'Неизвестно')
                name = user_data.get('name', 'Неизвестно')
                print(f"✅ Авторизация успешна!")
                print(f"👤 Username: @{username}")
                print(f"📝 Имя: {name}")
                return True
            except:
                print("⚠️ Ответ получен, но не JSON")
                return False
        elif response.status_code == 401:
            print("❌ Неавторизован - токены недействительны")
            print("💡 Обновите токены: python update_tokens.py")
            return False
        elif response.status_code == 403:
            print("❌ Доступ запрещен")
            return False
        else:
            print(f"⚠️ Неожиданный статус: {response.status_code}")
            print(f"📄 Ответ: {response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"❌ Ошибка соединения: {e}")
        return False

def test_like_comprehensive():
    """Комплексное тестирование лайков"""
    
    # Загружаем данные аккаунта
    accounts_dir = "data/accounts"
    if not os.path.exists(accounts_dir):
        print("❌ Папка accounts не найдена")
        print("💡 Создайте аккаунт через farm_controller.py")
        return
        
    accounts = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
    if not accounts:
        print("❌ Аккаунты не найдены")
        print("💡 Создайте аккаунт через farm_controller.py")
        return
        
    account_file = os.path.join(accounts_dir, accounts[0])
    print(f"🔍 Используемый аккаунт: {accounts[0]}")
    
    try:
        with open(account_file, 'r', encoding='utf-8') as f:
            account_data = json.load(f)
    except Exception as e:
        print(f"❌ Ошибка загрузки аккаунта: {e}")
        return
    
    # Проверяем формат токенов
    if not check_tokens_format(account_data):
        print("\n❌ Проблемы с токенами")
        print("💡 Обновите токены: python update_tokens.py")
        return
    
    # Создаем API клиент
    try:
        api = XApi(account_data)
    except Exception as e:
        print(f"❌ Ошибка создания API клиента: {e}")
        return
    
    # Тест соединения
    if not test_connection(api):
        print("\n❌ Проблемы с соединением")
        return
    
    # Тест извлечения ID
    print("\n🔍 ТЕСТ ИЗВЛЕЧЕНИЯ ID ТВИТОВ:")
    print("=" * 40)
    
    test_input = input("🐦 Введите URL или ID твита для теста: ").strip()
    if not test_input:
        test_input = "1955765507778601006"
        print(f"🔄 Используем тестовый ID: {test_input}")
    
    tweet_id = extract_tweet_id(test_input)
    if not tweet_id:
        print("❌ Неверный формат твита")
        return
    
    print(f"✅ Извлеченный ID: {tweet_id}")
    
    # Тест лайка
    print(f"\n🧪 ТЕСТИРОВАНИЕ ЛАЙКА")
    print(f"📝 ID твита: {tweet_id}")
    print(f"👤 Аккаунт: {account_data.get('name', 'Неизвестный')}")
    print("=" * 40)
    
    print("🚀 Попытка поставить лайк...")
    result = api.like_tweet(tweet_id)
    
    if result:
        print("✅ Лайк успешно поставлен!")
        
        # Пауза перед тестом удаления лайка
        import time
        print("\n⏳ Ожидание 3 секунды...")
        time.sleep(3)
        
        # Тест удаления лайка
        print("🔄 Тестирование удаления лайка...")
        unlike_result = api.unlike_tweet(tweet_id)
        if unlike_result:
            print("✅ Лайк успешно удален!")
        else:
            print("❌ Не удалось удалить лайк")
    else:
        print("❌ Лайк не поставлен")
        
        # Проверяем детали твита
        print("\n🔍 Проверка существования твита...")
        details = api.get_tweet_details(tweet_id)
        if details:
            print("✅ Твит существует и доступен")
        else:
            print("❌ Твит недоступен или не существует")
    
    print(f"\n📊 ИТОГИ ТЕСТИРОВАНИЯ:")
    print("=" * 30)
    print(f"🔗 Токены: {'✅ OK' if check_tokens_format(account_data) else '❌ Проблема'}")
    print(f"🌐 Соединение: {'✅ OK' if test_connection(api) else '❌ Проблема'}")
    print(f"❤️ Лайки: {'✅ Работают' if result else '❌ Не работают'}")

if __name__ == "__main__":
    print("🚀 КОМПЛЕКСНЫЙ ТЕСТ ЛАЙКОВ")
    print("=" * 50)
    test_like_comprehensive()
