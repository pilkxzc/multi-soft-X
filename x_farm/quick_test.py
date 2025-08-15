#!/usr/bin/env python3
"""
Быстрый тест API исправлений
"""

# Тест функции извлечения ID
def test_extract_tweet_id():
    from x_api import extract_tweet_id
    
    test_cases = [
        "1955765507778601006",  # Уже ID
        "https://x.com/megymin_xz/status/1955765507778601006",  # Full URL
        "https://twitter.com/user/status/1955765507778601006",  # Twitter URL
        "/status/1955765507778601006",  # Partial URL
        "invalid",  # Invalid
    ]
    
    expected = [
        "1955765507778601006",
        "1955765507778601006", 
        "1955765507778601006",
        "1955765507778601006",
        "",
    ]
    
    print("🧪 ТЕСТ ИЗВЛЕЧЕНИЯ ID ТВИТОВ")
    print("=" * 40)
    
    for i, (test_input, expected_output) in enumerate(zip(test_cases, expected)):
        result = extract_tweet_id(test_input)
        status = "✅" if result == expected_output else "❌"
        print(f"{status} {i+1}. '{test_input}' -> '{result}' (ожидалось: '{expected_output}')")
    
    print("\n✅ Тест извлечения ID завершен")

# Тест импортов
def test_imports():
    print("\n🔍 ТЕСТ ИМПОРТОВ")
    print("=" * 20)
    
    try:
        from x_api import XApi
        print("✅ XApi импорт успешен")
        
        from account_manager import AccountManager  
        print("✅ AccountManager импорт успешен")
        
        from x_farm import XFarm
        print("✅ XFarm импорт успешен")
        
        print("✅ Все импорты работают!")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка импорта: {e}")
        return False

if __name__ == "__main__":
    print("🚀 БЫСТРЫЙ ТЕСТ ИСПРАВЛЕНИЙ")
    print("=" * 50)
    
    # Тест извлечения ID
    test_extract_tweet_id()
    
    # Тест импортов
    imports_ok = test_imports()
    
    if imports_ok:
        print("\n🎯 СИСТЕМА ГОТОВА К РАБОТЕ!")
        print("💡 Запустите: python farm_controller.py")
    else:
        print("\n❌ Есть проблемы с импортами")
        print("💡 Проверьте файлы")
