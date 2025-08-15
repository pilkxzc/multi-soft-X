#!/usr/bin/env python3
"""
Стабільний timezone бот для довготривалої роботи
"""
import os
import json
import time
import random
import requests
from datetime import datetime
import pytz
from dotenv import load_dotenv
import logging

# Налаштування логування
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('timezone_bot.log'),
        logging.StreamHandler()
    ]
)

class StableTimezoneBot:
    """Стабільний бот для публікації часу"""
    
    def __init__(self):
        self.session = None
        self.api_config = None
        self.setup_complete = False
        self.logger = logging.getLogger(__name__)
        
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
            'Париж': 'Europe/Paris',
            'Сінгапур': 'Asia/Singapore',
            'Гонконг': 'Asia/Hong_Kong'
        }
        
        # Емодзі для міст
        self.city_emojis = {
            'Київ': '🇺🇦',
            'Москва': '🇷🇺',
            'Лондон': '🇬🇧', 
            'Нью-Йорк': '🗽',
            'Лос-Анджелес': '🌴',
            'Токіо': '🇯🇵',
            'Сідней': '🇦🇺',
            'Дубай': '🇦🇪',
            'Берлін': '🇩🇪',
            'Париж': '🇫🇷',
            'Сінгапур': '🇸🇬',
            'Гонконг': '🇭🇰'
        }
        
    def setup(self):
        """Налаштування бота"""
        
        self.logger.info("🕐 Запуск Stable Timezone Bot")
        
        # Завантаження конфігурації
        load_dotenv()
        
        # Завантаження API конфігурації
        if not os.path.exists('api_headers.json'):
            self.logger.error("❌ API конфігурація відсутня")
            return False
            
        with open('api_headers.json', 'r', encoding='utf-8') as f:
            self.api_config = json.load(f)
        
        self.logger.info(f"✅ API конфігурація: {self.api_config.get('method', 'невідомо')}")
        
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
            self.logger.info(f"🔄 Проксі: {proxy_host}:{proxy_port}")
        
        self.session.verify = False
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        
        self.logger.info("✅ Stable Timezone Bot налаштований")
        self.setup_complete = True
        return True
    
    def get_current_times(self):
        """Отримання поточного часу"""
        
        times = {}
        
        for city, timezone in self.timezones.items():
            try:
                tz = pytz.timezone(timezone)
                current_time = datetime.now(tz)
                times[city] = {
                    'time': current_time.strftime('%H:%M:%S'),
                    'date': current_time.strftime('%d.%m'),
                    'weekday': current_time.strftime('%A')[:3]
                }
            except Exception as e:
                self.logger.warning(f"⚠️ Помилка часу для {city}: {e}")
                times[city] = {
                    'time': "??:??:??",
                    'date': "??.??",
                    'weekday': "???"
                }
        
        return times
    
    def generate_time_post(self):
        """Генерація поста з часом"""
        
        times = self.get_current_times()
        
        # Різні шаблони для різноманітності
        templates = [
            "🕐 Світовий час зараз:\n{times}\n\n#WorldTime #Clock #Global",
            "⏰ Поточний час у містах світу:\n{times}\n\n#TimeZones #International",
            "🌍 Час по планеті ({date}):\n{times}\n\n#WorldClock #Time",
            "⌚ Міжнародний час:\n{times}\n\n#GlobalTime #Cities",
            "🕒 Актуальний час у світі:\n{times}\n\n#CurrentTime #World",
            "🌐 Часові пояси онлайн:\n{times}\n\n#TimezoneUpdate #Live"
        ]
        
        # Пріоритетні міста (Київ та Москва завжди)
        priority_cities = ['Київ', 'Москва']
        other_cities = [city for city in times.keys() if city not in priority_cities]
        
        # Випадкові додаткові міста (4-6 штук)
        additional_cities = random.sample(other_cities, min(random.randint(4, 6), len(other_cities)))
        
        selected_cities = priority_cities + additional_cities
        
        # Форматування часів
        time_lines = []
        current_date = datetime.now().strftime('%d.%m.%Y')
        
        for city in selected_cities:
            if city in times:
                emoji = self.city_emojis.get(city, '🏙️')
                city_time = times[city]['time']
                city_date = times[city]['date']
                
                # Додаємо дату тільки якщо вона відрізняється від поточної
                if city_date != datetime.now().strftime('%d.%m'):
                    time_lines.append(f"{emoji} {city}: {city_time} ({city_date})")
                else:
                    time_lines.append(f"{emoji} {city}: {city_time}")
        
        times_text = '\n'.join(time_lines)
        
        # Вибір шаблону
        template = random.choice(templates)
        post_text = template.format(times=times_text, date=current_date)
        
        return post_text
    
    def post_tweet(self, text):
        """Публікація твіту з обробкою помилок"""
        
        if not self.setup_complete:
            self.logger.error("❌ Бот не налаштований")
            return False
        
        # Підготовка даних
        variables = self.api_config['variables_template'].copy()
        variables['tweet_text'] = text
        
        payload = {
            'variables': variables,
            'features': self.api_config.get('features', {})
        }
        
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                response = self.session.post(
                    self.api_config['url'],
                    headers=self.api_config['headers'],
                    json=payload,
                    timeout=30
                )
                
                if response.status_code == 200:
                    self.logger.info("✅ Пост успішно опублікований")
                    return True
                    
                elif response.status_code == 429:
                    self.logger.warning("⏰ Rate limit - очікування...")
                    time.sleep(60)
                    continue
                    
                else:
                    self.logger.error(f"❌ Помилка публікації: {response.status_code}")
                    
                    if attempt < max_retries - 1:
                        self.logger.info(f"🔄 Спроба {attempt + 2}/{max_retries}")
                        time.sleep(10)
                    
            except Exception as e:
                self.logger.error(f"❌ Помилка запиту (спроба {attempt + 1}): {e}")
                
                if attempt < max_retries - 1:
                    time.sleep(10)
        
        return False
    
    def run_infinite(self):
        """Нескінченна робота з публікацією кожну хвилину"""
        
        self.logger.info("🚀 НЕСКІНЧЕННА РОБОТА - публікація кожну хвилину")
        self.logger.info("⏹️ Ctrl+C для зупинки")
        
        post_count = 0
        success_count = 0
        start_time = time.time()
        
        try:
            while True:
                post_count += 1
                current_time = datetime.now().strftime('%H:%M:%S')
                
                self.logger.info(f"🕐 [{current_time}] Пост #{post_count}")
                
                # Генерація та публікація
                try:
                    post_text = self.generate_time_post()
                    self.logger.info(f"📝 Контент створено ({len(post_text)} символів)")
                    
                    if self.post_tweet(post_text):
                        success_count += 1
                        self.logger.info(f"✅ Успіх! Загалом: {success_count}/{post_count}")
                    else:
                        self.logger.error(f"❌ Невдача. Загалом: {success_count}/{post_count}")
                        
                except Exception as e:
                    self.logger.error(f"❌ Помилка генерації контенту: {e}")
                
                # Статистика кожні 10 постів
                if post_count % 10 == 0:
                    uptime = (time.time() - start_time) / 60
                    success_rate = (success_count / post_count) * 100
                    self.logger.info(f"📊 Статистика: {uptime:.0f}хв, {success_rate:.1f}% успіху")
                
                # Очікування наступної хвилини
                self.logger.info("⏳ Очікування наступної хвилини...")
                time.sleep(60)
                
        except KeyboardInterrupt:
            uptime = (time.time() - start_time) / 60
            self.logger.info(f"⏹️ Зупинено користувачем")
            self.logger.info(f"📊 Фінальна статистика:")
            self.logger.info(f"⏰ Час роботи: {uptime:.1f} хвилин")
            self.logger.info(f"📝 Всього постів: {post_count}")
            self.logger.info(f"✅ Успішно: {success_count}")
            self.logger.info(f"📈 Відсоток успіху: {(success_count/post_count)*100:.1f}%")

def main():
    """Головна функція"""
    
    bot = StableTimezoneBot()
    
    if not bot.setup():
        print("❌ Помилка налаштування")
        return
    
    print("\n🚀 Stable Timezone Bot готовий!")
    print("📝 Буде публікувати пост кожну хвилину")
    print("⏹️ Ctrl+C для зупинки")
    
    input("\n🎯 Натисніть Enter для початку або Ctrl+C для відміни...")
    
    bot.run_infinite()

if __name__ == "__main__":
    main()
