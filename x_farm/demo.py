#!/usr/bin/env python3
"""
Швидке демо X Farm
"""
import os
import sys
import json

def create_demo_account():
    """Створення демо акаунта з реальними даними"""
    
    # Читаємо дані з основного проекту
    main_env_path = "../.env"
    
    if os.path.exists(main_env_path):
        with open(main_env_path, 'r', encoding='utf-8') as f:
            env_content = f.read()
        
        # Витягуємо токени
        ct0 = None
        auth_token = None
        
        for line in env_content.split('\n'):
            if line.startswith('TWITTER_CT0='):
                ct0 = line.split('=', 1)[1]
            elif line.startswith('TWITTER_AUTH_TOKEN='):
                auth_token = line.split('=', 1)[1]
        
        if ct0 and auth_token:
            demo_account = {
                "name": "demo_account",
                "ct0": ct0,
                "auth_token": auth_token,
                "personalization_id": "",
                "guest_id": "",
                "twid": "",
                "proxy": {
                    "host": "178.208.178.149",
                    "port": "53063",
                    "username": "RQQ6C0VF",
                    "password": "MZH4VXZU"
                },
                "settings": {
                    "max_likes_per_hour": 30,
                    "max_retweets_per_hour": 15,
                    "max_follows_per_hour": 10,
                    "delay_min": 3,
                    "delay_max": 8,
                    "active": True
                }
            }
            
            # Створюємо папку та файл
            os.makedirs("accounts", exist_ok=True)
            
            with open("accounts/demo_account.json", 'w', encoding='utf-8') as f:
                json.dump(demo_account, f, indent=2, ensure_ascii=False)
            
            print("✅ Демо акаунт створено з реальними токенами!")
            return True
        else:
            print("❌ Не знайдено токени в ../.env")
            return False
    else:
        print("❌ Файл ../.env не знайдено")
        return False

def quick_test():
    """Швидкий тест ферми"""
    
    print("🚀 ШВИДКЕ ДЕМО X FARM")
    print("=" * 30)
    
    # Створюємо демо акаунт
    if not create_demo_account():
        return
    
    # Імпортуємо та тестуємо
    try:
        from account_manager import AccountManager
        from x_farm import XFarm
        
        print("\n🔍 Тестування акаунтів...")
        manager = AccountManager()
        manager.test_all_accounts()
        
        print("\n🎯 Ініціалізація ферми...")
        farm = XFarm()
        
        if farm.initialize():
            print("✅ Ферма готова до роботи!")
            
            # Демо дії
            print("\n🧪 ДЕМО ТЕСТ:")
            
            # Тест пошуку
            print("🔍 Тест пошуку твітів...")
            tweet_ids = farm.search_and_interact("#bitcoin", "view", 3)
            
            if tweet_ids:
                print(f"✅ Знайдено {len(tweet_ids)} твітів")
                
                # Тест лайків
                print("👍 Тест лайків...")
                farm.like_tweets(tweet_ids[:2])
                
                print("🎉 Демо завершено успішно!")
            else:
                print("⚠️ Твіти не знайдено для демо")
            
            farm.print_stats()
            
        else:
            print("❌ Помилка ініціалізації ферми")
            
    except ImportError as e:
        print(f"❌ Помилка імпорту: {e}")
        print("💡 Переконайтеся що всі файли створені")
    except Exception as e:
        print(f"❌ Помилка: {e}")

if __name__ == "__main__":
    quick_test()
