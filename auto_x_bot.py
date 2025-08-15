#!/usr/bin/env python3
"""
Автоматичний X бот з повною інтеграцією
"""
import os
import json
import time
import random
import requests
from datetime import datetime
from dotenv import load_dotenv

class AutoXBot:
    """Автоматичний бот для X з повною функціональністю"""
    
    def __init__(self):
        self.session = None
        self.api_config = None
        self.setup_complete = False
        
    def setup(self):
        """Повне налаштування бота"""
        
        print("🤖 АВТОМАТИЧНИЙ X БОТ")
        print("=" * 30)
        
        # Завантаження конфігурації
        load_dotenv()
        
        # Перевірка API конфігурації
        if not os.path.exists('api_headers.json'):
            print("⚠️ API конфігурація відсутня")
            print("🔄 Автоматичне створення...")
            
            from enhanced_api import EnhancedAPIExtractor
            extractor = EnhancedAPIExtractor()
            
            if not extractor.run_enhanced_extraction():
                print("❌ Помилка створення конфігурації")
                return False
        
        # Завантаження API конфігурації
        with open('api_headers.json', 'r', encoding='utf-8') as f:
            self.api_config = json.load(f)
        
        print(f"✅ API конфігурація: {self.api_config.get('method', 'невідомо')}")
        
        # Налаштування сесії
        self.session = requests.Session()
        
        # Cookies
        cookies = {
            'ct0': os.getenv('TWITTER_CT0'),
            'auth_token': os.getenv('TWITTER_AUTH_TOKEN'),
            'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID', ''),
            'guest_id': os.getenv('TWITTER_GUEST_ID', ''),
            'twid': os.getenv('TWITTER_TWID', ''),
        }
        self.session.cookies.update(cookies)
        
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
            
            self.session.proxies.update({
                'http': proxy_url,
                'https': proxy_url
            })
            print(f"🔄 Проксі: {proxy_host}:{proxy_port}")
        
        self.session.verify = False
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        print("✅ Бот налаштований")
        self.setup_complete = True
        return True
    
    def post_tweet(self, text):
        """Публікація твіту"""
        
        if not self.setup_complete:
            print("❌ Бот не налаштований")
            return False
        
        # Підготовка даних
        variables = self.api_config['variables_template'].copy()
        variables['tweet_text'] = text
        
        payload = {
            'variables': variables,
            'features': self.api_config['features']
        }
        
        try:
            response = self.session.post(
                self.api_config['url'],
                headers=self.api_config['headers'],
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"✅ Твіт опублікований: {text[:50]}...")
                
                try:
                    data = response.json()
                    if 'data' in data and 'create_tweet' in data['data']:
                        tweet_id = data['data']['create_tweet']['tweet_results']['result']['rest_id']
                        print(f"🔗 https://x.com/i/web/status/{tweet_id}")
                        return tweet_id
                except:
                    pass
                return True
            else:
                print(f"❌ Помилка публікації: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Помилка: {e}")
            return False
    
    def generate_content(self):
        """Генерація контенту для постів"""
        
        templates = [
            "🤖 Автоматичний пост #{} - бот працює!",
            "🚀 Bot Status: Active at {} #AutoBot",
            "⚡ Automated post #{} - система працює!",
            "🔥 X Bot активний! Пост #{} о {}",
            "💪 Automatic posting #{} - все працює!",
            "🎯 Bot test #{} at {} - success!",
            "🌟 Автопост #{} від бота о {}",
            "🔄 Система активна! Пост #{} - {}",
        ]
        
        current_time = datetime.now().strftime("%H:%M")
        post_number = random.randint(1000, 9999)
        
        template = random.choice(templates)
        
        if template.count('{}') == 2:
            return template.format(post_number, current_time)
        else:
            return template.format(post_number)
    
    def run_auto_posting(self, count=3, delay=60):
        """Автоматична публікація постів"""
        
        print(f"\n🚀 АВТОМАТИЧНА ПУБЛІКАЦІЯ: {count} постів")
        print(f"⏰ Інтервал: {delay} секунд")
        print("-" * 40)
        
        success_count = 0
        
        for i in range(count):
            print(f"\n📝 Пост {i+1}/{count}")
            
            # Генерація контенту
            content = self.generate_content()
            
            # Публікація
            if self.post_tweet(content):
                success_count += 1
                print("✅ Успішно!")
            else:
                print("❌ Помилка публікації")
            
            # Пауза між постами (крім останнього)
            if i < count - 1:
                print(f"⏳ Очікування {delay} секунд...")
                time.sleep(delay)
        
        # Результати
        print(f"\n📊 РЕЗУЛЬТАТИ:")
        print(f"✅ Успішно: {success_count}/{count}")
        print(f"📈 Відсоток: {(success_count/count)*100:.1f}%")
        
        if success_count == count:
            print("🎉 Всі пости опубліковані успішно!")
        elif success_count > 0:
            print("⚠️ Частковий успіх")
        else:
            print("❌ Всі пости не вдалися")
        
        return success_count
    
    def demo_mode(self):
        """Демонстраційний режим"""
        
        print("\n🎭 ДЕМОНСТРАЦІЙНИЙ РЕЖИМ")
        print("=" * 35)
        
        # Тест підключення
        print("1️⃣ Тест підключення...")
        test_content = f"🧪 Тест підключення {datetime.now().strftime('%H:%M:%S')}"
        
        if self.post_tweet(test_content):
            print("✅ Підключення працює!")
        else:
            print("❌ Проблема з підключенням")
            return
        
        # Пауза
        print("\n⏳ Пауза 30 секунд...")
        time.sleep(30)
        
        # Серія постів
        print("\n2️⃣ Серія автоматичних постів...")
        self.run_auto_posting(count=3, delay=45)
        
        print("\n🎉 ДЕМОНСТРАЦІЯ ЗАВЕРШЕНА!")

def main():
    """Головна функція"""
    
    bot = AutoXBot()
    
    try:
        # Налаштування
        if not bot.setup():
            print("❌ Помилка налаштування бота")
            return
        
        # Меню
        print("\n🎮 РЕЖИМИ РОБОТИ:")
        print("1. Демонстраційний режим (рекомендовано)")
        print("2. Одиночний пост")
        print("3. Автоматична серія постів")
        print("4. Тест API")
        
        choice = input("\n💡 Оберіть режим (1-4): ").strip()
        
        if choice == "1":
            bot.demo_mode()
            
        elif choice == "2":
            text = input("📝 Введіть текст поста: ")
            if text:
                bot.post_tweet(text)
            else:
                print("❌ Порожній текст")
                
        elif choice == "3":
            try:
                count = int(input("📊 Кількість постів (1-10): "))
                delay = int(input("⏰ Затримка в секундах (30-300): "))
                
                if 1 <= count <= 10 and 30 <= delay <= 300:
                    bot.run_auto_posting(count, delay)
                else:
                    print("❌ Невірні параметри")
            except ValueError:
                print("❌ Введіть числа")
                
        elif choice == "4":
            test_text = f"🧪 API тест {datetime.now().strftime('%H:%M:%S')}"
            bot.post_tweet(test_text)
            
        else:
            print("❌ Невірний вибір")
            
    except KeyboardInterrupt:
        print("\n\n⏹️ Зупинено користувачем")
    except Exception as e:
        print(f"\n❌ Помилка: {e}")

if __name__ == "__main__":
    main()
