#!/usr/bin/env python3
"""
Простий гід для отримання X API заголовків
"""

print("🔧 ІНСТРУКЦІЯ: Отримання X API заголовків для публікації")
print("=" * 70)

print("\n📋 ЩО ПОТРІБНО ЗРОБИТИ:")
print("1. Відкрити браузер та увійти в X.com як @zlyva_xzz")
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
print("Запустіть: python parse_api_headers.py")
print("Вставте скопійовані дані та створіть api_headers.json")

print("\n⚠️ ВАЖЛИВО:")
print("• Query ID змінюється періодично")
print("• CSRF токен має збігатися з cookies")
print("• Authorization Bearer може оновлюватися")
print("• Тестуйте на простих постах спочатку")

print("\n✅ ПІСЛЯ СТВОРЕННЯ api_headers.json:")
print("Запустіть: python test_api_posting.py")

print("\n🎯 НАСТУПНІ КРОКИ:")
print("1. Виконайте інструкції вище")
print("2. Запустіть: python parse_api_headers.py")
print("3. Створіть файл api_headers.json")
print("4. Запустіть: python test_api_posting.py")
print("5. Перевірте результат публікації")
