"""
Encryption Utilities
Утиліти для шифрування та дешифрування даних
"""

import os
import base64
import json
import hashlib
from typing import Any, Union, Optional

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from .logger import get_logger

logger = get_logger(__name__)


class EncryptionManager:
    """Менеджер шифрування для безпечного зберігання даних"""
    
    def __init__(self, encryption_key: Optional[str] = None):
        self.encryption_key = encryption_key or os.getenv('DATABASE_ENCRYPTION_KEY')
        
        if not self.encryption_key:
            logger.warning("Ключ шифрування не знайдено, генерується новий")
            self.encryption_key = self.generate_key()
        
        self.fernet = self._create_fernet_cipher()
    
    def _create_fernet_cipher(self) -> Fernet:
        """Створення Fernet cipher з ключа"""
        try:
            # Якщо ключ не в правильному форматі, створюємо з пароля
            if len(self.encryption_key) != 44 or not self.encryption_key.endswith('='):
                key_bytes = self._derive_key_from_password(self.encryption_key)
            else:
                key_bytes = self.encryption_key.encode()
            
            return Fernet(key_bytes)
            
        except Exception as e:
            logger.error(f"Помилка створення cipher: {e}")
            raise
    
    def _derive_key_from_password(self, password: str, salt: Optional[bytes] = None) -> bytes:
        """Створення ключа з пароля за допомогою PBKDF2"""
        try:
            if salt is None:
                # Використовуємо фіксований salt для консистентності
                salt = b'twitter_bot_salt_2023'
            
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            
            key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
            return key
            
        except Exception as e:
            logger.error(f"Помилка створення ключа з пароля: {e}")
            raise
    
    @staticmethod
    def generate_key() -> str:
        """Генерація нового ключа шифрування"""
        return Fernet.generate_key().decode()
    
    def encrypt_data(self, data: Any) -> str:
        """
        Шифрування даних
        
        Args:
            data: Дані для шифрування (будь-який тип, що підтримує JSON)
        
        Returns:
            str: Зашифровані дані в base64
        """
        try:
            # Серіалізація в JSON
            if isinstance(data, (dict, list)):
                json_data = json.dumps(data, ensure_ascii=False)
            else:
                json_data = str(data)
            
            # Шифрування
            encrypted_bytes = self.fernet.encrypt(json_data.encode('utf-8'))
            
            # Кодування в base64 для зберігання
            return base64.urlsafe_b64encode(encrypted_bytes).decode()
            
        except Exception as e:
            logger.error(f"Помилка шифрування даних: {e}")
            raise
    
    def decrypt_data(self, encrypted_data: str) -> Any:
        """
        Дешифрування даних
        
        Args:
            encrypted_data: Зашифровані дані в base64
        
        Returns:
            Any: Розшифровані дані
        """
        try:
            # Декодування з base64
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode())
            
            # Дешифрування
            decrypted_bytes = self.fernet.decrypt(encrypted_bytes)
            decrypted_text = decrypted_bytes.decode('utf-8')
            
            # Спроба десеріалізації з JSON
            try:
                return json.loads(decrypted_text)
            except json.JSONDecodeError:
                return decrypted_text
                
        except Exception as e:
            logger.error(f"Помилка дешифрування даних: {e}")
            raise
    
    def encrypt_file(self, file_path: str, output_path: Optional[str] = None) -> bool:
        """
        Шифрування файлу
        
        Args:
            file_path: Шлях до файлу для шифрування
            output_path: Шлях для збереження зашифрованого файлу
        
        Returns:
            bool: Успішність операції
        """
        try:
            if not output_path:
                output_path = file_path + '.encrypted'
            
            with open(file_path, 'rb') as infile:
                file_data = infile.read()
            
            encrypted_data = self.fernet.encrypt(file_data)
            
            with open(output_path, 'wb') as outfile:
                outfile.write(encrypted_data)
            
            logger.info(f"Файл зашифровано: {file_path} -> {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка шифрування файлу {file_path}: {e}")
            return False
    
    def decrypt_file(self, encrypted_file_path: str, output_path: Optional[str] = None) -> bool:
        """
        Дешифрування файлу
        
        Args:
            encrypted_file_path: Шлях до зашифрованого файлу
            output_path: Шлях для збереження розшифрованого файлу
        
        Returns:
            bool: Успішність операції
        """
        try:
            if not output_path:
                output_path = encrypted_file_path.replace('.encrypted', '')
            
            with open(encrypted_file_path, 'rb') as infile:
                encrypted_data = infile.read()
            
            decrypted_data = self.fernet.decrypt(encrypted_data)
            
            with open(output_path, 'wb') as outfile:
                outfile.write(decrypted_data)
            
            logger.info(f"Файл розшифровано: {encrypted_file_path} -> {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка дешифрування файлу {encrypted_file_path}: {e}")
            return False
    
    def hash_data(self, data: str, algorithm: str = 'sha256') -> str:
        """
        Хешування даних
        
        Args:
            data: Дані для хешування
            algorithm: Алгоритм хешування (md5, sha1, sha256, sha512)
        
        Returns:
            str: Хеш в hex форматі
        """
        try:
            hash_obj = hashlib.new(algorithm)
            hash_obj.update(data.encode('utf-8'))
            return hash_obj.hexdigest()
            
        except Exception as e:
            logger.error(f"Помилка хешування даних: {e}")
            raise
    
    def verify_hash(self, data: str, hash_value: str, algorithm: str = 'sha256') -> bool:
        """
        Перевірка хешу
        
        Args:
            data: Оригінальні дані
            hash_value: Хеш для порівняння
            algorithm: Алгоритм хешування
        
        Returns:
            bool: Чи співпадає хеш
        """
        try:
            calculated_hash = self.hash_data(data, algorithm)
            return calculated_hash == hash_value
            
        except Exception as e:
            logger.error(f"Помилка перевірки хешу: {e}")
            return False
    
    def create_secure_token(self, length: int = 32) -> str:
        """
        Створення безпечного токена
        
        Args:
            length: Довжина токена в байтах
        
        Returns:
            str: Безпечний токен в hex форматі
        """
        try:
            return os.urandom(length).hex()
            
        except Exception as e:
            logger.error(f"Помилка створення токена: {e}")
            raise


# Глобальний екземпляр
encryption_manager = EncryptionManager()


def encrypt_data(data: Any, encryption_key: Optional[str] = None) -> str:
    """
    Швидке шифрування даних
    
    Args:
        data: Дані для шифрування
        encryption_key: Ключ шифрування (опціонально)
    
    Returns:
        str: Зашифровані дані
    """
    if encryption_key and encryption_key != encryption_manager.encryption_key:
        temp_manager = EncryptionManager(encryption_key)
        return temp_manager.encrypt_data(data)
    
    return encryption_manager.encrypt_data(data)


def decrypt_data(encrypted_data: str, encryption_key: Optional[str] = None) -> Any:
    """
    Швидке дешифрування даних
    
    Args:
        encrypted_data: Зашифровані дані
        encryption_key: Ключ шифрування (опціонально)
    
    Returns:
        Any: Розшифровані дані
    """
    if encryption_key and encryption_key != encryption_manager.encryption_key:
        temp_manager = EncryptionManager(encryption_key)
        return temp_manager.decrypt_data(encrypted_data)
    
    return encryption_manager.decrypt_data(encrypted_data)


def generate_encryption_key() -> str:
    """Генерація нового ключа шифрування"""
    return EncryptionManager.generate_key()


def hash_password(password: str) -> str:
    """Хешування пароля"""
    return encryption_manager.hash_data(password, 'sha256')


def verify_password(password: str, hash_value: str) -> bool:
    """Перевірка пароля"""
    return encryption_manager.verify_hash(password, hash_value, 'sha256')