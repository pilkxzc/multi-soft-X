#!/usr/bin/env python3
"""
Швидке створення конфігурації API з отриманими даними
"""
import json

# Отримані дані від користувача
QUERY_ID = "mGOM24dT4fPg08ByvrpP2A"
API_URL = f"https://x.com/i/api/graphql/{QUERY_ID}/CreateTweet"

print("🎯 ЗНАЙДЕНО API ЕНДПОІНТ ДЛЯ ПУБЛІКАЦІЇ!")
print("=" * 50)
print(f"URL: {API_URL}")
print(f"Query ID: {QUERY_ID}")
print(f"Method: POST")

print("\n📋 ТЕПЕР ПОТРІБНО ОТРИМАТИ:")
print("1. Request Headers (всі заголовки)")
print("2. Request Payload (JSON дані)")

print("\n🔧 ІНСТРУКЦІЯ:")
print("1. У Network tab знайдіть запит CreateTweet")
print("2. Клікніть на нього")
print("3. Скопіюйте ВСІ Request Headers")
print("4. Скопіюйте Request Payload")
print("5. Запустіть цей скрипт для обробки")

print("\n" + "="*50)

def collect_data_interactively():
    """Збір даних від користувача"""
    
    print("\n📥 ВСТАВТЕ REQUEST HEADERS:")
    print("(Скопіюйте з Developer Tools → Headers → Request Headers)")
    print("Закінчіть вводом пустого рядка:")
    
    headers_lines = []
    while True:
        line = input()
        if line.strip() == "":
            break
        headers_lines.append(line)
    
    print("\n📥 ВСТАВТЕ REQUEST PAYLOAD:")
    print("(Скопіюйте з Developer Tools → Payload)")
    print("Закінчіть вводом пустого рядка:")
    
    payload_lines = []
    while True:
        line = input()
        if line.strip() == "":
            break
        payload_lines.append(line)
    
    # Обробка заголовків
    headers = {}
    for line in headers_lines:
        if ':' in line:
            key, value = line.split(':', 1)
            key = key.strip().lower()
            value = value.strip()
            
            # Важливі заголовки для X API
            important_headers = [
                'authorization', 'x-csrf-token', 'x-client-transaction-id',
                'x-twitter-auth-type', 'x-twitter-client-language', 
                'x-twitter-active-user', 'content-type', 'referer', 'origin'
            ]
            
            if key in important_headers:
                headers[key] = value
    
    # Обробка payload
    payload_text = '\n'.join(payload_lines)
    try:
        payload_data = json.loads(payload_text)
    except:
        print("⚠️ Не вдалося розпарсити payload як JSON")
        payload_data = {}
    
    # Створення конфігурації
    api_config = {
        "queryId": QUERY_ID,
        "url": API_URL,
        "headers": headers,
        "variables_template": payload_data.get('variables', {}),
        "features": payload_data.get('features', {}),
        "created": "2025-08-15"
    }
    
    # Збереження
    with open('api_headers.json', 'w', encoding='utf-8') as f:
        json.dump(api_config, f, indent=2, ensure_ascii=False)
    
    print("\n✅ ГОТОВО!")
    print("📄 Створено api_headers.json")
    print(f"🔧 Знайдено заголовків: {len(headers)}")
    print(f"🆔 Query ID: {QUERY_ID}")
    
    print("\n📊 ЗНАЙДЕНІ ЗАГОЛОВКИ:")
    for key, value in headers.items():
        print(f"   {key}: {value[:50]}{'...' if len(value) > 50 else ''}")
    
    print(f"\n🚀 Тепер запустіть: python test_api_posting.py")
    
    return True

def create_template():
    """Створення шаблону якщо немає даних"""
    
    template = {
        "queryId": QUERY_ID,
        "url": API_URL,
        "headers": {
            "authorization": "Bearer ПОТРІБНО_ВСТАВИТИ",
            "x-csrf-token": "БУДЕ_АВТОМАТИЧНО_ЗАМІНЕНО",
            "x-client-transaction-id": "ПОТРІБНО_ВСТАВИТИ", 
            "x-twitter-auth-type": "OAuth2Session",
            "x-twitter-client-language": "en",
            "x-twitter-active-user": "yes",
            "content-type": "application/json",
            "referer": "https://x.com/compose/tweet",
            "origin": "https://x.com"
        },
        "variables_template": {
            "tweet_text": "ТЕКСТ_БУДЕ_ЗАМІНЕНО",
            "dark_request": False,
            "media": {
                "media_entities": [],
                "possibly_sensitive": False
            },
            "semantic_annotation_ids": []
        },
        "features": {
            "ПОТРІБНО_ВСТАВИТИ_З_PAYLOAD": True
        },
        "created": "2025-08-15"
    }
    
    with open('api_headers_template.json', 'w', encoding='utf-8') as f:
        json.dump(template, f, indent=2, ensure_ascii=False)
    
    print("✅ Створено api_headers_template.json")
    print("📝 Відредагуйте його та перейменуйте в api_headers.json")

if __name__ == "__main__":
    print("🔧 ОБРОБКА X API ДАНИХ")
    print("=" * 30)
    print("Оберіть опцію:")
    print("1. Ввести дані зараз (рекомендовано)")
    print("2. Створити шаблон для ручного заповнення")
    
    choice = input("\nВаш вибір (1 або 2): ").strip()
    
    if choice == "1":
        collect_data_interactively()
    elif choice == "2":
        create_template()
    else:
        print("❌ Неправильний вибір")
        create_template()
