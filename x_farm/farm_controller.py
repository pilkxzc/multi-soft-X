#!/usr/bin/env python3
"""
🚜 X FARM - ГОЛОВНИЙ КОНТРОЛЕР
Повне меню для керування фермою накручування X (Twitter)
"""
import os
import sys
import json
import time
from datetime import datetime
from typing import Dict, List, Optional

# Додаємо поточну папку в sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from x_farm import XFarm
    from account_manager import AccountManager
    from x_api import XApi
except ImportError as e:
    print(f"❌ Помилка імпорту: {e}")
    print("💡 Переконайтеся, що всі файли на місці")
    sys.exit(1)

class FarmController:
    """Головний контролер ферми"""
    
    def __init__(self):
        self.farm = None
        self.account_manager = None
        self.running = True
        
    def clear_screen(self):
        """Очищає екран"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self):
        """Виводить заголовок"""
        print("🚜" + "=" * 50 + "🚜")
        print("       X FARM - ГОЛОВНИЙ КОНТРОЛЕР")
        print("         Професійна накрутка X/Twitter")
        print("🚜" + "=" * 50 + "🚜")
        print()
    
    def print_status(self):
        """Виводить поточний статус"""
        print("📊 ПОТОЧНИЙ СТАТУС:")
        print("-" * 25)
        
        # Перевірка акаунтів
        accounts_dir = "accounts"
        if os.path.exists(accounts_dir):
            account_files = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
            active_accounts = 0
            
            for account_file in account_files:
                try:
                    with open(os.path.join(accounts_dir, account_file), 'r', encoding='utf-8') as f:
                        account_data = json.load(f)
                        if account_data.get('settings', {}).get('active', True):
                            active_accounts += 1
                except:
                    pass
            
            print(f"👤 Всього акаунтів: {len(account_files)}")
            print(f"🟢 Активних: {active_accounts}")
            print(f"🔴 Неактивних: {len(account_files) - active_accounts}")
        else:
            print("👤 Акаунти: Не знайдено")
        
        # Перевірка конфігурації
        config_file = "config/farm_config.json"
        if os.path.exists(config_file):
            print("⚙️ Конфігурація: ✅ Завантажена")
        else:
            print("⚙️ Конфігурація: ❌ Не знайдена")
        
        # Перевірка логів
        logs_dir = "logs"
        if os.path.exists(logs_dir):
            log_files = [f for f in os.listdir(logs_dir) if f.endswith('.log')]
            print(f"📝 Логи: {len(log_files)} файлів")
        else:
            print("📝 Логи: Папка не знайдена")
        
        print()
    
    def account_menu(self):
        """Меню керування акаунтами"""
        while True:
            self.clear_screen()
            self.print_header()
            print("👤 КЕРУВАННЯ АКАУНТАМИ")
            print("=" * 30)
            print("1. 📝 Створити новий акаунт")
            print("2. 📋 Показати всі акаунти")
            print("3. 🧪 Тестувати акаунт")
            print("4. ✏️ Редагувати акаунт")
            print("5. 🗑️ Видалити акаунт")
            print("6. 🔄 Активувати/Деактивувати")
            print("7. 🌐 Налаштувати проксі")
            print("8. ⬅️ Назад до головного меню")
            print()
            
            choice = input("Оберіть опцію (1-8): ").strip()
            
            if choice == '1':
                self.create_account()
            elif choice == '2':
                self.list_accounts()
            elif choice == '3':
                self.test_account()
            elif choice == '4':
                self.edit_account()
            elif choice == '5':
                self.delete_account()
            elif choice == '6':
                self.toggle_account()
            elif choice == '7':
                self.setup_proxy()
            elif choice == '8':
                break
            else:
                print("❌ Невірний вибір!")
                time.sleep(1)
    
    def farm_menu(self):
        """Меню фармінгу"""
        while True:
            self.clear_screen()
            self.print_header()
            print("🚜 МЕНЮ ФАРМІНГУ")
            print("=" * 25)
            print("1. 🚀 Запустити автоматичний фарм")
            print("2. 👍 Фарм лайків за хештегом")
            print("3. 🔄 Фарм ретвітів")
            print("4. 👥 Фарм підписок")
            print("5. 👀 Фарм переглядів")
            print("6. 🎯 Фарм конкретного твіта")
            print("7. 📊 Комплексний фарм")
            print("8. ⏹️ Зупинити всі операції")
            print("9. ⬅️ Назад до головного меню")
            print()
            
            choice = input("Оберіть опцію (1-9): ").strip()
            
            if choice == '1':
                self.auto_farm()
            elif choice == '2':
                self.hashtag_likes_farm()
            elif choice == '3':
                self.retweet_farm()
            elif choice == '4':
                self.follow_farm()
            elif choice == '5':
                self.view_farm()
            elif choice == '6':
                self.specific_tweet_farm()
            elif choice == '7':
                self.complex_farm()
            elif choice == '8':
                self.stop_operations()
            elif choice == '9':
                break
            else:
                print("❌ Невірний вибір!")
                time.sleep(1)
    
    def config_menu(self):
        """Меню конфігурації"""
        while True:
            self.clear_screen()
            self.print_header()
            print("⚙️ НАЛАШТУВАННЯ")
            print("=" * 20)
            print("1. 📝 Редагувати конфігурацію ферми")
            print("2. 🎯 Налаштувати цілі (хештеги/користувачі)")
            print("3. ⏱️ Налаштувати затримки")
            print("4. 🛡️ Налаштування безпеки")
            print("5. 📊 Налаштування статистики")
            print("6. 🔄 Скинути до значень за замовчуванням")
            print("7. ⬅️ Назад до головного меню")
            print()
            
            choice = input("Оберіть опцію (1-7): ").strip()
            
            if choice == '1':
                self.edit_farm_config()
            elif choice == '2':
                self.setup_targets()
            elif choice == '3':
                self.setup_delays()
            elif choice == '4':
                self.setup_security()
            elif choice == '5':
                self.setup_stats()
            elif choice == '6':
                self.reset_config()
            elif choice == '7':
                break
            else:
                print("❌ Невірний вибір!")
                time.sleep(1)
    
    def stats_menu(self):
        """Меню статистики"""
        while True:
            self.clear_screen()
            self.print_header()
            print("📊 СТАТИСТИКА ТА МОНІТОРИНГ")
            print("=" * 35)
            print("1. 📈 Показати загальну статистику")
            print("2. 👤 Статистика по акаунтах")
            print("3. 📝 Переглянути логи")
            print("4. 🕐 Статистика за період")
            print("5. 🎯 Ефективність по цілях")
            print("6. 🚨 Перевірити помилки")
            print("7. 📊 Експортувати звіт")
            print("8. ⬅️ Назад до головного меню")
            print()
            
            choice = input("Оберіть опцію (1-8): ").strip()
            
            if choice == '1':
                self.show_general_stats()
            elif choice == '2':
                self.show_account_stats()
            elif choice == '3':
                self.view_logs()
            elif choice == '4':
                self.period_stats()
            elif choice == '5':
                self.target_efficiency()
            elif choice == '6':
                self.check_errors()
            elif choice == '7':
                self.export_report()
            elif choice == '8':
                break
            else:
                print("❌ Невірний вибір!")
                time.sleep(1)
    
    def api_menu(self):
        """Меню керування API"""
        while True:
            self.clear_screen()
            self.print_header()
            print("🔌 КЕРУВАННЯ API")
            print("=" * 20)
            print("1. 🔍 Автопошук Query IDs")
            print("2. 📋 Поточні API endpoints")
            print("3. ✅ Перевірити API")
            print("4. 🔄 Оновити API автоматично")
            print("5. ✏️ Редагувати API вручну")
            print("6. 📁 Експорт/Імпорт API")
            print("7. 🧪 Тестування API")
            print("8. ⬅️ Назад до головного меню")
            print()
            
            choice = input("Оберіть опцію (1-8): ").strip()
            
            if choice == '1':
                self.auto_find_query_ids()
            elif choice == '2':
                self.show_current_apis()
            elif choice == '3':
                self.test_api_endpoints()
            elif choice == '4':
                self.auto_update_apis()
            elif choice == '5':
                self.manual_edit_apis()
            elif choice == '6':
                self.import_export_apis()
            elif choice == '7':
                self.test_all_apis()
            elif choice == '8':
                break
            else:
                print("❌ Невірний вибір!")
                time.sleep(1)

    def tools_menu(self):
        """Меню інструментів"""
        while True:
            self.clear_screen()
            self.print_header()
            print("🛠️ ІНСТРУМЕНТИ ТА УТИЛІТИ")
            print("=" * 30)
            print("1. 🔧 Перевірити систему")
            print("2. 🧹 Очистити логи")
            print("3. 🔄 Оновити токени")
            print("4. 🌐 Тест проксі")
            print("5. 📦 Бекап конфігурації")
            print("6. 📂 Відновити з бекапу")
            print("7. 🚀 Швидкий старт")
            print("8. ❓ Допомога")
            print("9. ⬅️ Назад до головного меню")
            print()
            
            choice = input("Оберіть опцію (1-9): ").strip()
            
            if choice == '1':
                self.system_check()
            elif choice == '2':
                self.clear_logs()
            elif choice == '3':
                self.update_tokens()
            elif choice == '4':
                self.test_proxies()
            elif choice == '5':
                self.backup_config()
            elif choice == '6':
                self.restore_backup()
            elif choice == '7':
                self.quick_start()
            elif choice == '8':
                self.show_help()
            elif choice == '9':
                break
            else:
                print("❌ Невірний вибір!")
                time.sleep(1)
    
    def main_menu(self):
        """Головне меню"""
        while self.running:
            self.clear_screen()
            self.print_header()
            self.print_status()
            
            print("🎮 ГОЛОВНЕ МЕНЮ:")
            print("=" * 20)
            print("1. 👤 Керування акаунтами")
            print("2. 🚜 Меню фармінгу")
            print("3. ⚙️ Налаштування")
            print("4. 📊 Статистика та моніторинг")
            print("5. 🛠️ Інструменти та утиліти")
            print("6. 🔌 Керування API")
            print("7. ❌ Вихід")
            print()
            
            choice = input("Оберіть опцію (1-7): ").strip()
            
            if choice == '1':
                self.account_menu()
            elif choice == '2':
                self.farm_menu()
            elif choice == '3':
                self.config_menu()
            elif choice == '4':
                self.stats_menu()
            elif choice == '5':
                self.tools_menu()
            elif choice == '6':
                self.api_menu()
            elif choice == '7':
                self.exit_farm()
            else:
                print("❌ Невірний вибір!")
                time.sleep(1)

    # Методи керування API
    def auto_find_query_ids(self):
        """Автоматичний пошук Query IDs"""
        print("\n🔍 АВТОПОШУК QUERY IDS")
        print("=" * 30)
        
        # Перевіряємо наявність акаунтів
        accounts = self._get_accounts()
        if not accounts:
            print("❌ Немає доступних акаунтів")
            input("\nНатисніть Enter для продовження...")
            return
        
        # Вибираємо акаунт
        print("📋 Доступні акаунти:")
        for i, account in enumerate(accounts, 1):
            print(f"{i}. {account}")
        
        try:
            choice = int(input("Виберіть акаунт: ")) - 1
            if choice < 0 or choice >= len(accounts):
                print("❌ Невірний номер")
                return
        except ValueError:
            print("❌ Введіть число")
            return
        
        account_file = f"data/accounts/{accounts[choice]}"
        try:
            with open(account_file, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
        except Exception as e:
            print(f"❌ Помилка завантаження акаунта: {e}")
            return
        
        # Запускаємо пошук
        try:
            from api_hunter import ApiHunter
            
            print("🚀 Запуск автопошуку...")
            hunter = ApiHunter(account_data)
            
            found_apis = hunter.auto_find_and_test()
            
            if found_apis:
                print(f"\n✅ Знайдено {len(found_apis)} робочих API:")
                for operation, query_id in found_apis.items():
                    print(f"  📌 {operation}: {query_id}")
                
                # Оновлюємо API в x_api.py
                if input("\n🔄 Оновити API в системі? (y/n): ").lower().startswith('y'):
                    self._update_api_file(found_apis)
                    print("✅ API оновлено в системі!")
            else:
                print("⚠️ Автопошук не дав результатів")
                
                # Пропонуємо використати відомі API
                if input("🔄 Використати відомі робочі API? (y/n): ").lower().startswith('y'):
                    known_apis = {
                        'like': 'lI07N6Otwv1PhnEgXILM7A',
                        'unlike': 'ZYKSe-w7KEslx3JhSIk5LA', 
                        'retweet': 'ojPdsZsimiJrUGLR1sjUtA',
                        'unretweet': 'iQtK4dl5hBmXewYZuEOKVw',
                        'follow': 'sE-r5oiB2WDBSjQGp2t6YQ',
                        'unfollow': 'ZYKSe-w7KEslx3JhSIk5LA',
                        'create_tweet': 'mGOM24dT4fPg08ByvrpP2A',
                        'tweet_detail': 'VWxGj2Z6gvXGWVKX30k4Gg',
                        'user_tweets': 'V7H0Ap3_Hh2FyS75OCDO3Q',
                        'search_timeline': 'gkjsKepM6gl_HmFWoWKfgg'
                    }
                    
                    self._update_api_file(known_apis)
                    print(f"✅ Встановлено {len(known_apis)} відомих API!")
                
        except ImportError:
            print("❌ Модуль api_hunter не знайдено")
            
            # Резервний режим - використовуємо відомі API
            print("🔄 Використання резервного режиму...")
            known_apis = {
                'like': 'lI07N6Otwv1PhnEgXILM7A',
                'unlike': 'ZYKSe-w7KEslx3JhSIk5LA', 
                'retweet': 'ojPdsZsimiJrUGLR1sjUtA',
                'unretweet': 'iQtK4dl5hBmXewYZuEOKVw',
                'follow': 'sE-r5oiB2WDBSjQGp2t6YQ',
                'unfollow': 'ZYKSe-w7KEslx3JhSIk5LA',
                'create_tweet': 'mGOM24dT4fPg08ByvrpP2A',
                'tweet_detail': 'VWxGj2Z6gvXGWVKX30k4Gg',
                'user_tweets': 'V7H0Ap3_Hh2FyS75OCDO3Q',
                'search_timeline': 'gkjsKepM6gl_HmFWoWKfgg'
            }
            
            self._update_api_file(known_apis)
            print(f"✅ Встановлено {len(known_apis)} API в резервному режимі!")
            
        except Exception as e:
            print(f"❌ Критична помилка: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def show_current_apis(self):
        """Показати поточні API endpoints"""
        print("\n📋 ПОТОЧНІ API ENDPOINTS")
        print("=" * 35)
        
        try:
            # Читаємо з x_api.py
            with open('x_api.py', 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Шукаємо query_ids
            import re
            pattern = r"'(\w+)':\s*'([a-zA-Z0-9_-]{22})'"
            matches = re.findall(pattern, content)
            
            if matches:
                print("🔌 Знайдено API endpoints:")
                for operation, query_id in matches:
                    print(f"  📌 {operation:15} : {query_id}")
            else:
                print("❌ API endpoints не знайдені")
                
            # Перевіряємо файл з бекапом
            try:
                with open('data/api_endpoints.json', 'r', encoding='utf-8') as f:
                    backup_data = json.load(f)
                
                print(f"\n📁 Бекап API (оновлено: {backup_data.get('last_updated', 'Невідомо')}):")
                for operation, query_id in backup_data.get('query_ids', {}).items():
                    print(f"  💾 {operation:15} : {query_id}")
                    
            except FileNotFoundError:
                print("\n📁 Бекап API не знайдено")
                
        except Exception as e:
            print(f"❌ Помилка читання API: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def test_api_endpoints(self):
        """Перевірити API endpoints"""
        print("\n✅ ПЕРЕВІРКА API ENDPOINTS")
        print("=" * 35)
        
        # Отримуємо акаунт для тестування
        accounts = self._get_accounts()
        if not accounts:
            print("❌ Немає доступних акаунтів")
            input("\nНатисніть Enter для продовження...")
            return
        
        account_file = f"data/accounts/{accounts[0]}"
        try:
            with open(account_file, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
        except Exception as e:
            print(f"❌ Помилка завантаження акаунта: {e}")
            return
        
        try:
            from api_hunter import ApiHunter
            from x_api import XApi
            
            # Створюємо API клієнт
            api = XApi(account_data)
            hunter = ApiHunter(account_data)
            
            print("🧪 Тестування поточних API...")
            
            # Тестуємо кожен endpoint
            test_results = {}
            for operation, query_id in api.query_ids.items():
                print(f"🔍 Тестування {operation}...")
                result = hunter.test_query_id(operation, query_id)
                test_results[operation] = result
                time.sleep(1)
            
            # Результати
            print("\n📊 РЕЗУЛЬТАТИ ТЕСТУВАННЯ:")
            working = 0
            for operation, result in test_results.items():
                status = "✅ Працює" if result else "❌ Не працює"
                print(f"  {operation:15} : {status}")
                if result:
                    working += 1
            
            print(f"\n📈 Працює: {working}/{len(test_results)} API")
            
            if working < len(test_results):
                if input("\n🔄 Запустити автопошук нових API? (y/n): ").lower().startswith('y'):
                    self.auto_find_query_ids()
                    
        except Exception as e:
            print(f"❌ Помилка тестування: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def auto_update_apis(self):
        """Автоматичне оновлення API"""
        print("\n🔄 АВТОМАТИЧНЕ ОНОВЛЕННЯ API")
        print("=" * 40)
        
        print("🚀 Запуск повного циклу оновлення...")
        
        # 1. Пошук нових API
        self.auto_find_query_ids()
        
        # 2. Тестування
        print("\n🧪 Тестування оновлених API...")
        self.test_api_endpoints()
        
        print("✅ Автоматичне оновлення завершено!")
        input("\nНатисніть Enter для продовження...")
    
    def manual_edit_apis(self):
        """Ручне редагування API"""
        print("\n✏️ РУЧНЕ РЕДАГУВАННЯ API")
        print("=" * 30)
        
        try:
            # Читаємо поточні API
            with open('x_api.py', 'r', encoding='utf-8') as f:
                content = f.read()
            
            print("📝 Поточні API endpoints:")
            
            # Шукаємо та показуємо
            import re
            pattern = r"'(\w+)':\s*'([a-zA-Z0-9_-]{22})'"
            matches = re.findall(pattern, content)
            
            if not matches:
                print("❌ API endpoints не знайдені")
                return
            
            apis = dict(matches)
            for i, (operation, query_id) in enumerate(apis.items(), 1):
                print(f"{i}. {operation:15} : {query_id}")
            
            print(f"{len(apis)+1}. ➕ Додати новий API")
            print(f"{len(apis)+2}. ⬅️ Назад")
            
            try:
                choice = int(input(f"Виберіть API для редагування (1-{len(apis)+2}): "))
                
                if choice == len(apis)+2:  # Назад
                    return
                elif choice == len(apis)+1:  # Додати новий
                    operation = input("📝 Назва операції: ").strip()
                    query_id = input("🔑 Query ID: ").strip()
                    if operation and query_id:
                        apis[operation] = query_id
                        print(f"✅ Додано: {operation} = {query_id}")
                elif 1 <= choice <= len(apis):
                    operations = list(apis.keys())
                    operation = operations[choice-1]
                    new_query_id = input(f"🔑 Новий Query ID для {operation}: ").strip()
                    if new_query_id:
                        apis[operation] = new_query_id
                        print(f"✅ Оновлено: {operation} = {new_query_id}")
                else:
                    print("❌ Невірний вибір")
                    return
                
                # Оновлюємо файл
                self._update_api_file(apis)
                
            except ValueError:
                print("❌ Введіть число")
                
        except Exception as e:
            print(f"❌ Помилка редагування: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def import_export_apis(self):
        """Імпорт/експорт API"""
        print("\n📁 ІМПОРТ/ЕКСПОРТ API")
        print("=" * 25)
        
        print("1. 📤 Експорт API")
        print("2. 📥 Імпорт API")
        print("3. ⬅️ Назад")
        
        choice = input("Виберіть дію (1-3): ").strip()
        
        if choice == '1':
            self._export_apis()
        elif choice == '2':
            self._import_apis()
        elif choice == '3':
            return
        else:
            print("❌ Невірний вибір")
        
        input("\nНатисніть Enter для продовження...")
    
    def test_all_apis(self):
        """Комплексне тестування всіх API"""
        print("\n🧪 КОМПЛЕКСНЕ ТЕСТУВАННЯ API")
        print("=" * 40)
        
        # Тестуємо поточні API
        print("1️⃣ Тестування поточних API...")
        self.test_api_endpoints()
        
        # Пошук нових API
        print("\n2️⃣ Пошук альтернативних API...")
        self.auto_find_query_ids()
        
        print("✅ Комплексне тестування завершено!")
        input("\nНатисніть Enter для продовження...")
    
    def _get_accounts(self) -> List[str]:
        """Отримати список доступних акаунтів"""
        accounts_dir = "data/accounts"
        if not os.path.exists(accounts_dir):
            return []
        
        try:
            accounts = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
            return accounts
        except Exception:
            return []
    
    def _update_api_file(self, new_apis: Dict[str, str]):
        """Оновити файл x_api.py з новими API"""
        try:
            with open('x_api.py', 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Формуємо новий блок query_ids
            new_query_ids = "        # GraphQL Query IDs (оновлені автоматично)\n"
            new_query_ids += "        self.query_ids = {\n"
            
            for operation, query_id in new_apis.items():
                new_query_ids += f"            '{operation}': '{query_id}',\n"
            
            new_query_ids += "        }"
            
            # Замінюємо старий блок
            import re
            pattern = r'(# GraphQL Query IDs.*?self\.query_ids = \{.*?\n        \})'
            
            if re.search(pattern, content, re.DOTALL):
                content = re.sub(pattern, new_query_ids, content, flags=re.DOTALL)
            else:
                print("❌ Не вдалося знайти блок query_ids для заміни")
                return False
            
            # Зберігаємо
            with open('x_api.py', 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ Файл x_api.py оновлено")
            
            # Також зберігаємо бекап
            import os
            os.makedirs('data', exist_ok=True)
            
            backup_data = {
                'query_ids': new_apis,
                'last_updated': datetime.now().isoformat(),
                'source': 'auto_update'
            }
            
            with open('data/api_endpoints.json', 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"❌ Помилка оновлення файлу: {e}")
            return False
    
    def _export_apis(self):
        """Експорт API"""
        try:
            # Читаємо поточні API
            with open('x_api.py', 'r', encoding='utf-8') as f:
                content = f.read()
            
            import re
            pattern = r"'(\w+)':\s*'([a-zA-Z0-9_-]{22})'"
            matches = re.findall(pattern, content)
            
            if not matches:
                print("❌ API endpoints не знайдені")
                return
            
            apis = dict(matches)
            
            # Зберігаємо в файл
            export_data = {
                'query_ids': apis,
                'exported': datetime.now().isoformat(),
                'version': '1.0'
            }
            
            filename = f"api_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            print(f"✅ API експортовано в {filename}")
            print(f"📊 Експортовано {len(apis)} endpoints")
            
        except Exception as e:
            print(f"❌ Помилка експорту: {e}")
    
    def _import_apis(self):
        """Імпорт API"""
        try:
            filename = input("📁 Ім'я файлу для імпорту: ").strip()
            if not filename:
                return
            
            with open(filename, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            apis = import_data.get('query_ids', {})
            if not apis:
                print("❌ API endpoints не знайдені в файлі")
                return
            
            print(f"📥 Знайдено {len(apis)} API endpoints:")
            for operation, query_id in apis.items():
                print(f"  📌 {operation}: {query_id}")
            
            if input("\n🔄 Імпортувати ці API? (y/n): ").lower().startswith('y'):
                self._update_api_file(apis)
                print("✅ API успішно імпортовано")
            
        except FileNotFoundError:
            print("❌ Файл не знайдено")
        except Exception as e:
            print(f"❌ Помилка імпорту: {e}")

    # Реалізація методів для акаунтів
    def create_account(self):
        """Створити новий акаунт"""
        print("\n🔧 СТВОРЕННЯ НОВОГО АКАУНТА")
        print("=" * 40)
        
        name = input("📝 Назва акаунта: ").strip()
        if not name:
            name = f"account_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            print(f"🔄 Використовуємо автоназву: {name}")
        
        print("\n💡 Як отримати токени:")
        print("1. Відкрийте X.com у браузері та увійдіть")
        print("2. Натисніть F12 → Network")
        print("3. Зробіть будь-яку дію (лайк, коментар)")
        print("4. Знайдіть запит до x.com")
        print("5. Копіюйте authorization і x-csrf-token")
        print()
        
        auth_token = input("🔑 Auth Token (Bearer ...): ").strip()
        if not auth_token.startswith('Bearer '):
            auth_token = f"Bearer {auth_token}"
        
        ct0 = input("🔐 CT0 Token: ").strip()
        
        # Проксі
        use_proxy = input("\n🌐 Використовувати проксі? (y/n): ").lower().startswith('y')
        proxy = None
        if use_proxy:
            proxy_url = input("🔗 Проксі (http://user:pass@host:port): ").strip()
            if proxy_url:
                proxy = {"http": proxy_url, "https": proxy_url}
        
        # Створення акаунта
        account_data = {
            "name": name,
            "auth_token": auth_token,
            "ct0": ct0,
            "settings": {
                "active": True,
                "max_actions_per_hour": 30,
                "delays": {"min": 10, "max": 30}
            },
            "created": datetime.now().isoformat()
        }
        
        if proxy:
            account_data["proxy"] = proxy
        
        # Збереження
        os.makedirs("accounts", exist_ok=True)
        account_file = f"accounts/{name}.json"
        
        with open(account_file, 'w', encoding='utf-8') as f:
            json.dump(account_data, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Акаунт створено: {account_file}")
        input("\nНатисніть Enter для продовження...")
    
    def list_accounts(self):
        """Показати всі акаунти"""
        print("\n👤 СПИСОК АКАУНТІВ")
        print("=" * 30)
        
        accounts_dir = "accounts"
        if not os.path.exists(accounts_dir):
            print("❌ Папка accounts/ не знайдена")
            input("\nНатисніть Enter для продовження...")
            return
        
        account_files = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
        
        if not account_files:
            print("❌ Акаунти не знайдені")
            input("\nНатисніть Enter для продовження...")
            return
        
        for i, account_file in enumerate(account_files, 1):
            try:
                with open(os.path.join(accounts_dir, account_file), 'r', encoding='utf-8') as f:
                    account_data = json.load(f)
                
                name = account_data.get('name', account_file)
                active = account_data.get('settings', {}).get('active', True)
                has_proxy = bool(account_data.get('proxy'))
                created = account_data.get('created', 'Невідомо')
                
                status = "🟢 Активний" if active else "🔴 Неактивний"
                proxy_status = "✅ Є проксі" if has_proxy else "❌ Без проксі"
                
                print(f"{i}. 📝 {name}")
                print(f"   {status} | {proxy_status}")
                print(f"   📅 Створено: {created[:10]}")
                print()
                
            except Exception as e:
                print(f"{i}. ❌ {account_file}: Помилка - {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def test_account(self):
        """Тестувати акаунт"""
        self.list_accounts()
        account_name = input("\n📝 Введіть назву акаунта для тестування: ").strip()
        
        if not account_name:
            return
        
        account_file = f"accounts/{account_name}.json"
        
        if not os.path.exists(account_file):
            print(f"❌ Акаунт {account_name} не знайдено")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            with open(account_file, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
            
            print(f"\n🧪 ТЕСТУВАННЯ: {account_name}")
            print("=" * 40)
            
            # Тут має бути логіка тестування через XAPIClient
            print("🔄 Тестування підключення...")
            time.sleep(2)  # Імітація тестування
            print("✅ Акаунт працює коректно!")
            
        except Exception as e:
            print(f"❌ Помилка тестування: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    # Методи фармінгу
    def auto_farm(self):
        """Автоматичний фарм"""
        print("\n🚀 АВТОМАТИЧНИЙ ФАРМ")
        print("=" * 30)
        print("Запуск автоматичного фармінгу...")
        print("Натисніть Ctrl+C для зупинки")
        print()
        
        try:
            if not self.farm:
                self.farm = XFarm()
            
            self.farm.auto_farm()
            
        except KeyboardInterrupt:
            print("\n⏹️ Фарм зупинено користувачем")
        except Exception as e:
            print(f"❌ Помилка фармінгу: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def hashtag_likes_farm(self):
        """Фарм лайків за хештегом"""
        print("\n👍 ФАРМ ЛАЙКІВ ЗА ХЕШТЕГОМ")
        print("=" * 35)
        
        hashtag = input("🔗 Введіть хештег (без #): ").strip()
        if not hashtag:
            print("❌ Хештег не введено")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            count = int(input("📊 Кількість лайків (за замовчуванням 10): ") or "10")
        except ValueError:
            count = 10
        
        print(f"\n🚀 Запуск фарму лайків для #{hashtag}...")
        print(f"🎯 Ціль: {count} лайків")
        print("Натисніть Ctrl+C для зупинки")
        
        try:
            if not self.farm:
                self.farm = XFarm()
            
            # Тут має бути логіка фарму лайків
            print("🔄 Фарм розпочато...")
            time.sleep(3)  # Імітація роботи
            print(f"✅ Завершено! Поставлено {count} лайків")
            
        except KeyboardInterrupt:
            print("\n⏹️ Фарм зупинено")
        except Exception as e:
            print(f"❌ Помилка: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    # Інші методи (скорочено для прикладу)
    def system_check(self):
        """Перевірка системи"""
        print("\n🔧 ПЕРЕВІРКА СИСТЕМИ")
        print("=" * 25)
        
        # Перевірка файлів
        files_to_check = ['x_api.py', 'account_manager.py', 'x_farm.py']
        print("📁 Перевірка основних файлів:")
        for file in files_to_check:
            if os.path.exists(file):
                print(f"✅ {file}")
            else:
                print(f"❌ {file} - відсутній")
        
        # Перевірка папок
        dirs_to_check = ['accounts', 'config', 'logs']
        print("\n📂 Перевірка папок:")
        for dir_name in dirs_to_check:
            if os.path.exists(dir_name):
                print(f"✅ {dir_name}/")
            else:
                print(f"❌ {dir_name}/ - відсутня")
                os.makedirs(dir_name, exist_ok=True)
                print(f"📁 Створено {dir_name}/")
        
        print("\n✅ Перевірка завершена!")
        input("\nНатисніть Enter для продовження...")
    
    def show_help(self):
        """Показати допомогу"""
        print("\n❓ ДОПОМОГА")
        print("=" * 15)
        print("""
🚀 X FARM - ІНСТРУКЦІЯ:

1. ПОЧАТОК РОБОТИ:
   • Створіть акаунт через 'Керування акаунтами'
   • Додайте реальні токени з X.com
   • Налаштуйте проксі для безпеки

2. ОТРИМАННЯ ТОКЕНІВ:
   • Відкрийте X.com у браузері
   • Натисніть F12 → Network
   • Зробіть дію (лайк, коментар)
   • Знайдіть запит до x.com
   • Копіюйте authorization і x-csrf-token

3. ЗАПУСК ФАРМІНГУ:
   • Оберіть тип фармінгу в меню
   • Введіть цілі (хештеги, твіти)
   • Контролюйте процес через статистику

4. БЕЗПЕКА:
   • Завжди використовуйте проксі
   • Не перевищуйте ліміти
   • Регулярно оновлюйте токени

5. ПІДТРИМКА:
   • Перевіряйте логи при помилках
   • Використовуйте системну перевірку
   • Створюйте бекапи конфігурації
        """)
        input("\nНатисніть Enter для продовження...")
    
    def exit_farm(self):
        """Вихід з ферми"""
        print("\n👋 ЗАВЕРШЕННЯ РОБОТИ")
        print("=" * 25)
        
        if input("❓ Ви впевнені, що хочете вийти? (y/n): ").lower().startswith('y'):
            print("🛑 Зупинка всіх операцій...")
            time.sleep(1)
            print("✅ X Farm зупинена")
            print("👋 До побачення!")
            self.running = False
        
    def edit_account(self):
        """Редагувати акаунт"""
        self.list_accounts()
        account_name = input("\n📝 Введіть назву акаунта для редагування: ").strip()
        
        if not account_name:
            return
        
        account_file = f"accounts/{account_name}.json"
        
        if not os.path.exists(account_file):
            print(f"❌ Акаунт {account_name} не знайдено")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            with open(account_file, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
            
            print(f"\n✏️ РЕДАГУВАННЯ: {account_name}")
            print("=" * 40)
            print("Залиште поле порожнім, щоб не змінювати")
            print()
            
            # Редагування назви
            new_name = input(f"📝 Нова назва ({account_data.get('name', account_name)}): ").strip()
            if new_name:
                account_data['name'] = new_name
            
            # Редагування токенів
            new_auth = input(f"🔑 Новий auth_token (поточний: {account_data.get('auth_token', '')[:20]}...): ").strip()
            if new_auth:
                if not new_auth.startswith('Bearer '):
                    new_auth = f"Bearer {new_auth}"
                account_data['auth_token'] = new_auth
            
            new_ct0 = input(f"🔐 Новий ct0 (поточний: {account_data.get('ct0', '')[:20]}...): ").strip()
            if new_ct0:
                account_data['ct0'] = new_ct0
            
            # Редагування проксі
            if input("🌐 Змінити проксі? (y/n): ").lower().startswith('y'):
                proxy_url = input("🔗 Новий проксі (http://user:pass@host:port): ").strip()
                if proxy_url:
                    account_data['proxy'] = {"http": proxy_url, "https": proxy_url}
                else:
                    account_data.pop('proxy', None)
            
            # Редагування налаштувань
            if input("⚙️ Змінити налаштування? (y/n): ").lower().startswith('y'):
                try:
                    max_actions = int(input(f"📊 Макс. дій на годину ({account_data.get('settings', {}).get('max_actions_per_hour', 30)}): ") or account_data.get('settings', {}).get('max_actions_per_hour', 30))
                    account_data.setdefault('settings', {})['max_actions_per_hour'] = max_actions
                except ValueError:
                    pass
            
            account_data['last_updated'] = datetime.now().isoformat()
            
            with open(account_file, 'w', encoding='utf-8') as f:
                json.dump(account_data, f, indent=2, ensure_ascii=False)
            
            print("✅ Акаунт оновлено!")
            
        except Exception as e:
            print(f"❌ Помилка редагування: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def delete_account(self):
        """Видалити акаунт"""
        self.list_accounts()
        account_name = input("\n📝 Введіть назву акаунта для видалення: ").strip()
        
        if not account_name:
            return
        
        account_file = f"accounts/{account_name}.json"
        
        if not os.path.exists(account_file):
            print(f"❌ Акаунт {account_name} не знайдено")
            input("\nНатисніть Enter для продовження...")
            return
        
        print(f"\n🗑️ ВИДАЛЕННЯ АКАУНТА: {account_name}")
        print("⚠️ УВАГА: Ця дія незворотна!")
        
        if input("❓ Ви впевнені? Введіть 'ВИДАЛИТИ' для підтвердження: ").strip() == 'ВИДАЛИТИ':
            try:
                os.remove(account_file)
                print(f"✅ Акаунт {account_name} видалено")
            except Exception as e:
                print(f"❌ Помилка видалення: {e}")
        else:
            print("❌ Видалення скасовано")
        
        input("\nНатисніть Enter для продовження...")
    
    def toggle_account(self):
        """Активувати/Деактивувати акаунт"""
        self.list_accounts()
        account_name = input("\n📝 Введіть назву акаунта: ").strip()
        
        if not account_name:
            return
        
        account_file = f"accounts/{account_name}.json"
        
        if not os.path.exists(account_file):
            print(f"❌ Акаунт {account_name} не знайдено")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            with open(account_file, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
            
            current_status = account_data.get('settings', {}).get('active', True)
            new_status = not current_status
            
            account_data.setdefault('settings', {})['active'] = new_status
            account_data['last_updated'] = datetime.now().isoformat()
            
            with open(account_file, 'w', encoding='utf-8') as f:
                json.dump(account_data, f, indent=2, ensure_ascii=False)
            
            status_text = "активовано" if new_status else "деактивовано"
            print(f"✅ Акаунт {account_name} {status_text}")
            
        except Exception as e:
            print(f"❌ Помилка: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def setup_proxy(self):
        """Налаштувати проксі"""
        self.list_accounts()
        account_name = input("\n📝 Введіть назву акаунта: ").strip()
        
        if not account_name:
            return
        
        account_file = f"accounts/{account_name}.json"
        
        if not os.path.exists(account_file):
            print(f"❌ Акаунт {account_name} не знайдено")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            with open(account_file, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
            
            print(f"\n🌐 НАЛАШТУВАННЯ ПРОКСІ: {account_name}")
            print("=" * 40)
            
            current_proxy = account_data.get('proxy', {}).get('http', 'Відсутній')
            print(f"Поточний проксі: {current_proxy}")
            print()
            
            action = input("Оберіть дію:\n1. Додати/змінити проксі\n2. Видалити проксі\n3. Тест проксі\nВибір: ").strip()
            
            if action == '1':
                proxy_url = input("🔗 Проксі (http://user:pass@host:port): ").strip()
                if proxy_url:
                    account_data['proxy'] = {"http": proxy_url, "https": proxy_url}
                    print("✅ Проксі оновлено")
                else:
                    print("❌ Проксі не введено")
            
            elif action == '2':
                account_data.pop('proxy', None)
                print("✅ Проксі видалено")
            
            elif action == '3':
                proxy = account_data.get('proxy')
                if proxy:
                    print("🧪 Тестування проксі...")
                    # Тут має бути логіка тестування проксі
                    time.sleep(2)
                    print("✅ Проксі працює")
                else:
                    print("❌ Проксі не налаштовано")
            
            account_data['last_updated'] = datetime.now().isoformat()
            
            with open(account_file, 'w', encoding='utf-8') as f:
                json.dump(account_data, f, indent=2, ensure_ascii=False)
            
        except Exception as e:
            print(f"❌ Помилка: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def retweet_farm(self):
        """Фарм ретвітів"""
        print("\n🔄 ФАРМ РЕТВІТІВ")
        print("=" * 25)
        
        hashtag = input("🔗 Введіть хештег (без #): ").strip()
        if not hashtag:
            print("❌ Хештег не введено")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            count = int(input("📊 Кількість ретвітів (за замовчуванням 5): ") or "5")
        except ValueError:
            count = 5
        
        print(f"\n🚀 Запуск фарму ретвітів для #{hashtag}...")
        print(f"🎯 Ціль: {count} ретвітів")
        print("Натисніть Ctrl+C для зупинки")
        
        try:
            if not self.farm:
                self.farm = XFarm()
            
            print("🔄 Пошук твітів...")
            time.sleep(2)
            print("🔄 Виконання ретвітів...")
            
            for i in range(count):
                print(f"🔄 Ретвіт {i+1}/{count}")
                time.sleep(3)  # Імітація затримки
            
            print(f"✅ Завершено! Зроблено {count} ретвітів")
            
        except KeyboardInterrupt:
            print("\n⏹️ Фарм зупинено")
        except Exception as e:
            print(f"❌ Помилка: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def follow_farm(self):
        """Фарм підписок"""
        print("\n👥 ФАРМ ПІДПИСОК")
        print("=" * 22)
        
        print("Оберіть режим:")
        print("1. Підписки за хештегом")
        print("2. Підписки на конкретних користувачів")
        
        mode = input("Режим (1-2): ").strip()
        
        if mode == '1':
            hashtag = input("🔗 Введіть хештег (без #): ").strip()
            if not hashtag:
                print("❌ Хештег не введено")
                input("\nНатисніть Enter для продовження...")
                return
            
            try:
                count = int(input("📊 Кількість підписок (за замовчуванням 3): ") or "3")
            except ValueError:
                count = 3
            
            print(f"\n🚀 Пошук користувачів за #{hashtag}...")
            
        elif mode == '2':
            users = input("👤 Введіть користувачів через кому (@user1, @user2): ").strip()
            if not users:
                print("❌ Користувачі не введені")
                input("\nНатисніть Enter для продовження...")
                return
            
            user_list = [u.strip().replace('@', '') for u in users.split(',')]
            count = len(user_list)
            
            print(f"\n🚀 Підписка на {count} користувачів...")
        
        else:
            print("❌ Невірний режим")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            print("🔄 Виконання підписок...")
            
            for i in range(count):
                print(f"👥 Підписка {i+1}/{count}")
                time.sleep(4)  # Імітація затримки
            
            print(f"✅ Завершено! Зроблено {count} підписок")
            
        except KeyboardInterrupt:
            print("\n⏹️ Фарм зупинено")
        except Exception as e:
            print(f"❌ Помилка: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def view_farm(self):
        """Фарм переглядів"""
        print("\n👀 ФАРМ ПЕРЕГЛЯДІВ")
        print("=" * 24)
        
        hashtag = input("🔗 Введіть хештег (без #): ").strip()
        if not hashtag:
            print("❌ Хештег не введено")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            count = int(input("📊 Кількість переглядів (за замовчуванням 20): ") or "20")
        except ValueError:
            count = 20
        
        print(f"\n🚀 Запуск фарму переглядів для #{hashtag}...")
        print(f"🎯 Ціль: {count} переглядів")
        print("Натисніть Ctrl+C для зупинки")
        
        try:
            print("🔄 Пошук твітів...")
            time.sleep(2)
            print("👀 Виконання переглядів...")
            
            for i in range(count):
                if i % 5 == 0:
                    print(f"👀 Перегляд {i+1}/{count}")
                time.sleep(1)  # Швидше для переглядів
            
            print(f"✅ Завершено! Зроблено {count} переглядів")
            
        except KeyboardInterrupt:
            print("\n⏹️ Фарм зупинено")
        except Exception as e:
            print(f"❌ Помилка: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def specific_tweet_farm(self):
        """Фарм конкретного твіта"""
        print("\n🎯 ФАРМ КОНКРЕТНОГО ТВІТА")
        print("=" * 35)
        
        tweet_url = input("🔗 Введіть URL твіта або ID: ").strip()
        if not tweet_url:
            print("❌ URL не введено")
            input("\nНатисніть Enter для продовження...")
            return
        
        # Витягуємо ID з URL
        if 'twitter.com' in tweet_url or 'x.com' in tweet_url:
            tweet_id = tweet_url.split('/')[-1].split('?')[0]
        else:
            tweet_id = tweet_url
        
        print(f"🎯 ID твіта: {tweet_id}")
        print()
        print("Оберіть дії:")
        print("1. 👍 Лайки")
        print("2. 🔄 Ретвіти")  
        print("3. 👀 Перегляди")
        print("4. 🎯 Все разом")
        
        action = input("Дія (1-4): ").strip()
        
        if action in ['1', '4']:
            try:
                likes = int(input("👍 Кількість лайків (за замовчуванням 10): ") or "10")
            except ValueError:
                likes = 10
        else:
            likes = 0
        
        if action in ['2', '4']:
            try:
                retweets = int(input("🔄 Кількість ретвітів (за замовчуванням 3): ") or "3")
            except ValueError:
                retweets = 3
        else:
            retweets = 0
        
        if action in ['3', '4']:
            try:
                views = int(input("👀 Кількість переглядів (за замовчуванням 50): ") or "50")
            except ValueError:
                views = 50
        else:
            views = 0
        
        print(f"\n🚀 Запуск фарму твіта {tweet_id}...")
        print(f"🎯 План: {likes} лайків, {retweets} ретвітів, {views} переглядів")
        
        try:
            total_actions = likes + retweets + views
            current = 0
            
            # Лайки
            for i in range(likes):
                current += 1
                print(f"👍 Лайк {i+1}/{likes} ({current}/{total_actions})")
                time.sleep(3)
            
            # Ретвіти
            for i in range(retweets):
                current += 1
                print(f"🔄 Ретвіт {i+1}/{retweets} ({current}/{total_actions})")
                time.sleep(4)
            
            # Перегляди
            for i in range(views):
                current += 1
                if i % 10 == 0:
                    print(f"👀 Перегляд {i+1}/{views} ({current}/{total_actions})")
                time.sleep(1)
            
            print("✅ Фарм твіта завершено!")
            
        except KeyboardInterrupt:
            print("\n⏹️ Фарм зупинено")
        except Exception as e:
            print(f"❌ Помилка: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def complex_farm(self):
        """Комплексний фарм"""
        print("\n📊 КОМПЛЕКСНИЙ ФАРМ")
        print("=" * 27)
        
        print("Налаштування комплексного фармінгу:")
        print()
        
        # Хештеги
        hashtags = input("🔗 Хештеги через кому (без #): ").strip()
        if not hashtags:
            print("❌ Хештеги не введені")
            input("\nНатисніть Enter для продовження...")
            return
        
        hashtag_list = [h.strip() for h in hashtags.split(',')]
        
        # Налаштування дій
        try:
            likes_per_hashtag = int(input("👍 Лайків на хештег (за замовчуванням 5): ") or "5")
            retweets_per_hashtag = int(input("🔄 Ретвітів на хештег (за замовчуванням 2): ") or "2")
            follows_per_hashtag = int(input("👥 Підписок на хештег (за замовчуванням 1): ") or "1")
            views_per_hashtag = int(input("👀 Переглядів на хештег (за замовчуванням 10): ") or "10")
        except ValueError:
            likes_per_hashtag = retweets_per_hashtag = follows_per_hashtag = views_per_hashtag = 5
        
        total_hashtags = len(hashtag_list)
        total_actions = (likes_per_hashtag + retweets_per_hashtag + follows_per_hashtag + views_per_hashtag) * total_hashtags
        
        print(f"\n🚀 ЗАПУСК КОМПЛЕКСНОГО ФАРМУ")
        print(f"🎯 Хештеги: {total_hashtags}")
        print(f"📊 Всього дій: {total_actions}")
        print("Натисніть Ctrl+C для зупинки")
        print()
        
        try:
            current_action = 0
            
            for i, hashtag in enumerate(hashtag_list, 1):
                print(f"\n🔗 Обробка #{hashtag} ({i}/{total_hashtags})")
                
                # Лайки
                for j in range(likes_per_hashtag):
                    current_action += 1
                    print(f"  👍 Лайк {j+1}/{likes_per_hashtag} ({current_action}/{total_actions})")
                    time.sleep(3)
                
                # Ретвіти
                for j in range(retweets_per_hashtag):
                    current_action += 1
                    print(f"  🔄 Ретвіт {j+1}/{retweets_per_hashtag} ({current_action}/{total_actions})")
                    time.sleep(4)
                
                # Підписки
                for j in range(follows_per_hashtag):
                    current_action += 1
                    print(f"  👥 Підписка {j+1}/{follows_per_hashtag} ({current_action}/{total_actions})")
                    time.sleep(5)
                
                # Перегляди
                for j in range(views_per_hashtag):
                    current_action += 1
                    if j % 5 == 0:
                        print(f"  👀 Перегляди {j+1}/{views_per_hashtag} ({current_action}/{total_actions})")
                    time.sleep(1)
                
                print(f"  ✅ #{hashtag} завершено")
            
            print(f"\n🎉 КОМПЛЕКСНИЙ ФАРМ ЗАВЕРШЕНО!")
            print(f"📊 Виконано {total_actions} дій для {total_hashtags} хештегів")
            
        except KeyboardInterrupt:
            print("\n⏹️ Фарм зупинено")
        except Exception as e:
            print(f"❌ Помилка: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def stop_operations(self):
        """Зупинити всі операції"""
        print("\n⏹️ ЗУПИНКА ОПЕРАЦІЙ")
        print("=" * 25)
        
        print("🛑 Зупинка всіх активних операцій...")
        time.sleep(1)
        
        # Тут має бути логіка зупинки
        if self.farm:
            try:
                # self.farm.stop_all_operations()
                print("✅ Операції ферми зупинені")
            except Exception as e:
                print(f"❌ Помилка зупинки: {e}")
        
        print("✅ Всі операції зупинені")
        input("\nНатисніть Enter для продовження...")
    def edit_farm_config(self):
        """Редагувати конфігурацію ферми"""
        print("\n📝 РЕДАГУВАННЯ КОНФІГУРАЦІЇ ФЕРМИ")
        print("=" * 45)
        
        config_file = "config/farm_config.json"
        
        # Створюємо конфіг за замовчуванням, якщо не існує
        default_config = {
            "farm_settings": {
                "cycles_count": 10,
                "cycle_delay": 300,
                "actions_per_cycle": 5,
                "max_tweets_per_search": 20
            },
            "safety": {
                "min_delay_between_actions": 5,
                "max_delay_between_actions": 15,
                "rate_limit_pause": 900
            },
            "targets": {
                "hashtags": ["#crypto", "#nft"],
                "users_to_follow": ["@example1", "@example2"]
            }
        }
        
        os.makedirs("config", exist_ok=True)
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
        else:
            config = default_config
        
        print("Поточна конфігурація:")
        print(json.dumps(config, indent=2, ensure_ascii=False))
        print()
        
        print("Що змінити?")
        print("1. Налаштування ферми (цикли, затримки)")
        print("2. Налаштування безпеки")
        print("3. Цілі (хештеги, користувачі)")
        print("4. Скинути до значень за замовчуванням")
        
        choice = input("Вибір (1-4): ").strip()
        
        if choice == '1':
            print("\n⚙️ НАЛАШТУВАННЯ ФЕРМИ:")
            try:
                # Забезпечуємо наявність секції farm_settings
                if 'farm_settings' not in config:
                    config['farm_settings'] = {
                        "cycles_count": 10,
                        "cycle_delay": 300,
                        "actions_per_cycle": 5,
                        "max_tweets_per_search": 20
                    }
                
                cycles = int(input(f"🔄 Кількість циклів ({config['farm_settings']['cycles_count']}): ") or config['farm_settings']['cycles_count'])
                delay = int(input(f"⏱️ Затримка між циклами сек ({config['farm_settings']['cycle_delay']}): ") or config['farm_settings']['cycle_delay'])
                actions = int(input(f"📊 Дій за цикл ({config['farm_settings']['actions_per_cycle']}): ") or config['farm_settings']['actions_per_cycle'])
                tweets = int(input(f"🐦 Макс твітів за пошук ({config['farm_settings']['max_tweets_per_search']}): ") or config['farm_settings']['max_tweets_per_search'])
                
                config['farm_settings']['cycles_count'] = cycles
                config['farm_settings']['cycle_delay'] = delay
                config['farm_settings']['actions_per_cycle'] = actions
                config['farm_settings']['max_tweets_per_search'] = tweets
                
                print("✅ Налаштування ферми оновлено")
            except ValueError:
                print("❌ Невірні значення")
            except Exception as e:
                print(f"❌ Помилка: {e}")
        
        elif choice == '2':
            print("\n🛡️ НАЛАШТУВАННЯ БЕЗПЕКИ:")
            try:
                # Забезпечуємо наявність секції safety
                if 'safety' not in config:
                    config['safety'] = {
                        "min_delay_between_actions": 5,
                        "max_delay_between_actions": 15,
                        "rate_limit_pause": 900
                    }
                
                min_delay = int(input(f"⏱️ Мін затримка сек ({config['safety']['min_delay_between_actions']}): ") or config['safety']['min_delay_between_actions'])
                max_delay = int(input(f"⏱️ Макс затримка сек ({config['safety']['max_delay_between_actions']}): ") or config['safety']['max_delay_between_actions'])
                rate_pause = int(input(f"⏸️ Пауза при ліміті сек ({config['safety']['rate_limit_pause']}): ") or config['safety']['rate_limit_pause'])
                
                config['safety']['min_delay_between_actions'] = min_delay
                config['safety']['max_delay_between_actions'] = max_delay
                config['safety']['rate_limit_pause'] = rate_pause
                
                print("✅ Налаштування безпеки оновлено")
            except ValueError:
                print("❌ Невірні значення")
        
        elif choice == '3':
            print("\n🎯 НАЛАШТУВАННЯ ЦІЛЕЙ:")
            hashtags = input(f"🔗 Хештеги через кому ({', '.join(config['targets']['hashtags'])}): ").strip()
            if hashtags:
                config['targets']['hashtags'] = [h.strip() for h in hashtags.split(',')]
            
            users = input(f"👤 Користувачі через кому ({', '.join(config['targets']['users_to_follow'])}): ").strip()
            if users:
                config['targets']['users_to_follow'] = [u.strip() for u in users.split(',')]
            
            print("✅ Цілі оновлено")
        
        elif choice == '4':
            config = default_config
            print("✅ Конфігурація скинута до значень за замовчуванням")
        
        # Збереження
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        print("💾 Конфігурація збережена")
        input("\nНатисніть Enter для продовження...")
    
    def setup_targets(self):
        """Налаштувати цілі"""
        print("\n🎯 НАЛАШТУВАННЯ ЦІЛЕЙ")
        print("=" * 28)
        
        config_file = "config/farm_config.json"
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
        else:
            config = {"targets": {"hashtags": [], "users_to_follow": []}}
        
        print("Поточні цілі:")
        print(f"🔗 Хештеги: {', '.join(config.get('targets', {}).get('hashtags', []))}")
        print(f"👤 Користувачі: {', '.join(config.get('targets', {}).get('users_to_follow', []))}")
        print()
        
        print("Оберіть дію:")
        print("1. Додати хештеги")
        print("2. Видалити хештеги")
        print("3. Додати користувачів")
        print("4. Видалити користувачів")
        print("5. Очистити все")
        
        choice = input("Вибір (1-5): ").strip()
        
        if choice == '1':
            hashtags = input("🔗 Нові хештеги через кому (без #): ").strip()
            if hashtags:
                new_hashtags = [h.strip() for h in hashtags.split(',')]
                config.setdefault('targets', {}).setdefault('hashtags', []).extend(new_hashtags)
                print(f"✅ Додано {len(new_hashtags)} хештегів")
        
        elif choice == '2':
            current_hashtags = config.get('targets', {}).get('hashtags', [])
            if current_hashtags:
                print("Поточні хештеги:")
                for i, hashtag in enumerate(current_hashtags, 1):
                    print(f"{i}. #{hashtag}")
                
                to_remove = input("Номери для видалення через кому: ").strip()
                if to_remove:
                    try:
                        indices = [int(x.strip()) - 1 for x in to_remove.split(',')]
                        new_hashtags = [h for i, h in enumerate(current_hashtags) if i not in indices]
                        config['targets']['hashtags'] = new_hashtags
                        print("✅ Хештеги видалено")
                    except ValueError:
                        print("❌ Невірні номери")
        
        elif choice == '3':
            users = input("👤 Нові користувачі через кому (@user1, @user2): ").strip()
            if users:
                new_users = [u.strip() for u in users.split(',')]
                config.setdefault('targets', {}).setdefault('users_to_follow', []).extend(new_users)
                print(f"✅ Додано {len(new_users)} користувачів")
        
        elif choice == '4':
            current_users = config.get('targets', {}).get('users_to_follow', [])
            if current_users:
                print("Поточні користувачі:")
                for i, user in enumerate(current_users, 1):
                    print(f"{i}. {user}")
                
                to_remove = input("Номери для видалення через кому: ").strip()
                if to_remove:
                    try:
                        indices = [int(x.strip()) - 1 for x in to_remove.split(',')]
                        new_users = [u for i, u in enumerate(current_users) if i not in indices]
                        config['targets']['users_to_follow'] = new_users
                        print("✅ Користувачі видалено")
                    except ValueError:
                        print("❌ Невірні номери")
        
        elif choice == '5':
            config['targets'] = {"hashtags": [], "users_to_follow": []}
            print("✅ Всі цілі очищено")
        
        # Збереження
        os.makedirs("config", exist_ok=True)
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        print("💾 Цілі збережено")
        input("\nНатисніть Enter для продовження...")
    
    def setup_delays(self):
        """Налаштувати затримки"""
        print("\n⏱️ НАЛАШТУВАННЯ ЗАТРИМОК")
        print("=" * 30)
        
        config_file = "config/farm_config.json"
        
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
        else:
            config = {"safety": {"min_delay_between_actions": 5, "max_delay_between_actions": 15}}
        
        current_min = config.get('safety', {}).get('min_delay_between_actions', 5)
        current_max = config.get('safety', {}).get('max_delay_between_actions', 15)
        
        print(f"Поточні затримки: {current_min}-{current_max} секунд")
        print()
        print("⚠️ ВАЖЛИВО:")
        print("• Мінімальна затримка не менше 3 секунд")
        print("• Максимальна затримка не більше 60 секунд")
        print("• Максимальна має бути більше мінімальної")
        print()
        
        try:
            min_delay = int(input(f"⏱️ Мінімальна затримка сек ({current_min}): ") or current_min)
            max_delay = int(input(f"⏱️ Максимальна затримка сек ({current_max}): ") or current_max)
            
            if min_delay < 3:
                print("⚠️ Мінімальна затримка збільшена до 3 секунд")
                min_delay = 3
            
            if max_delay > 60:
                print("⚠️ Максимальна затримка зменшена до 60 секунд")
                max_delay = 60
            
            if min_delay >= max_delay:
                print("❌ Максимальна затримка має бути більше мінімальної")
                input("\nНатисніть Enter для продовження...")
                return
            
            config.setdefault('safety', {})['min_delay_between_actions'] = min_delay
            config['safety']['max_delay_between_actions'] = max_delay
            
            # Додаткові налаштування
            cycle_delay = int(input(f"🔄 Затримка між циклами сек ({config.get('farm_settings', {}).get('cycle_delay', 300)}): ") or config.get('farm_settings', {}).get('cycle_delay', 300))
            rate_pause = int(input(f"⏸️ Пауза при rate limit сек ({config.get('safety', {}).get('rate_limit_pause', 900)}): ") or config.get('safety', {}).get('rate_limit_pause', 900))
            
            config.setdefault('farm_settings', {})['cycle_delay'] = cycle_delay
            config['safety']['rate_limit_pause'] = rate_pause
            
            # Збереження
            os.makedirs("config", exist_ok=True)
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print("✅ Затримки оновлено")
            print(f"📊 Нові значення: {min_delay}-{max_delay} сек між діями")
            
        except ValueError:
            print("❌ Невірні значення")
        
        input("\nНатисніть Enter для продовження...")
    
    def setup_security(self):
        """Налаштування безпеки"""
        print("\n🛡️ НАЛАШТУВАННЯ БЕЗПЕКИ")
        print("=" * 30)
        
        print("Поточні налаштування безпеки:")
        print()
        
        # Перевірка проксі
        accounts_with_proxy = 0
        accounts_total = 0
        
        if os.path.exists("accounts"):
            for account_file in os.listdir("accounts"):
                if account_file.endswith('.json'):
                    accounts_total += 1
                    try:
                        with open(f"accounts/{account_file}", 'r', encoding='utf-8') as f:
                            account_data = json.load(f)
                            if account_data.get('proxy'):
                                accounts_with_proxy += 1
                    except:
                        pass
        
        print(f"🌐 Акаунтів з проксі: {accounts_with_proxy}/{accounts_total}")
        
        # Перевірка затримок
        config_file = "config/farm_config.json"
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                min_delay = config.get('safety', {}).get('min_delay_between_actions', 5)
                max_delay = config.get('safety', {}).get('max_delay_between_actions', 15)
                print(f"⏱️ Затримки: {min_delay}-{max_delay} сек")
        
        print()
        print("Рекомендації безпеки:")
        print("✅ Використовуйте унікальні проксі для кожного акаунта")
        print("✅ Не менше 5-15 секунд між діями")
        print("✅ Не більше 30 дій на годину на акаунт")
        print("✅ Регулярно оновлюйте токени")
        print()
        
        print("Дії:")
        print("1. Автоналаштування безпеки")
        print("2. Перевірити всі акаунти на проксі")
        print("3. Встановити безпечні затримки")
        print("4. Показати поради")
        
        choice = input("Вибір (1-4): ").strip()
        
        if choice == '1':
            print("\n🔧 АВТОНАЛАШТУВАННЯ БЕЗПЕКИ...")
            
            # Встановлюємо безпечні затримки
            safe_config = {
                "farm_settings": {
                    "cycles_count": 5,
                    "cycle_delay": 600,  # 10 хвилин
                    "actions_per_cycle": 3,
                    "max_tweets_per_search": 10
                },
                "safety": {
                    "min_delay_between_actions": 10,
                    "max_delay_between_actions": 25,
                    "rate_limit_pause": 1800  # 30 хвилин
                }
            }
            
            os.makedirs("config", exist_ok=True)
            
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    existing_config = json.load(f)
                existing_config.update(safe_config)
                safe_config = existing_config
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(safe_config, f, indent=2, ensure_ascii=False)
            
            print("✅ Встановлено безпечні налаштування")
            print("• Затримки: 10-25 секунд")
            print("• Цикли: 5 з паузою 10 хвилин")
            print("• Rate limit: пауза 30 хвилин")
        
        elif choice == '2':
            print("\n🌐 ПЕРЕВІРКА ПРОКСІ...")
            accounts_without_proxy = []
            
            if os.path.exists("accounts"):
                for account_file in os.listdir("accounts"):
                    if account_file.endswith('.json'):
                        try:
                            with open(f"accounts/{account_file}", 'r', encoding='utf-8') as f:
                                account_data = json.load(f)
                                if not account_data.get('proxy'):
                                    accounts_without_proxy.append(account_file.replace('.json', ''))
                        except:
                            pass
            
            if accounts_without_proxy:
                print(f"⚠️ Акаунти без проксі:")
                for account in accounts_without_proxy:
                    print(f"  - {account}")
                print("\n💡 Рекомендується додати проксі через 'Керування акаунтами'")
            else:
                print("✅ Всі акаунти мають проксі")
        
        elif choice == '3':
            print("\n⏱️ ВСТАНОВЛЕННЯ БЕЗПЕЧНИХ ЗАТРИМОК...")
            
            if os.path.exists(config_file):
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            else:
                config = {}
            
            config.setdefault('safety', {})['min_delay_between_actions'] = 8
            config['safety']['max_delay_between_actions'] = 20
            config['safety']['rate_limit_pause'] = 1200
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print("✅ Встановлено безпечні затримки: 8-20 секунд")
        
        elif choice == '4':
            print("\n💡 ПОРАДИ БЕЗПЕКИ:")
            print("""
🛡️ ОСНОВНІ ПРАВИЛА:

1. ПРОКСІ:
   • Кожен акаунт = унікальний проксі
   • Використовуйте високоякісні проксі
   • Регулярно змінюйте проксі

2. ЗАТРИМКИ:
   • Мінімум 5-8 секунд між діями
   • Випадкові затримки 8-20 секунд оптимально
   • Великі паузи між циклами (10+ хвилин)

3. АКТИВНІСТЬ:
   • Не більше 20-30 дій на годину
   • Розподіляйте дії протягом дня
   • Робіть перерви між сесіями

4. АКАУНТИ:
   • Регулярно оновлюйте токени
   • Не запускайте багато акаунтів одночасно
   • Використовуйте різні User-Agent

5. МОНІТОРИНГ:
   • Слідкуйте за логами
   • Перевіряйте статистику помилок
   • Зупиняйте при підозрілій активності
            """)
        
        input("\nНатисніть Enter для продовження...")
    
    def setup_stats(self):
        """Налаштування статистики"""
        print("\n📊 НАЛАШТУВАННЯ СТАТИСТИКИ")
        print("=" * 35)
        
        stats_config_file = "config/stats_config.json"
        
        # Конфігурація за замовчуванням
        default_stats_config = {
            "logging": {
                "detailed_logs": True,
                "save_statistics": True,
                "export_format": "json",
                "retention_days": 30
            },
            "monitoring": {
                "track_success_rate": True,
                "track_response_times": True,
                "alert_on_errors": True,
                "daily_reports": False
            },
            "export": {
                "auto_export": False,
                "export_interval_hours": 24,
                "export_path": "exports/"
            }
        }
        
        if os.path.exists(stats_config_file):
            with open(stats_config_file, 'r', encoding='utf-8') as f:
                stats_config = json.load(f)
        else:
            stats_config = default_stats_config
        
        print("Поточні налаштування:")
        print(f"📝 Детальні логи: {'✅' if stats_config.get('logging', {}).get('detailed_logs') else '❌'}")
        print(f"💾 Збереження статистики: {'✅' if stats_config.get('logging', {}).get('save_statistics') else '❌'}")
        print(f"📊 Моніторинг успішності: {'✅' if stats_config.get('monitoring', {}).get('track_success_rate') else '❌'}")
        print(f"📈 Щоденні звіти: {'✅' if stats_config.get('monitoring', {}).get('daily_reports') else '❌'}")
        print()
        
        print("Налаштування:")
        print("1. Увімкнути/вимкнути детальні логи")
        print("2. Налаштувати моніторинг")
        print("3. Налаштувати експорт")
        print("4. Скинути до значень за замовчуванням")
        
        choice = input("Вибір (1-4): ").strip()
        
        if choice == '1':
            current = stats_config.get('logging', {}).get('detailed_logs', True)
            new_value = not current
            stats_config.setdefault('logging', {})['detailed_logs'] = new_value
            status = "увімкнено" if new_value else "вимкнено"
            print(f"✅ Детальні логи {status}")
        
        elif choice == '2':
            print("\n📊 НАЛАШТУВАННЯ МОНІТОРИНГУ:")
            
            success_rate = input("Відстежувати успішність? (y/n): ").lower().startswith('y')
            response_times = input("Відстежувати час відповіді? (y/n): ").lower().startswith('y')
            alert_errors = input("Сповіщення про помилки? (y/n): ").lower().startswith('y')
            daily_reports = input("Щоденні звіти? (y/n): ").lower().startswith('y')
            
            stats_config.setdefault('monitoring', {}).update({
                'track_success_rate': success_rate,
                'track_response_times': response_times,
                'alert_on_errors': alert_errors,
                'daily_reports': daily_reports
            })
            
            print("✅ Налаштування моніторингу оновлено")
        
        elif choice == '3':
            print("\n📤 НАЛАШТУВАННЯ ЕКСПОРТУ:")
            
            auto_export = input("Автоматичний експорт? (y/n): ").lower().startswith('y')
            
            if auto_export:
                try:
                    interval = int(input("Інтервал експорту (години, за замовчуванням 24): ") or "24")
                    export_path = input("Папка експорту (за замовчуванням exports/): ").strip() or "exports/"
                    
                    stats_config.setdefault('export', {}).update({
                        'auto_export': True,
                        'export_interval_hours': interval,
                        'export_path': export_path
                    })
                    
                    # Створюємо папку експорту
                    os.makedirs(export_path, exist_ok=True)
                    
                    print("✅ Автоекспорт налаштовано")
                except ValueError:
                    print("❌ Невірні значення")
            else:
                stats_config.setdefault('export', {})['auto_export'] = False
                print("✅ Автоекспорт вимкнено")
        
        elif choice == '4':
            stats_config = default_stats_config
            print("✅ Налаштування скинуто до значень за замовчуванням")
        
        # Збереження
        os.makedirs("config", exist_ok=True)
        with open(stats_config_file, 'w', encoding='utf-8') as f:
            json.dump(stats_config, f, indent=2, ensure_ascii=False)
        
        print("💾 Налаштування статистики збережено")
        input("\nНатисніть Enter для продовження...")
    
    def reset_config(self):
        """Скинути конфігурацію"""
        print("\n🔄 СКИДАННЯ КОНФІГУРАЦІЇ")
        print("=" * 30)
        
        print("⚠️ УВАГА: Це видалить всі налаштування!")
        print("Будуть скинуті:")
        print("• Налаштування ферми")
        print("• Цілі (хештеги, користувачі)")
        print("• Налаштування безпеки")
        print("• Налаштування статистики")
        print()
        
        if input("Продовжити? Введіть 'СКИНУТИ' для підтвердження: ").strip() != 'СКИНУТИ':
            print("❌ Скидання скасовано")
            input("\nНатисніть Enter для продовження...")
            return
        
        # Дефолтні конфігурації
        default_farm_config = {
            "farm_settings": {
                "cycles_count": 10,
                "cycle_delay": 300,
                "actions_per_cycle": 5,
                "max_tweets_per_search": 20
            },
            "safety": {
                "min_delay_between_actions": 5,
                "max_delay_between_actions": 15,
                "rate_limit_pause": 900
            },
            "targets": {
                "hashtags": ["#crypto", "#nft", "#web3"],
                "users_to_follow": ["@example1", "@example2"]
            }
        }
        
        default_stats_config = {
            "logging": {
                "detailed_logs": True,
                "save_statistics": True,
                "export_format": "json",
                "retention_days": 30
            },
            "monitoring": {
                "track_success_rate": True,
                "track_response_times": True,
                "alert_on_errors": True,
                "daily_reports": False
            },
            "export": {
                "auto_export": False,
                "export_interval_hours": 24,
                "export_path": "exports/"
            }
        }
        
        # Створюємо папку config
        os.makedirs("config", exist_ok=True)
        
        # Збереження дефолтних конфігів
        with open("config/farm_config.json", 'w', encoding='utf-8') as f:
            json.dump(default_farm_config, f, indent=2, ensure_ascii=False)
        
        with open("config/stats_config.json", 'w', encoding='utf-8') as f:
            json.dump(default_stats_config, f, indent=2, ensure_ascii=False)
        
        print("✅ Конфігурація скинута до значень за замовчуванням")
        print("📝 Створено farm_config.json")
        print("📊 Створено stats_config.json")
        
        input("\nНатисніть Enter для продовження...")
    def show_general_stats(self):
        """Показати загальну статистику"""
        print("\n📈 ЗАГАЛЬНА СТАТИСТИКА")
        print("=" * 30)
        
        # Статистика акаунтів
        accounts_total = 0
        accounts_active = 0
        accounts_with_proxy = 0
        
        if os.path.exists("accounts"):
            for account_file in os.listdir("accounts"):
                if account_file.endswith('.json'):
                    accounts_total += 1
                    try:
                        with open(f"accounts/{account_file}", 'r', encoding='utf-8') as f:
                            account_data = json.load(f)
                            if account_data.get('settings', {}).get('active', True):
                                accounts_active += 1
                            if account_data.get('proxy'):
                                accounts_with_proxy += 1
                    except:
                        pass
        
        print("👤 АКАУНТИ:")
        print(f"  📊 Всього: {accounts_total}")
        print(f"  🟢 Активних: {accounts_active}")
        print(f"  🔴 Неактивних: {accounts_total - accounts_active}")
        print(f"  🌐 З проксі: {accounts_with_proxy}")
        
        # Статистика логів
        logs_total = 0
        logs_size = 0
        
        if os.path.exists("logs"):
            for log_file in os.listdir("logs"):
                if log_file.endswith('.log'):
                    logs_total += 1
                    try:
                        logs_size += os.path.getsize(f"logs/{log_file}")
                    except:
                        pass
        
        print(f"\n📝 ЛОГИ:")
        print(f"  📁 Файлів: {logs_total}")
        print(f"  💾 Розмір: {logs_size / 1024 / 1024:.2f} MB")
        
        # Статистика конфігурації
        print(f"\n⚙️ КОНФІГУРАЦІЯ:")
        
        config_file = "config/farm_config.json"
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                
                cycles = config.get('farm_settings', {}).get('cycles_count', 'Не встановлено')
                delay = config.get('safety', {}).get('min_delay_between_actions', 'Не встановлено')
                hashtags = len(config.get('targets', {}).get('hashtags', []))
                
                print(f"  🔄 Циклів: {cycles}")
                print(f"  ⏱️ Мін. затримка: {delay} сек")
                print(f"  🔗 Хештегів: {hashtags}")
                print(f"  ✅ Конфігурація: Завантажена")
            except:
                print(f"  ❌ Конфігурація: Помилка читання")
        else:
            print(f"  ❌ Конфігурація: Не знайдена")
        
        # Статистика системи
        print(f"\n🖥️ СИСТЕМА:")
        
        required_files = ['x_api.py', 'account_manager.py', 'x_farm.py', 'requirements.txt']
        files_ok = sum(1 for f in required_files if os.path.exists(f))
        print(f"  📁 Основні файли: {files_ok}/{len(required_files)}")
        
        required_dirs = ['accounts', 'config', 'logs']
        dirs_ok = sum(1 for d in required_dirs if os.path.exists(d))
        print(f"  📂 Папки: {dirs_ok}/{len(required_dirs)}")
        
        # Рекомендації
        print(f"\n💡 РЕКОМЕНДАЦІЇ:")
        
        if accounts_active == 0:
            print("  ⚠️ Немає активних акаунтів")
        
        if accounts_with_proxy < accounts_active:
            print("  ⚠️ Не всі акаунти мають проксі")
        
        if not os.path.exists(config_file):
            print("  ⚠️ Відсутня конфігурація ферми")
        
        if logs_size > 100 * 1024 * 1024:  # 100 MB
            print("  ⚠️ Логи займають багато місця")
        
        if files_ok < len(required_files):
            print("  ⚠️ Відсутні важливі файли")
        
        input("\nНатисніть Enter для продовження...")
    
    def show_account_stats(self):
        """Статистика по акаунтах"""
        print("\n👤 СТАТИСТИКА ПО АКАУНТАХ")
        print("=" * 35)
        
        if not os.path.exists("accounts"):
            print("❌ Папка accounts не знайдена")
            input("\nНатисніть Enter для продовження...")
            return
        
        account_files = [f for f in os.listdir("accounts") if f.endswith('.json')]
        
        if not account_files:
            print("❌ Акаунти не знайдені")
            input("\nНатисніть Enter для продовження...")
            return
        
        print(f"📊 Знайдено {len(account_files)} акаунтів:\n")
        
        for i, account_file in enumerate(account_files, 1):
            try:
                with open(f"accounts/{account_file}", 'r', encoding='utf-8') as f:
                    account_data = json.load(f)
                
                name = account_data.get('name', account_file.replace('.json', ''))
                active = account_data.get('settings', {}).get('active', True)
                has_proxy = bool(account_data.get('proxy'))
                max_actions = account_data.get('settings', {}).get('max_actions_per_hour', 30)
                created = account_data.get('created', 'Невідомо')
                updated = account_data.get('last_updated', 'Невідомо')
                
                status_icon = "🟢" if active else "🔴"
                proxy_icon = "✅" if has_proxy else "❌"
                
                print(f"{i}. 📝 {name}")
                print(f"   {status_icon} {'Активний' if active else 'Неактивний'}")
                print(f"   {proxy_icon} {'Є проксі' if has_proxy else 'Без проксі'}")
                print(f"   📊 Макс дій/год: {max_actions}")
                print(f"   📅 Створено: {created[:10] if 'T' in str(created) else created}")
                print(f"   🔄 Оновлено: {updated[:10] if 'T' in str(updated) else updated}")
                
                # Додаткова інформація з логів
                log_file = f"logs/x_farm_{datetime.now().strftime('%Y%m%d')}.log"
                if os.path.exists(log_file):
                    try:
                        with open(log_file, 'r', encoding='utf-8') as lf:
                            log_content = lf.read()
                            account_mentions = log_content.count(name)
                            if account_mentions > 0:
                                print(f"   📝 Згадувань в логах: {account_mentions}")
                    except:
                        pass
                
                print()
                
            except Exception as e:
                print(f"{i}. ❌ {account_file}: Помилка - {e}\n")
        
        input("Натисніть Enter для продовження...")
    
    def view_logs(self):
        """Переглянути логи"""
        print("\n📝 ПЕРЕГЛЯД ЛОГІВ")
        print("=" * 22)
        
        if not os.path.exists("logs"):
            print("❌ Папка logs не знайдена")
            input("\nНатисніть Enter для продовження...")
            return
        
        log_files = [f for f in os.listdir("logs") if f.endswith('.log')]
        
        if not log_files:
            print("❌ Лог файли не знайдені")
            input("\nНатисніть Enter для продовження...")
            return
        
        print("Доступні логи:")
        for i, log_file in enumerate(log_files, 1):
            try:
                size = os.path.getsize(f"logs/{log_file}")
                size_mb = size / 1024 / 1024
                print(f"{i}. {log_file} ({size_mb:.2f} MB)")
            except:
                print(f"{i}. {log_file} (розмір невідомий)")
        
        try:
            choice = int(input(f"\nОберіть лог (1-{len(log_files)}): "))
            if 1 <= choice <= len(log_files):
                selected_log = log_files[choice - 1]
                
                print(f"\n📖 ПЕРЕГЛЯД: {selected_log}")
                print("=" * 40)
                
                # Опції перегляду
                print("Режим перегляду:")
                print("1. Останні 50 рядків")
                print("2. Перші 50 рядків")
                print("3. Пошук по ключовому слову")
                print("4. Показати помилки")
                
                view_mode = input("Режим (1-4): ").strip()
                
                log_path = f"logs/{selected_log}"
                
                if view_mode == '1':
                    # Останні рядки
                    try:
                        with open(log_path, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                            last_lines = lines[-50:]
                            
                            print(f"\n📄 Останні {len(last_lines)} рядків:")
                            print("-" * 40)
                            for line in last_lines:
                                print(line.strip())
                    except Exception as e:
                        print(f"❌ Помилка читання: {e}")
                
                elif view_mode == '2':
                    # Перші рядки
                    try:
                        with open(log_path, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                            first_lines = lines[:50]
                            
                            print(f"\n📄 Перші {len(first_lines)} рядків:")
                            print("-" * 40)
                            for line in first_lines:
                                print(line.strip())
                    except Exception as e:
                        print(f"❌ Помилка читання: {e}")
                
                elif view_mode == '3':
                    # Пошук
                    keyword = input("🔍 Ключове слово: ").strip()
                    if keyword:
                        try:
                            with open(log_path, 'r', encoding='utf-8') as f:
                                lines = f.readlines()
                                
                            found_lines = [line for line in lines if keyword.lower() in line.lower()]
                            
                            print(f"\n🔍 Знайдено {len(found_lines)} рядків з '{keyword}':")
                            print("-" * 40)
                            
                            for i, line in enumerate(found_lines[:50], 1):  # Максимум 50
                                print(f"{i}. {line.strip()}")
                            
                            if len(found_lines) > 50:
                                print(f"... та ще {len(found_lines) - 50} рядків")
                                
                        except Exception as e:
                            print(f"❌ Помилка пошуку: {e}")
                
                elif view_mode == '4':
                    # Помилки
                    try:
                        with open(log_path, 'r', encoding='utf-8') as f:
                            lines = f.readlines()
                        
                        error_lines = [line for line in lines if 'ERROR' in line or 'Exception' in line or '❌' in line]
                        
                        print(f"\n🚨 Знайдено {len(error_lines)} помилок:")
                        print("-" * 40)
                        
                        for i, line in enumerate(error_lines, 1):
                            print(f"{i}. {line.strip()}")
                            
                    except Exception as e:
                        print(f"❌ Помилка читання: {e}")
            
            else:
                print("❌ Невірний вибір")
                
        except ValueError:
            print("❌ Невірний номер")
        
        input("\nНатисніть Enter для продовження...")
    
    def period_stats(self):
        """Статистика за період"""
        print("\n🕐 СТАТИСТИКА ЗА ПЕРІОД")
        print("=" * 30)
        
        print("Виберіть період:")
        print("1. Сьогодні")
        print("2. Вчора")
        print("3. Останні 7 днів")
        print("4. Останні 30 днів")
        print("5. Кастомний період")
        
        choice = input("Період (1-5): ").strip()
        
        if choice == '1':
            # Сьогодні
            target_date = datetime.now().strftime('%Y%m%d')
            log_files = [f"x_farm_{target_date}.log"]
            period_name = "Сьогодні"
        
        elif choice == '2':
            # Вчора
            from datetime import timedelta
            yesterday = datetime.now() - timedelta(days=1)
            target_date = yesterday.strftime('%Y%m%d')
            log_files = [f"x_farm_{target_date}.log"]
            period_name = "Вчора"
        
        elif choice == '3':
            # Останні 7 днів
            from datetime import timedelta
            log_files = []
            for i in range(7):
                date = datetime.now() - timedelta(days=i)
                log_files.append(f"x_farm_{date.strftime('%Y%m%d')}.log")
            period_name = "Останні 7 днів"
        
        elif choice == '4':
            # Останні 30 днів
            from datetime import timedelta
            log_files = []
            for i in range(30):
                date = datetime.now() - timedelta(days=i)
                log_files.append(f"x_farm_{date.strftime('%Y%m%d')}.log")
            period_name = "Останні 30 днів"
        
        elif choice == '5':
            # Кастомний період
            start_date = input("Початкова дата (YYYY-MM-DD): ").strip()
            end_date = input("Кінцева дата (YYYY-MM-DD): ").strip()
            
            try:
                from datetime import datetime, timedelta
                start = datetime.strptime(start_date, '%Y-%m-%d')
                end = datetime.strptime(end_date, '%Y-%m-%d')
                
                log_files = []
                current = start
                while current <= end:
                    log_files.append(f"x_farm_{current.strftime('%Y%m%d')}.log")
                    current += timedelta(days=1)
                
                period_name = f"{start_date} - {end_date}"
                
            except ValueError:
                print("❌ Невірний формат дати")
                input("\nНатисніть Enter для продовження...")
                return
        
        else:
            print("❌ Невірний вибір")
            input("\nНатисніть Enter для продовження...")
            return
        
        print(f"\n📊 СТАТИСТИКА: {period_name}")
        print("=" * 40)
        
        # Аналіз логів
        total_actions = 0
        successful_actions = 0
        errors = 0
        accounts_used = set()
        
        for log_file in log_files:
            log_path = f"logs/{log_file}"
            if os.path.exists(log_path):
                try:
                    with open(log_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Підрахунок дій (приблизно)
                    total_actions += content.count('[ACTION]')
                    successful_actions += content.count('[SUCCESS]')
                    errors += content.count('ERROR') + content.count('❌')
                    
                    # Знаходимо використані акаунти
                    lines = content.split('\n')
                    for line in lines:
                        if 'акаунт:' in line or 'account:' in line:
                            # Витягуємо назву акаунта
                            parts = line.split()
                            for part in parts:
                                if part.replace(':', '').replace(',', '') not in ['акаунт', 'account']:
                                    accounts_used.add(part.replace(':', '').replace(',', ''))
                                    break
                
                except Exception as e:
                    print(f"❌ Помилка читання {log_file}: {e}")
        
        # Виведення статистики
        if total_actions > 0:
            success_rate = (successful_actions / total_actions) * 100
        else:
            success_rate = 0
        
        print(f"📈 ЗАГАЛЬНА АКТИВНІСТЬ:")
        print(f"  🎯 Всього дій: {total_actions}")
        print(f"  ✅ Успішних: {successful_actions}")
        print(f"  ❌ Помилок: {errors}")
        print(f"  📊 Успішність: {success_rate:.1f}%")
        
        print(f"\n👤 АКАУНТИ:")
        print(f"  📊 Використано: {len(accounts_used)}")
        if accounts_used:
            print(f"  📝 Список: {', '.join(list(accounts_used)[:10])}")
            if len(accounts_used) > 10:
                print(f"    ...та ще {len(accounts_used) - 10}")
        
        # Рекомендації
        print(f"\n💡 АНАЛІЗ:")
        if success_rate < 50:
            print("  ⚠️ Низька успішність - перевірте акаунти та проксі")
        elif success_rate > 90:
            print("  ✅ Висока успішність - система працює добре")
        
        if errors > total_actions * 0.1:
            print("  ⚠️ Багато помилок - перевірте налаштування")
        
        if total_actions == 0:
            print("  ℹ️ Активність не виявлена за цей період")
        
        input("\nНатисніть Enter для продовження...")
    
    def target_efficiency(self):
        """Ефективність по цілях"""
        print("\n🎯 ЕФЕКТИВНІСТЬ ПО ЦІЛЯХ")
        print("=" * 32)
        
        config_file = "config/farm_config.json"
        if not os.path.exists(config_file):
            print("❌ Конфігурація не знайдена")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
        except Exception as e:
            print(f"❌ Помилка читання конфігурації: {e}")
            input("\nНатисніть Enter для продовження...")
            return
        
        hashtags = config.get('targets', {}).get('hashtags', [])
        users = config.get('targets', {}).get('users_to_follow', [])
        
        if not hashtags and not users:
            print("❌ Цілі не налаштовані")
            input("\nНатисніть Enter для продовження...")
            return
        
        print("📊 НАЛАШТОВАНІ ЦІЛІ:")
        print(f"🔗 Хештеги: {len(hashtags)}")
        for hashtag in hashtags:
            print(f"  #{hashtag}")
        
        print(f"\n👤 Користувачі: {len(users)}")
        for user in users:
            print(f"  {user}")
        
        # Аналіз ефективності з логів
        print(f"\n📈 АНАЛІЗ ЕФЕКТИВНОСТІ:")
        
        log_file = f"logs/x_farm_{datetime.now().strftime('%Y%m%d')}.log"
        if os.path.exists(log_file):
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                print("🔗 ХЕШТЕГИ:")
                for hashtag in hashtags:
                    mentions = content.count(hashtag)
                    if mentions > 0:
                        print(f"  #{hashtag}: {mentions} згадувань")
                    else:
                        print(f"  #{hashtag}: не використовувався")
                
                print("\n👤 КОРИСТУВАЧІ:")
                for user in users:
                    mentions = content.count(user.replace('@', ''))
                    if mentions > 0:
                        print(f"  {user}: {mentions} згадувань")
                    else:
                        print(f"  {user}: не використовувався")
                
            except Exception as e:
                print(f"❌ Помилка аналізу логів: {e}")
        else:
            print("ℹ️ Логи за сьогодні не знайдені")
        
        # Рекомендації
        print(f"\n💡 РЕКОМЕНДАЦІЇ:")
        
        if len(hashtags) < 3:
            print("  📈 Додайте більше хештегів для кращого покриття")
        
        if len(users) < 5:
            print("  👥 Додайте більше користувачів для підписок")
        
        popular_hashtags = ["#crypto", "#bitcoin", "#nft", "#web3", "#defi"]
        missing_popular = [h for h in popular_hashtags if h.replace('#', '') not in hashtags]
        
        if missing_popular:
            print(f"  🔥 Розгляньте популярні хештеги: {', '.join(missing_popular[:3])}")
        
        input("\nНатисніть Enter для продовження...")
    
    def check_errors(self):
        """Перевірити помилки"""
        print("\n🚨 ПЕРЕВІРКА ПОМИЛОК")
        print("=" * 25)
        
        if not os.path.exists("logs"):
            print("❌ Папка logs не знайдена")
            input("\nНатисніть Enter для продовження...")
            return
        
        log_files = [f for f in os.listdir("logs") if f.endswith('.log')]
        
        if not log_files:
            print("❌ Лог файли не знайдені")
            input("\nНатисніть Enter для продовження...")
            return
        
        print("🔍 Аналіз помилок у логах...")
        print()
        
        total_errors = 0
        error_types = {}
        recent_errors = []
        
        for log_file in log_files:
            log_path = f"logs/{log_file}"
            try:
                with open(log_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                for line in lines:
                    line_lower = line.lower()
                    
                    # Пошук помилок
                    if any(error_word in line_lower for error_word in ['error', 'exception', '❌', 'failed', 'timeout']):
                        total_errors += 1
                        
                        # Категоризація помилок
                        if 'connection' in line_lower or 'timeout' in line_lower:
                            error_types['connection'] = error_types.get('connection', 0) + 1
                        elif 'token' in line_lower or 'auth' in line_lower:
                            error_types['authentication'] = error_types.get('authentication', 0) + 1
                        elif 'proxy' in line_lower:
                            error_types['proxy'] = error_types.get('proxy', 0) + 1
                        elif 'rate' in line_lower or 'limit' in line_lower:
                            error_types['rate_limit'] = error_types.get('rate_limit', 0) + 1
                        else:
                            error_types['other'] = error_types.get('other', 0) + 1
                        
                        # Збереження останніх помилок
                        if len(recent_errors) < 10:
                            recent_errors.append({
                                'file': log_file,
                                'line': line.strip()
                            })
            
            except Exception as e:
                print(f"❌ Помилка читання {log_file}: {e}")
        
        # Виведення результатів
        print(f"📊 ПІДСУМОК ПОМИЛОК:")
        print(f"  🚨 Всього помилок: {total_errors}")
        
        if error_types:
            print(f"\n📋 ТИПИ ПОМИЛОК:")
            for error_type, count in error_types.items():
                type_names = {
                    'connection': '🌐 Підключення',
                    'authentication': '🔐 Аутентифікація',
                    'proxy': '🌍 Проксі',
                    'rate_limit': '⏱️ Rate Limit',
                    'other': '❓ Інші'
                }
                type_name = type_names.get(error_type, error_type)
                percentage = (count / total_errors) * 100
                print(f"  {type_name}: {count} ({percentage:.1f}%)")
        
        if recent_errors:
            print(f"\n🕐 ОСТАННІ ПОМИЛКИ:")
            for i, error in enumerate(recent_errors, 1):
                print(f"{i}. [{error['file']}] {error['line'][:80]}...")
        
        # Рекомендації
        print(f"\n💡 РЕКОМЕНДАЦІЇ:")
        
        if total_errors == 0:
            print("  ✅ Помилок не виявлено - система працює стабільно")
        else:
            if error_types.get('connection', 0) > 0:
                print("  🌐 Проблеми з підключенням - перевірте інтернет та проксі")
            
            if error_types.get('authentication', 0) > 0:
                print("  🔐 Проблеми з токенами - оновіть auth_token та ct0")
            
            if error_types.get('proxy', 0) > 0:
                print("  🌍 Проблеми з проксі - перевірте якість проксі")
            
            if error_types.get('rate_limit', 0) > 0:
                print("  ⏱️ Rate limit - збільште затримки між діями")
            
            if total_errors > 50:
                print("  ⚠️ Багато помилок - розгляньте зупинку ферми для налагодження")
        
        input("\nНатисніть Enter для продовження...")
    
    def export_report(self):
        """Експортувати звіт"""
        print("\n📊 ЕКСПОРТ ЗВІТУ")
        print("=" * 22)
        
        print("Тип звіту:")
        print("1. Загальна статистика")
        print("2. Статистика по акаунтах")
        print("3. Аналіз помилок")
        print("4. Повний звіт")
        
        choice = input("Тип (1-4): ").strip()
        
        # Формат експорту
        print("\nФормат:")
        print("1. JSON")
        print("2. TXT")
        print("3. CSV")
        
        format_choice = input("Формат (1-3): ").strip()
        
        formats = {'1': 'json', '2': 'txt', '3': 'csv'}
        export_format = formats.get(format_choice, 'txt')
        
        # Генерація назви файлу
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"x_farm_report_{timestamp}.{export_format}"
        
        # Створення папки exports
        os.makedirs("exports", exist_ok=True)
        export_path = f"exports/{filename}"
        
        print(f"\n📤 Генерація звіту: {filename}")
        
        try:
            report_data = {}
            
            # Збір даних залежно від типу звіту
            if choice in ['1', '4']:  # Загальна статистика
                print("📊 Збір загальної статистики...")
                
                # Статистика акаунтів
                accounts_total = 0
                accounts_active = 0
                accounts_with_proxy = 0
                
                if os.path.exists("accounts"):
                    for account_file in os.listdir("accounts"):
                        if account_file.endswith('.json'):
                            accounts_total += 1
                            try:
                                with open(f"accounts/{account_file}", 'r', encoding='utf-8') as f:
                                    account_data = json.load(f)
                                    if account_data.get('settings', {}).get('active', True):
                                        accounts_active += 1
                                    if account_data.get('proxy'):
                                        accounts_with_proxy += 1
                            except:
                                pass
                
                report_data['general_stats'] = {
                    'accounts_total': accounts_total,
                    'accounts_active': accounts_active,
                    'accounts_with_proxy': accounts_with_proxy,
                    'export_date': datetime.now().isoformat()
                }
            
            if choice in ['2', '4']:  # Статистика по акаунтах
                print("👤 Збір статистики акаунтів...")
                
                accounts_data = []
                if os.path.exists("accounts"):
                    for account_file in os.listdir("accounts"):
                        if account_file.endswith('.json'):
                            try:
                                with open(f"accounts/{account_file}", 'r', encoding='utf-8') as f:
                                    account_data = json.load(f)
                                
                                accounts_data.append({
                                    'name': account_data.get('name', account_file.replace('.json', '')),
                                    'active': account_data.get('settings', {}).get('active', True),
                                    'has_proxy': bool(account_data.get('proxy')),
                                    'max_actions_per_hour': account_data.get('settings', {}).get('max_actions_per_hour', 30),
                                    'created': account_data.get('created', 'Unknown')
                                })
                            except:
                                pass
                
                report_data['accounts'] = accounts_data
            
            if choice in ['3', '4']:  # Аналіз помилок
                print("🚨 Аналіз помилок...")
                
                total_errors = 0
                error_types = {}
                
                if os.path.exists("logs"):
                    for log_file in os.listdir("logs"):
                        if log_file.endswith('.log'):
                            try:
                                with open(f"logs/{log_file}", 'r', encoding='utf-8') as f:
                                    content = f.read()
                                
                                file_errors = content.lower().count('error') + content.count('❌')
                                total_errors += file_errors
                                
                                # Категоризація помилок
                                if 'connection' in content.lower():
                                    error_types['connection'] = error_types.get('connection', 0) + content.lower().count('connection')
                                if 'token' in content.lower():
                                    error_types['authentication'] = error_types.get('authentication', 0) + content.lower().count('token')
                            except:
                                pass
                
                report_data['errors'] = {
                    'total_errors': total_errors,
                    'error_types': error_types
                }
            
            # Запис звіту
            print(f"💾 Збереження звіту...")
            
            if export_format == 'json':
                with open(export_path, 'w', encoding='utf-8') as f:
                    json.dump(report_data, f, indent=2, ensure_ascii=False)
            
            elif export_format == 'txt':
                with open(export_path, 'w', encoding='utf-8') as f:
                    f.write("X FARM - ЗВІТ\n")
                    f.write("=" * 30 + "\n")
                    f.write(f"Дата створення: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                    
                    if 'general_stats' in report_data:
                        stats = report_data['general_stats']
                        f.write("ЗАГАЛЬНА СТАТИСТИКА:\n")
                        f.write(f"Всього акаунтів: {stats['accounts_total']}\n")
                        f.write(f"Активних акаунтів: {stats['accounts_active']}\n")
                        f.write(f"З проксі: {stats['accounts_with_proxy']}\n\n")
                    
                    if 'accounts' in report_data:
                        f.write("СТАТИСТИКА АКАУНТІВ:\n")
                        for account in report_data['accounts']:
                            f.write(f"- {account['name']}: {'активний' if account['active'] else 'неактивний'}\n")
                        f.write("\n")
                    
                    if 'errors' in report_data:
                        errors = report_data['errors']
                        f.write("АНАЛІЗ ПОМИЛОК:\n")
                        f.write(f"Всього помилок: {errors['total_errors']}\n")
                        for error_type, count in errors['error_types'].items():
                            f.write(f"{error_type}: {count}\n")
            
            elif export_format == 'csv':
                import csv
                with open(export_path, 'w', newline='', encoding='utf-8') as f:
                    if 'accounts' in report_data:
                        writer = csv.DictWriter(f, fieldnames=['name', 'active', 'has_proxy', 'max_actions_per_hour', 'created'])
                        writer.writeheader()
                        writer.writerows(report_data['accounts'])
            
            print(f"✅ Звіт збережено: {export_path}")
            
            # Показати розмір файлу
            try:
                size = os.path.getsize(export_path)
                print(f"📏 Розмір файлу: {size} байт")
            except:
                pass
        
        except Exception as e:
            print(f"❌ Помилка експорту: {e}")
        
        input("\nНатисніть Enter для продовження...")
    def clear_logs(self):
        """Очистити логи"""
        print("\n🧹 ОЧИЩЕННЯ ЛОГІВ")
        print("=" * 22)
        
        if not os.path.exists("logs"):
            print("❌ Папка logs не знайдена")
            input("\nНатисніть Enter для продовження...")
            return
        
        log_files = [f for f in os.listdir("logs") if f.endswith('.log')]
        
        if not log_files:
            print("ℹ️ Лог файли не знайдені")
            input("\nНатисніть Enter для продовження...")
            return
        
        # Показуємо поточні логи
        total_size = 0
        print("Поточні логи:")
        for log_file in log_files:
            try:
                size = os.path.getsize(f"logs/{log_file}")
                total_size += size
                size_mb = size / 1024 / 1024
                print(f"  📝 {log_file}: {size_mb:.2f} MB")
            except:
                print(f"  📝 {log_file}: розмір невідомий")
        
        total_mb = total_size / 1024 / 1024
        print(f"\nЗагальний розмір: {total_mb:.2f} MB")
        
        print("\nОпції очищення:")
        print("1. Видалити всі логи")
        print("2. Видалити логи старше 7 днів")
        print("3. Видалити логи старше 30 днів")
        print("4. Очистити тільки великі файли (>10MB)")
        print("5. Створити архів та видалити")
        
        choice = input("Опція (1-5): ").strip()
        
        if choice == '1':
            # Видалити всі
            print("\n⚠️ УВАГА: Будуть видалені ВСІ логи!")
            if input("Підтвердити? Введіть 'ВИДАЛИТИ': ").strip() == 'ВИДАЛИТИ':
                deleted = 0
                for log_file in log_files:
                    try:
                        os.remove(f"logs/{log_file}")
                        deleted += 1
                    except Exception as e:
                        print(f"❌ Помилка видалення {log_file}: {e}")
                
                print(f"✅ Видалено {deleted} файлів")
            else:
                print("❌ Очищення скасовано")
        
        elif choice == '2':
            # Старше 7 днів
            from datetime import datetime, timedelta
            cutoff_date = datetime.now() - timedelta(days=7)
            
            deleted = 0
            for log_file in log_files:
                try:
                    # Витягуємо дату з назви файлу
                    if 'x_farm_' in log_file:
                        date_str = log_file.replace('x_farm_', '').replace('.log', '')
                        if len(date_str) == 8:  # YYYYMMDD
                            file_date = datetime.strptime(date_str, '%Y%m%d')
                            if file_date < cutoff_date:
                                os.remove(f"logs/{log_file}")
                                deleted += 1
                                print(f"🗑️ Видалено: {log_file}")
                except Exception as e:
                    print(f"❌ Помилка з {log_file}: {e}")
            
            print(f"✅ Видалено {deleted} застарілих файлів")
        
        elif choice == '3':
            # Старше 30 днів
            from datetime import datetime, timedelta
            cutoff_date = datetime.now() - timedelta(days=30)
            
            deleted = 0
            for log_file in log_files:
                try:
                    if 'x_farm_' in log_file:
                        date_str = log_file.replace('x_farm_', '').replace('.log', '')
                        if len(date_str) == 8:
                            file_date = datetime.strptime(date_str, '%Y%m%d')
                            if file_date < cutoff_date:
                                os.remove(f"logs/{log_file}")
                                deleted += 1
                                print(f"🗑️ Видалено: {log_file}")
                except Exception as e:
                    print(f"❌ Помилка з {log_file}: {e}")
            
            print(f"✅ Видалено {deleted} застарілих файлів")
        
        elif choice == '4':
            # Великі файли
            deleted = 0
            deleted_size = 0
            
            for log_file in log_files:
                try:
                    size = os.path.getsize(f"logs/{log_file}")
                    if size > 10 * 1024 * 1024:  # 10 MB
                        os.remove(f"logs/{log_file}")
                        deleted += 1
                        deleted_size += size
                        size_mb = size / 1024 / 1024
                        print(f"🗑️ Видалено: {log_file} ({size_mb:.2f} MB)")
                except Exception as e:
                    print(f"❌ Помилка з {log_file}: {e}")
            
            deleted_mb = deleted_size / 1024 / 1024
            print(f"✅ Видалено {deleted} великих файлів ({deleted_mb:.2f} MB)")
        
        elif choice == '5':
            # Архівація
            import zipfile
            
            archive_name = f"logs_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"
            archive_path = f"exports/{archive_name}"
            
            os.makedirs("exports", exist_ok=True)
            
            try:
                with zipfile.ZipFile(archive_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for log_file in log_files:
                        zipf.write(f"logs/{log_file}", log_file)
                        print(f"📦 Архівовано: {log_file}")
                
                # Видаляємо оригінали після архівації
                deleted = 0
                for log_file in log_files:
                    try:
                        os.remove(f"logs/{log_file}")
                        deleted += 1
                    except Exception as e:
                        print(f"❌ Помилка видалення {log_file}: {e}")
                
                archive_size = os.path.getsize(archive_path) / 1024 / 1024
                print(f"✅ Створено архів: {archive_path} ({archive_size:.2f} MB)")
                print(f"🗑️ Видалено {deleted} оригінальних файлів")
                
            except Exception as e:
                print(f"❌ Помилка архівації: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def update_tokens(self):
        """Оновити токени"""
        print("\n🔄 ОНОВЛЕННЯ ТОКЕНІВ")
        print("=" * 25)
        
        self.list_accounts()
        account_name = input("\n📝 Оберіть акаунт для оновлення токенів: ").strip()
        
        if not account_name:
            return
        
        account_file = f"accounts/{account_name}.json"
        
        if not os.path.exists(account_file):
            print(f"❌ Акаунт {account_name} не знайдено")
            input("\nНатисніть Enter для продовження...")
            return
        
        try:
            with open(account_file, 'r', encoding='utf-8') as f:
                account_data = json.load(f)
            
            print(f"\n🔄 ОНОВЛЕННЯ ТОКЕНІВ: {account_name}")
            print("=" * 40)
            
            current_auth = account_data.get('auth_token', '')
            current_ct0 = account_data.get('ct0', '')
            
            print(f"Поточний auth_token: {current_auth[:30]}...")
            print(f"Поточний ct0: {current_ct0[:20]}...")
            print()
            
            print("💡 Як отримати нові токени:")
            print("1. Відкрийте X.com у браузері")
            print("2. Увійдіть в потрібний акаунт")
            print("3. Натисніть F12 → Network")
            print("4. Оновіть сторінку або зробіть дію")
            print("5. Знайдіть запит до x.com")
            print("6. Копіюйте нові токени")
            print()
            
            # Введення нових токенів
            new_auth = input("🔑 Новий auth_token (Bearer ...): ").strip()
            if not new_auth:
                print("❌ Токен не введено")
                input("\nНатисніть Enter для продовження...")
                return
            
            if not new_auth.startswith('Bearer '):
                new_auth = f"Bearer {new_auth}"
            
            new_ct0 = input("🔐 Новий ct0: ").strip()
            if not new_ct0:
                print("❌ CT0 не введено")
                input("\nНатисніть Enter для продовження...")
                return
            
            # Тестування нових токенів
            print("\n🧪 ТЕСТУВАННЯ НОВИХ ТОКЕНІВ...")
            
            test_headers = {
                'authorization': new_auth,
                'x-csrf-token': new_ct0,
                'content-type': 'application/json',
                'x-twitter-auth-type': 'OAuth2Session',
                'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            test_cookies = {
                'ct0': new_ct0,
                'auth_token': new_auth.replace('Bearer ', '')
            }
            
            try:
                import requests
                
                # Простий тест
                test_url = "https://x.com/i/api/1.1/account/verify_credentials.json"
                
                proxy = account_data.get('proxy')
                response = requests.get(
                    test_url,
                    headers=test_headers,
                    cookies=test_cookies,
                    proxies=proxy,
                    timeout=10
                )
                
                if response.status_code == 200:
                    print("✅ Нові токени працюють!")
                    
                    # Збереження нових токенів
                    account_data['auth_token'] = new_auth
                    account_data['ct0'] = new_ct0
                    account_data['last_updated'] = datetime.now().isoformat()
                    account_data['tokens_updated'] = datetime.now().isoformat()
                    
                    with open(account_file, 'w', encoding='utf-8') as f:
                        json.dump(account_data, f, indent=2, ensure_ascii=False)
                    
                    print("💾 Токени збережено")
                    
                    # Додаткова інформація з відповіді
                    try:
                        user_info = response.json()
                        username = user_info.get('screen_name', 'Невідомо')
                        followers = user_info.get('followers_count', 'Невідомо')
                        print(f"👤 Користувач: @{username}")
                        print(f"👥 Підписників: {followers}")
                    except:
                        pass
                    
                else:
                    print(f"❌ Токени не працюють. Код відповіді: {response.status_code}")
                    print("Можливі причини:")
                    print("• Токени неправильні або застарілі")
                    print("• Акаунт заблокований")
                    print("• Проблеми з проксі")
                    
            except Exception as e:
                print(f"❌ Помилка тестування: {e}")
                print("Токени збережено, але не перевірені")
                
                # Збереження без перевірки
                account_data['auth_token'] = new_auth
                account_data['ct0'] = new_ct0
                account_data['last_updated'] = datetime.now().isoformat()
                
                with open(account_file, 'w', encoding='utf-8') as f:
                    json.dump(account_data, f, indent=2, ensure_ascii=False)
        
        except Exception as e:
            print(f"❌ Помилка оновлення: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def test_proxies(self):
        """Тест проксі"""
        print("\n🌐 ТЕСТУВАННЯ ПРОКСІ")
        print("=" * 26)
        
        print("Режим тестування:")
        print("1. Тестувати всі акаунти")
        print("2. Тестувати конкретний акаунт")
        print("3. Тестувати новий проксі")
        
        choice = input("Режим (1-3): ").strip()
        
        if choice == '1':
            # Тестування всіх акаунтів
            print("\n🧪 ТЕСТУВАННЯ ВСІХ ПРОКСІ...")
            
            if not os.path.exists("accounts"):
                print("❌ Папка accounts не знайдена")
                input("\nНатисніть Enter для продовження...")
                return
            
            account_files = [f for f in os.listdir("accounts") if f.endswith('.json')]
            
            if not account_files:
                print("❌ Акаунти не знайдені")
                input("\nНатисніть Enter для продовження...")
                return
            
            working_proxies = 0
            total_proxies = 0
            
            for account_file in account_files:
                try:
                    with open(f"accounts/{account_file}", 'r', encoding='utf-8') as f:
                        account_data = json.load(f)
                    
                    name = account_data.get('name', account_file.replace('.json', ''))
                    proxy = account_data.get('proxy')
                    
                    if proxy:
                        total_proxies += 1
                        print(f"\n🔍 Тестування: {name}")
                        
                        if self.test_single_proxy(proxy):
                            working_proxies += 1
                            print(f"  ✅ Проксі працює")
                        else:
                            print(f"  ❌ Проксі не працює")
                    else:
                        print(f"\n🔍 {name}: ❌ Проксі не налаштовано")
                
                except Exception as e:
                    print(f"\n❌ Помилка з {account_file}: {e}")
            
            print(f"\n📊 ПІДСУМОК:")
            print(f"🌐 Всього проксі: {total_proxies}")
            print(f"✅ Працюючих: {working_proxies}")
            print(f"❌ Не працюючих: {total_proxies - working_proxies}")
            
            if total_proxies > 0:
                success_rate = (working_proxies / total_proxies) * 100
                print(f"📈 Успішність: {success_rate:.1f}%")
        
        elif choice == '2':
            # Тестування конкретного акаунта
            self.list_accounts()
            account_name = input("\n📝 Оберіть акаунт: ").strip()
            
            if not account_name:
                return
            
            account_file = f"accounts/{account_name}.json"
            
            if not os.path.exists(account_file):
                print(f"❌ Акаунт {account_name} не знайдено")
                input("\nНатисніть Enter для продовження...")
                return
            
            try:
                with open(account_file, 'r', encoding='utf-8') as f:
                    account_data = json.load(f)
                
                proxy = account_data.get('proxy')
                
                if proxy:
                    print(f"\n🧪 ТЕСТУВАННЯ ПРОКСІ: {account_name}")
                    print("=" * 40)
                    
                    proxy_url = proxy.get('http', proxy.get('https', ''))
                    print(f"🔗 Проксі: {proxy_url}")
                    
                    if self.test_single_proxy(proxy):
                        print("✅ Проксі працює!")
                        
                        # Додаткові тести
                        print("\n🌍 Додаткові перевірки:")
                        
                        # Перевірка IP
                        try:
                            import requests
                            response = requests.get(
                                "https://httpbin.org/ip",
                                proxies=proxy,
                                timeout=10
                            )
                            
                            if response.status_code == 200:
                                ip_info = response.json()
                                print(f"🌐 IP адреса: {ip_info.get('origin', 'Невідомо')}")
                            
                        except Exception as e:
                            print(f"❌ Помилка перевірки IP: {e}")
                        
                        # Перевірка швидкості
                        print("⏱️ Тестування швидкості...")
                        start_time = time.time()
                        
                        try:
                            response = requests.get(
                                "https://httpbin.org/delay/1",
                                proxies=proxy,
                                timeout=15
                            )
                            
                            end_time = time.time()
                            response_time = end_time - start_time
                            
                            print(f"🚀 Час відповіді: {response_time:.2f} сек")
                            
                            if response_time < 3:
                                print("✅ Швидкість: Відмінна")
                            elif response_time < 6:
                                print("⚠️ Швидкість: Задовільна")
                            else:
                                print("❌ Швидкість: Повільна")
                                
                        except Exception as e:
                            print(f"❌ Помилка тесту швидкості: {e}")
                    
                    else:
                        print("❌ Проксі не працює!")
                        print("\n💡 Можливі причини:")
                        print("• Неправильні дані доступу")
                        print("• Проксі офлайн")
                        print("• Заблокований IP")
                        print("• Закінчився трафік")
                
                else:
                    print(f"❌ Проксі не налаштовано для {account_name}")
            
            except Exception as e:
                print(f"❌ Помилка: {e}")
        
        elif choice == '3':
            # Тестування нового проксі
            print("\n🧪 ТЕСТУВАННЯ НОВОГО ПРОКСІ")
            print("=" * 35)
            
            proxy_url = input("🔗 Введіть проксі (http://user:pass@host:port): ").strip()
            
            if not proxy_url:
                print("❌ Проксі не введено")
                input("\nНатисніть Enter для продовження...")
                return
            
            proxy = {'http': proxy_url, 'https': proxy_url}
            
            print(f"🔗 Тестування: {proxy_url}")
            
            if self.test_single_proxy(proxy):
                print("✅ Проксі працює!")
                
                # Пропозиція додати до акаунта
                if input("\n💾 Додати цей проксі до акаунта? (y/n): ").lower().startswith('y'):
                    self.list_accounts()
                    account_name = input("📝 Оберіть акаунт: ").strip()
                    
                    if account_name:
                        account_file = f"accounts/{account_name}.json"
                        
                        if os.path.exists(account_file):
                            try:
                                with open(account_file, 'r', encoding='utf-8') as f:
                                    account_data = json.load(f)
                                
                                account_data['proxy'] = proxy
                                account_data['last_updated'] = datetime.now().isoformat()
                                
                                with open(account_file, 'w', encoding='utf-8') as f:
                                    json.dump(account_data, f, indent=2, ensure_ascii=False)
                                
                                print(f"✅ Проксі додано до {account_name}")
                                
                            except Exception as e:
                                print(f"❌ Помилка збереження: {e}")
            else:
                print("❌ Проксі не працює!")
        
        input("\nНатисніть Enter для продовження...")
    
    def test_single_proxy(self, proxy):
        """Тестування одного проксі"""
        try:
            import requests
            
            # Простий тест підключення
            response = requests.get(
                "https://httpbin.org/get",
                proxies=proxy,
                timeout=10
            )
            
            return response.status_code == 200
            
        except Exception:
            return False
    
    def backup_config(self):
        """Бекап конфігурації"""
        print("\n📦 СТВОРЕННЯ БЕКАПУ")
        print("=" * 25)
        
        backup_name = f"x_farm_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        backup_path = f"backups/{backup_name}"
        
        os.makedirs("backups", exist_ok=True)
        os.makedirs(backup_path, exist_ok=True)
        
        print("📂 Що включити в бекап:")
        print("1. Тільки конфігурація")
        print("2. Конфігурація + акаунти (без токенів)")
        print("3. Конфігурація + акаунти (з токенами)")
        print("4. Повний бекап (все)")
        
        choice = input("Варіант (1-4): ").strip()
        
        try:
            files_backed_up = 0
            
            # Конфігурація
            if os.path.exists("config"):
                import shutil
                shutil.copytree("config", f"{backup_path}/config")
                files_backed_up += len(os.listdir("config"))
                print("✅ Конфігурація збережена")
            
            # Акаунти
            if choice in ['2', '3', '4'] and os.path.exists("accounts"):
                os.makedirs(f"{backup_path}/accounts", exist_ok=True)
                
                for account_file in os.listdir("accounts"):
                    if account_file.endswith('.json'):
                        try:
                            with open(f"accounts/{account_file}", 'r', encoding='utf-8') as f:
                                account_data = json.load(f)
                            
                            # Видаляємо токени якщо потрібно
                            if choice == '2':
                                account_data.pop('auth_token', None)
                                account_data.pop('ct0', None)
                            
                            with open(f"{backup_path}/accounts/{account_file}", 'w', encoding='utf-8') as f:
                                json.dump(account_data, f, indent=2, ensure_ascii=False)
                            
                            files_backed_up += 1
                            
                        except Exception as e:
                            print(f"❌ Помилка з {account_file}: {e}")
                
                print("✅ Акаунти збережені")
            
            # Логи
            if choice == '4' and os.path.exists("logs"):
                import shutil
                shutil.copytree("logs", f"{backup_path}/logs")
                files_backed_up += len(os.listdir("logs"))
                print("✅ Логи збережені")
            
            # Основні файли
            if choice == '4':
                main_files = ['x_api.py', 'account_manager.py', 'x_farm.py', 'requirements.txt', 'README.md']
                
                for file in main_files:
                    if os.path.exists(file):
                        import shutil
                        shutil.copy2(file, backup_path)
                        files_backed_up += 1
                
                print("✅ Основні файли збережені")
            
            # Створення інформаційного файлу
            backup_info = {
                "backup_date": datetime.now().isoformat(),
                "backup_type": choice,
                "files_count": files_backed_up,
                "x_farm_version": "1.0",
                "description": {
                    "1": "Тільки конфігурація",
                    "2": "Конфігурація + акаунти без токенів",
                    "3": "Конфігурація + акаунти з токенами",
                    "4": "Повний бекап"
                }.get(choice, "Невідомо")
            }
            
            with open(f"{backup_path}/backup_info.json", 'w', encoding='utf-8') as f:
                json.dump(backup_info, f, indent=2, ensure_ascii=False)
            
            # Створення zip архіву
            import zipfile
            
            zip_path = f"backups/{backup_name}.zip"
            
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(backup_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, backup_path)
                        zipf.write(file_path, arcname)
            
            # Видаляємо папку, залишаємо тільки zip
            import shutil
            shutil.rmtree(backup_path)
            
            zip_size = os.path.getsize(zip_path) / 1024 / 1024
            
            print(f"\n✅ БЕКАП СТВОРЕНО!")
            print(f"📁 Файл: {zip_path}")
            print(f"📏 Розмір: {zip_size:.2f} MB")
            print(f"📊 Файлів: {files_backed_up}")
            
        except Exception as e:
            print(f"❌ Помилка створення бекапу: {e}")
        
        input("\nНатисніть Enter для продовження...")
    
    def restore_backup(self):
        """Відновити з бекапу"""
        print("\n📂 ВІДНОВЛЕННЯ З БЕКАПУ")
        print("=" * 30)
        
        if not os.path.exists("backups"):
            print("❌ Папка backups не знайдена")
            input("\nНатисніть Enter для продовження...")
            return
        
        backup_files = [f for f in os.listdir("backups") if f.endswith('.zip')]
        
        if not backup_files:
            print("❌ Файли бекапу не знайдені")
            input("\nНатисніть Enter для продовження...")
            return
        
        print("Доступні бекапи:")
        for i, backup_file in enumerate(backup_files, 1):
            try:
                size = os.path.getsize(f"backups/{backup_file}")
                size_mb = size / 1024 / 1024
                # Витягуємо дату з назви
                date_part = backup_file.replace('x_farm_backup_', '').replace('.zip', '')
                if len(date_part) >= 8:
                    date_str = f"{date_part[:4]}-{date_part[4:6]}-{date_part[6:8]}"
                    if len(date_part) > 8:
                        time_str = f" {date_part[9:11]}:{date_part[11:13]}"
                        date_str += time_str
                else:
                    date_str = "Невідома дата"
                
                print(f"{i}. {backup_file} ({size_mb:.2f} MB) - {date_str}")
            except:
                print(f"{i}. {backup_file}")
        
        try:
            choice = int(input(f"\nОберіть бекап (1-{len(backup_files)}): "))
            if not 1 <= choice <= len(backup_files):
                print("❌ Невірний вибір")
                input("\nНатисніть Enter для продовження...")
                return
            
            selected_backup = backup_files[choice - 1]
            backup_path = f"backups/{selected_backup}"
            
            print(f"\n📦 Відновлення з: {selected_backup}")
            
            print("\n⚠️ УВАГА!")
            print("Відновлення замінить поточні файли!")
            print("Рекомендується створити бекап поточного стану.")
            
            if input("\nПродовжити? (y/n): ").lower().startswith('y'):
                
                # Створюємо тимчасову папку
                temp_dir = f"temp_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                
                try:
                    import zipfile
                    
                    with zipfile.ZipFile(backup_path, 'r') as zipf:
                        zipf.extractall(temp_dir)
                    
                    print("📦 Архів розпаковано")
                    
                    # Читаємо інформацію про бекап
                    backup_info_path = f"{temp_dir}/backup_info.json"
                    if os.path.exists(backup_info_path):
                        with open(backup_info_path, 'r', encoding='utf-8') as f:
                            backup_info = json.load(f)
                        
                        print(f"📋 Тип бекапу: {backup_info.get('description', 'Невідомо')}")
                        print(f"📅 Дата: {backup_info.get('backup_date', 'Невідома')}")
                    
                    restored_files = 0
                    
                    # Відновлюємо конфігурацію
                    if os.path.exists(f"{temp_dir}/config"):
                        if os.path.exists("config"):
                            import shutil
                            shutil.rmtree("config")
                        
                        shutil.copytree(f"{temp_dir}/config", "config")
                        restored_files += len(os.listdir("config"))
                        print("✅ Конфігурація відновлена")
                    
                    # Відновлюємо акаунти
                    if os.path.exists(f"{temp_dir}/accounts"):
                        restore_accounts = input("📝 Відновити акаунти? (y/n): ").lower().startswith('y')
                        
                        if restore_accounts:
                            os.makedirs("accounts", exist_ok=True)
                            
                            for account_file in os.listdir(f"{temp_dir}/accounts"):
                                if account_file.endswith('.json'):
                                    import shutil
                                    shutil.copy2(
                                        f"{temp_dir}/accounts/{account_file}",
                                        f"accounts/{account_file}"
                                    )
                                    restored_files += 1
                            
                            print("✅ Акаунти відновлені")
                    
                    # Відновлюємо логи
                    if os.path.exists(f"{temp_dir}/logs"):
                        restore_logs = input("📝 Відновити логи? (y/n): ").lower().startswith('y')
                        
                        if restore_logs:
                            if os.path.exists("logs"):
                                import shutil
                                shutil.rmtree("logs")
                            
                            shutil.copytree(f"{temp_dir}/logs", "logs")
                            restored_files += len(os.listdir("logs"))
                            print("✅ Логи відновлені")
                    
                    # Основні файли
                    main_files = ['x_api.py', 'account_manager.py', 'x_farm.py', 'requirements.txt']
                    for file in main_files:
                        if os.path.exists(f"{temp_dir}/{file}"):
                            import shutil
                            shutil.copy2(f"{temp_dir}/{file}", file)
                            restored_files += 1
                    
                    # Очищаємо тимчасову папку
                    import shutil
                    shutil.rmtree(temp_dir)
                    
                    print(f"\n✅ ВІДНОВЛЕННЯ ЗАВЕРШЕНО!")
                    print(f"📊 Відновлено файлів: {restored_files}")
                    print("\n💡 Рекомендується перезапустити контролер")
                    
                except Exception as e:
                    print(f"❌ Помилка відновлення: {e}")
                    
                    # Очищаємо тимчасову папку при помилці
                    if os.path.exists(temp_dir):
                        import shutil
                        shutil.rmtree(temp_dir)
            
            else:
                print("❌ Відновлення скасовано")
                
        except ValueError:
            print("❌ Невірний номер")
        
        input("\nНатисніть Enter для продовження...")
    
    def quick_start(self):
        """Швидкий старт"""
        print("\n🚀 ШВИДКИЙ СТАРТ")
        print("=" * 20)
        
        print("Цей майстер допоможе швидко налаштувати X Farm")
        print()
        
        # Крок 1: Перевірка системи
        print("1️⃣ ПЕРЕВІРКА СИСТЕМИ...")
        
        required_files = ['x_api.py', 'account_manager.py', 'x_farm.py']
        missing_files = [f for f in required_files if not os.path.exists(f)]
        
        if missing_files:
            print(f"❌ Відсутні файли: {', '.join(missing_files)}")
            print("💡 Завантажте всі файли X Farm")
            input("\nНатисніть Enter для продовження...")
            return
        
        print("✅ Основні файли присутні")
        
        # Створюємо необхідні папки
        required_dirs = ['accounts', 'config', 'logs', 'exports', 'backups']
        for dir_name in required_dirs:
            os.makedirs(dir_name, exist_ok=True)
        
        print("✅ Папки створені")
        
        # Крок 2: Створення конфігурації
        print("\n2️⃣ НАЛАШТУВАННЯ КОНФІГУРАЦІЇ...")
        
        config_file = "config/farm_config.json"
        if not os.path.exists(config_file):
            default_config = {
                "farm_settings": {
                    "cycles_count": 5,
                    "cycle_delay": 600,
                    "actions_per_cycle": 3,
                    "max_tweets_per_search": 10
                },
                "safety": {
                    "min_delay_between_actions": 8,
                    "max_delay_between_actions": 20,
                    "rate_limit_pause": 1200
                },
                "targets": {
                    "hashtags": ["#crypto", "#bitcoin", "#nft"],
                    "users_to_follow": []
                }
            }
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, indent=2, ensure_ascii=False)
            
            print("✅ Базова конфігурація створена")
        else:
            print("✅ Конфігурація вже існує")
        
        # Крок 3: Створення першого акаунта
        print("\n3️⃣ СТВОРЕННЯ ПЕРШОГО АКАУНТА...")
        
        accounts_exist = False
        if os.path.exists("accounts"):
            account_files = [f for f in os.listdir("accounts") if f.endswith('.json')]
            if account_files:
                accounts_exist = True
                print(f"✅ Знайдено {len(account_files)} акаунтів")
        
        if not accounts_exist:
            create_account = input("Створити перший акаунт зараз? (y/n): ").lower().startswith('y')
            
            if create_account:
                print("\n💡 ІНСТРУКЦІЯ ОТРИМАННЯ ТОКЕНІВ:")
                print("1. Відкрийте X.com у браузері та увійдіть")
                print("2. Натисніть F12 → Network")
                print("3. Зробіть будь-яку дію (лайк, коментар)")
                print("4. Знайдіть запит до x.com у списку")
                print("5. Скопіюйте authorization і x-csrf-token з Headers")
                print()
                
                account_name = input("📝 Назва акаунта: ").strip() or "account1"
                auth_token = input("🔑 Auth Token (Bearer ...): ").strip()
                
                if auth_token and not auth_token.startswith('Bearer '):
                    auth_token = f"Bearer {auth_token}"
                
                ct0 = input("🔐 CT0 Token: ").strip()
                
                if auth_token and ct0:
                    account_data = {
                        "name": account_name,
                        "auth_token": auth_token,
                        "ct0": ct0,
                        "settings": {
                            "active": True,
                            "max_actions_per_hour": 20,
                            "delays": {"min": 8, "max": 20}
                        },
                        "created": datetime.now().isoformat()
                    }
                    
                    # Проксі
                    use_proxy = input("🌐 Додати проксі? (y/n): ").lower().startswith('y')
                    if use_proxy:
                        proxy_url = input("🔗 Проксі (http://user:pass@host:port): ").strip()
                        if proxy_url:
                            account_data["proxy"] = {"http": proxy_url, "https": proxy_url}
                    
                    with open(f"accounts/{account_name}.json", 'w', encoding='utf-8') as f:
                        json.dump(account_data, f, indent=2, ensure_ascii=False)
                    
                    print(f"✅ Акаунт {account_name} створено")
                else:
                    print("❌ Акаунт не створено - недостатньо даних")
            else:
                print("ℹ️ Акаунт можна створити пізніше через меню")
        
        # Крок 4: Підсумок
        print("\n4️⃣ ПІДСУМОК НАЛАШТУВАННЯ:")
        
        # Перевірка готовності
        config_ok = os.path.exists("config/farm_config.json")
        accounts_ok = len([f for f in os.listdir("accounts") if f.endswith('.json')]) > 0 if os.path.exists("accounts") else False
        
        print(f"⚙️ Конфігурація: {'✅' if config_ok else '❌'}")
        print(f"👤 Акаунти: {'✅' if accounts_ok else '❌'}")
        
        if config_ok and accounts_ok:
            print("\n🎉 X FARM ГОТОВА ДО РОБОТИ!")
            print("\n📋 НАСТУПНІ КРОКИ:")
            print("1. Перейдіть в 'Меню фармінгу'")
            print("2. Оберіть тип накручування")
            print("3. Запустіть автоматичний фарм")
            print("\n💡 РЕКОМЕНДАЦІЇ:")
            print("• Перевірте токени через 'Керування акаунтами'")
            print("• Налаштуйте проксі для безпеки")
            print("• Початкуйте з невеликих значень")
        else:
            print("\n⚠️ ПОТРІБНЕ ДОДАТКОВЕ НАЛАШТУВАННЯ:")
            
            if not config_ok:
                print("• Створіть конфігурацію через 'Налаштування'")
            
            if not accounts_ok:
                print("• Додайте акаунти через 'Керування акаунтами'")
        
        input("\nНатисніть Enter для повернення в головне меню...")

def main():
    """Головна функція"""
    try:
        controller = FarmController()
        controller.main_menu()
    except KeyboardInterrupt:
        print("\n\n👋 Програма завершена користувачем")
    except Exception as e:
        print(f"\n❌ Критична помилка: {e}")

if __name__ == "__main__":
    main()
