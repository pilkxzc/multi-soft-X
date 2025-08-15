"""
Rate Limiter
Система обмеження швидкості запитів для уникнення блокування
"""

import asyncio
import time
from typing import Dict, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict, deque

from .logger import get_logger
from .config import get_config

logger = get_logger(__name__)


class RateLimiter:
    """Система обмеження швидкості запитів"""
    
    def __init__(self):
        # Лічильники запитів для різних endpoint'ів
        self.request_counts = defaultdict(lambda: deque())
        self.last_request_time = defaultdict(float)
        
        # Блокування endpoint'ів
        self.blocked_until = defaultdict(float)
        
        # Налаштування за замовчуванням
        self.default_limits = {
            'follows_per_hour': 25,
            'likes_per_hour': 100,
            'retweets_per_hour': 50,
            'comments_per_hour': 25,
            'posts_per_day': 10,
            'actions_per_minute': 5
        }
        
        # Мінімальні затримки між запитами (секунди)
        self.min_delays = {
            'follow': 30,
            'like': 5,
            'retweet': 10,
            'comment': 60,
            'post': 300
        }
        
        self._limits_loaded = False
    
    async def _load_limits_from_config(self):
        """Завантаження лімітів з конфігурації"""
        try:
            config = await get_config()
            security_rules = config.get('rate_limits', {})
            
            if security_rules:
                self.default_limits.update(security_rules)
                logger.info("Rate limits завантажено з конфігурації")
        except Exception as e:
            logger.error(f"Помилка завантаження rate limits: {e}")
    
    async def can_make_request(self, action: str, account_id: Optional[str] = None) -> Tuple[bool, float]:
        """
        Перевірка чи можна виконати запит
        
        Args:
            action: Тип дії (follow, like, retweet, comment, post)
            account_id: ID акаунта (для індивідуальних лімітів)
        
        Returns:
            Tuple[bool, float]: (можна_виконати, секунд_до_наступного_запиту)
        """
        try:
            # Завантаження лімітів при першому використанні
            if not self._limits_loaded:
                await self._load_limits_from_config()
                self._limits_loaded = True
            current_time = time.time()
            key = f"{account_id}:{action}" if account_id else action
            
            # Перевірка чи endpoint заблокований
            if key in self.blocked_until and current_time < self.blocked_until[key]:
                wait_time = self.blocked_until[key] - current_time
                return False, wait_time
            
            # Очищення старих записів
            await self._cleanup_old_requests(key)
            
            # Перевірка лімітів
            if not await self._check_limits(action, key):
                # Розрахунок часу очікування
                wait_time = await self._calculate_wait_time(action, key)
                return False, wait_time
            
            # Перевірка мінімальної затримки
            last_request = self.last_request_time.get(key, 0)
            min_delay = self.min_delays.get(action, 1)
            
            if current_time - last_request < min_delay:
                wait_time = min_delay - (current_time - last_request)
                return False, wait_time
            
            return True, 0
            
        except Exception as e:
            logger.error(f"Помилка перевірки rate limit для {action}: {e}")
            return False, 60  # Безпечна затримка при помилці
    
    async def record_request(self, action: str, account_id: Optional[str] = None, success: bool = True) -> None:
        """
        Запис виконаного запиту
        
        Args:
            action: Тип дії
            account_id: ID акаунта
            success: Чи успішний запит
        """
        try:
            current_time = time.time()
            key = f"{account_id}:{action}" if account_id else action
            
            # Запис часу запиту
            self.request_counts[key].append(current_time)
            self.last_request_time[key] = current_time
            
            # Логування
            status = "SUCCESS" if success else "FAILED"
            logger.info(f"Rate limit: {action} {status} for {account_id or 'global'}")
            
        except Exception as e:
            logger.error(f"Помилка запису запиту: {e}")
    
    async def wait_if_needed(self, action: str, account_id: Optional[str] = None) -> float:
        """
        Очікування якщо потрібно перед виконанням запиту
        
        Args:
            action: Тип дії
            account_id: ID акаунта
        
        Returns:
            float: Час очікування в секундах
        """
        try:
            can_proceed, wait_time = await self.can_make_request(action, account_id)
            
            if not can_proceed and wait_time > 0:
                logger.info(f"Rate limit: очікування {wait_time:.1f}с для {action}")
                await asyncio.sleep(wait_time)
                return wait_time
            
            return 0
            
        except Exception as e:
            logger.error(f"Помилка очікування rate limit: {e}")
            return 0
    
    async def block_endpoint(self, action: str, account_id: Optional[str] = None, duration: float = 3600) -> None:
        """
        Блокування endpoint на певний час
        
        Args:
            action: Тип дії
            account_id: ID акаунта
            duration: Тривалість блокування в секундах
        """
        try:
            key = f"{account_id}:{action}" if account_id else action
            self.blocked_until[key] = time.time() + duration
            
            logger.warning(f"Endpoint заблоковано: {key} на {duration}с")
            
        except Exception as e:
            logger.error(f"Помилка блокування endpoint: {e}")
    
    async def unblock_endpoint(self, action: str, account_id: Optional[str] = None) -> None:
        """Розблокування endpoint"""
        try:
            key = f"{account_id}:{action}" if account_id else action
            
            if key in self.blocked_until:
                del self.blocked_until[key]
                logger.info(f"Endpoint розблоковано: {key}")
                
        except Exception as e:
            logger.error(f"Помилка розблокування endpoint: {e}")
    
    async def get_stats(self, account_id: Optional[str] = None) -> Dict:
        """
        Отримання статистики rate limit
        
        Args:
            account_id: ID акаунта (None для глобальної статистики)
        
        Returns:
            Dict: Статистика запитів
        """
        try:
            stats = {}
            current_time = time.time()
            
            for key, requests in self.request_counts.items():
                # Фільтрація по акаунту якщо потрібно
                if account_id:
                    if not key.startswith(f"{account_id}:"):
                        continue
                    action = key.split(':', 1)[1]
                else:
                    if ':' in key:
                        continue
                    action = key
                
                # Підрахунок запитів за останню годину
                hour_ago = current_time - 3600
                hour_requests = sum(1 for req_time in requests if req_time > hour_ago)
                
                # Підрахунок запитів за останню хвилину
                minute_ago = current_time - 60
                minute_requests = sum(1 for req_time in requests if req_time > minute_ago)
                
                stats[action] = {
                    'requests_last_hour': hour_requests,
                    'requests_last_minute': minute_requests,
                    'last_request': self.last_request_time.get(key, 0),
                    'is_blocked': key in self.blocked_until and current_time < self.blocked_until[key]
                }
            
            return stats
            
        except Exception as e:
            logger.error(f"Помилка отримання статистики: {e}")
            return {}
    
    async def reset_limits(self, action: Optional[str] = None, account_id: Optional[str] = None) -> None:
        """
        Скидання лімітів
        
        Args:
            action: Тип дії (None для всіх)
            account_id: ID акаунта (None для всіх)
        """
        try:
            if action and account_id:
                key = f"{account_id}:{action}"
                if key in self.request_counts:
                    self.request_counts[key].clear()
                if key in self.last_request_time:
                    del self.last_request_time[key]
                if key in self.blocked_until:
                    del self.blocked_until[key]
            elif action:
                keys_to_clear = [k for k in self.request_counts.keys() if k.endswith(f":{action}") or k == action]
                for key in keys_to_clear:
                    self.request_counts[key].clear()
                    if key in self.last_request_time:
                        del self.last_request_time[key]
                    if key in self.blocked_until:
                        del self.blocked_until[key]
            else:
                self.request_counts.clear()
                self.last_request_time.clear()
                self.blocked_until.clear()
            
            logger.info(f"Rate limits скинуто для: {action or 'all'}")
            
        except Exception as e:
            logger.error(f"Помилка скидання лімітів: {e}")
    
    # Приватні методи
    
    async def _cleanup_old_requests(self, key: str) -> None:
        """Очищення старих записів запитів"""
        try:
            current_time = time.time()
            cutoff_time = current_time - 86400  # 24 години
            
            if key in self.request_counts:
                # Видалення запитів старше 24 годин
                while (self.request_counts[key] and 
                       self.request_counts[key][0] < cutoff_time):
                    self.request_counts[key].popleft()
                    
        except Exception as e:
            logger.error(f"Помилка очищення старих запитів: {e}")
    
    async def _check_limits(self, action: str, key: str) -> bool:
        """Перевірка лімітів для дії"""
        try:
            current_time = time.time()
            requests = self.request_counts[key]
            
            # Перевірка погодинного ліміту
            hour_ago = current_time - 3600
            hour_requests = sum(1 for req_time in requests if req_time > hour_ago)
            hour_limit = self.default_limits.get(f"{action}s_per_hour", 100)
            
            if hour_requests >= hour_limit:
                return False
            
            # Перевірка хвилинного ліміту
            minute_ago = current_time - 60
            minute_requests = sum(1 for req_time in requests if req_time > minute_ago)
            minute_limit = self.default_limits.get("actions_per_minute", 5)
            
            if minute_requests >= minute_limit:
                return False
            
            # Перевірка денного ліміту для постів
            if action == 'post':
                day_ago = current_time - 86400
                day_requests = sum(1 for req_time in requests if req_time > day_ago)
                day_limit = self.default_limits.get("posts_per_day", 10)
                
                if day_requests >= day_limit:
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Помилка перевірки лімітів: {e}")
            return False
    
    async def _calculate_wait_time(self, action: str, key: str) -> float:
        """Розрахунок часу очікування"""
        try:
            current_time = time.time()
            requests = self.request_counts[key]
            
            if not requests:
                return 0
            
            # Знаходження найстаршого запиту, який потрібно врахувати
            hour_limit = self.default_limits.get(f"{action}s_per_hour", 100)
            minute_limit = self.default_limits.get("actions_per_minute", 5)
            
            # Час до скидання погодинного ліміту
            if len(requests) >= hour_limit:
                oldest_relevant = requests[-hour_limit]
                wait_time_hour = 3600 - (current_time - oldest_relevant)
                if wait_time_hour > 0:
                    return wait_time_hour
            
            # Час до скидання хвилинного ліміту
            minute_ago = current_time - 60
            recent_requests = [req for req in requests if req > minute_ago]
            
            if len(recent_requests) >= minute_limit:
                oldest_recent = min(recent_requests)
                wait_time_minute = 60 - (current_time - oldest_recent)
                if wait_time_minute > 0:
                    return wait_time_minute
            
            return 0
            
        except Exception as e:
            logger.error(f"Помилка розрахунку часу очікування: {e}")
            return 60


# Глобальний екземпляр
rate_limiter = RateLimiter()