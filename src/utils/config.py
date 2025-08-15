"""
Configuration Manager
Управління конфігураціями проекту
"""

import os
import json
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional, Union
from datetime import datetime

import aiofiles
from dotenv import load_dotenv

from .logger import get_logger

logger = get_logger(__name__)

# Завантаження змінних середовища
load_dotenv()


class ConfigManager:
    """Менеджер конфігурацій"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self._config_cache = {}
        self._last_modified = {}
        
        # Основні файли конфігурації
        self.main_config_file = self.config_dir / "settings.json"
        self.accounts_config_file = self.config_dir / "accounts.json"
        self.content_templates_file = self.config_dir / "content_templates.json"
        self.targeting_rules_file = self.config_dir / "targeting_rules.json"
        self.security_rules_file = self.config_dir / "security_rules.json"
        
        # Конфігурації будуть створені при першому завантаженні
        self._configs_created = False
    
    async def load_config(self, config_name: str = "settings") -> Dict[str, Any]:
        """
        Завантаження конфігурації
        
        Args:
            config_name: Назва конфігураційного файлу без розширення
        """
        try:
            # Створення конфігурацій за замовчуванням при першому завантаженні
            if not self._configs_created:
                await self._create_default_configs()
                self._configs_created = True
            config_file = self.config_dir / f"{config_name}.json"
            
            # Перевірка чи файл існує
            if not config_file.exists():
                logger.warning(f"Конфігураційний файл не знайдено: {config_file}")
                return {}
            
            # Перевірка чи потрібно перезавантажити
            if await self._should_reload_config(config_name, config_file):
                async with aiofiles.open(config_file, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    config_data = json.loads(content)
                
                # Оновлення кешу
                self._config_cache[config_name] = config_data
                self._last_modified[config_name] = config_file.stat().st_mtime
                
                logger.info(f"Конфігурацію завантажено: {config_name}")
            
            return self._config_cache.get(config_name, {})
            
        except Exception as e:
            logger.error(f"Помилка завантаження конфігурації {config_name}: {e}")
            return {}
    
    async def save_config(self, config_name: str, config_data: Dict[str, Any]) -> bool:
        """
        Збереження конфігурації
        
        Args:
            config_name: Назва конфігураційного файлу
            config_data: Дані для збереження
        """
        try:
            config_file = self.config_dir / f"{config_name}.json"
            
            # Додавання метаданих
            config_data['_metadata'] = {
                'last_updated': datetime.now().isoformat(),
                'version': '1.0'
            }
            
            async with aiofiles.open(config_file, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(config_data, indent=2, ensure_ascii=False))
            
            # Оновлення кешу
            self._config_cache[config_name] = config_data
            self._last_modified[config_name] = config_file.stat().st_mtime
            
            logger.info(f"Конфігурацію збережено: {config_name}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка збереження конфігурації {config_name}: {e}")
            return False
    
    async def get_setting(self, key: str, default: Any = None, config_name: str = "settings") -> Any:
        """
        Отримання окремого налаштування
        
        Args:
            key: Ключ налаштування (підтримує dot notation, наприклад 'database.host')
            default: Значення за замовчуванням
            config_name: Назва конфігурації
        """
        try:
            config = await self.load_config(config_name)
            
            # Підтримка dot notation
            keys = key.split('.')
            value = config
            
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return default
            
            return value
            
        except Exception as e:
            logger.error(f"Помилка отримання налаштування {key}: {e}")
            return default
    
    async def set_setting(self, key: str, value: Any, config_name: str = "settings") -> bool:
        """
        Встановлення окремого налаштування
        
        Args:
            key: Ключ налаштування (підтримує dot notation)
            value: Нове значення
            config_name: Назва конфігурації
        """
        try:
            config = await self.load_config(config_name)
            
            # Підтримка dot notation
            keys = key.split('.')
            current = config
            
            # Створення вкладених словників якщо потрібно
            for k in keys[:-1]:
                if k not in current:
                    current[k] = {}
                current = current[k]
            
            # Встановлення значення
            current[keys[-1]] = value
            
            # Збереження конфігурації
            return await self.save_config(config_name, config)
            
        except Exception as e:
            logger.error(f"Помилка встановлення налаштування {key}: {e}")
            return False
    
    async def reload_all_configs(self) -> Dict[str, bool]:
        """Перезавантаження всіх конфігурацій"""
        results = {}
        
        for config_file in self.config_dir.glob("*.json"):
            config_name = config_file.stem
            try:
                # Очищення кешу
                if config_name in self._config_cache:
                    del self._config_cache[config_name]
                if config_name in self._last_modified:
                    del self._last_modified[config_name]
                
                # Перезавантаження
                await self.load_config(config_name)
                results[config_name] = True
                
            except Exception as e:
                logger.error(f"Помилка перезавантаження {config_name}: {e}")
                results[config_name] = False
        
        return results
    
    def get_env_setting(self, key: str, default: Any = None, cast_type: type = str) -> Any:
        """
        Отримання налаштування зі змінних середовища
        
        Args:
            key: Ключ змінної середовища
            default: Значення за замовчуванням
            cast_type: Тип для приведення значення
        """
        try:
            value = os.getenv(key, default)
            
            if value is None:
                return default
            
            # Приведення типу
            if cast_type == bool:
                return value.lower() in ('true', '1', 'yes', 'on')
            elif cast_type == int:
                return int(value)
            elif cast_type == float:
                return float(value)
            elif cast_type == list:
                return value.split(',') if value else []
            
            return cast_type(value)
            
        except Exception as e:
            logger.error(f"Помилка отримання змінної середовища {key}: {e}")
            return default
    
    # Приватні методи
    
    async def _should_reload_config(self, config_name: str, config_file: Path) -> bool:
        """Перевірка чи потрібно перезавантажити конфігурацію"""
        try:
            if config_name not in self._config_cache:
                return True
            
            if config_name not in self._last_modified:
                return True
            
            current_mtime = config_file.stat().st_mtime
            cached_mtime = self._last_modified[config_name]
            
            return current_mtime > cached_mtime
            
        except Exception:
            return True
    
    async def _create_default_configs(self) -> None:
        """Створення конфігурацій за замовчуванням"""
        try:
            # Основні налаштування
            if not self.main_config_file.exists():
                default_settings = {
                    "mode": "conservative",
                    "daily_limits": {
                        "follows": 25,
                        "unfollows": 25,
                        "likes": 100,
                        "unlikes": 50,
                        "retweets": 50,
                        "comments": 25,
                        "posts": 10
                    },
                    "rate_limiting": {
                        "enabled": True,
                        "actions_per_hour": 100,
                        "actions_per_minute": 5,
                        "delay_between_actions": {
                            "min": 30,
                            "max": 120
                        }
                    },
                    "safety": {
                        "human_behavior": True,
                        "random_delays": True,
                        "proxy_rotation": True,
                        "user_agent_rotation": True,
                        "avoid_detection": True
                    },
                    "targeting": {
                        "competitor_followers": True,
                        "hashtag_users": True,
                        "trending_topics": False,
                        "location_based": False,
                        "language_filter": ["en", "uk"]
                    },
                    "content": {
                        "auto_generation": False,
                        "use_templates": True,
                        "include_hashtags": True,
                        "max_hashtags": 5,
                        "include_mentions": False
                    },
                    "notifications": {
                        "telegram": {
                            "enabled": False,
                            "events": ["errors", "milestones", "warnings"]
                        },
                        "email": {
                            "enabled": False,
                            "events": ["critical_errors"]
                        }
                    }
                }
                await self.save_config("settings", default_settings)
            
            # Налаштування акаунтів
            if not self.accounts_config_file.exists():
                default_accounts = {
                    "accounts": [],
                    "active_account": None,
                    "rotation": {
                        "enabled": False,
                        "interval_hours": 24
                    }
                }
                await self.save_config("accounts", default_accounts)
            
            # Шаблони контенту
            if not self.content_templates_file.exists():
                default_templates = {
                    "tweet_templates": [
                        "Цікавий факт: {fact} #цікаво #факти",
                        "Сьогодні вивчив: {learning} #навчання #розвиток",
                        "Думки про {topic}: {thoughts} #роздуми"
                    ],
                    "comment_templates": [
                        "Цікаво! 👍",
                        "Дуже корисно, дякую!",
                        "Повністю згоден з вами",
                        "Чудова думка! 💡"
                    ],
                    "hashtag_groups": {
                        "tech": ["#технології", "#інновації", "#IT", "#програмування"],
                        "business": ["#бізнес", "#стартап", "#підприємництво"],
                        "lifestyle": ["#життя", "#мотивація", "#успіх"]
                    }
                }
                await self.save_config("content_templates", default_templates)
            
            # Правила таргетингу
            if not self.targeting_rules_file.exists():
                default_targeting = {
                    "follow_criteria": {
                        "min_followers": 100,
                        "max_followers": 10000,
                        "min_following": 50,
                        "max_following": 5000,
                        "min_tweets": 10,
                        "account_age_days": 30,
                        "verified_accounts": True,
                        "private_accounts": False
                    },
                    "engagement_criteria": {
                        "min_likes": 1,
                        "min_retweets": 0,
                        "max_age_hours": 24,
                        "avoid_spam": True,
                        "avoid_nsfw": True
                    },
                    "blacklist": {
                        "keywords": ["spam", "bot", "fake"],
                        "usernames": [],
                        "domains": []
                    }
                }
                await self.save_config("targeting_rules", default_targeting)
            
            # Правила безпеки
            if not self.security_rules_file.exists():
                default_security = {
                    "rate_limits": {
                        "follows_per_hour": 25,
                        "likes_per_hour": 100,
                        "retweets_per_hour": 50,
                        "comments_per_hour": 25,
                        "posts_per_day": 10,
                        "actions_per_minute": 5
                    },
                    "detection_avoidance": {
                        "random_delays": True,
                        "human_behavior_simulation": True,
                        "browser_fingerprint_randomization": True,
                        "proxy_rotation": True,
                        "user_agent_rotation": True
                    },
                    "monitoring": {
                        "track_api_limits": True,
                        "monitor_account_health": True,
                        "alert_on_suspicious_activity": True,
                        "auto_pause_on_errors": True
                    }
                }
                await self.save_config("security_rules", default_security)
            
            logger.info("Конфігурації за замовчуванням створено")
            
        except Exception as e:
            logger.error(f"Помилка створення конфігурацій за замовчуванням: {e}")


# Глобальний екземпляр
config_manager = ConfigManager()


async def get_config(config_name: str = "settings") -> Dict[str, Any]:
    """Швидкий доступ до конфігурації"""
    return await config_manager.load_config(config_name)


async def load_config(config_name: str = "settings") -> Dict[str, Any]:
    """Аліас для get_config"""
    return await config_manager.load_config(config_name)