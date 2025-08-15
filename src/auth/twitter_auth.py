"""
Twitter Authentication Manager
Управління автентифікацією Twitter API (OAuth 1.1a, OAuth 2.0, Bearer Token)
"""

import os
import asyncio
import logging
from typing import Optional, Dict, Any, Tuple
from datetime import datetime, timedelta

import tweepy
import requests
from requests_oauthlib import OAuth1Session
from cryptography.fernet import Fernet

from src.utils.logger import get_logger
from src.utils.encryption import encrypt_data, decrypt_data
from src.utils.config import get_config

logger = get_logger(__name__)


class TwitterAuth:
    """Клас для управління автентифікацією Twitter API"""
    
    def __init__(self):
        self.config = None  # Буде завантажена асинхронно
        self.api_key = os.getenv('TWITTER_API_KEY')
        self.api_secret = os.getenv('TWITTER_API_SECRET')
        self.access_token = os.getenv('TWITTER_ACCESS_TOKEN')
        self.access_token_secret = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
        self.bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
        
        # Клієнти API
        self.v1_client: Optional[tweepy.API] = None
        self.v2_client: Optional[tweepy.Client] = None
        self.session: Optional[requests.Session] = None
        
        # Стан автентифікації
        self.authenticated = False
        self.auth_method = None
        self.rate_limits = {}
        self.last_rate_limit_check = None
    
    async def _initialize_config(self):
        """Асинхронна ініціалізація конфігурації"""
        if self.config is None:
            self.config = await get_config()
    
    async def authenticate_oauth1(self) -> bool:
        """
        Автентифікація через OAuth 1.1a
        Використовується для повного доступу до API
        """
        try:
            # Ініціалізація конфігурації
            await self._initialize_config()
            
            if not all([self.api_key, self.api_secret, self.access_token, self.access_token_secret]):
                missing_creds = []
                if not self.api_key: missing_creds.append("TWITTER_API_KEY")
                if not self.api_secret: missing_creds.append("TWITTER_API_SECRET") 
                if not self.access_token: missing_creds.append("TWITTER_ACCESS_TOKEN")
                if not self.access_token_secret: missing_creds.append("TWITTER_ACCESS_TOKEN_SECRET")
                logger.error(f"Відсутні OAuth 1.1a credentials: {', '.join(missing_creds)}")
                logger.error("Налаштуйте API ключі в .env файлі")
                return False
            
            # Створення OAuth 1.1a handler
            auth = tweepy.OAuth1UserHandler(
                consumer_key=self.api_key,
                consumer_secret=self.api_secret,
                access_token=self.access_token,
                access_token_secret=self.access_token_secret
            )
            
            # Ініціалізація API v1.1
            self.v1_client = tweepy.API(
                auth,
                wait_on_rate_limit=True,
                retry_count=3,
                retry_delay=60,
                retry_errors={500, 502, 503, 504}
            )
            
            # Перевірка валідності credentials
            if await self.validate_credentials():
                self.authenticated = True
                self.auth_method = "oauth1"
                logger.info("OAuth 1.1a автентифікація успішна")
                return True
            else:
                logger.error("OAuth 1.1a credentials невалідні")
                return False
                
        except Exception as e:
            logger.error(f"Помилка OAuth 1.1a автентифікації: {e}")
            return False
    
    async def authenticate_oauth2(self) -> bool:
        """
        Автентифікація через OAuth 2.0 Bearer Token
        Використовується для читання даних
        """
        try:
            # Ініціалізація конфігурації
            await self._initialize_config()
            
            if not self.bearer_token:
                logger.error("Відсутній TWITTER_BEARER_TOKEN")
                logger.error("Налаштуйте Bearer Token в .env файлі")
                return False
            
            # Ініціалізація API v2
            self.v2_client = tweepy.Client(
                bearer_token=self.bearer_token,
                wait_on_rate_limit=True,
                return_type=dict
            )
            
            # Перевірка валідності токена
            if await self.validate_bearer_token():
                self.authenticated = True
                self.auth_method = "oauth2"
                logger.info("OAuth 2.0 Bearer Token автентифікація успішна")
                return True
            else:
                logger.error("Bearer Token невалідний")
                return False
                
        except Exception as e:
            logger.error(f"Помилка OAuth 2.0 автентифікації: {e}")
            return False
    
    async def authenticate_hybrid(self) -> bool:
        """
        Гібридна автентифікація (OAuth 1.1a + Bearer Token)
        Максимальна функціональність
        """
        try:
            oauth1_success = await self.authenticate_oauth1()
            oauth2_success = await self.authenticate_oauth2()
            
            if oauth1_success and oauth2_success:
                self.authenticated = True
                self.auth_method = "hybrid"
                logger.info("Гібридна автентифікація успішна")
                return True
            elif oauth1_success:
                self.authenticated = True
                self.auth_method = "oauth1"
                logger.warning("Часткова автентифікація: тільки OAuth 1.1a")
                return True
            elif oauth2_success:
                self.authenticated = True
                self.auth_method = "oauth2"
                logger.warning("Часткова автентифікація: тільки Bearer Token")
                return True
            else:
                logger.error("Всі методи автентифікації провалилися")
                return False
                
        except Exception as e:
            logger.error(f"Помилка гібридної автентифікації: {e}")
            return False
    
    async def validate_credentials(self) -> bool:
        """Перевірка валідності OAuth 1.1a credentials"""
        try:
            if not self.v1_client:
                return False
            
            # Отримання інформації про поточного користувача
            user = await asyncio.to_thread(self.v1_client.verify_credentials)
            if user:
                logger.info(f"Автентифіковано як: @{user.screen_name}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Помилка валідації credentials: {e}")
            return False
    
    async def validate_bearer_token(self) -> bool:
        """Перевірка валідності Bearer Token"""
        try:
            if not self.v2_client:
                return False
            
            # Тестовий запит до API v2
            response = await asyncio.to_thread(
                self.v2_client.get_me,
                user_fields=['id', 'username', 'name']
            )
            
            if response and 'data' in response:
                user_data = response['data']
                logger.info(f"Bearer Token валідний для: @{user_data.get('username')}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Помилка валідації Bearer Token: {e}")
            return False
    
    async def refresh_tokens(self) -> bool:
        """
        Оновлення токенів доступу
        Для OAuth 2.0 PKCE flow
        """
        try:
            # TODO: Реалізувати оновлення токенів для OAuth 2.0 PKCE
            logger.info("Оновлення токенів не реалізовано для поточного методу")
            return False
            
        except Exception as e:
            logger.error(f"Помилка оновлення токенів: {e}")
            return False
    
    async def get_rate_limits(self) -> Dict[str, Any]:
        """Отримання інформації про rate limits"""
        try:
            if not self.authenticated:
                return {}
            
            current_time = datetime.now()
            
            # Кешування rate limits на 1 хвилину
            if (self.last_rate_limit_check and 
                current_time - self.last_rate_limit_check < timedelta(minutes=1)):
                return self.rate_limits
            
            if self.v1_client:
                # Отримання rate limits для API v1.1
                limits = await asyncio.to_thread(
                    self.v1_client.get_rate_limit_status
                )
                self.rate_limits = limits
                self.last_rate_limit_check = current_time
            
            return self.rate_limits
            
        except Exception as e:
            logger.error(f"Помилка отримання rate limits: {e}")
            return {}
    
    async def check_rate_limit(self, endpoint: str) -> Tuple[bool, int]:
        """
        Перевірка rate limit для конкретного endpoint
        
        Returns:
            Tuple[bool, int]: (можна_виконати_запит, секунд_до_скидання)
        """
        try:
            limits = await self.get_rate_limits()
            
            if not limits or endpoint not in limits.get('resources', {}):
                return True, 0
            
            endpoint_limits = limits['resources'][endpoint]
            remaining = endpoint_limits.get('remaining', 0)
            reset_time = endpoint_limits.get('reset', 0)
            
            if remaining > 0:
                return True, 0
            else:
                current_time = datetime.now().timestamp()
                wait_time = max(0, reset_time - current_time)
                return False, int(wait_time)
                
        except Exception as e:
            logger.error(f"Помилка перевірки rate limit: {e}")
            return True, 0
    
    async def wait_for_rate_limit(self, endpoint: str) -> None:
        """Очікування скидання rate limit"""
        try:
            can_proceed, wait_time = await self.check_rate_limit(endpoint)
            
            if not can_proceed and wait_time > 0:
                logger.info(f"Очікування скидання rate limit для {endpoint}: {wait_time}с")
                await asyncio.sleep(wait_time + 5)  # +5 секунд для безпеки
                
        except Exception as e:
            logger.error(f"Помилка очікування rate limit: {e}")
    
    async def create_aiohttp_session(self) -> aiohttp.ClientSession:
        """Створення aiohttp сесії з автентифікацією"""
        try:
            headers = {}
            
            if self.bearer_token:
                headers['Authorization'] = f'Bearer {self.bearer_token}'
            
            timeout = aiohttp.ClientTimeout(total=30)
            
            self.session = aiohttp.ClientSession(
                headers=headers,
                timeout=timeout,
                connector=aiohttp.TCPConnector(limit=100, limit_per_host=10)
            )
            
            return self.session
            
        except Exception as e:
            logger.error(f"Помилка створення aiohttp сесії: {e}")
            raise
    
    async def close_session(self) -> None:
        """Закриття aiohttp сесії"""
        try:
            if self.session and not self.session.closed:
                await self.session.close()
                
        except Exception as e:
            logger.error(f"Помилка закриття сесії: {e}")
    
    def get_api_client(self, version: str = "v1") -> Optional[Any]:
        """
        Отримання API клієнта
        
        Args:
            version: "v1" або "v2"
        """
        if version == "v1":
            return self.v1_client
        elif version == "v2":
            return self.v2_client
        else:
            return None
    
    def is_authenticated(self) -> bool:
        """Перевірка статусу автентифікації"""
        return self.authenticated
    
    def get_auth_method(self) -> Optional[str]:
        """Отримання поточного методу автентифікації"""
        return self.auth_method
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.create_aiohttp_session()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close_session()


# Глобальний екземпляр для використання в інших модулях
twitter_auth = TwitterAuth()