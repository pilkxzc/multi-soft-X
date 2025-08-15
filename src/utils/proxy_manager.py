"""
Proxy Manager
Управління проксі серверами для уникнення блокування
"""

import os
import json
import time
import random
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from pathlib import Path

import requests

from .logger import get_logger
from .config import get_config

logger = get_logger(__name__)


class ProxyManager:
    """Менеджер проксі серверів"""
    
    def __init__(self, proxy_file: str = "data/proxies.json"):
        self.proxy_file = Path(proxy_file)
        self.proxy_file.parent.mkdir(parents=True, exist_ok=True)
        
        self.proxies = []
        self.current_proxy_index = 0
        self.proxy_stats = {}
        self.blocked_proxies = set()
        self.last_rotation_time = datetime.now()
        
        # Налаштування
        self.rotation_interval = timedelta(minutes=30)
        self.max_failures = 3
        self.test_timeout = 10
        self.test_url = "https://httpbin.org/ip"
        
        # Проксі будуть завантажені при першому використанні
        self._initialized = False
    
    def _initialize_proxies(self):
        """Ініціалізація проксі списку"""
        try:
            # Спочатку завантажуємо з environment variables
            self.load_proxy_from_env()
            
            # Завантаження з файлу
            await self.load_proxies_from_file()
            
            # Завантаження з URL якщо є
            proxy_url = os.getenv('PROXY_LIST_URL')
            if proxy_url and not self.proxies:
                await self.load_proxies_from_url(proxy_url)
            
            # Тестування проксі
            if self.proxies:
                await self.test_all_proxies()
            
            logger.info(f"Проксі менеджер ініціалізовано: {len(self.proxies)} проксі")
            
        except Exception as e:
            logger.error(f"Помилка ініціалізації проксі менеджера: {e}")
    
    async def load_proxy_from_env(self) -> bool:
        """Завантаження проксі з environment variables"""
        try:
            proxy_host = os.getenv('PROXY_HOST')
            proxy_port = os.getenv('PROXY_PORT')
            proxy_username = os.getenv('PROXY_USERNAME')
            proxy_password = os.getenv('PROXY_PASSWORD')
            
            if proxy_host and proxy_port:
                proxy_config = {
                    'host': proxy_host,
                    'port': int(proxy_port),
                    'username': proxy_username,
                    'password': proxy_password,
                    'protocol': 'http',
                    'country': 'Unknown',
                    'added_at': datetime.now().isoformat(),
                    'source': 'environment'
                }
                
                # Додаємо проксі до списку
                self.proxies.append(proxy_config)
                logger.info(f"Завантажено проксі з environment: {proxy_host}:{proxy_port}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Помилка завантаження проксі з environment: {e}")
            return False
    
    async def load_proxies_from_file(self) -> bool:
        """Завантаження проксі з файлу"""
        try:
            if not self.proxy_file.exists():
                return False
            
            async with aiofiles.open(self.proxy_file, 'r', encoding='utf-8') as f:
                content = await f.read()
                
            if content.strip():
                data = json.loads(content)
                self.proxies = data.get('proxies', [])
                self.proxy_stats = data.get('stats', {})
                
                logger.info(f"Завантажено {len(self.proxies)} проксі з файлу")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Помилка завантаження проксі з файлу: {e}")
            return False
    
    async def save_proxies_to_file(self) -> bool:
        """Збереження проксі у файл"""
        try:
            data = {
                'proxies': self.proxies,
                'stats': self.proxy_stats,
                'last_updated': datetime.now().isoformat()
            }
            
            async with aiofiles.open(self.proxy_file, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(data, indent=2, ensure_ascii=False))
            
            logger.info(f"Збережено {len(self.proxies)} проксі у файл")
            return True
            
        except Exception as e:
            logger.error(f"Помилка збереження проксі: {e}")
            return False
    
    async def load_proxies_from_url(self, url: str, auth: Optional[Dict] = None) -> bool:
        """
        Завантаження проксі з URL
        
        Args:
            url: URL для завантаження проксі
            auth: Аутентифікація (username, password)
        """
        try:
            timeout = aiohttp.ClientTimeout(total=30)
            auth_obj = None
            
            if auth:
                auth_obj = aiohttp.BasicAuth(auth['username'], auth['password'])
            
            async with aiohttp.ClientSession(timeout=timeout, auth=auth_obj) as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        content = await response.text()
                        proxies = self._parse_proxy_list(content)
                        
                        if proxies:
                            self.proxies.extend(proxies)
                            await self.save_proxies_to_file()
                            
                            logger.info(f"Завантажено {len(proxies)} проксі з URL")
                            return True
            
            return False
            
        except Exception as e:
            logger.error(f"Помилка завантаження проксі з URL: {e}")
            return False
    
    def _parse_proxy_list(self, content: str) -> List[Dict]:
        """Парсинг списку проксі з тексту"""
        try:
            proxies = []
            lines = content.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                # Формат: protocol://ip:port або ip:port:username:password
                if '://' in line:
                    parts = line.split('://', 1)
                    protocol = parts[0]
                    address = parts[1]
                else:
                    protocol = 'http'  # За замовчуванням
                    address = line
                
                # Парсинг адреси
                if address.count(':') >= 1:
                    if address.count(':') == 3:  # ip:port:username:password
                        ip, port, username, password = address.split(':')
                        auth = {'username': username, 'password': password}
                    else:  # ip:port
                        ip, port = address.split(':', 1)
                        auth = None
                    
                    proxy = {
                        'protocol': protocol,
                        'host': ip,
                        'port': int(port),
                        'auth': auth,
                        'url': f"{protocol}://{ip}:{port}",
                        'added_at': datetime.now().isoformat()
                    }
                    
                    proxies.append(proxy)
            
            return proxies
            
        except Exception as e:
            logger.error(f"Помилка парсингу проксі списку: {e}")
            return []
    
    async def test_proxy(self, proxy: Dict) -> bool:
        """
        Тестування одного проксі
        
        Args:
            proxy: Словник з даними проксі
        
        Returns:
            bool: Чи працює проксі
        """
        try:
            proxy_url = proxy['url']
            auth = proxy.get('auth')
            
            timeout = aiohttp.ClientTimeout(total=self.test_timeout)
            
            connector_kwargs = {}
            if proxy['protocol'] in ['socks4', 'socks5']:
                # Для SOCKS проксі потрібен спеціальний connector
                connector_kwargs['proxy'] = proxy_url
            
            connector = aiohttp.TCPConnector(**connector_kwargs)
            
            auth_obj = None
            if auth:
                auth_obj = aiohttp.BasicAuth(auth['username'], auth['password'])
            
            async with aiohttp.ClientSession(
                connector=connector,
                timeout=timeout,
                auth=auth_obj
            ) as session:
                
                proxy_param = proxy_url if proxy['protocol'] in ['http', 'https'] else None
                
                async with session.get(self.test_url, proxy=proxy_param) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Перевірка чи IP змінився
                        proxy_ip = data.get('origin', '').split(',')[0].strip()
                        
                        # Оновлення статистики
                        proxy_id = f"{proxy['host']}:{proxy['port']}"
                        self.proxy_stats[proxy_id] = {
                            'last_test': datetime.now().isoformat(),
                            'status': 'working',
                            'response_time': 0,  # TODO: додати вимірювання часу відповіді
                            'detected_ip': proxy_ip
                        }
                        
                        return True
            
            return False
            
        except Exception as e:
            logger.error(f"Помилка тестування проксі {proxy.get('url')}: {e}")
            
            # Оновлення статистики для неробочого проксі
            proxy_id = f"{proxy['host']}:{proxy['port']}"
            self.proxy_stats[proxy_id] = {
                'last_test': datetime.now().isoformat(),
                'status': 'failed',
                'error': str(e)
            }
            
            return False
    
    async def test_all_proxies(self) -> Dict[str, int]:
        """
        Тестування всіх проксі
        
        Returns:
            Dict: Статистика тестування
        """
        try:
            if not self.proxies:
                return {'total': 0, 'working': 0, 'failed': 0}
            
            logger.info(f"Тестування {len(self.proxies)} проксі...")
            
            # Тестування паралельно, але з обмеженням
            semaphore = asyncio.Semaphore(10)  # Максимум 10 одночасних тестів
            
            async def test_with_semaphore(proxy):
                async with semaphore:
                    return await self.test_proxy(proxy)
            
            tasks = [test_with_semaphore(proxy) for proxy in self.proxies]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Підрахунок результатів
            working = sum(1 for result in results if result is True)
            failed = len(results) - working
            
            # Видалення неробочих проксі
            working_proxies = []
            for i, result in enumerate(results):
                if result is True:
                    working_proxies.append(self.proxies[i])
                else:
                    proxy_id = f"{self.proxies[i]['host']}:{self.proxies[i]['port']}"
                    self.blocked_proxies.add(proxy_id)
            
            self.proxies = working_proxies
            
            # Збереження результатів
            await self.save_proxies_to_file()
            
            stats = {'total': len(results), 'working': working, 'failed': failed}
            logger.info(f"Тестування завершено: {working}/{len(results)} проксі працюють")
            
            return stats
            
        except Exception as e:
            logger.error(f"Помилка тестування всіх проксі: {e}")
            return {'total': 0, 'working': 0, 'failed': 0}
    
    async def get_random_proxy(self) -> Optional[Dict]:
        """Отримання випадкового робочого проксі"""
        try:
            # Ініціалізація при першому використанні
            if not self._initialized:
                await self._initialize_proxies()
                self._initialized = True
            if not self.proxies:
                return None
            
            # Фільтрація заблокованих проксі
            available_proxies = []
            for proxy in self.proxies:
                proxy_id = f"{proxy['host']}:{proxy['port']}"
                if proxy_id not in self.blocked_proxies:
                    available_proxies.append(proxy)
            
            if not available_proxies:
                # Якщо всі проксі заблоковані, скидаємо блокування
                self.blocked_proxies.clear()
                available_proxies = self.proxies
            
            return random.choice(available_proxies)
            
        except Exception as e:
            logger.error(f"Помилка отримання випадкового проксі: {e}")
            return None
    
    async def get_next_proxy(self) -> Optional[Dict]:
        """Отримання наступного проксі в порядку ротації"""
        try:
            if not self.proxies:
                return None
            
            # Ротація проксі
            proxy = self.proxies[self.current_proxy_index]
            self.current_proxy_index = (self.current_proxy_index + 1) % len(self.proxies)
            
            # Перевірка чи проксі не заблокований
            proxy_id = f"{proxy['host']}:{proxy['port']}"
            if proxy_id in self.blocked_proxies:
                return await self.get_next_proxy()  # Рекурсивно шукаємо наступний
            
            return proxy
            
        except Exception as e:
            logger.error(f"Помилка отримання наступного проксі: {e}")
            return None
    
    async def mark_proxy_failed(self, proxy: Dict, error: str = "") -> None:
        """Позначення проксі як неробочого"""
        try:
            proxy_id = f"{proxy['host']}:{proxy['port']}"
            self.blocked_proxies.add(proxy_id)
            
            # Оновлення статистики
            if proxy_id not in self.proxy_stats:
                self.proxy_stats[proxy_id] = {}
            
            self.proxy_stats[proxy_id].update({
                'status': 'failed',
                'last_failure': datetime.now().isoformat(),
                'failure_reason': error,
                'failure_count': self.proxy_stats[proxy_id].get('failure_count', 0) + 1
            })
            
            logger.warning(f"Проксі позначено як неробочий: {proxy_id}")
            
        except Exception as e:
            logger.error(f"Помилка позначення проксі як неробочого: {e}")
    
    async def unblock_proxy(self, proxy: Dict) -> None:
        """Розблокування проксі"""
        try:
            proxy_id = f"{proxy['host']}:{proxy['port']}"
            self.blocked_proxies.discard(proxy_id)
            
            logger.info(f"Проксі розблоковано: {proxy_id}")
            
        except Exception as e:
            logger.error(f"Помилка розблокування проксі: {e}")
    
    async def rotate_if_needed(self) -> bool:
        """Ротація проксі якщо потрібно"""
        try:
            current_time = datetime.now()
            
            if current_time - self.last_rotation_time > self.rotation_interval:
                # Час для ротації
                await self.test_all_proxies()
                self.last_rotation_time = current_time
                
                logger.info("Виконано ротацію проксі")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Помилка ротації проксі: {e}")
            return False
    
    def get_stats(self) -> Dict:
        """Отримання статистики проксі"""
        try:
            total_proxies = len(self.proxies)
            blocked_count = len(self.blocked_proxies)
            working_count = total_proxies - blocked_count
            
            return {
                'total_proxies': total_proxies,
                'working_proxies': working_count,
                'blocked_proxies': blocked_count,
                'current_index': self.current_proxy_index,
                'last_rotation': self.last_rotation_time.isoformat(),
                'detailed_stats': self.proxy_stats
            }
            
        except Exception as e:
            logger.error(f"Помилка отримання статистики проксі: {e}")
            return {}
    
    async def add_proxy(self, proxy_url: str, auth: Optional[Dict] = None) -> bool:
        """Додавання нового проксі"""
        try:
            # Парсинг URL
            if '://' not in proxy_url:
                proxy_url = f"http://{proxy_url}"
            
            from urllib.parse import urlparse
            parsed = urlparse(proxy_url)
            
            proxy = {
                'protocol': parsed.scheme,
                'host': parsed.hostname,
                'port': parsed.port or 8080,
                'auth': auth,
                'url': proxy_url,
                'added_at': datetime.now().isoformat()
            }
            
            # Тестування перед додаванням
            if await self.test_proxy(proxy):
                self.proxies.append(proxy)
                await self.save_proxies_to_file()
                
                logger.info(f"Проксі додано: {proxy_url}")
                return True
            else:
                logger.warning(f"Проксі не працює: {proxy_url}")
                return False
            
        except Exception as e:
            logger.error(f"Помилка додавання проксі: {e}")
            return False


# Глобальний екземпляр
proxy_manager = ProxyManager()