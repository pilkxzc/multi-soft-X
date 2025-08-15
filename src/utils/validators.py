"""
Validators
Валідатори для перевірки даних
"""

import re
from typing import Optional, List, Dict, Any
from urllib.parse import urlparse
from datetime import datetime

try:
    import dns.resolver
    DNS_AVAILABLE = True
except ImportError:
    DNS_AVAILABLE = False

from .logger import get_logger

logger = get_logger(__name__)


class DataValidator:
    """Клас для валідації різних типів даних"""
    
    # Регулярні вирази
    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    TWITTER_USERNAME_REGEX = re.compile(r'^[a-zA-Z0-9_]{1,15}$')
    PHONE_REGEX = re.compile(r'^\+?[1-9]\d{1,14}$')
    URL_REGEX = re.compile(
        r'^https?://'  # http:// або https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP
        r'(?::\d+)?'  # порт
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """
        Валідація email адреси
        
        Args:
            email: Email адреса для перевірки
        
        Returns:
            bool: True якщо email валідний
        """
        try:
            if not email or not isinstance(email, str):
                return False
            
            email = email.strip().lower()
            
            # Базова перевірка формату
            if not DataValidator.EMAIL_REGEX.match(email):
                return False
            
            # Перевірка довжини
            if len(email) > 254:  # RFC 5321
                return False
            
            # Розділення на локальну частину та домен
            local, domain = email.rsplit('@', 1)
            
            # Перевірка локальної частини
            if len(local) > 64:  # RFC 5321
                return False
            
            # Перевірка домену
            if len(domain) > 253:
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Помилка валідації email {email}: {e}")
            return False
    
    @staticmethod
    def validate_twitter_username(username: str) -> bool:
        """
        Валідація Twitter username
        
        Args:
            username: Username для перевірки
        
        Returns:
            bool: True якщо username валідний
        """
        try:
            if not username or not isinstance(username, str):
                return False
            
            # Видалення @ якщо є
            username = username.lstrip('@').strip()
            
            # Перевірка формату
            if not DataValidator.TWITTER_USERNAME_REGEX.match(username):
                return False
            
            # Перевірка довжини
            if not (1 <= len(username) <= 15):
                return False
            
            # Перевірка заборонених username
            forbidden_usernames = [
                'twitter', 'admin', 'root', 'api', 'www', 'mail', 'ftp',
                'support', 'help', 'about', 'blog', 'news', 'status'
            ]
            
            if username.lower() in forbidden_usernames:
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Помилка валідації username {username}: {e}")
            return False
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """
        Валідація номера телефону
        
        Args:
            phone: Номер телефону для перевірки
        
        Returns:
            bool: True якщо номер валідний
        """
        try:
            if not phone or not isinstance(phone, str):
                return False
            
            # Очищення номера від пробілів та спеціальних символів
            cleaned_phone = re.sub(r'[^\d+]', '', phone.strip())
            
            # Перевірка формату
            if not DataValidator.PHONE_REGEX.match(cleaned_phone):
                return False
            
            # Перевірка довжини
            digits_only = re.sub(r'[^\d]', '', cleaned_phone)
            if not (7 <= len(digits_only) <= 15):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Помилка валідації телефону {phone}: {e}")
            return False
    
    @staticmethod
    def validate_url(url: str) -> bool:
        """
        Валідація URL
        
        Args:
            url: URL для перевірки
        
        Returns:
            bool: True якщо URL валідний
        """
        try:
            if not url or not isinstance(url, str):
                return False
            
            url = url.strip()
            
            # Перевірка формату
            if not DataValidator.URL_REGEX.match(url):
                return False
            
            # Парсинг URL
            parsed = urlparse(url)
            
            # Перевірка схеми
            if parsed.scheme not in ['http', 'https']:
                return False
            
            # Перевірка хоста
            if not parsed.netloc:
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Помилка валідації URL {url}: {e}")
            return False
    
    @staticmethod
    def validate_password(password: str, min_length: int = 8) -> Dict[str, Any]:
        """
        Валідація пароля з детальним аналізом
        
        Args:
            password: Пароль для перевірки
            min_length: Мінімальна довжина пароля
        
        Returns:
            Dict: Результат валідації з деталями
        """
        try:
            result = {
                'valid': False,
                'score': 0,
                'issues': [],
                'suggestions': []
            }
            
            if not password or not isinstance(password, str):
                result['issues'].append("Пароль не може бути порожнім")
                return result
            
            # Перевірка довжини
            if len(password) < min_length:
                result['issues'].append(f"Пароль повинен містити мінімум {min_length} символів")
            else:
                result['score'] += 1
            
            # Перевірка наявності цифр
            if not re.search(r'\d', password):
                result['issues'].append("Пароль повинен містити принаймні одну цифру")
            else:
                result['score'] += 1
            
            # Перевірка наявності малих літер
            if not re.search(r'[a-z]', password):
                result['issues'].append("Пароль повинен містити принаймні одну малу літеру")
            else:
                result['score'] += 1
            
            # Перевірка наявності великих літер
            if not re.search(r'[A-Z]', password):
                result['issues'].append("Пароль повинен містити принаймні одну велику літеру")
            else:
                result['score'] += 1
            
            # Перевірка наявності спеціальних символів
            if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
                result['issues'].append("Пароль повинен містити принаймні один спеціальний символ")
            else:
                result['score'] += 1
            
            # Перевірка на поширені паролі
            common_passwords = [
                'password', '123456', '123456789', 'qwerty', 'abc123',
                'password123', 'admin', '12345678', '1234567890'
            ]
            
            if password.lower() in common_passwords:
                result['issues'].append("Пароль занадто поширений")
                result['score'] -= 2
            
            # Додавання рекомендацій
            if result['score'] < 3:
                result['suggestions'].extend([
                    "Використовуйте комбінацію великих і малих літер",
                    "Додайте цифри та спеціальні символи",
                    "Збільште довжину пароля"
                ])
            
            # Визначення валідності
            result['valid'] = result['score'] >= 3 and len(result['issues']) == 0
            
            return result
            
        except Exception as e:
            logger.error(f"Помилка валідації пароля: {e}")
            return {'valid': False, 'score': 0, 'issues': ['Помилка валідації'], 'suggestions': []}
    
    @staticmethod
    def validate_hashtag(hashtag: str) -> bool:
        """
        Валідація хештегу
        
        Args:
            hashtag: Хештег для перевірки
        
        Returns:
            bool: True якщо хештег валідний
        """
        try:
            if not hashtag or not isinstance(hashtag, str):
                return False
            
            # Видалення # якщо є
            hashtag = hashtag.lstrip('#').strip()
            
            # Перевірка довжини
            if not (1 <= len(hashtag) <= 100):
                return False
            
            # Перевірка символів (літери, цифри, підкреслення)
            if not re.match(r'^[a-zA-Z0-9_\u0400-\u04FF]+$', hashtag):
                return False
            
            # Не може складатися тільки з цифр
            if hashtag.isdigit():
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Помилка валідації хештегу {hashtag}: {e}")
            return False
    
    @staticmethod
    def validate_tweet_content(content: str) -> Dict[str, Any]:
        """
        Валідація контенту твіта
        
        Args:
            content: Контент твіта
        
        Returns:
            Dict: Результат валідації
        """
        try:
            result = {
                'valid': False,
                'length': 0,
                'issues': [],
                'warnings': []
            }
            
            if not content or not isinstance(content, str):
                result['issues'].append("Контент не може бути порожнім")
                return result
            
            content = content.strip()
            result['length'] = len(content)
            
            # Перевірка довжини (Twitter limit 280 символів)
            if result['length'] > 280:
                result['issues'].append(f"Контент занадто довгий ({result['length']}/280 символів)")
            elif result['length'] > 260:
                result['warnings'].append("Контент близько до ліміту символів")
            
            if result['length'] == 0:
                result['issues'].append("Контент не може бути порожнім")
            
            # Перевірка на спам-ознаки
            spam_indicators = [
                r'(follow|підпишись).{0,10}(back|взаємно)',
                r'(click|натисни).{0,20}(link|посилання)',
                r'(buy|купи).{0,10}(now|зараз)',
                r'(free|безкоштовно).{0,20}(money|гроші)',
                r'(win|виграй).{0,20}(prize|приз)'
            ]
            
            for pattern in spam_indicators:
                if re.search(pattern, content, re.IGNORECASE):
                    result['warnings'].append("Контент може бути розцінений як спам")
                    break
            
            # Перевірка кількості хештегів
            hashtags = re.findall(r'#\w+', content)
            if len(hashtags) > 5:
                result['warnings'].append("Занадто багато хештегів (рекомендується не більше 5)")
            
            # Перевірка кількості згадок
            mentions = re.findall(r'@\w+', content)
            if len(mentions) > 3:
                result['warnings'].append("Занадто багато згадок (рекомендується не більше 3)")
            
            # Перевірка на повторювані символи
            if re.search(r'(.)\1{4,}', content):
                result['warnings'].append("Виявлено повторювані символи")
            
            # Валідність визначається відсутністю критичних помилок
            result['valid'] = len(result['issues']) == 0
            
            return result
            
        except Exception as e:
            logger.error(f"Помилка валідації контенту твіта: {e}")
            return {'valid': False, 'length': 0, 'issues': ['Помилка валідації'], 'warnings': []}
    
    @staticmethod
    def validate_proxy(proxy_url: str) -> Dict[str, Any]:
        """
        Валідація проксі URL
        
        Args:
            proxy_url: URL проксі
        
        Returns:
            Dict: Результат валідації з деталями
        """
        try:
            result = {
                'valid': False,
                'protocol': None,
                'host': None,
                'port': None,
                'issues': []
            }
            
            if not proxy_url or not isinstance(proxy_url, str):
                result['issues'].append("URL проксі не може бути порожнім")
                return result
            
            # Парсинг URL
            parsed = urlparse(proxy_url)
            
            # Перевірка протоколу
            if parsed.scheme not in ['http', 'https', 'socks4', 'socks5']:
                result['issues'].append("Непідтримуваний протокол проксі")
            else:
                result['protocol'] = parsed.scheme
            
            # Перевірка хоста
            if not parsed.hostname:
                result['issues'].append("Відсутній хост проксі")
            else:
                result['host'] = parsed.hostname
            
            # Перевірка порту
            if not parsed.port:
                result['issues'].append("Відсутній порт проксі")
            elif not (1 <= parsed.port <= 65535):
                result['issues'].append("Невалідний порт проксі")
            else:
                result['port'] = parsed.port
            
            # Валідність
            result['valid'] = len(result['issues']) == 0
            
            return result
            
        except Exception as e:
            logger.error(f"Помилка валідації проксі {proxy_url}: {e}")
            return {'valid': False, 'issues': ['Помилка валідації проксі']}
    
    @staticmethod
    def validate_json_data(data: str) -> Dict[str, Any]:
        """
        Валідація JSON даних
        
        Args:
            data: JSON рядок
        
        Returns:
            Dict: Результат валідації
        """
        try:
            import json
            
            result = {
                'valid': False,
                'parsed_data': None,
                'error': None
            }
            
            if not data or not isinstance(data, str):
                result['error'] = "JSON дані не можуть бути порожніми"
                return result
            
            try:
                parsed = json.loads(data.strip())
                result['valid'] = True
                result['parsed_data'] = parsed
            except json.JSONDecodeError as e:
                result['error'] = f"Невалідний JSON: {str(e)}"
            
            return result
            
        except Exception as e:
            logger.error(f"Помилка валідації JSON: {e}")
            return {'valid': False, 'error': 'Помилка валідації JSON'}


# Швидкі функції для основних валідацій

def validate_email(email: str) -> bool:
    """Швидка валідація email"""
    return DataValidator.validate_email(email)


def validate_twitter_username(username: str) -> bool:
    """Швидка валідація Twitter username"""
    return DataValidator.validate_twitter_username(username)


def validate_phone(phone: str) -> bool:
    """Швидка валідація телефону"""
    return DataValidator.validate_phone(phone)


def validate_url(url: str) -> bool:
    """Швидка валідація URL"""
    return DataValidator.validate_url(url)


def validate_hashtag(hashtag: str) -> bool:
    """Швидка валідація хештегу"""
    return DataValidator.validate_hashtag(hashtag)


# Глобальний екземпляр
validator = DataValidator()