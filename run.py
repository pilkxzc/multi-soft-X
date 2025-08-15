#!/usr/bin/env python3
"""
Twitter Bot Advanced - Runner Script
Скрипт для запуску бота з додатковими опціями
"""

import os
import sys
import argparse
import asyncio
from pathlib import Path

# Додавання src до Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.main import TwitterBot
from src.utils.logger import setup_logging, get_logger
from src.utils.config import config_manager
from src.utils.database import database_manager

logger = get_logger(__name__)


async def check_configuration():
    """Перевірка конфігурації"""
    print("🔍 Перевірка конфігурації...")
    
    # Перевірка змінних середовища
    required_vars = [
        'TWITTER_API_KEY',
        'TWITTER_API_SECRET', 
        'DATABASE_ENCRYPTION_KEY'
    ]
    
    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Відсутні змінні середовища: {', '.join(missing_vars)}")
        print("📝 Створіть .env файл на основі env.example")
        return False
    
    # Перевірка конфігураційних файлів
    config_files = ['settings.json', 'content_templates.json', 'targeting_rules.json']
    for config_file in config_files:
        config_path = Path('config') / config_file
        if not config_path.exists():
            print(f"❌ Відсутній конфігураційний файл: {config_file}")
            return False
    
    # Завантаження конфігурації
    try:
        from src.utils.config import config_manager
        config = await config_manager.load_config('settings')
        print("✅ Конфігурація завантажена успішно")
        
        # Відображення основних налаштувань
        print(f"📊 Режим роботи: {config.get('mode', 'не встановлено')}")
        daily_limits = config.get('daily_limits', {})
        print(f"📈 Денні ліміти: {daily_limits.get('follows', 0)} підписок, {daily_limits.get('likes', 0)} лайків")
        
        return True
    except Exception as e:
        print(f"❌ Помилка завантаження конфігурації: {e}")
        return False


async def test_twitter_connection():
    """Тестування підключення до Twitter"""
    print("🐦 Тестування підключення до Twitter...")
    
    try:
        from src.auth.hybrid_auth import hybrid_auth
        
        # Спроба автентифікації
        success = await hybrid_auth.auto_authenticate()
        
        if success:
            auth_method = hybrid_auth.get_auth_method()
            username = hybrid_auth.get_username()
            
            print(f"✅ Підключення до Twitter успішне")
            print(f"🔑 Метод автентифікації: {auth_method}")
            
            if username:
                print(f"� Користувач: @{username}")
            
            return True
        else:
            print("❌ Не вдалося підключитися до Twitter")
            
            # Перевірка наявності credentials
            ct0 = os.getenv('TWITTER_CT0')
            auth_token = os.getenv('TWITTER_AUTH_TOKEN')
            api_key = os.getenv('TWITTER_API_KEY')
            
            if ct0 and auth_token:
                print("📝 Знайдено cookies, але вони можуть бути невалідними")
            elif api_key:
                print("📝 Знайдено API ключі, але вони можуть бути невалідними")
            else:
                print("📝 Не знайдено cookies або API ключів в .env файлі")
            
            return False
            
    except Exception as e:
        print(f"❌ Помилка тестування Twitter: {e}")
        return False


async def test_database():
    """Тестування бази даних"""
    print("🗃️ Тестування бази даних...")
    
    try:
        # Використовуємо стандартний метод отримання з'єднання
        # який сам ініціалізує базу при потребі
        from src.utils.database import get_database
        db = await get_database()
        
        # Перевіряємо, чи ініціалізована база даних
        if not db._initialized:
            await db._initialize_database()
            db._initialized = True
            
        print("✅ База даних ініціалізована успішно")
        
        # Тестовий запит для перевірки таблиць
        import aiosqlite
        async with aiosqlite.connect(db.db_path) as connection:
            cursor = await connection.execute("SELECT name FROM sqlite_master WHERE type='table'")
            rows = await cursor.fetchall()
            tables = [row[0] for row in rows]
            
        print(f"📋 Створено таблиць: {len(tables)}")
        if len(tables) > 0:
            print(f"📋 Таблиці: {', '.join(tables)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Помилка бази даних: {e}")
        return False


async def test_proxy_connection():
    """Тестування проксі підключення"""
    print("🌐 Тестування проксі...")
    
    try:
        import aiohttp
        
        proxy_host = os.getenv('PROXY_HOST')
        proxy_port = os.getenv('PROXY_PORT')
        proxy_username = os.getenv('PROXY_USERNAME')
        proxy_password = os.getenv('PROXY_PASSWORD')
        proxy_enabled = os.getenv('PROXY_ENABLED', 'false').lower() == 'true'
        
        if not proxy_enabled:
            print("ℹ️ Проксі відключений в налаштуваннях")
            return True
        
        if not proxy_host or not proxy_port:
            print("⚠️ Проксі включений, але не налаштований")
            return False
        
        print(f"🔍 Перевірка проксі: {proxy_host}:{proxy_port}")
        
        # Формування URL проксі
        if proxy_username and proxy_password:
            proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
        else:
            proxy_url = f"http://{proxy_host}:{proxy_port}"
        
        timeout = aiohttp.ClientTimeout(total=10)
        
        async with aiohttp.ClientSession(timeout=timeout) as session:
            try:
                async with session.get(
                    'https://httpbin.org/ip',
                    proxy=proxy_url
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        proxy_ip = data.get('origin', 'Unknown')
                        print(f"✅ Проксі працює. IP через проксі: {proxy_ip}")
                        return True
                    else:
                        print(f"❌ Проксі відповів з кодом: {response.status}")
                        return False
            except Exception as e:
                print(f"❌ Помилка підключення до проксі: {e}")
                return False
                
    except Exception as e:
        print(f"❌ Помилка тестування проксі: {e}")
        return False


async def run_diagnostics():
    """Повна діагностика системи"""
    print("🔧 Запуск діагностики Twitter Bot Advanced...")
    print("=" * 50)
    
    checks = [
        ("Конфігурація", check_configuration),
        ("Twitter API", test_twitter_connection),
        ("База даних", test_database),
        ("Проксі", test_proxy_connection)
    ]
    
    results = {}
    
    for check_name, check_func in checks:
        try:
            result = await check_func()
            results[check_name] = result
            print()
        except Exception as e:
            print(f"❌ Критична помилка в {check_name}: {e}")
            results[check_name] = False
            print()
    
    # Підсумок
    print("=" * 50)
    print("📋 Підсумок діагностики:")
    
    all_passed = True
    for check_name, result in results.items():
        status = "✅ ПРОЙДЕНО" if result else "❌ ПРОВАЛЕНО"
        print(f"  {check_name}: {status}")
        if not result:
            all_passed = False
    
    if all_passed:
        print("\n🎉 Всі перевірки пройдено! Бот готовий до запуску.")
        print("▶️  Запустіть бота командою: python run.py --start")
    else:
        print("\n⚠️  Деякі перевірки провалено. Виправте помилки перед запуском.")
    
    return all_passed


async def create_sample_config():
    """Створення зразкової конфігурації"""
    print("📝 Створення зразкової конфігурації...")
    
    # Створення директорій
    for directory in ['config', 'data', 'logs', 'assets/avatars', 'assets/banners']:
        Path(directory).mkdir(parents=True, exist_ok=True)
    
    # Створення .env файлу якщо не існує
    env_file = Path('.env')
    if not env_file.exists():
        env_example = Path('env.example')
        if env_example.exists():
            import shutil
            shutil.copy(env_example, env_file)
            print("✅ Створено .env файл з прикладу")
        else:
            # Створення базового .env файлу
            env_content = """# Twitter API Configuration
TWITTER_API_KEY=your_twitter_api_key_here
TWITTER_API_SECRET=your_twitter_api_secret_here
TWITTER_ACCESS_TOKEN=your_access_token_here
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret_here
TWITTER_BEARER_TOKEN=your_bearer_token_here

# Database Configuration
DATABASE_ENCRYPTION_KEY=your_32_character_encryption_key_here

# Logging
LOG_LEVEL=INFO
DEBUG=false
"""
            env_file.write_text(env_content, encoding='utf-8')
            print("✅ Створено базовий .env файл")
    
    print("✅ Зразкова конфігурація створена")
    print("📝 Відредагуйте .env файл з вашими API ключами")


def main():
    """Головна функція"""
    parser = argparse.ArgumentParser(
        description='Twitter Bot Advanced - Автоматизація Twitter',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Приклади використання:
  python run.py --check          Перевірка конфігурації
  python run.py --diagnose       Повна діагностика системи
  python run.py --start          Запуск бота
  python run.py --setup          Створення зразкової конфігурації
  python run.py --generate-keys  Генерація ключів шифрування
  python run.py --test-proxy     Тестування проксі
  python run.py --test-cookies   Тестування Twitter cookies
        """
    )
    
    parser.add_argument('--start', action='store_true',
                       help='Запустити бота')
    parser.add_argument('--check', action='store_true',
                       help='Перевірити конфігурацію')
    parser.add_argument('--diagnose', action='store_true',
                       help='Повна діагностика системи')
    parser.add_argument('--setup', action='store_true',
                       help='Створити зразкову конфігурацію')
    parser.add_argument('--generate-keys', action='store_true',
                       help='Згенерувати ключі шифрування')
    parser.add_argument('--test-proxy', action='store_true',
                       help='Протестувати проксі налаштування')
    parser.add_argument('--test-cookies', action='store_true',
                       help='Протестувати Twitter cookies')
    parser.add_argument('--log-level', default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Рівень логування')
    parser.add_argument('--console', action='store_true',
                       help='Виводити логи в консоль')
    
    args = parser.parse_args()
    
    # Налаштування логування
    setup_logging(
        log_level=args.log_level,
        console_output=args.console or not args.start
    )
    
    try:
        if args.setup:
            asyncio.run(create_sample_config())
        elif args.generate_keys:
            # Імпорт та запуск генератора ключів
            import subprocess
            subprocess.run([sys.executable, "generate_keys.py"])
        elif args.test_proxy:
            # Імпорт та запуск тестера проксі
            import subprocess
            subprocess.run([sys.executable, "test_proxy.py"])
        elif args.test_cookies:
            # Імпорт та запуск тестера cookies
            import subprocess
            subprocess.run([sys.executable, "test_cookies.py"])
        elif args.check:
            asyncio.run(check_configuration())
        elif args.diagnose:
            asyncio.run(run_diagnostics())
        elif args.start:
            print("🚀 Запуск Twitter Bot Advanced...")
            print("⚠️  Переконайтеся, що Twitter API ключі налаштовані!")
            print("🔧 Для діагностики запустіть: python run.py --diagnose")
            print()
            
            bot = TwitterBot()
            success = asyncio.run(bot.start())
            
            if not success:
                print()
                print("❌ Бот не вдалося запустити")
                print("💡 Можливі причини:")
                print("   - Відсутні або неправильні Twitter API ключі")
                print("   - Проблеми з інтернет-підключенням")
                print("   - Проблеми з проксі (якщо увімкнений)")
                print()
                print("🔧 Запустіть діагностику: python run.py --diagnose")
        else:
            parser.print_help()
    
    except KeyboardInterrupt:
        print("\n👋 Програма перервана користувачем")
    except Exception as e:
        print(f"❌ Критична помилка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()