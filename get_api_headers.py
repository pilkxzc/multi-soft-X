#!/usr/bin/env python3
"""
Інструкція для отримання X API заголовків для публікації постів
"""

def print_instructions():
    """Детальна інструкція для користувача"""
    
    print("🔧 ІНСТРУКЦІЯ: Отримання X API заголовків для публікації")
    print("=" * 70)
    
    print("\n📋 ЩО ПОТРІБНО ЗРОБИТИ:")
    print("1. Відкрити браузер та увійти в X.com")
    print("2. Перейти на https://x.com/compose/tweet")
    print("3. Відкрити Developer Tools (F12)")
    print("4. Перейти на вкладку Network")
    print("5. Написати тестовий пост та натиснути 'Post'")
    print("6. Знайти запит CreateTweet або statuses/update")
    print("7. Скопіювати заголовки та дані")
    
    print("\n🎯 ЩО ШУКАТИ В NETWORK TAB:")
    print("- Назва запиту: 'CreateTweet' або 'update.json'")
    print("- Метод: POST")
    print("- Статус: 200 (успішно)")
    
    print("\n📄 ПОТРІБНІ ЗАГОЛОВКИ:")
    headers_needed = [
        "authorization",
        "x-csrf-token", 
        "x-client-transaction-id",
        "x-twitter-auth-type",
        "x-twitter-client-language",
        "x-twitter-active-user",
        "content-type"
    ]
    
    for header in headers_needed:
        print(f"   • {header}")
    
    print("\n📊 ПОТРІБНІ ДАНІ (Request Payload):")
    print("   • variables (JSON об'єкт)")
    print("   • features (JSON об'єкт)")
    print("   • queryId (рядок)")
    
    print("\n🔍 ДЕТАЛЬНІ КРОКИ:")
    print("\n1️⃣ ВІДКРИТИ DEVELOPER TOOLS:")
    print("   - Натисніть F12 у браузері")
    print("   - Перейдіть на вкладку 'Network'")
    print("   - Поставте фільтр 'Fetch/XHR'")
    
    print("\n2️⃣ НАПИСАТИ ТЕСТОВИЙ ПОСТ:")
    print("   - Перейдіть на https://x.com/compose/tweet")
    print("   - Напишіть: 'Test post for API headers 🤖'")
    print("   - НЕ публікуйте поки що!")
    
    print("\n3️⃣ ПУБЛІКУВАТИ ТА ПЕРЕХОПИТИ ЗАПИТ:")
    print("   - Натисніть 'Post'")
    print("   - Швидко перейдіть до Network tab")
    print("   - Знайдіть запит з назвою 'CreateTweet'")
    
    print("\n4️⃣ СКОПІЮВАТИ ДАНІ:")
    print("   - Клікніть на запит CreateTweet")
    print("   - Перейдіть на вкладку 'Headers'")
    print("   - Скопіюйте всі заголовки Request Headers")
    print("   - Перейдіть на 'Payload' та скопіюйте JSON")
    
    print("\n📝 ПРИКЛАД ЯК ВИГЛЯДАЄ CreateTweet ЗАПИТ:")
    print("URL: https://x.com/i/api/graphql/[QUERY_ID]/CreateTweet")
    print("Method: POST")
    print("Content-Type: application/json")
    
    print("\n🎯 ПІСЛЯ ОТРИМАННЯ ДАНИХ:")
    print("Створіть файл 'api_headers.json' з такою структурою:")
    
    example_structure = '''
{
    "headers": {
        "authorization": "Bearer AAAA...",
        "x-csrf-token": "ваш_csrf_токен",
        "x-client-transaction-id": "...",
        "x-twitter-auth-type": "OAuth2Session",
        "x-twitter-client-language": "en",
        "x-twitter-active-user": "yes",
        "content-type": "application/json"
    },
    "queryId": "знайдений_query_id",
    "variables_template": {
        "tweet_text": "ТЕКСТ_ПОСТУ",
        "dark_request": false,
        "media": {"media_entities": [], "possibly_sensitive": false},
        "semantic_annotation_ids": []
    },
    "features": {
        "знайдені_features": "значення"
    }
}
'''
    
    print(example_structure)
    
    print("\n⚠️ ВАЖЛИВО:")
    print("• Query ID змінюється періодично")
    print("• CSRF токен має збігатися з cookies")
    print("• Authorization Bearer може оновлюватися")
    print("• Тестуйте на простих постах спочатку")
    
    print("\n✅ ПІСЛЯ СТВОРЕННЯ api_headers.json:")
    print("Запустіть: python test_api_posting.py")

def create_test_script():
    """Створення тестового скрипту для API публікації"""
    
    script_content = '''#!/usr/bin/env python3
"""
Тест публікації через X API з отриманими заголовками
"""
import os
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

def load_api_config():
    """Завантаження API конфігурації"""
    try:
        with open('api_headers.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ Файл api_headers.json не знайдено!")
        print("💡 Спочатку виконайте інструкції з get_api_headers.py")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Помилка JSON в api_headers.json: {e}")
        return None

def test_api_posting():
    """Тест публікації через API"""
    
    load_dotenv()
    
    print("🚀 ТЕСТ ПУБЛІКАЦІЇ ЧЕРЕЗ X API")
    print("=" * 40)
    
    # Завантаження API конфігурації
    api_config = load_api_config()
    if not api_config:
        return False
    
    # Налаштування сесії
    session = requests.Session()
    
    # Cookies
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    session.cookies.update({
        'ct0': ct0,
        'auth_token': auth_token,
        'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID', ''),
        'guest_id': os.getenv('TWITTER_GUEST_ID', ''),
        'twid': os.getenv('TWITTER_TWID', ''),
    })
    
    # Проксі
    proxy_host = os.getenv('PROXY_HOST')
    proxy_port = os.getenv('PROXY_PORT')
    proxy_username = os.getenv('PROXY_USERNAME')
    proxy_password = os.getenv('PROXY_PASSWORD')
    
    if proxy_host and proxy_port:
        if proxy_username and proxy_password:
            proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
        else:
            proxy_url = f"http://{proxy_host}:{proxy_port}"
        
        session.proxies.update({
            'http': proxy_url,
            'https': proxy_url
        })
        print(f"🔄 Проксі: {proxy_host}:{proxy_port}")
    
    session.verify = False
    
    # Підготовка даних для публікації
    test_text = f"🤖 API Test {datetime.now().strftime('%H:%M:%S')} - автоматична публікація працює! #BotTest"
    
    # Заголовки з api_config
    headers = api_config['headers'].copy()
    headers['x-csrf-token'] = ct0  # Оновлюємо CSRF токен
    
    # Дані для твіту
    variables = api_config['variables_template'].copy()
    variables['tweet_text'] = test_text
    
    payload = {
        'variables': variables,
        'features': api_config['features']
    }
    
    # URL з query ID
    query_id = api_config['queryId']
    url = f"https://x.com/i/api/graphql/{query_id}/CreateTweet"
    
    print(f"📝 Публікація: {test_text}")
    print(f"🔗 URL: {url}")
    
    try:
        response = session.post(url, headers=headers, json=payload, timeout=30)
        
        print(f"📡 Статус відповіді: {response.status_code}")
        
        if response.status_code == 200:
            try:
                response_data = response.json()
                print("🎉 УСПІХ! Пост опублікований!")
                
                # Спроба знайти URL посту
                if 'data' in response_data:
                    tweet_data = response_data['data']
                    if 'create_tweet' in tweet_data and 'tweet_results' in tweet_data['create_tweet']:
                        tweet_result = tweet_data['create_tweet']['tweet_results']['result']
                        if 'rest_id' in tweet_result:
                            tweet_id = tweet_result['rest_id']
                            username = "zlyva_xzz"  # Ваш username
                            tweet_url = f"https://x.com/{username}/status/{tweet_id}"
                            print(f"🔗 URL посту: {tweet_url}")
                
                print(f"📊 Відповідь сервера: {json.dumps(response_data, indent=2)[:500]}...")
                return True
                
            except json.JSONDecodeError:
                print("🎉 УСПІХ! Пост опублікований (відповідь не JSON)")
                return True
                
        elif response.status_code == 403:
            print("❌ 403 Forbidden - перевірте заголовки та CSRF токен")
            try:
                error_data = response.json()
                print(f"📄 Помилка: {error_data}")
            except:
                print(f"📄 Текст помилки: {response.text[:300]}")
                
        elif response.status_code == 400:
            print("❌ 400 Bad Request - неправильний формат даних")
            try:
                error_data = response.json()
                print(f"📄 Помилка: {error_data}")
            except:
                print(f"📄 Текст помилки: {response.text[:300]}")
                
        else:
            print(f"❌ Неочікуваний статус: {response.status_code}")
            print(f"📄 Відповідь: {response.text[:300]}")
        
        return False
        
    except Exception as e:
        print(f"❌ Помилка запиту: {e}")
        return False

if __name__ == "__main__":
    test_api_posting()
"""
    
    with open('test_api_posting.py', 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    print("✅ Створено test_api_posting.py")

if __name__ == "__main__":
    print_instructions()
    print("\n" + "="*70)
    create_test_script()
    
    print("\n🎯 НАСТУПНІ КРОКИ:")
    print("1. Виконайте інструкції вище")
    print("2. Створіть файл api_headers.json")
    print("3. Запустіть: python test_api_posting.py")
    print("4. Перевірте результат публікації")
