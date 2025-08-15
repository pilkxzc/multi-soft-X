"""
Logging System
Система логування з підтримкою ротації файлів та різних рівнів
"""

import os
import logging
import logging.handlers
from pathlib import Path
from typing import Optional
from datetime import datetime

import colorama
from colorama import Fore, Back, Style

# Ініціалізація colorama для Windows
colorama.init()


class ColoredFormatter(logging.Formatter):
    """Кольоровий форматтер для консольного виводу"""
    
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Back.WHITE + Style.BRIGHT
    }
    
    def format(self, record):
        log_color = self.COLORS.get(record.levelname, '')
        record.levelname = f"{log_color}{record.levelname}{Style.RESET_ALL}"
        record.name = f"{Fore.BLUE}{record.name}{Style.RESET_ALL}"
        return super().format(record)


def setup_logging(
    log_level: str = "INFO",
    log_file: str = "logs/main.log",
    max_file_size: str = "10MB",
    backup_count: int = 5,
    console_output: bool = True
) -> None:
    """
    Налаштування системи логування
    
    Args:
        log_level: Рівень логування (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Шлях до файлу логів
        max_file_size: Максимальний розмір файлу логів
        backup_count: Кількість резервних файлів
        console_output: Виводити логи в консоль
    """
    
    # Створення директорії для логів
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Парсинг розміру файлу
    size_multipliers = {'KB': 1024, 'MB': 1024**2, 'GB': 1024**3}
    size_value = int(max_file_size[:-2])
    size_unit = max_file_size[-2:].upper()
    max_bytes = size_value * size_multipliers.get(size_unit, 1024**2)
    
    # Основний логгер
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Очищення існуючих handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Форматтер для файлів
    file_formatter = logging.Formatter(
        fmt='%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Форматтер для консолі
    console_formatter = ColoredFormatter(
        fmt='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    
    # File handler з ротацією
    file_handler = logging.handlers.RotatingFileHandler(
        filename=log_file,
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)
    root_logger.addHandler(file_handler)
    
    # Console handler
    if console_output:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, log_level.upper()))
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)
    
    # Окремі файли для різних типів логів
    
    # Error logs
    error_handler = logging.handlers.RotatingFileHandler(
        filename=log_path.parent / "errors.log",
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(file_formatter)
    root_logger.addHandler(error_handler)
    
    # Interaction logs
    interaction_handler = logging.handlers.RotatingFileHandler(
        filename=log_path.parent / "interactions.log",
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    interaction_handler.setLevel(logging.INFO)
    interaction_handler.setFormatter(file_formatter)
    
    # Додавання фільтру для interaction логів
    class InteractionFilter(logging.Filter):
        def filter(self, record):
            return 'interaction' in record.name.lower()
    
    interaction_handler.addFilter(InteractionFilter())
    root_logger.addHandler(interaction_handler)
    
    # Security logs
    security_handler = logging.handlers.RotatingFileHandler(
        filename=log_path.parent / "security.log",
        maxBytes=max_bytes,
        backupCount=backup_count,
        encoding='utf-8'
    )
    security_handler.setLevel(logging.WARNING)
    security_handler.setFormatter(file_formatter)
    
    # Фільтр для security логів
    class SecurityFilter(logging.Filter):
        def filter(self, record):
            return any(keyword in record.getMessage().lower() 
                      for keyword in ['security', 'auth', 'token', 'login', 'suspicious'])
    
    security_handler.addFilter(SecurityFilter())
    root_logger.addHandler(security_handler)
    
    # Налаштування рівнів для сторонніх бібліотек
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('selenium').setLevel(logging.WARNING)
    logging.getLogger('requests').setLevel(logging.WARNING)
    logging.getLogger('aiohttp').setLevel(logging.WARNING)
    
    # Початковий лог
    logger = logging.getLogger(__name__)
    logger.info(f"Система логування ініціалізована. Рівень: {log_level}")


def get_logger(name: str) -> logging.Logger:
    """
    Отримання логгера з вказаним ім'ям
    
    Args:
        name: Ім'я логгера (зазвичай __name__)
    
    Returns:
        logging.Logger: Налаштований логгер
    """
    return logging.getLogger(name)


class TwitterBotLogger:
    """Спеціальний логгер для Twitter Bot з додатковою функціональністю"""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def log_interaction(self, action: str, target: str, success: bool, details: Optional[str] = None):
        """Логування взаємодій з Twitter"""
        status = "SUCCESS" if success else "FAILED"
        message = f"INTERACTION | {action} | {target} | {status}"
        if details:
            message += f" | {details}"
        
        if success:
            self.logger.info(message)
        else:
            self.logger.warning(message)
    
    def log_security_event(self, event_type: str, details: str, severity: str = "WARNING"):
        """Логування подій безпеки"""
        message = f"SECURITY | {event_type} | {details}"
        
        if severity.upper() == "CRITICAL":
            self.logger.critical(message)
        elif severity.upper() == "ERROR":
            self.logger.error(message)
        else:
            self.logger.warning(message)
    
    def log_api_call(self, endpoint: str, method: str, status_code: int, response_time: float):
        """Логування API викликів"""
        message = f"API | {method} {endpoint} | {status_code} | {response_time:.2f}ms"
        
        if 200 <= status_code < 300:
            self.logger.info(message)
        elif 400 <= status_code < 500:
            self.logger.warning(message)
        else:
            self.logger.error(message)
    
    def log_rate_limit(self, endpoint: str, limit: int, remaining: int, reset_time: int):
        """Логування rate limits"""
        message = f"RATE_LIMIT | {endpoint} | {remaining}/{limit} | Reset: {reset_time}"
        
        if remaining < limit * 0.1:  # Менше 10% залишилось
            self.logger.warning(message)
        else:
            self.logger.info(message)
    
    def log_account_action(self, account_id: str, action: str, success: bool, details: Optional[str] = None):
        """Логування дій з акаунтами"""
        status = "SUCCESS" if success else "FAILED"
        message = f"ACCOUNT | {account_id} | {action} | {status}"
        if details:
            message += f" | {details}"
        
        if success:
            self.logger.info(message)
        else:
            self.logger.error(message)


def get_bot_logger(name: str) -> TwitterBotLogger:
    """Отримання спеціального логгера для бота"""
    return TwitterBotLogger(name)


# Ініціалізація за замовчуванням
if not logging.getLogger().handlers:
    setup_logging(
        log_level=os.getenv('LOG_LEVEL', 'INFO'),
        log_file=os.getenv('LOG_FILE', 'logs/main.log'),
        max_file_size=os.getenv('LOG_MAX_SIZE', '10MB'),
        backup_count=int(os.getenv('LOG_BACKUP_COUNT', '5')),
        console_output=os.getenv('DEBUG', 'false').lower() == 'true'
    )