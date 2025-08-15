#!/usr/bin/env python3
"""
Парсер для автоматичного витягування X API заголовків з Network tab
"""
import json
import re

def parse_headers_from_text():
    """Інтерактивний парсер заголовків"""
    
    print("🔧 ПАРСЕР X API ЗАГОЛОВКІВ")
    print("=" * 40)
    print("📋 Інструкція:")
    print("1. Скопіюйте всі Request Headers з Network tab")
    print("2. Вставте їх нижче та натисніть Enter двічі")
    print("3. Скопіюйте Request Payload")
    print("4. Вставте його та натисніть Enter двічі")
    print("\n" + "="*40)
    
    # Збирання заголовків
    print("\n📥 Вставте Request Headers (закінчіть двома Enter):")
    headers_text = ""
    empty_lines = 0
    
    while empty_lines < 2:
        line = input()
        if line.strip() == "":
            empty_lines += 1
        else:
            empty_lines = 0
            headers_text += line + "\n"
    
    # Збирання payload
    print("\n📥 Вставте Request Payload (закінчіть двома Enter):")
    payload_text = ""
    empty_lines = 0
    
    while empty_lines < 2:
        line = input()
        if line.strip() == "":
            empty_lines += 1
        else:
            empty_lines = 0
            payload_text += line + "\n"
    
    # Парсинг заголовків
    headers = {}
    
    # Патерни для заголовків
    header_patterns = [
        r'(\w+(?:-\w+)*)\s*:\s*(.+)',  # standard-header: value
        r'"(\w+(?:-\w+)*)"\s*:\s*"([^"]*)"',  # "header": "value"
        r'(\w+(?:-\w+)*)\s*=\s*(.+)',  # header=value
    ]
    
    for line in headers_text.split('\n'):
        line = line.strip()
        if not line:
            continue
            
        for pattern in header_patterns:
            match = re.match(pattern, line, re.IGNORECASE)
            if match:
                key, value = match.groups()
                key = key.lower().strip()
                value = value.strip().strip('"').strip("'")
                
                # Фільтруємо потрібні заголовки
                important_headers = [
                    'authorization', 'x-csrf-token', 'x-client-transaction-id',
                    'x-twitter-auth-type', 'x-twitter-client-language', 
                    'x-twitter-active-user', 'content-type', 'referer',
                    'origin', 'user-agent'
                ]
                
                if key in important_headers:
                    headers[key] = value
                break
    
    # Парсинг payload
    payload_data = {}
    query_id = ""
    
    try:
        # Спроба парсити як JSON
        if payload_text.strip().startswith('{'):
            payload_data = json.loads(payload_text.strip())
        else:
            # Пошук JSON в тексті
            json_match = re.search(r'\{.*\}', payload_text, re.DOTALL)
            if json_match:
                payload_data = json.loads(json_match.group())
    except json.JSONDecodeError:
        print("⚠️ Не вдалося розпарсити payload як JSON")
    
    # Витягування query ID з URL (якщо є)
    url_match = re.search(r'/graphql/([a-zA-Z0-9_-]+)/CreateTweet', headers_text + payload_text)
    if url_match:
        query_id = url_match.group(1)
    
    # Створення конфігурації
    api_config = {
        "headers": headers,
        "queryId": query_id,
        "variables_template": payload_data.get('variables', {}),
        "features": payload_data.get('features', {})
    }
    
    # Збереження в файл
    with open('api_headers.json', 'w', encoding='utf-8') as f:
        json.dump(api_config, f, indent=2, ensure_ascii=False)
    
    print("\n✅ ГОТОВО!")
    print(f"📄 Створено api_headers.json")
    print(f"🔧 Знайдено заголовків: {len(headers)}")
    print(f"🆔 Query ID: {query_id or 'не знайдено'}")
    
    # Показати результат
    print("\n📊 ЗНАЙДЕНІ ЗАГОЛОВКИ:")
    for key, value in headers.items():
        print(f"   {key}: {value[:50]}{'...' if len(value) > 50 else ''}")
    
    if query_id:
        print(f"\n🎯 Query ID: {query_id}")
    else:
        print("\n⚠️ Query ID не знайдено - шукайте в URL запиту")
    
    print("\n🚀 Тепер запустіть: python test_api_posting.py")

def create_manual_template():
    """Створення шаблону для ручного заповнення"""
    
    template = {
        "headers": {
            "authorization": "Bearer ВСТАВТЕ_СЮДИ",
            "x-csrf-token": "БУДЕ_АВТОМАТИЧНО_ЗАМІНЕНО", 
            "x-client-transaction-id": "ВСТАВТЕ_СЮДИ",
            "x-twitter-auth-type": "OAuth2Session",
            "x-twitter-client-language": "en",
            "x-twitter-active-user": "yes",
            "content-type": "application/json",
            "referer": "https://x.com/compose/tweet",
            "origin": "https://x.com"
        },
        "queryId": "ВСТАВТЕ_QUERY_ID_З_URL",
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
            "ВСТАВТЕ_FEATURES_З_PAYLOAD": True
        }
    }
    
    with open('api_headers_template.json', 'w', encoding='utf-8') as f:
        json.dump(template, f, indent=2, ensure_ascii=False)
    
    print("✅ Створено api_headers_template.json для ручного заповнення")

if __name__ == "__main__":
    print("🔧 X API HEADERS ПАРСЕР")
    print("=" * 30)
    print("Оберіть опцію:")
    print("1. Автоматичний парсинг (рекомендовано)")
    print("2. Створити шаблон для ручного заповнення")
    
    choice = input("\nВаш вибір (1 або 2): ").strip()
    
    if choice == "1":
        parse_headers_from_text()
    elif choice == "2":
        create_manual_template()
        print("\nРедагуйте api_headers_template.json та перейменуйте в api_headers.json")
    else:
        print("❌ Неправильний вибір")
