#!/usr/bin/env python3
"""
X Farm - Основний модуль для накрутки взаємодій
"""
import os
import time
import random
import json
import threading
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from account_manager import AccountManager
from x_api import XAPIClient
import logging

# Налаштування логування
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/farm.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class XFarm:
    """Основний клас X Farm для накрутки взаємодій"""
    
    def __init__(self):
        self.account_manager = AccountManager()
        self.running = False
        self.stats = {
            'likes': 0,
            'retweets': 0,
            'follows': 0,
            'views': 0,
            'tweets': 0,
            'errors': 0,
            'start_time': None
        }
        self.logger = logging.getLogger(__name__)
        
        # Завантаження конфігурації
        self.load_config()
    
    def load_config(self):
        """Завантаження конфігурації ферми"""
        
        config_file = "config/farm_config.json"
        
        # Дефолтна конфігурація
        default_config = {
            "targets": {
                "tweet_ids": [],
                "user_ids": [],
                "search_queries": ["#crypto", "#bitcoin", "#ethereum"]
            },
            "actions": {
                "like_enabled": True,
                "retweet_enabled": True,
                "follow_enabled": True,
                "view_enabled": True,
                "comment_enabled": False
            },
            "limits": {
                "likes_per_account_per_hour": 50,
                "retweets_per_account_per_hour": 30,
                "follows_per_account_per_hour": 20,
                "views_per_account_per_hour": 100
            },
            "delays": {
                "min_delay": 3,
                "max_delay": 10,
                "action_delay": 1,
                "error_delay": 30
            },
            "safety": {
                "randomize_order": True,
                "distribute_actions": True,
                "avoid_detection": True
            }
        }
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
                self.logger.info("[CONFIG] Конфігурація завантажена")
        except FileNotFoundError:
            # Створюємо дефолтну конфігурацію
            os.makedirs("config", exist_ok=True)
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, indent=2, ensure_ascii=False)
            self.config = default_config
            self.logger.info("📝 Створено дефолтну конфігурацію")
        except Exception as e:
            self.logger.error(f"❌ Помилка завантаження конфігурації: {e}")
            self.config = default_config
    
    def initialize(self):
        """Ініціалізація ферми"""
        
        self.logger.info("🚀 Ініціалізація X Farm")
        
        # Ініціалізуємо клієнтів
        self.account_manager.initialize_clients()
        
        if not self.account_manager.clients:
            self.logger.error("❌ Немає робочих акаунтів!")
            return False
        
        self.logger.info(f"[READY] Готово: {len(self.account_manager.clients)} акаунтів")
        return True
    
    def like_tweets(self, tweet_ids: List[str], clients_count: int = None):
        """Накрутка лайків для твітів"""
        
        if not tweet_ids:
            self.logger.warning("⚠️ Немає ID твітів для лайків")
            return
        
        clients = self.account_manager.get_all_clients()
        if clients_count:
            clients = clients[:clients_count]
        
        self.logger.info(f"👍 Накрутка лайків: {len(tweet_ids)} твітів, {len(clients)} акаунтів")
        
        for tweet_id in tweet_ids:
            # Випадкова кількість лайків (50-90% акаунтів)
            like_count = random.randint(int(len(clients) * 0.5), int(len(clients) * 0.9))
            selected_clients = random.sample(clients, like_count)
            
            self.logger.info(f"📝 Твіт {tweet_id}: {like_count} лайків")
            
            for client in selected_clients:
                try:
                    if client.like_tweet(tweet_id):
                        self.stats['likes'] += 1
                    else:
                        self.stats['errors'] += 1
                    
                    # Затримка між діями
                    delay = random.randint(
                        self.config['delays']['min_delay'],
                        self.config['delays']['max_delay']
                    )
                    time.sleep(delay)
                    
                except Exception as e:
                    self.logger.error(f"❌ Помилка лайку {tweet_id}: {e}")
                    self.stats['errors'] += 1
            
            # Затримка між твітами
            time.sleep(random.randint(5, 15))
    
    def retweet_tweets(self, tweet_ids: List[str], clients_count: int = None):
        """Накрутка ретвітів"""
        
        if not tweet_ids:
            self.logger.warning("⚠️ Немає ID твітів для ретвітів")
            return
        
        clients = self.account_manager.get_all_clients()
        if clients_count:
            clients = clients[:clients_count]
        
        self.logger.info(f"🔄 Накрутка ретвітів: {len(tweet_ids)} твітів, {len(clients)} акаунтів")
        
        for tweet_id in tweet_ids:
            # Менше ретвітів ніж лайків (20-50% акаунтів)
            retweet_count = random.randint(int(len(clients) * 0.2), int(len(clients) * 0.5))
            selected_clients = random.sample(clients, retweet_count)
            
            self.logger.info(f"📝 Твіт {tweet_id}: {retweet_count} ретвітів")
            
            for client in selected_clients:
                try:
                    if client.retweet(tweet_id):
                        self.stats['retweets'] += 1
                    else:
                        self.stats['errors'] += 1
                    
                    delay = random.randint(
                        self.config['delays']['min_delay'],
                        self.config['delays']['max_delay']
                    )
                    time.sleep(delay)
                    
                except Exception as e:
                    self.logger.error(f"❌ Помилка ретвіту {tweet_id}: {e}")
                    self.stats['errors'] += 1
            
            time.sleep(random.randint(10, 25))
    
    def follow_users(self, user_ids: List[str], clients_count: int = None):
        """Накрутка підписок"""
        
        if not user_ids:
            self.logger.warning("⚠️ Немає ID користувачів для підписок")
            return
        
        clients = self.account_manager.get_all_clients()
        if clients_count:
            clients = clients[:clients_count]
        
        self.logger.info(f"👤 Накрутка підписок: {len(user_ids)} користувачів, {len(clients)} акаунтів")
        
        for user_id in user_ids:
            # Менше підписок (10-30% акаунтів)
            follow_count = random.randint(int(len(clients) * 0.1), int(len(clients) * 0.3))
            selected_clients = random.sample(clients, follow_count)
            
            self.logger.info(f"📝 Користувач {user_id}: {follow_count} підписок")
            
            for client in selected_clients:
                try:
                    if client.follow_user(user_id):
                        self.stats['follows'] += 1
                    else:
                        self.stats['errors'] += 1
                    
                    delay = random.randint(
                        self.config['delays']['min_delay'] * 2,
                        self.config['delays']['max_delay'] * 2
                    )
                    time.sleep(delay)
                    
                except Exception as e:
                    self.logger.error(f"❌ Помилка підписки {user_id}: {e}")
                    self.stats['errors'] += 1
            
            time.sleep(random.randint(15, 30))
    
    def view_tweets(self, tweet_ids: List[str], clients_count: int = None):
        """Накрутка переглядів"""
        
        if not tweet_ids:
            self.logger.warning("⚠️ Немає ID твітів для переглядів")
            return
        
        clients = self.account_manager.get_all_clients()
        if clients_count:
            clients = clients[:clients_count]
        
        self.logger.info(f"👁️ Накрутка переглядів: {len(tweet_ids)} твітів, {len(clients)} акаунтів")
        
        for tweet_id in tweet_ids:
            # Багато переглядів (70-100% акаунтів)
            view_count = random.randint(int(len(clients) * 0.7), len(clients))
            selected_clients = random.sample(clients, view_count)
            
            self.logger.info(f"📝 Твіт {tweet_id}: {view_count} переглядів")
            
            for client in selected_clients:
                try:
                    if client.view_tweet(tweet_id):
                        self.stats['views'] += 1
                    else:
                        self.stats['errors'] += 1
                    
                    # Коротша затримка для переглядів
                    delay = random.randint(1, 3)
                    time.sleep(delay)
                    
                except Exception as e:
                    self.logger.error(f"❌ Помилка перегляду {tweet_id}: {e}")
                    self.stats['errors'] += 1
            
            time.sleep(random.randint(3, 8))
    
    def search_and_interact(self, query: str, action_type: str = "like", count: int = 10):
        """Пошук твітів та взаємодія з ними"""
        
        client = self.account_manager.get_random_client()
        if not client:
            self.logger.error("❌ Немає доступних клієнтів")
            return []
        
        self.logger.info(f"🔍 Пошук: '{query}' для {action_type}")
        
        try:
            tweets = client.search_tweets(query, count)
            tweet_ids = []
            
            for tweet_data in tweets:
                try:
                    # Витягуємо ID твіту з структури даних
                    tweet_content = tweet_data.get('content', {}).get('itemContent', {})
                    if 'tweet_results' in tweet_content:
                        tweet_id = tweet_content['tweet_results']['result']['rest_id']
                        tweet_ids.append(tweet_id)
                except:
                    continue
            
            self.logger.info(f"[SEARCH] Знайдено {len(tweet_ids)} твітів")
            
            # Виконуємо дії
            if action_type == "like":
                self.like_tweets(tweet_ids)
            elif action_type == "retweet":
                self.retweet_tweets(tweet_ids)
            elif action_type == "view":
                self.view_tweets(tweet_ids)
            
            return tweet_ids
            
        except Exception as e:
            self.logger.error(f"❌ Помилка пошуку '{query}': {e}")
            return []
    
    def run_auto_farm(self, duration_hours: int = 1):
        """Автоматична робота ферми"""
        
        self.logger.info(f"🚀 ЗАПУСК АВТОМАТИЧНОЇ ФЕРМИ: {duration_hours} годин")
        self.running = True
        self.stats['start_time'] = datetime.now()
        
        end_time = datetime.now() + timedelta(hours=duration_hours)
        
        try:
            while self.running and datetime.now() < end_time:
                cycle_start = datetime.now()
                self.logger.info(f"🔄 Новий цикл: {cycle_start.strftime('%H:%M:%S')}")
                
                # Пошук та лайки
                if self.config['actions']['like_enabled']:
                    for query in self.config['targets']['search_queries']:
                        self.search_and_interact(query, "like", 5)
                        time.sleep(random.randint(30, 60))
                
                # Пошук та ретвіти
                if self.config['actions']['retweet_enabled']:
                    query = random.choice(self.config['targets']['search_queries'])
                    self.search_and_interact(query, "retweet", 3)
                    time.sleep(random.randint(60, 120))
                
                # Обробка цільових твітів
                if self.config['targets']['tweet_ids']:
                    if self.config['actions']['like_enabled']:
                        self.like_tweets(self.config['targets']['tweet_ids'][:3])
                    
                    if self.config['actions']['view_enabled']:
                        self.view_tweets(self.config['targets']['tweet_ids'])
                
                # Обробка цільових користувачів
                if self.config['targets']['user_ids'] and self.config['actions']['follow_enabled']:
                    self.follow_users(self.config['targets']['user_ids'][:2])
                
                # Статистика циклу
                cycle_time = (datetime.now() - cycle_start).seconds
                self.logger.info(f"[CYCLE] Цикл завершено за {cycle_time} сек")
                
                # Пауза між циклами
                pause_time = random.randint(300, 600)  # 5-10 хвилин
                self.logger.info(f"⏳ Пауза {pause_time//60} хв до наступного циклу")
                time.sleep(pause_time)
                
        except KeyboardInterrupt:
            self.logger.info("⏹️ Зупинено користувачем")
        except Exception as e:
            self.logger.error(f"❌ Помилка автоферми: {e}")
        finally:
            self.running = False
            self.print_stats()
    
    def print_stats(self):
        """Виведення статистики"""
        
        if self.stats['start_time']:
            uptime = datetime.now() - self.stats['start_time']
            uptime_str = f"{uptime.seconds//3600}г {(uptime.seconds%3600)//60}хв"
        else:
            uptime_str = "N/A"
        
        self.logger.info("📊 СТАТИСТИКА ФЕРМИ:")
        self.logger.info(f"⏰ Час роботи: {uptime_str}")
        self.logger.info(f"👍 Лайків: {self.stats['likes']}")
        self.logger.info(f"🔄 Ретвітів: {self.stats['retweets']}")
        self.logger.info(f"👤 Підписок: {self.stats['follows']}")
        self.logger.info(f"👁️ Переглядів: {self.stats['views']}")
        self.logger.info(f"📝 Твітів: {self.stats['tweets']}")
        self.logger.info(f"❌ Помилок: {self.stats['errors']}")
        
        total_actions = sum([
            self.stats['likes'],
            self.stats['retweets'], 
            self.stats['follows'],
            self.stats['views'],
            self.stats['tweets']
        ])
        
        self.logger.info(f"🎯 Всього дій: {total_actions}")
        
        if total_actions > 0:
            success_rate = ((total_actions - self.stats['errors']) / total_actions) * 100
            self.logger.info(f"📈 Успішність: {success_rate:.1f}%")

def main():
    """Головна функція"""
    
    farm = XFarm()
    
    if not farm.initialize():
        print("❌ Помилка ініціалізації")
        return
    
    print("\n🎮 X FARM - МЕНЮ:")
    print("1. Автоматична ферма (1 година)")
    print("2. Автоматична ферма (користувацький час)")
    print("3. Накрутка конкретних твітів")
    print("4. Накрутка конкретних користувачів")
    print("5. Пошук та лайки")
    print("6. Тест всіх акаунтів")
    print("7. Статистика акаунтів")
    
    choice = input("\n💡 Оберіть режим (1-7): ").strip()
    
    try:
        if choice == "1":
            farm.run_auto_farm(1)
            
        elif choice == "2":
            hours = int(input("⏰ Скільки годин працювати? "))
            farm.run_auto_farm(hours)
            
        elif choice == "3":
            tweet_ids = input("📝 ID твітів (через кому): ").strip().split(',')
            tweet_ids = [tid.strip() for tid in tweet_ids if tid.strip()]
            
            if tweet_ids:
                action = input("Дія (like/retweet/view): ").strip()
                if action == "like":
                    farm.like_tweets(tweet_ids)
                elif action == "retweet":
                    farm.retweet_tweets(tweet_ids)
                elif action == "view":
                    farm.view_tweets(tweet_ids)
                else:
                    print("❌ Невідома дія")
            else:
                print("❌ Немає ID твітів")
                
        elif choice == "4":
            user_ids = input("👤 ID користувачів (через кому): ").strip().split(',')
            user_ids = [uid.strip() for uid in user_ids if uid.strip()]
            
            if user_ids:
                farm.follow_users(user_ids)
            else:
                print("❌ Немає ID користувачів")
                
        elif choice == "5":
            query = input("🔍 Пошуковий запит: ").strip()
            count = int(input("📊 Кількість твітів (10-50): ") or "10")
            
            if query:
                farm.search_and_interact(query, "like", count)
            else:
                print("❌ Порожній запит")
                
        elif choice == "6":
            farm.account_manager.test_all_accounts()
            
        elif choice == "7":
            stats = farm.account_manager.get_account_stats()
            print(f"\n📊 СТАТИСТИКА АКАУНТІВ:")
            print(f"📝 Всього: {stats['total']}")
            print(f"✅ Активних: {stats['active']}")
            print(f"🚀 Працюючих: {stats['working']}")
            print(f"⏸️ Неактивних: {stats['inactive']}")
            print(f"❌ Не працюючих: {stats['failed']}")
            
        else:
            print("❌ Невірний вибір")
            
    except KeyboardInterrupt:
        print("\n⏹️ Програму зупинено")
    except Exception as e:
        print(f"❌ Помилка: {e}")

if __name__ == "__main__":
    main()
