#!/usr/bin/env python3
"""
Швидкий тест timezone бота - публікація кожні 30 секунд для демонстрації
"""
import os
import json
import time
import random
import requests
from datetime import datetime
import pytz
from dotenv import load_dotenv

def quick_timezone_test():
    """Швидке тестування timezone бота"""
    
    print("⚡ ШВИДКИЙ ТЕСТ TIMEZONE БОТА")
    print("📝 Публікація кожні 30 секунд (для демонстрації)")
    print("=" * 50)
    
    # Налаштування
    load_dotenv()
    
    if not os.path.exists('api_headers.json'):
        print("❌ API конфігурація відсутня")
        return
    
    with open('api_headers.json', 'r', encoding='utf-8') as f:
        api_config = json.load(f)
    
    print(f"✅ API конфігурація: {api_config.get('method', 'невідомо')}")
    
    # Сесія
    session = requests.Session()
    
    cookies = {
        'ct0': os.getenv('TWITTER_CT0'),
        'auth_token': os.getenv('TWITTER_AUTH_TOKEN'),
    }
    session.cookies.update(cookies)
    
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
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    # Часові пояси
    timezones = {
        'Київ': 'Europe/Kiev',
        'Москва': 'Europe/Moscow', 
        'Лондон': 'Europe/London',
        'Нью-Йорк': 'America/New_York',
        'Токіо': 'Asia/Tokyo',
        'Сідней': 'Australia/Sydney'
    }
    
    city_emojis = {
        'Київ': '🇺🇦',
        'Москва': '🇷🇺',
        'Лондон': '🇬🇧', 
        'Нью-Йорк': '🗽',
        'Токіо': '🇯🇵',
        'Сідней': '🇦🇺'
    }
    
    def get_times():
        times = {}
        for city, timezone in timezones.items():
            try:
                tz = pytz.timezone(timezone)
                current_time = datetime.now(tz)
                times[city] = current_time.strftime('%H:%M:%S')
            except:
                times[city] = "??:??:??"
        return times
    
    def generate_post():
        times = get_times()
        
        time_lines = []
        # Пріоритет: Київ та Москва
        for city in ['Київ', 'Москва']:
            emoji = city_emojis.get(city, '🏙️')
            time_lines.append(f"{emoji} {city}: {times[city]}")
        
        # Додаткові міста
        other_cities = [c for c in times.keys() if c not in ['Київ', 'Москва']]
        selected = random.sample(other_cities, min(3, len(other_cities)))
        
        for city in selected:
            emoji = city_emojis.get(city, '🏙️')
            time_lines.append(f"{emoji} {city}: {times[city]}")
        
        times_text = '\n'.join(time_lines)
        
        templates = [
            f"🕐 Час у світі:\n{times_text}\n\n#WorldTime #TimezoneBot",
            f"⏰ Міжнародний час:\n{times_text}\n\n#GlobalTime #Clock",
            f"🌍 Зараз у світі:\n{times_text}\n\n#TimeZones #World"
        ]
        
        return random.choice(templates)
    
    def post_tweet(text):
        variables = api_config['variables_template'].copy()
        variables['tweet_text'] = text
        
        payload = {
            'variables': variables,
            'features': api_config.get('features', {})
        }
        
        try:
            response = session.post(
                api_config['url'],
                headers=api_config['headers'],
                json=payload,
                timeout=30
            )
            
            return response.status_code == 200
        except:
            return False
    
    # Тестування
    print("\n🚀 ПОЧАТОК ШВИДКОГО ТЕСТУВАННЯ")
    print("⏹️ Ctrl+C для зупинки")
    print("-" * 30)
    
    post_count = 0
    success_count = 0
    
    try:
        for i in range(5):  # 5 тестових постів
            post_count += 1
            current_time = datetime.now().strftime('%H:%M:%S')
            
            print(f"\n🕐 [{current_time}] Тест #{post_count}/5")
            
            post_text = generate_post()
            print(f"📝 Генеровано: {len(post_text)} символів")
            
            if post_tweet(post_text):
                success_count += 1
                print("✅ Опублікований!")
            else:
                print("❌ Помилка публікації")
            
            if i < 4:  # Не чекати після останнього
                print("⏳ Очікування 30 сек...")
                time.sleep(30)
    
    except KeyboardInterrupt:
        print("\n⏹️ Тестування зупинено")
    
    # Результати
    print(f"\n📊 РЕЗУЛЬТАТИ ТЕСТУВАННЯ:")
    print(f"📝 Всього: {post_count}")
    print(f"✅ Успішно: {success_count}")
    print(f"📈 Відсоток: {(success_count/post_count)*100:.1f}%")
    
    if success_count > 0:
        print("🎉 TIMEZONE БОТ ПРАЦЮЄ!")
        print("🚀 Готовий до запуску stable_timezone_bot.py")
    else:
        print("⚠️ Потрібна перевірка налаштувань")

if __name__ == "__main__":
    quick_timezone_test()
