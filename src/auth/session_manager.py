"""
Session Manager
Управління сесіями, cookies та браузерними даними
"""

import os
import json
import time
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import urlparse

import requests
from fake_useragent import UserAgent

from ..utils.logger import get_logger
from ..utils.encryption import encrypt_data, decrypt_data
from ..utils.proxy_manager import ProxyManager

logger = get_logger(__name__)


class SessionManager:
    """Менеджер сесій для управління браузерними сесіями та cookies"""
    
    def __init__(self, sessions_dir: str = "data/sessions"):
        self.sessions_dir = Path(sessions_dir)
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        
        self.active_sessions = {}
        self.user_agents = UserAgent()
        self.proxy_manager = ProxyManager()
        
        # Налаштування сесій
        self.session_timeout = timedelta(hours=2)
        self.max_sessions = 10
        self.encryption_key = os.getenv('DATABASE_ENCRYPTION_KEY')
    
    def create_session(self, 
                           account_id: str, 
                           proxy: Optional[Dict] = None,
                           custom_headers: Optional[Dict] = None) -> requests.Session:
        """
        Створення нової HTTP сесії для акаунта
        
        Args:
            account_id: Унікальний ідентифікатор акаунта
            proxy: Налаштування проксі
            custom_headers: Додаткові заголовки
        """
        try:
            # Закриття існуючої сесії якщо є
            await self.close_session(account_id)
            
            # Завантаження збережених cookies
            cookies = await self._load_cookies(account_id)
            
            # Генерація User-Agent
            user_agent = self._generate_user_agent()
            
            # Базові заголовки
            headers = {
                'User-Agent': user_agent,
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Cache-Control': 'max-age=0'
            }
            
            # Додавання кастомних заголовків
            if custom_headers:
                headers.update(custom_headers)
            
            # Налаштування проксі
            connector_kwargs = {}
            if proxy:
                connector_kwargs.update(await self._setup_proxy(proxy))
            
            # Створення connector
            connector = aiohttp.TCPConnector(
                limit=100,
                limit_per_host=10,
                ttl_dns_cache=300,
                use_dns_cache=True,
                **connector_kwargs
            )
            
            # Налаштування timeout
            timeout = aiohttp.ClientTimeout(
                total=30,
                connect=10,
                sock_read=10
            )
            
            # Створення сесії
            session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                headers=headers,
                cookies=cookies,
                raise_for_status=False
            )
            
            # Збереження сесії
            self.active_sessions[account_id] = {
                'session': session,
                'created_at': datetime.now(),
                'user_agent': user_agent,
                'proxy': proxy,
                'request_count': 0
            }
            
            logger.info(f"HTTP сесія створена для акаунта: {account_id}")
            return session
            
        except Exception as e:
            logger.error(f"Помилка створення сесії для {account_id}: {e}")
            raise
    
    async def get_session(self, account_id: str) -> Optional[aiohttp.ClientSession]:
        """Отримання існуючої сесії"""
        try:
            if account_id not in self.active_sessions:
                return None
            
            session_data = self.active_sessions[account_id]
            session = session_data['session']
            
            # Перевірка чи сесія не закрита
            if session.closed:
                del self.active_sessions[account_id]
                return None
            
            # Перевірка терміну дії сесії
            if self._is_session_expired(session_data):
                await self.close_session(account_id)
                return None
            
            return session
            
        except Exception as e:
            logger.error(f"Помилка отримання сесії для {account_id}: {e}")
            return None
    
    async def close_session(self, account_id: str) -> bool:
        """Закриття сесії для акаунта"""
        try:
            if account_id not in self.active_sessions:
                return True
            
            session_data = self.active_sessions[account_id]
            session = session_data['session']
            
            # Збереження cookies перед закриттям
            await self._save_cookies(account_id, session.cookie_jar)
            
            # Закриття сесії
            if not session.closed:
                await session.close()
            
            # Видалення з активних сесій
            del self.active_sessions[account_id]
            
            logger.info(f"Сесія закрита для акаунта: {account_id}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка закриття сесії для {account_id}: {e}")
            return False
    
    async def close_all_sessions(self) -> None:
        """Закриття всіх активних сесій"""
        try:
            accounts = list(self.active_sessions.keys())
            
            for account_id in accounts:
                await self.close_session(account_id)
            
            logger.info(f"Закрито всіх сесій: {len(accounts)}")
            
        except Exception as e:
            logger.error(f"Помилка закриття всіх сесій: {e}")
    
    async def rotate_session(self, account_id: str) -> Optional[aiohttp.ClientSession]:
        """Ротація сесії (закриття старої та створення нової)"""
        try:
            # Отримання поточних налаштувань
            current_proxy = None
            if account_id in self.active_sessions:
                current_proxy = self.active_sessions[account_id].get('proxy')
            
            # Закриття поточної сесії
            await self.close_session(account_id)
            
            # Отримання нового проксі
            new_proxy = await self.proxy_manager.get_random_proxy()
            if not new_proxy:
                new_proxy = current_proxy
            
            # Створення нової сесії
            return await self.create_session(account_id, new_proxy)
            
        except Exception as e:
            logger.error(f"Помилка ротації сесії для {account_id}: {e}")
            return None
    
    async def update_session_stats(self, account_id: str) -> None:
        """Оновлення статистики сесії"""
        try:
            if account_id in self.active_sessions:
                self.active_sessions[account_id]['request_count'] += 1
                
        except Exception as e:
            logger.error(f"Помилка оновлення статистики сесії: {e}")
    
    async def get_session_info(self, account_id: str) -> Optional[Dict[str, Any]]:
        """Отримання інформації про сесію"""
        try:
            if account_id not in self.active_sessions:
                return None
            
            session_data = self.active_sessions[account_id]
            
            return {
                'account_id': account_id,
                'created_at': session_data['created_at'].isoformat(),
                'user_agent': session_data['user_agent'],
                'proxy': session_data.get('proxy'),
                'request_count': session_data.get('request_count', 0),
                'is_expired': self._is_session_expired(session_data)
            }
            
        except Exception as e:
            logger.error(f"Помилка отримання інформації про сесію: {e}")
            return None
    
    async def list_active_sessions(self) -> List[str]:
        """Список активних сесій"""
        return list(self.active_sessions.keys())
    
    async def cleanup_expired_sessions(self) -> int:
        """Очищення прострочених сесій"""
        try:
            expired_count = 0
            accounts = list(self.active_sessions.keys())
            
            for account_id in accounts:
                session_data = self.active_sessions[account_id]
                if self._is_session_expired(session_data):
                    await self.close_session(account_id)
                    expired_count += 1
            
            logger.info(f"Очищено прострочених сесій: {expired_count}")
            return expired_count
            
        except Exception as e:
            logger.error(f"Помилка очищення прострочених сесій: {e}")
            return 0
    
    # Приватні методи
    
    async def _load_cookies(self, account_id: str) -> Optional[aiohttp.CookieJar]:
        """Завантаження збережених cookies"""
        try:
            cookies_file = self.sessions_dir / f"{account_id}_cookies.json"
            
            if not cookies_file.exists():
                return None
            
            async with aiofiles.open(cookies_file, 'r', encoding='utf-8') as f:
                content = await f.read()
                
            if not content.strip():
                return None
            
            # Розшифровка cookies
            encrypted_cookies = json.loads(content)
            cookies_data = decrypt_data(encrypted_cookies, self.encryption_key)
            
            # Створення CookieJar
            cookie_jar = aiohttp.CookieJar()
            
            for cookie_data in cookies_data:
                cookie_jar.update_cookies({
                    cookie_data['name']: cookie_data['value']
                })
            
            return cookie_jar
            
        except Exception as e:
            logger.error(f"Помилка завантаження cookies для {account_id}: {e}")
            return None
    
    async def _save_cookies(self, account_id: str, cookie_jar: aiohttp.CookieJar) -> bool:
        """Збереження cookies"""
        try:
            cookies_data = []
            
            for cookie in cookie_jar:
                cookies_data.append({
                    'name': cookie.key,
                    'value': cookie.value,
                    'domain': cookie.get('domain', ''),
                    'path': cookie.get('path', '/'),
                    'expires': cookie.get('expires'),
                    'secure': cookie.get('secure', False),
                    'httponly': cookie.get('httponly', False)
                })
            
            # Шифрування cookies
            encrypted_cookies = encrypt_data(cookies_data, self.encryption_key)
            
            # Збереження у файл
            cookies_file = self.sessions_dir / f"{account_id}_cookies.json"
            
            async with aiofiles.open(cookies_file, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(encrypted_cookies, indent=2))
            
            return True
            
        except Exception as e:
            logger.error(f"Помилка збереження cookies для {account_id}: {e}")
            return False
    
    def _generate_user_agent(self) -> str:
        """Генерація випадкового User-Agent"""
        try:
            return self.user_agents.random
        except Exception:
            # Fallback User-Agent
            return ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    
    async def _setup_proxy(self, proxy: Dict) -> Dict:
        """Налаштування проксі для connector"""
        try:
            proxy_url = proxy.get('url')
            if not proxy_url:
                return {}
            
            parsed = urlparse(proxy_url)
            
            if parsed.scheme in ['http', 'https']:
                return {'proxy': proxy_url}
            elif parsed.scheme in ['socks4', 'socks5']:
                return {'proxy': proxy_url}
            
            return {}
            
        except Exception as e:
            logger.error(f"Помилка налаштування проксі: {e}")
            return {}
    
    def _is_session_expired(self, session_data: Dict) -> bool:
        """Перевірка чи прострочена сесія"""
        try:
            created_at = session_data['created_at']
            return datetime.now() - created_at > self.session_timeout
            
        except Exception:
            return True
    
    async def __aenter__(self):
        """Async context manager entry"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close_all_sessions()


# Глобальний екземпляр
session_manager = SessionManager()