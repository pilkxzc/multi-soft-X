#!/usr/bin/env python3
"""
Автоматичний бот для публікації часу в різних часових поясах
"""
import os
import json
import time
import random
import requests
from datetime import datetime
import pytz
from dotenv import load_dotenv

class TimezoneBot:
    """Бот для автоматичної публікації часу"""
    
    def __init__(self):
        self.session = None
        self.api_config = None
        self.setup_complete = False
        
        # Популярні часові пояси
        self.timezones = {
            'Київ': 'Europe/Kiev',
            'Москва': 'Europe/Moscow', 
            'Лондон': 'Europe/London',
            'Нью-Йорк': 'America/New_York',
            'Лос-Анджелес': 'America/Los_Angeles',
            'Токіо': 'Asia/Tokyo',
            'Сідней': 'Australia/Sydney',
            'Дубай': 'Asia/Dubai',
            'Берлін': 'Europe/Berlin',
            'Париж': 'Europe/Paris'
        }
        
        # Емодзі для різних міст
        self.city_emojis = {
            'Київ': '🇺🇦',
            'Москва': '🇷🇺',
            'Лондон': '🇬🇧', 
            'Нью-Йорк': '🇺🇸',
            'Лос-Анджелес': '🌴',
            'Токіо': '🇯🇵',
            'Сідней': '🇦🇺',
            'Дубай': '🇦🇪',
            'Берлін': '🇩🇪',
            'Париж': '🇫🇷'
        }
        
    def setup(self):
        """Налаштування бота"""
        
        print("🕐 TIMEZONE BOT - АВТОМАТИЧНА ПУБЛІКАЦІЯ ЧАСУ")
        print("=" * 55)
        
        # Завантаження конфігурації
        load_dotenv()
        
        # Перевірка API конфігурації
        if not os.path.exists('api_headers.json'):
            print("⚠️ API конфігурація відсутня")
            print("🔄 Використання існуючої конфігурації...")
            
            # Якщо немає конфігурації, створимо базову
            self.create_basic_config()
        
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
        
        print("✅ Timezone Bot налаштований")
        self.setup_complete = True
        return True
    
    def create_basic_config(self):
        """Створення базової API конфігурації якщо відсутня"""
        
        basic_config = {
            "queryId": "mGOM24dT4fPg08ByvrpP2A",
            "url": "https://x.com/i/api/graphql/mGOM24dT4fPg08ByvrpP2A/CreateTweet",
            "headers": {
                "authorization": "Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA",
                "x-csrf-token": os.getenv('TWITTER_CT0'),
                "content-type": "application/json",
                "x-twitter-auth-type": "OAuth2Session"
            },
            "variables_template": {
                "tweet_text": "ТЕКСТ_БУДЕ_ЗАМІНЕНО",
                "dark_request": False,
                "media": {"media_entities": [], "possibly_sensitive": False}
            },
            "features": {},
            "method": "basic_for_timezone_bot"
        }
        
        with open('api_headers.json', 'w', encoding='utf-8') as f:
            json.dump(basic_config, f, indent=2, ensure_ascii=False)
    
    def get_current_times(self):
        """Отримання поточного часу в різних часових поясах"""
        
        times = {}
        
        for city, timezone in self.timezones.items():
            try:
                tz = pytz.timezone(timezone)
                current_time = datetime.now(tz)
                times[city] = current_time.strftime('%H:%M:%S')
            except Exception as e:
                print(f"⚠️ Помилка часу для {city}: {e}")
                times[city] = "??:??:??"
        
        return times
    
    def generate_time_post(self):
        """Генерація поста з часом"""
        
        times = self.get_current_times()
        
        # Шаблони постів
        templates = [
            "🕐 Поточний час у світі:\n{times}\n#WorldTime #Clock",
            "⏰ Зараз у різних містах:\n{times}\n#TimeZones #Global",
            "🌍 Час по планеті:\n{times}\n#WorldClock #Time",
            "⌚ Міжнародний час:\n{times}\n#International #Clock",
            "🕒 Актуальний час:\n{times}\n#CurrentTime #World"
        ]
        
        # Форматування часів для поста
        time_lines = []
        
        # Спочатку Київ та Москва (як запрошено)
        priority_cities = ['Київ', 'Москва']
        other_cities = [city for city in times.keys() if city not in priority_cities]
        
        # Додаємо пріоритетні міста
        for city in priority_cities:
            if city in times:
                emoji = self.city_emojis.get(city, '🏙️')
                time_lines.append(f"{emoji} {city}: {times[city]}")
        
        # Додаємо випадкові 4-6 інших міст
        selected_cities = random.sample(other_cities, min(random.randint(4, 6), len(other_cities)))
        
        for city in selected_cities:
            emoji = self.city_emojis.get(city, '🏙️')
            time_lines.append(f"{emoji} {city}: {times[city]}")
        
        times_text = '\n'.join(time_lines)
        
        # Вибір шаблону та створення поста
        template = random.choice(templates)
        post_text = template.format(times=times_text)
        
        return post_text
    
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
            'features': self.api_config.get('features', {})
        }
        
        try:
            response = self.session.post(
                self.api_config['url'],
                headers=self.api_config['headers'],
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"✅ Пост опублікований!")
                return True
            else:
                print(f"❌ Помилка публікації: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"📄 Деталі: {error_data}")
                except:
                    print(f"📄 Відповідь: {response.text[:200]}")
                return False
                
        except Exception as e:
            print(f"❌ Помилка: {e}")
            return False
    
    def run_continuous(self, duration_minutes=60):
        """Безперервна робота з публікацією кожну хвилину"""
        
        print(f"\n🚀 БЕЗПЕРЕРВНА РОБОТА: {duration_minutes} хвилин")
        print("📝 Публікація кожну хвилину")
        print("⏹️ Ctrl+C для зупинки")
        print("-" * 50)
        
        start_time = time.time()
        post_count = 0
        success_count = 0
        
        try:
            while True:
                # Перевірка часу роботи
                elapsed = (time.time() - start_time) / 60
                if elapsed >= duration_minutes:
                    print(f"\n⏰ Завершено: працював {duration_minutes} хвилин")
                    break
                
                post_count += 1
                current_time = datetime.now().strftime('%H:%M:%S')
                
                print(f"\n🕐 [{current_time}] Пост #{post_count}")
                
                # Генерація та публікація
                post_text = self.generate_time_post()
                print(f"📝 Контент: {post_text[:100]}...")
                
                if self.post_tweet(post_text):
                    success_count += 1
                    print(f"✅ Успіх! ({success_count}/{post_count})")
                else:
                    print(f"❌ Невдача ({success_count}/{post_count})")
                
                # Очікування до наступної хвилини
                print("⏳ Очікування наступної хвилини...")
                time.sleep(60)  # 60 секунд = 1 хвилина
                
        except KeyboardInterrupt:
            print(f"\n⏹️ Зупинено користувачем")
        
        # Підсумки
        print(f"\n📊 СТАТИСТИКА РОБОТИ:")
        print(f"⏰ Час роботи: {elapsed:.1f} хвилин")
        print(f"📝 Всього постів: {post_count}")
        print(f"✅ Успішно: {success_count}")
        print(f"❌ Невдач: {post_count - success_count}")
        print(f"📈 Відсоток успіху: {(success_count/post_count)*100:.1f}%" if post_count > 0 else "📈 Відсоток успіху: 0%")
        
        return success_count, post_count
    
    def demo_mode(self):
        """Демонстраційний режим - 3 пости з коротким інтервалом"""
        
        print("\n🎭 ДЕМОНСТРАЦІЙНИЙ РЕЖИМ")
        print("📝 3 пости з інтервалом 30 секунд")
        print("-" * 40)
        
        for i in range(3):
            print(f"\n🕐 Демо пост {i+1}/3")
            
            post_text = self.generate_time_post()
            print(f"📝 Контент генеровано")
            
            if self.post_tweet(post_text):
                print("✅ Опублікований!")
            else:
                print("❌ Помилка публікації")
            
            if i < 2:  # Не чекати після останнього поста
                print("⏳ Очікування 30 секунд...")
                time.sleep(30)
        
        print("\n🎉 Демонстрація завершена!")

def main():
    """Головна функція"""
    
    bot = TimezoneBot()
    
    try:
        # Налаштування
        if not bot.setup():
            print("❌ Помилка налаштування бота")
            return
        
        # Меню
        print("\n🎮 РЕЖИМИ РОБОТИ:")
        print("1. Демонстрація (3 пости)")
        print("2. Безперервна робота (60 хвилин)")
        print("3. Користувацька тривалість")
        print("4. Один пост зараз")
        
        choice = input("\n💡 Оберіть режим (1-4): ").strip()
        
        if choice == "1":
            bot.demo_mode()
            
        elif choice == "2":
            print("\n🚀 Запуск на 60 хвилин...")
            bot.run_continuous(60)
            
        elif choice == "3":
            try:
                duration = int(input("⏰ Тривалість в хвилинах (1-1440): "))
                if 1 <= duration <= 1440:  # До 24 годин
                    print(f"\n🚀 Запуск на {duration} хвилин...")
                    bot.run_continuous(duration)
                else:
                    print("❌ Невірна тривалість")
            except ValueError:
                print("❌ Введіть число")
                
        elif choice == "4":
            print("\n📝 Публікація одного поста...")
            post_text = bot.generate_time_post()
            print(f"📄 Контент: {post_text}")
            bot.post_tweet(post_text)
            
        else:
            print("❌ Невірний вибір")
            
    except KeyboardInterrupt:
        print("\n\n⏹️ Програму зупинено")
    except Exception as e:
        print(f"\n❌ Помилка: {e}")

if __name__ == "__main__":
    main()
