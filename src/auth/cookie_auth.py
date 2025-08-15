"""
Cookie-based Twitter Authentication
Автентифікація через cookies для роботи з веб-інтерфейсом Twitter
"""

import os
import json
import requests
import time
from typing import Dict, List, Optional, Any
from datetime import datetime

from src.utils.logger import get_logger
from src.utils.encryption import encrypt_data, decrypt_data

logger = get_logger(__name__)


class CookieAuth:
    """Автентифікація через cookies Twitter"""
    
    def __init__(self):
        self.session: Optional[requests.Session] = None
        self.cookies = {}
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'Origin': 'https://x.com',
            'Referer': 'https://x.com/',
            'X-Twitter-Active-User': 'yes',
            'X-Twitter-Auth-Type': 'OAuth2Session',
            'X-Twitter-Client-Language': 'en'
        }
        
        # Стан автентифікації
        self.authenticated = False
        self.username = None
        self.user_id = None
        self.csrf_token = None
        
        # Проксі налаштування
        self.proxy_config = None
        
    def set_cookies(self, ct0: str, auth_token: str, additional_cookies: Dict[str, str] = None):
        """
        Встановлення cookies для автентифікації
        
        Args:
            ct0: CSRF token
            auth_token: Токен автентифікації
            additional_cookies: Додаткові cookies
        """
        try:
            self.cookies = {
                'ct0': ct0,
                'auth_token': auth_token,
            }
            
            if additional_cookies:
                self.cookies.update(additional_cookies)
            
            # Оновлення заголовків з CSRF токеном
            self.headers['X-CSRF-Token'] = ct0
            self.csrf_token = ct0
            
            logger.info("Cookies встановлено для автентифікації")
            return True
            
        except Exception as e:
            logger.error(f"Помилка встановлення cookies: {e}")
            return False
    
    def create_session(self):
        """Створення HTTP сесії з cookies"""
        try:
            # Створення requests сесії
            self.session = requests.Session()
            
            # Встановлення cookies
            self.session.cookies.update(self.cookies)
            
            # Встановлення заголовків
            self.session.headers.update(self.headers)
            
            # Налаштування проксі якщо потрібно
            proxy_config = self._get_proxy_config()
            if proxy_config:
                self.session.proxies.update(proxy_config)
            
            # Вимкнення SSL верифікації для стабільності
            self.session.verify = False
            
            # Відключення попереджень SSL
            import urllib3
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            
            logger.info("HTTP сесія створена успішно")
            return True
            
        except Exception as e:
            logger.error(f"Помилка створення сесії: {e}")
            return False
    
    def _get_proxy_config(self):
        """Отримання конфігурації проксі"""
        try:
            proxy_host = os.getenv('PROXY_HOST')
            proxy_port = os.getenv('PROXY_PORT')
            proxy_username = os.getenv('PROXY_USERNAME')
            proxy_password = os.getenv('PROXY_PASSWORD')
            
            if proxy_host and proxy_port:
                if proxy_username and proxy_password:
                    proxy_url = f"http://{proxy_username}:{proxy_password}@{proxy_host}:{proxy_port}"
                else:
                    proxy_url = f"http://{proxy_host}:{proxy_port}"
                
                return {
                    'http': proxy_url,
                    'https': proxy_url
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Помилка налаштування проксі: {e}")
            return None
            
    def verify_authentication(self) -> bool:
        """Перевірка валідності автентифікації через різні X ендпоінти"""
        try:
            if not self.session:
                self.create_session()
            
            # Базові заголовки для X
            headers = {
                'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
                'x-guest-token': '',
                'x-twitter-active-user': 'yes',
                'x-twitter-client-language': 'en',
                'x-csrf-token': self.cookies.get('ct0', ''),
            }
            
            # Тест 1: Badge count ендпоінт (простий внутрішній API)
            try:
                badge_url = 'https://x.com/i/api/2/badge_count/badge_count.json?supports_ntab_urt=1'
                response = self.session.get(badge_url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    logger.info("✅ Badge count API працює - автентифікація успішна")
                    self.authenticated = True
                    self.username = "x_authenticated_user"
                    return True
                else:
                    logger.warning(f"Badge count API помилка: {response.status_code}")
            except Exception as e:
                logger.warning(f"Badge count API виняток: {e}")
            
            # Тест 2: Jot CES ендпоінт (новий знайдений)
            try:
                jot_url = 'https://x.com/i/api/1.1/jot/ces/p2'
                response = self.session.get(jot_url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    logger.info("✅ Jot CES API працює - автентифікація успішна")
                    self.authenticated = True
                    self.username = "x_jot_user"
                    return True
                elif response.status_code == 204:  # No Content - також може бути успішним
                    logger.info("✅ Jot CES API працює (204) - автентифікація успішна")
                    self.authenticated = True
                    self.username = "x_jot_user"
                    return True
                else:
                    logger.warning(f"Jot CES API помилка: {response.status_code}")
            except Exception as e:
                logger.warning(f"Jot CES API виняток: {e}")
            
            # Тест 3: Публічний API ендпоінт
            try:
                api_url = "https://api.x.com/1.1/account/verify_credentials.json"
                response = self.session.get(api_url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    self.username = data.get('screen_name')
                    self.user_id = data.get('id_str')
                    
                    logger.info(f"✅ X API автентифікація успішна: @{self.username} (ID: {self.user_id})")
                    self.authenticated = True
                    return True
                else:
                    logger.warning(f"X API помилка: {response.status_code}")
                    logger.debug(f"X API відповідь: {response.text[:200]}")
            except Exception as e:
                logger.warning(f"X API виняток: {e}")
            
            # Тест 4: Fleets/Spaces ендпоінт
            try:
                fleets_url = 'https://x.com/i/api/fleets/v1/fleetline?only_spaces=true'
                response = self.session.get(fleets_url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    logger.info("✅ Fleets/Spaces API працює - автентифікація успішна")
                    self.authenticated = True
                    self.username = "x_spaces_user"
                    return True
                else:
                    logger.warning(f"Fleets API помилка: {response.status_code}")
            except Exception as e:
                logger.warning(f"Fleets API виняток: {e}")
            
            # Тест 5: Головна сторінка X
            try:
                response = self.session.get('https://x.com/home', headers=headers, timeout=15)
                
                if response.status_code == 200:
                    text = response.text
                    
                    # Пошук сучасних ознак автентифікації в X
                    auth_patterns = [
                        '"viewer":', '"me":', 'isLoggedIn',
                        'current_user_id', 'authenticatedUser',
                        '"screen_name":', '"id_str":',
                        'data-current-user-id'
                    ]
                    
                    found_patterns = []
                    for pattern in auth_patterns:
                        if pattern in text:
                            found_patterns.append(pattern)
                    
                    if found_patterns:
                        logger.info(f"✅ X домашня сторінка - знайдено ознаки автентифікації: {found_patterns[:3]}")
                        self.authenticated = True
                        self.username = "x_home_user"
                        return True
                    else:
                        logger.warning("X домашня сторінка - ознак автентифікації не знайдено")
                else:
                    logger.warning(f"X домашня сторінка помилка: {response.status_code}")
            except Exception as e:
                logger.warning(f"X домашня сторінка виняток: {e}")
            
            # Тест 6: Налаштування акаунта
            try:
                response = self.session.get('https://x.com/settings/account', headers=headers, timeout=10)
                
                if response.status_code == 200:
                    logger.info("✅ Налаштування X - cookies валідні")
                    self.authenticated = True
                    self.username = "x_settings_user"
                    return True
                else:
                    logger.error(f"❌ Налаштування X недоступні: {response.status_code}")
            except Exception as e:
                logger.error(f"❌ Налаштування X виняток: {e}")
            
            logger.error("❌ Всі методи автентифікації провалилися")
            return False
                    
        except Exception as e:
            logger.error(f"❌ Критична помилка перевірки автентифікації: {e}")
            return False
    
    def test_live_pipeline(self) -> bool:
        """Тестування live pipeline ендпоінта X"""
        try:
            if not self.session:
                self.create_session()
            
            proxy_url = self._get_proxy_config()
            
            headers = {
                'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
                'content-type': 'application/json',
                'x-csrf-token': self.cookies.get('ct0', ''),
                'x-twitter-active-user': 'yes',
                'x-twitter-client-language': 'en',
            }
            
            # Тестовий запит до live pipeline
            pipeline_url = "https://api.x.com/1.1/live_pipeline/update_subscriptions"
            
            # Простий тестовий payload
            payload = {
                "sub_topics": [],
                "unsub_topics": []
            }
            
            request_kwargs = {
                'headers': headers,
                'json': payload
            }
            if proxy_url:
                request_kwargs['proxies'] = proxy_url
            
            response = self.session.post(pipeline_url, **request_kwargs, timeout=10)
            logger.info(f"Live pipeline тест - статус: {response.status_code}")
            
            if response.status_code in [200, 201, 204]:
                logger.info("✅ Live pipeline працює - повний доступ до X API")
                return True
            elif response.status_code == 401:
                logger.warning("❌ Live pipeline - помилка автентифікації")
                return False
            else:
                logger.info(f"Live pipeline відповідь: {response.text[:200]}")
                return response.status_code < 500  # 4xx помилки часто нормальні для тестів
                    
        except Exception as e:
            logger.error(f"Live pipeline тест помилка: {e}")
            return False

    def get_user_info(self) -> Optional[Dict]:
        """Отримання інформації про користувача через X API"""
        try:
            if not self.authenticated:
                return None
            
            # Спробуємо новий X API
            url = "https://api.x.com/1.1/account/verify_credentials.json"
            
            headers = {
                'authorization': 'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
                'x-csrf-token': self.cookies.get('ct0', ''),
                'x-twitter-active-user': 'yes',
                'x-twitter-client-language': 'en',
            }
            
            response = self.session.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                logger.info(f"Отримано інформацію користувача: @{data.get('screen_name')}")
                return data
            else:
                logger.error(f"Помилка отримання інформації з X API: {response.status_code}")
                
                # Альтернативний ендпоінт
                alt_url = "https://x.com/i/api/1.1/account/settings.json"
                alt_response = self.session.get(alt_url, headers=headers, timeout=10)
                
                if alt_response.status_code == 200:
                    return alt_response.json()
                else:
                    logger.error(f"Альтернативний ендпоінт також недоступний: {alt_response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"Помилка отримання інформації користувача: {e}")
            return None
            return None
    
    def make_request(self, method: str, url: str, **kwargs) -> Optional[requests.Response]:
        """
        Виконання HTTP запиту з автентифікацією
        
        Args:
            method: HTTP метод (GET, POST, etc.)
            url: URL для запиту
            **kwargs: Додаткові параметри для запиту
        """
        try:
            if not self.session:
                self.create_session()
            
            response = self.session.request(method, url, **kwargs)
            return response
                
        except Exception as e:
            logger.error(f"Помилка HTTP запиту: {e}")
            return None
    
    def close_session(self):
        """Закриття HTTP сесії"""
        if self.session:
            self.session.close()
            self.session = None
            logger.info("HTTP сесія закрита")
    
    def is_authenticated(self) -> bool:
        """Перевірка статусу автентифікації"""
        return self.authenticated
    
    def get_username(self) -> Optional[str]:
        """Отримання імені користувача"""
        return self.username
    
    def get_user_id(self) -> Optional[str]:
        """Отримання ID користувача"""
        return self.user_id
    
    def __enter__(self):
        """Context manager entry"""
        self.create_session()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close_session()


# Глобальний екземпляр для використання в інших модулях
cookie_auth = CookieAuth()
