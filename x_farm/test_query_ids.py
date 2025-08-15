#!/usr/bin/env python3
"""
Продвинутый тестер Query IDs с детальной диагностикой
"""

import json
import os
import requests
import time
from x_api import XApi, extract_tweet_id
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def load_account():
    """Загрузить данные аккаунта"""
    accounts_dir = "data/accounts"
    accounts = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
    
    if not accounts:
        print("❌ Аккаунты не найдены")
        return None
        
    account_file = os.path.join(accounts_dir, accounts[0])
    with open(account_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def test_like_endpoints():
    """Тестирование различных Query IDs для лайков"""
    print("🧪 ТЕСТИРОВАНИЕ QUERY IDS ДЛЯ ЛАЙКОВ")
    print("=" * 50)
    
    account_data = load_account()
    if not account_data:
        return
    
    # Различные Query IDs для лайков (найденные в разное время)
    like_query_ids = [
        'lI07N6Otwv1PhnEgXILM7A',  # Основной
        'aHz52KLkgqNvNjib6Y0pNQ',  # Альтернативный 1
        'C7WEElhPVJ8fFB7kQTrXVg',  # Альтернативный 2
        'uPGcOBN81J2F6x9Cb5UNcQ',  # Альтернативный 3
        'lI07N6Otwv1PhnEgXILM1A',  # Вариация 1
        'M8bj2UvJEg_BWdBnTfNsJQ',  # Новый вариант
    ]
    
    api = XApi(account_data)
    test_tweet_id = "1955765507778601006"  # Тестовый твит
    
    print(f"🎯 Тестируем твит: {test_tweet_id}")
    print()
    
    for i, query_id in enumerate(like_query_ids, 1):
        print(f"🧪 Тест {i}: {query_id}")
        
        # Подменяем Query ID в API
        original_id = api.query_ids.get('like', '')
        api.query_ids['like'] = query_id
        
        try:
            # Тестируем лайк
            result = test_like_with_details(api, test_tweet_id, query_id)
            
            if result:
                print(f"  ✅ РАБОТАЕТ! Query ID: {query_id}")
                
                # Сохраняем рабочий ID
                save_working_id('like', query_id)
                break
            else:
                print(f"  ❌ Не работает")
                
        except Exception as e:
            print(f"  ❌ Ошибка: {e}")
        
        # Восстанавливаем оригинальный ID
        api.query_ids['like'] = original_id
        
        print()
        time.sleep(2)  # Пауза между тестами

def test_like_with_details(api, tweet_id, query_id):
    """Детальное тестирование лайка"""
    
    url = f"https://x.com/i/api/graphql/{query_id}/FavoriteTweet"
    
    variables = {
        "tweet_id": tweet_id
    }
    
    payload = {
        'variables': variables,
        'features': {
            "responsive_web_graphql_exclude_directive_enabled": True,
            "verified_phone_label_enabled": False,
            "creator_subscriptions_tweet_preview_api_enabled": True,
            "responsive_web_graphql_timeline_navigation_enabled": True,
            "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False,
        }
    }
    
    try:
        response = api.session.post(url, json=payload, timeout=10)
        
        print(f"    📡 Статус: {response.status_code}")
        
        if response.status_code == 200:
            try:
                data = response.json()
                if 'data' in data:
                    print("    ✅ Успешный ответ с данными")
                    return True
                else:
                    print("    ⚠️ Ответ без данных")
                    print(f"    📄 Ответ: {str(data)[:200]}...")
                    return False
            except:
                print("    ⚠️ Ответ не JSON")
                return False
        elif response.status_code == 400:
            try:
                data = response.json()
                if 'errors' in data:
                    errors = data['errors']
                    print(f"    ⚠️ Ошибки API: {len(errors)}")
                    for error in errors[:2]:  # Показываем первые 2 ошибки
                        print(f"      - {error.get('message', 'Неизвестная ошибка')}")
                    
                    # Проверяем тип ошибок
                    error_codes = [e.get('code', 0) for e in errors]
                    if 64 in error_codes:  # Suspended account
                        print("    ❌ Аккаунт заблокирован")
                        return False
                    elif 366 in error_codes:  # Malformed variables
                        print("    ⚠️ Неверные параметры, но endpoint рабочий")
                        return True
                    elif any('not found' in str(e).lower() for e in errors):
                        print("    ⚠️ Твит не найден, но endpoint рабочий")
                        return True
                    else:
                        return False
                else:
                    print(f"    ❌ 400 без ошибок: {str(data)[:200]}...")
                    return False
            except:
                print("    ❌ 400 не JSON")
                return False
        elif response.status_code == 401:
            print("    ❌ Неавторизован (токены)")
            return False
        elif response.status_code == 403:
            print("    ❌ Доступ запрещен")
            return False
        elif response.status_code == 404:
            print("    ❌ Endpoint не найден")
            return False
        else:
            print(f"    ❌ Неожиданный статус: {response.status_code}")
            print(f"    📄 Ответ: {response.text[:200]}...")
            return False
            
    except Exception as e:
        print(f"    ❌ Исключение: {e}")
        return False

def save_working_id(operation, query_id):
    """Сохранить рабочий Query ID"""
    try:
        filename = "working_query_ids.json"
        
        # Загружаем существующие
        working_ids = {}
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                working_ids = json.load(f)
        
        # Добавляем новый
        working_ids[operation] = {
            'query_id': query_id,
            'tested': time.strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'working'
        }
        
        # Сохраняем
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(working_ids, f, indent=2, ensure_ascii=False)
        
        print(f"    💾 Сохранен в {filename}")
        
    except Exception as e:
        print(f"    ⚠️ Ошибка сохранения: {e}")

def test_retweet_endpoints():
    """Тестирование Query IDs для ретвитов"""
    print("\n🧪 ТЕСТИРОВАНИЕ QUERY IDS ДЛЯ РЕТВИТОВ")
    print("=" * 50)
    
    account_data = load_account()
    if not account_data:
        return
    
    retweet_query_ids = [
        'ojPdsZsimiJrUGLR1sjUtA',  # Основной
        'mFSb8Z-b5G1Qg2J4D6pSrQ',  # Альтернативный 1
        'Q3YGa8hG1J2F6x9Cb5UNcQ',  # Альтернативный 2
        'T2nWa1hG1J2F6x9Cb5UXcQ',  # Альтернативный 3
    ]
    
    api = XApi(account_data)
    test_tweet_id = "1955765507778601006"
    
    print(f"🎯 Тестируем твит: {test_tweet_id}")
    print()
    
    for i, query_id in enumerate(retweet_query_ids, 1):
        print(f"🧪 Тест {i}: {query_id}")
        
        original_id = api.query_ids.get('retweet', '')
        api.query_ids['retweet'] = query_id
        
        try:
            result = test_retweet_with_details(api, test_tweet_id, query_id)
            
            if result:
                print(f"  ✅ РАБОТАЕТ! Query ID: {query_id}")
                save_working_id('retweet', query_id)
                break
            else:
                print(f"  ❌ Не работает")
                
        except Exception as e:
            print(f"  ❌ Ошибка: {e}")
        
        api.query_ids['retweet'] = original_id
        print()
        time.sleep(2)

def test_retweet_with_details(api, tweet_id, query_id):
    """Детальное тестирование ретвита"""
    
    url = f"https://x.com/i/api/graphql/{query_id}/CreateRetweet"
    
    variables = {
        "tweet_id": tweet_id,
        "dark_request": False
    }
    
    payload = {
        'variables': variables,
        'features': {
            "responsive_web_graphql_exclude_directive_enabled": True,
            "verified_phone_label_enabled": False,
        }
    }
    
    try:
        response = api.session.post(url, json=payload, timeout=10)
        
        print(f"    📡 Статус: {response.status_code}")
        
        # Аналогично тестированию лайков
        if response.status_code == 200:
            try:
                data = response.json()
                if 'data' in data:
                    print("    ✅ Успешный ответ")
                    return True
                else:
                    print("    ⚠️ Ответ без данных")
                    return False
            except:
                print("    ⚠️ Ответ не JSON")
                return False
        elif response.status_code == 400:
            try:
                data = response.json()
                if 'errors' in data:
                    errors = data['errors']
                    print(f"    ⚠️ Ошибки API: {len(errors)}")
                    
                    error_codes = [e.get('code', 0) for e in errors]
                    if 366 in error_codes or any('not found' in str(e).lower() for e in errors):
                        print("    ⚠️ Endpoint работает, но параметры неверные")
                        return True
                    else:
                        return False
                else:
                    return False
            except:
                return False
        else:
            print(f"    ❌ Статус: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"    ❌ Исключение: {e}")
        return False

if __name__ == "__main__":
    print("🔍 ПРОДВИНУТЫЙ ТЕСТЕР QUERY IDS")
    print("=" * 60)
    
    print("Выберите тест:")
    print("1. 👍 Тестирование лайков")
    print("2. 🔄 Тестирование ретвитов")
    print("3. 🎯 Оба теста")
    
    choice = input("\nВыбор (1-3): ").strip()
    
    if choice == '1':
        test_like_endpoints()
    elif choice == '2':
        test_retweet_endpoints()
    elif choice == '3':
        test_like_endpoints()
        test_retweet_endpoints()
    else:
        print("❌ Неверный выбор")
    
    print("\n✅ Тестирование завершено!")
    if os.path.exists("working_query_ids.json"):
        print("💾 Рабочие ID сохранены в working_query_ids.json")
