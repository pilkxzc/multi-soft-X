"""
Hybrid Authentication Manager
Гібридний менеджер автентифікації (API + Cookies)
"""

import os
import asyncio
from typing import Optional, Dict, Any, Literal
from datetime import datetime

from .twitter_auth import TwitterAuth
from .cookie_auth import CookieAuth
from src.utils.logger import get_logger
from src.utils.config import get_config

logger = get_logger(__name__)

AuthMethod = Literal["api", "cookies", "hybrid"]


class HybridAuthManager:
    """Гібридний менеджер автентифікації"""
    
    def __init__(self):
        self.api_auth = TwitterAuth()
        self.cookie_auth = CookieAuth()
        
        self.primary_method: Optional[AuthMethod] = None
        self.authenticated = False
        self.config = None
        
    async def _initialize_config(self):
        """Ініціалізація конфігурації"""
        if self.config is None:
            self.config = await get_config()
    
    async def authenticate_with_cookies(self, ct0: str, auth_token: str, additional_cookies: Dict[str, str] = None) -> bool:
        """
        Автентифікація через cookies
        
        Args:
            ct0: CSRF token
            auth_token: Токен автентифікації
            additional_cookies: Додаткові cookies
        """
        try:
            logger.info("🍪 Спроба автентифікації через cookies...")
            
            # Встановлення cookies
            cookies_set = await self.cookie_auth.set_cookies(ct0, auth_token, additional_cookies)
            if not cookies_set:
                return False
            
            # Перевірка автентифікації
            auth_success = await self.cookie_auth.verify_authentication()
            
            if auth_success:
                self.primary_method = "cookies"
                self.authenticated = True
                logger.info("✅ Cookie автентифікація успішна")
                return True
            else:
                logger.error("❌ Cookie автентифікація провалилася")
                return False
                
        except Exception as e:
            logger.error(f"Помилка cookie автентифікації: {e}")
            return False
    
    async def authenticate_with_api(self) -> bool:
        """Автентифікація через Twitter API"""
        try:
            logger.info("🔑 Спроба автентифікації через API...")
            
            auth_success = await self.api_auth.authenticate_hybrid()
            
            if auth_success:
                self.primary_method = "api"
                self.authenticated = True
                logger.info("✅ API автентифікація успішна")
                return True
            else:
                logger.error("❌ API автентифікація провалилася")
                return False
                
        except Exception as e:
            logger.error(f"Помилка API автентифікації: {e}")
            return False
    
    async def auto_authenticate(self) -> bool:
        """
        Автоматична автентифікація (спробує всі доступні методи)
        """
        try:
            await self._initialize_config()
            
            # Перевірка наявності cookies в environment
            ct0 = os.getenv('TWITTER_CT0')
            auth_token = os.getenv('TWITTER_AUTH_TOKEN')
            
            # Спочатку пробуємо cookies якщо є
            if ct0 and auth_token:
                logger.info("🍪 Знайдено cookies в environment, пробуємо cookie автентифікацію...")
                if await self.authenticate_with_cookies(ct0, auth_token):
                    return True
            
            # Якщо cookies не спрацювали, пробуємо API
            logger.info("🔑 Пробуємо API автентифікацію...")
            if await self.authenticate_with_api():
                return True
            
            logger.error("❌ Всі методи автентифікації провалилися")
            return False
            
        except Exception as e:
            logger.error(f"Помилка автоматичної автентифікації: {e}")
            return False
    
    def get_auth_method(self) -> Optional[AuthMethod]:
        """Отримання поточного методу автентифікації"""
        return self.primary_method
    
    def is_authenticated(self) -> bool:
        """Перевірка статусу автентифікації"""
        return self.authenticated
    
    def get_username(self) -> Optional[str]:
        """Отримання імені користувача"""
        if self.primary_method == "cookies":
            return self.cookie_auth.get_username()
        elif self.primary_method == "api":
            return None  # API метод поки не повертає username
        return None
    
    def get_user_id(self) -> Optional[str]:
        """Отримання ID користувача"""
        if self.primary_method == "cookies":
            return self.cookie_auth.get_user_id()
        elif self.primary_method == "api":
            return None  # API метод поки не повертає user_id
        return None
    
    async def get_session(self):
        """Отримання активної сесії"""
        if self.primary_method == "cookies":
            return self.cookie_auth.session
        elif self.primary_method == "api":
            return self.api_auth.session
        return None
    
    async def make_request(self, method: str, url: str, **kwargs):
        """Виконання HTTP запиту через активну автентифікацію"""
        if self.primary_method == "cookies":
            return await self.cookie_auth.make_request(method, url, **kwargs)
        elif self.primary_method == "api":
            # Для API методу потрібна окрема реалізація
            pass
        return None
    
    async def close_sessions(self):
        """Закриття всіх активних сесій"""
        await self.cookie_auth.close_session()
        await self.api_auth.close_session()
    
    async def __aenter__(self):
        """Async context manager entry"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close_sessions()


# Глобальний екземпляр
hybrid_auth = HybridAuthManager()
