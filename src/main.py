"""
Twitter Bot Advanced - Main Entry Point
Головна точка входу для Twitter бота
"""

import os
import sys
import asyncio
import signal
from typing import Optional
from pathlib import Path

# Додавання src до Python path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils.logger import setup_logging, get_logger
from src.utils.config import get_config
from src.auth.hybrid_auth import hybrid_auth
from src.interactions.interaction_manager import InteractionManager
from src.content.content_manager import ContentManager
from src.profile.profile_manager import ProfileManager
from src.account.account_manager import AccountManager

logger = get_logger(__name__)


class TwitterBot:
    """Головний клас Twitter бота"""
    
    def __init__(self):
        self.running = False
        self.config = None
        
        # Менеджери
        self.auth_manager = hybrid_auth
        self.interaction_manager = None
        self.content_manager = None
        self.profile_manager = None
        self.account_manager = None
        
        # Задачі
        self.tasks = []
    
    async def initialize(self) -> bool:
        """Ініціалізація бота"""
        try:
            logger.info("🚀 Ініціалізація Twitter Bot Advanced...")
            
            # Завантаження конфігурації
            self.config = await get_config()
            logger.info("✅ Конфігурацію завантажено")
            
            # Автентифікація
            auth_success = await self.auth_manager.auto_authenticate()
            if not auth_success:
                logger.error("❌ Помилка автентифікації")
                logger.error("💡 Рішення: Налаштуйте Twitter cookies або API ключі в .env файлі")
                logger.error("📖 Інструкція: TWITTER_COOKIE_SETUP.md")
                logger.error("🔧 Діагностика: python run.py --diagnose")
                return False
            logger.info("✅ Автентифікація успішна")
            
            # Ініціалізація менеджерів
            self.interaction_manager = InteractionManager()
            self.content_manager = ContentManager()
            self.profile_manager = ProfileManager()
            self.account_manager = AccountManager()
            
            logger.info("✅ Менеджери ініціалізовано")
            
            # Перевірка налаштувань
            await self._validate_settings()
            
            logger.info("🎯 Twitter Bot Advanced готовий до роботи!")
            return True
            
        except Exception as e:
            logger.error(f"❌ Помилка ініціалізації: {e}")
            return False
    
    async def start(self) -> bool:
        """Запуск бота"""
        try:
            if not await self.initialize():
                return False
            
            self.running = True
            logger.info("▶️ Запуск Twitter Bot Advanced...")
            
            # Створення основних задач
            self.tasks = [
                asyncio.create_task(self._interaction_loop()),
                asyncio.create_task(self._content_loop()),
                asyncio.create_task(self._profile_loop()),
                asyncio.create_task(self._monitoring_loop())
            ]
            
            # Очікування завершення всіх задач
            await asyncio.gather(*self.tasks, return_exceptions=True)
            return True
            
        except KeyboardInterrupt:
            logger.info("⏹️ Отримано сигнал зупинки")
            return True
        except Exception as e:
            logger.error(f"❌ Помилка під час роботи: {e}")
            return False
        finally:
            await self.stop()
    
    async def stop(self) -> None:
        """Зупинка бота"""
        try:
            logger.info("⏹️ Зупинка Twitter Bot Advanced...")
            self.running = False
            
            # Скасування всіх задач
            for task in self.tasks:
                if not task.done():
                    task.cancel()
            
            # Очікування завершення задач
            if self.tasks:
                await asyncio.gather(*self.tasks, return_exceptions=True)
            
            # Закриття з'єднань
            if self.auth_manager:
                await self.auth_manager.close_session()
            
            logger.info("✅ Twitter Bot Advanced зупинено")
            
        except Exception as e:
            logger.error(f"❌ Помилка під час зупинки: {e}")
    
    async def _interaction_loop(self) -> None:
        """Основний цикл взаємодій"""
        try:
            logger.info("🔄 Запуск циклу взаємодій")
            
            while self.running:
                try:
                    if self.interaction_manager:
                        await self.interaction_manager.execute_random_interactions()
                    
                    # Пауза між циклами
                    await asyncio.sleep(300)  # 5 хвилин
                    
                except Exception as e:
                    logger.error(f"Помилка в циклі взаємодій: {e}")
                    await asyncio.sleep(60)  # Пауза при помилці
                    
        except asyncio.CancelledError:
            logger.info("Цикл взаємодій скасовано")
        except Exception as e:
            logger.error(f"Критична помилка в циклі взаємодій: {e}")
    
    async def _content_loop(self) -> None:
        """Цикл управління контентом"""
        try:
            logger.info("📝 Запуск циклу контенту")
            
            while self.running:
                try:
                    if self.content_manager:
                        await self.content_manager.process_scheduled_content()
                    
                    # Пауза між перевірками
                    await asyncio.sleep(600)  # 10 хвилин
                    
                except Exception as e:
                    logger.error(f"Помилка в циклі контенту: {e}")
                    await asyncio.sleep(60)
                    
        except asyncio.CancelledError:
            logger.info("Цикл контенту скасовано")
        except Exception as e:
            logger.error(f"Критична помилка в циклі контенту: {e}")
    
    async def _profile_loop(self) -> None:
        """Цикл управління профілем"""
        try:
            logger.info("👤 Запуск циклу профілю")
            
            while self.running:
                try:
                    if self.profile_manager:
                        await self.profile_manager.update_profile_if_needed()
                    
                    # Пауза між оновленнями профілю
                    await asyncio.sleep(3600)  # 1 година
                    
                except Exception as e:
                    logger.error(f"Помилка в циклі профілю: {e}")
                    await asyncio.sleep(300)
                    
        except asyncio.CancelledError:
            logger.info("Цикл профілю скасовано")
        except Exception as e:
            logger.error(f"Критична помилка в циклі профілю: {e}")
    
    async def _monitoring_loop(self) -> None:
        """Цикл моніторингу"""
        try:
            logger.info("📊 Запуск циклу моніторингу")
            
            while self.running:
                try:
                    if self.account_manager:
                        await self.account_manager.check_account_health()
                    
                    # Пауза між перевірками
                    await asyncio.sleep(1800)  # 30 хвилин
                    
                except Exception as e:
                    logger.error(f"Помилка в циклі моніторингу: {e}")
                    await asyncio.sleep(300)
                    
        except asyncio.CancelledError:
            logger.info("Цикл моніторингу скасовано")
        except Exception as e:
            logger.error(f"Критична помилка в циклі моніторингу: {e}")
    
    async def _validate_settings(self) -> None:
        """Валідація налаштувань"""
        try:
            # Перевірка обов'язкових налаштувань
            required_env_vars = [
                'TWITTER_API_KEY',
                'TWITTER_API_SECRET',
                'DATABASE_ENCRYPTION_KEY'
            ]
            
            missing_vars = []
            for var in required_env_vars:
                if not os.getenv(var):
                    missing_vars.append(var)
            
            if missing_vars:
                logger.warning(f"Відсутні змінні середовища: {', '.join(missing_vars)}")
            
            # Перевірка лімітів
            daily_limits = self.config.get('daily_limits', {})
            if not daily_limits:
                logger.warning("Не налаштовано денні ліміти")
            
            # Перевірка налаштувань безпеки
            safety = self.config.get('safety', {})
            if not safety.get('rate_limiting', True):
                logger.warning("⚠️ Rate limiting вимкнено - це може призвести до блокування!")
            
        except Exception as e:
            logger.error(f"Помилка валідації налаштувань: {e}")


async def main():
    """Головна функція"""
    
    # Налаштування логування
    setup_logging(
        log_level=os.getenv('LOG_LEVEL', 'INFO'),
        console_output=True
    )
    
    # Створення та запуск бота
    bot = TwitterBot()
    
    # Обробка сигналів для graceful shutdown
    def signal_handler(signum, frame):
        logger.info(f"Отримано сигнал {signum}")
        asyncio.create_task(bot.stop())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    try:
        await bot.start()
    except KeyboardInterrupt:
        logger.info("Програма перервана користувачем")
    except Exception as e:
        logger.error(f"Критична помилка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 До побачення!")
    except Exception as e:
        print(f"❌ Критична помилка: {e}")
        sys.exit(1)