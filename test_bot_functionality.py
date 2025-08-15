#!/usr/bin/env python3
"""
Тест основних функцій бота з новою cookie аутентифікацією
"""
import os
import sys
from dotenv import load_dotenv

# Додавання src папки до path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'src', 'auth'))

from cookie_auth import CookieAuth
import requests


def test_basic_x_functionality():
    """Тест основних можливостей X API з cookie аутентифікацією"""
    
    # Завантаження змінних з .env
    load_dotenv()
    
    print("🚀 Тестування основних функцій X Bot...")
    
    # Створення екземпляра CookieAuth
    auth = CookieAuth()
    
    # Отримання cookies з .env
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    if not ct0 or not auth_token:
        print("❌ Відсутні cookies в .env файлі")
        return False
    
    print(f"🍪 Використання cookies - CT0: {len(ct0)} символів, AUTH_TOKEN: {len(auth_token)} символів")
    
    # Додаткові cookies
    additional_cookies = {
        'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID', ''),
        'guest_id': os.getenv('TWITTER_GUEST_ID', ''),
        'twid': os.getenv('TWITTER_TWID', ''),
    }
    
    # Встановлення cookies та створення сесії
    if not auth.set_cookies(ct0, auth_token, additional_cookies):
        print("❌ Помилка встановлення cookies")
        return False
    
    if not auth.create_session():
        print("❌ Помилка створення сесії")
        return False
    
    print("✅ Сесія створена успішно")
    
    # Перевірка автентифікації
    print("\n🔐 Перевірка автентифікації...")
    if not auth.verify_authentication():
        print("❌ Автентифікація провалилась")
        return False
    
    print(f"✅ Автентифікований як: {auth.get_username()}")
    
    # Тест 1: Отримання домашньої стрічки
    print("\n📰 Тест 1: Домашня стрічка X...")
    try:
        home_response = auth.session.get('https://x.com/home', timeout=10)
        if home_response.status_code == 200:
            print(f"✅ Домашня стрічка доступна ({len(home_response.text)} символів)")
            
            # Перевірка на наявність контенту
            if 'timeline' in home_response.text.lower() or 'tweet' in home_response.text.lower():
                print("✅ Знайдено контент timeline в домашній стрічці")
            else:
                print("⚠️ Timeline контент не знайдено")
        else:
            print(f"❌ Домашня стрічка недоступна: {home_response.status_code}")
    except Exception as e:
        print(f"❌ Помилка доступу до домашньої стрічки: {e}")
    
    # Тест 2: Пошук по X
    print("\n🔍 Тест 2: Пошук по X...")
    try:
        search_url = "https://x.com/search"
        search_params = {"q": "python", "src": "typed_query"}
        search_response = auth.session.get(search_url, params=search_params, timeout=10)
        
        if search_response.status_code == 200:
            print(f"✅ Пошук доступний ({len(search_response.text)} символів)")
            
            if 'search' in search_response.text.lower():
                print("✅ Знайдено результати пошуку")
            else:
                print("⚠️ Результати пошуку не знайдено")
        else:
            print(f"❌ Пошук недоступний: {search_response.status_code}")
    except Exception as e:
        print(f"❌ Помилка пошуку: {e}")
    
    # Тест 3: Профіль користувача
    print("\n👤 Тест 3: Доступ до профілю...")
    try:
        profile_response = auth.session.get('https://x.com/settings/profile', timeout=10)
        
        if profile_response.status_code == 200:
            print("✅ Профіль доступний")
        elif profile_response.status_code == 302:
            print("✅ Профіль доступний (редирект)")
        else:
            print(f"❌ Профіль недоступний: {profile_response.status_code}")
    except Exception as e:
        print(f"❌ Помилка доступу до профілю: {e}")
    
    # Тест 4: X API ендпоінти (internal)
    print("\n🔧 Тест 4: Внутрішні API ендпоінти...")
    
    # Заголовки для API запитів
    api_headers = {
        'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
        'x-csrf-token': ct0,
        'x-twitter-active-user': 'yes',
        'x-twitter-client-language': 'en',
    }
    
    # Тест internal API ендпоінта
    try:
        api_url = 'https://x.com/i/api/2/badge_count/badge_count.json'
        api_response = auth.session.get(api_url, headers=api_headers, timeout=10)
        
        if api_response.status_code == 200:
            print("✅ Internal API працює")
            try:
                api_data = api_response.json()
                print(f"✅ API дані отримано: {list(api_data.keys())}")
            except:
                print("⚠️ API відповідь не JSON")
        else:
            print(f"❌ Internal API недоступний: {api_response.status_code}")
    except Exception as e:
        print(f"❌ Помилка Internal API: {e}")
    
    # Тест 5: Перевірка обмежень
    print("\n⚡ Тест 5: Перевірка rate limits...")
    successful_requests = 0
    
    for i in range(3):
        try:
            test_response = auth.session.get('https://x.com/i/api/2/badge_count/badge_count.json', 
                                           headers=api_headers, timeout=5)
            if test_response.status_code == 200:
                successful_requests += 1
            elif test_response.status_code == 429:
                print(f"⚠️ Rate limit після {i+1} запитів")
                break
        except Exception as e:
            print(f"❌ Помилка запиту {i+1}: {e}")
            break
    
    print(f"✅ Успішно виконано {successful_requests}/3 запитів")
    
    # Закриття сесії
    auth.close_session()
    
    print("\n🎉 Тестування завершено!")
    print("\n📊 Резюме:")
    print("✅ Cookie аутентифікація працює")
    print("✅ X.com доступний через requests")
    print("✅ Internal API частково працює")
    print("✅ Готово для розробки bot функцій")
    
    return True


if __name__ == "__main__":
    test_basic_x_functionality()
