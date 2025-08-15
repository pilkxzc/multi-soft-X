"""
Token Manager
Управління токенами доступу, їх зберігання та оновлення
"""

import os
import json
import asyncio
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from pathlib import Path

from cryptography.fernet import Fernet
import aiofiles

from src.utils.logger import get_logger
from src.utils.encryption import encrypt_data, decrypt_data
from src.utils.database import get_database

logger = get_logger(__name__)


class TokenManager:
    """Менеджер токенів для безпечного зберігання та управління"""
    
    def __init__(self, storage_path: str = "data/tokens.json"):
        self.storage_path = Path(storage_path)
        self.encryption_key = os.getenv('DATABASE_ENCRYPTION_KEY')
        self.tokens_cache = {}
        self.last_refresh_check = None
        
        # Створення директорії для зберігання
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
    
    async def store_tokens(self, account_id: str, tokens: Dict[str, Any]) -> bool:
        """
        Зберігання токенів для акаунта
        
        Args:
            account_id: Унікальний ідентифікатор акаунта
            tokens: Словник з токенами
        """
        try:
            # Шифрування токенів
            encrypted_tokens = encrypt_data(tokens, self.encryption_key)
            
            # Завантаження існуючих токенів
            all_tokens = await self._load_tokens_file()
            
            # Додавання нових токенів
            all_tokens[account_id] = {
                'tokens': encrypted_tokens,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
                'expires_at': self._calculate_expiry(tokens)
            }
            
            # Збереження у файл
            await self._save_tokens_file(all_tokens)
            
            # Оновлення кешу
            self.tokens_cache[account_id] = tokens
            
            logger.info(f"Токени збережено для акаунта: {account_id}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка збереження токенів для {account_id}: {e}")
            return False
    
    async def get_tokens(self, account_id: str) -> Optional[Dict[str, Any]]:
        """
        Отримання токенів для акаунта
        
        Args:
            account_id: Унікальний ідентифікатор акаунта
        """
        try:
            # Перевірка кешу
            if account_id in self.tokens_cache:
                return self.tokens_cache[account_id]
            
            # Завантаження з файлу
            all_tokens = await self._load_tokens_file()
            
            if account_id not in all_tokens:
                logger.warning(f"Токени не знайдено для акаунта: {account_id}")
                return None
            
            token_data = all_tokens[account_id]
            
            # Перевірка терміну дії
            if self._is_expired(token_data):
                logger.warning(f"Токени прострочені для акаунта: {account_id}")
                await self.remove_tokens(account_id)
                return None
            
            # Розшифровка токенів
            decrypted_tokens = decrypt_data(
                token_data['tokens'], 
                self.encryption_key
            )
            
            # Додавання до кешу
            self.tokens_cache[account_id] = decrypted_tokens
            
            return decrypted_tokens
            
        except Exception as e:
            logger.error(f"Помилка отримання токенів для {account_id}: {e}")
            return None
    
    async def update_tokens(self, account_id: str, new_tokens: Dict[str, Any]) -> bool:
        """Оновлення токенів для акаунта"""
        try:
            all_tokens = await self._load_tokens_file()
            
            if account_id not in all_tokens:
                logger.warning(f"Акаунт не знайдено для оновлення: {account_id}")
                return await self.store_tokens(account_id, new_tokens)
            
            # Шифрування нових токенів
            encrypted_tokens = encrypt_data(new_tokens, self.encryption_key)
            
            # Оновлення даних
            all_tokens[account_id].update({
                'tokens': encrypted_tokens,
                'updated_at': datetime.now().isoformat(),
                'expires_at': self._calculate_expiry(new_tokens)
            })
            
            # Збереження
            await self._save_tokens_file(all_tokens)
            
            # Оновлення кешу
            self.tokens_cache[account_id] = new_tokens
            
            logger.info(f"Токени оновлено для акаунта: {account_id}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка оновлення токенів для {account_id}: {e}")
            return False
    
    async def remove_tokens(self, account_id: str) -> bool:
        """Видалення токенів для акаунта"""
        try:
            all_tokens = await self._load_tokens_file()
            
            if account_id in all_tokens:
                del all_tokens[account_id]
                await self._save_tokens_file(all_tokens)
            
            # Видалення з кешу
            if account_id in self.tokens_cache:
                del self.tokens_cache[account_id]
            
            logger.info(f"Токени видалено для акаунта: {account_id}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка видалення токенів для {account_id}: {e}")
            return False
    
    async def list_accounts(self) -> List[str]:
        """Отримання списку всіх акаунтів з токенами"""
        try:
            all_tokens = await self._load_tokens_file()
            return list(all_tokens.keys())
            
        except Exception as e:
            logger.error(f"Помилка отримання списку акаунтів: {e}")
            return []
    
    async def refresh_expired_tokens(self) -> Dict[str, bool]:
        """
        Оновлення прострочених токенів для всіх акаунтів
        
        Returns:
            Dict[str, bool]: Результати оновлення для кожного акаунта
        """
        try:
            results = {}
            all_tokens = await self._load_tokens_file()
            
            for account_id, token_data in all_tokens.items():
                if self._is_expired(token_data):
                    logger.info(f"Оновлення прострочених токенів для: {account_id}")
                    
                    # Спроба оновлення токенів
                    success = await self._refresh_account_tokens(account_id)
                    results[account_id] = success
                    
                    if not success:
                        logger.warning(f"Не вдалося оновити токени для: {account_id}")
            
            return results
            
        except Exception as e:
            logger.error(f"Помилка оновлення прострочених токенів: {e}")
            return {}
    
    async def validate_all_tokens(self) -> Dict[str, bool]:
        """
        Валідація всіх збережених токенів
        
        Returns:
            Dict[str, bool]: Статус валідності для кожного акаунта
        """
        try:
            results = {}
            accounts = await self.list_accounts()
            
            for account_id in accounts:
                tokens = await self.get_tokens(account_id)
                if tokens:
                    is_valid = await self._validate_tokens(account_id, tokens)
                    results[account_id] = is_valid
                    
                    if not is_valid:
                        logger.warning(f"Невалідні токени для акаунта: {account_id}")
                else:
                    results[account_id] = False
            
            return results
            
        except Exception as e:
            logger.error(f"Помилка валідації токенів: {e}")
            return {}
    
    async def cleanup_expired_tokens(self) -> int:
        """
        Очищення прострочених токенів
        
        Returns:
            int: Кількість видалених записів
        """
        try:
            cleaned_count = 0
            all_tokens = await self._load_tokens_file()
            accounts_to_remove = []
            
            for account_id, token_data in all_tokens.items():
                if self._is_expired(token_data, buffer_hours=24):  # 24 години буфер
                    accounts_to_remove.append(account_id)
            
            for account_id in accounts_to_remove:
                await self.remove_tokens(account_id)
                cleaned_count += 1
            
            logger.info(f"Очищено прострочених токенів: {cleaned_count}")
            return cleaned_count
            
        except Exception as e:
            logger.error(f"Помилка очищення прострочених токенів: {e}")
            return 0
    
    async def backup_tokens(self, backup_path: Optional[str] = None) -> bool:
        """Створення резервної копії токенів"""
        try:
            if not backup_path:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_path = f"data/tokens_backup_{timestamp}.json"
            
            all_tokens = await self._load_tokens_file()
            
            async with aiofiles.open(backup_path, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(all_tokens, indent=2, ensure_ascii=False))
            
            logger.info(f"Резервна копія токенів створена: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка створення резервної копії: {e}")
            return False
    
    async def restore_tokens(self, backup_path: str) -> bool:
        """Відновлення токенів з резервної копії"""
        try:
            if not Path(backup_path).exists():
                logger.error(f"Файл резервної копії не існує: {backup_path}")
                return False
            
            async with aiofiles.open(backup_path, 'r', encoding='utf-8') as f:
                content = await f.read()
                backup_tokens = json.loads(content)
            
            await self._save_tokens_file(backup_tokens)
            
            # Очищення кешу для перезавантаження
            self.tokens_cache.clear()
            
            logger.info(f"Токени відновлено з резервної копії: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка відновлення токенів: {e}")
            return False
    
    # Приватні методи
    
    async def _load_tokens_file(self) -> Dict[str, Any]:
        """Завантаження токенів з файлу"""
        try:
            if not self.storage_path.exists():
                return {}
            
            async with aiofiles.open(self.storage_path, 'r', encoding='utf-8') as f:
                content = await f.read()
                return json.loads(content) if content.strip() else {}
                
        except Exception as e:
            logger.error(f"Помилка завантаження токенів: {e}")
            return {}
    
    async def _save_tokens_file(self, tokens: Dict[str, Any]) -> None:
        """Збереження токенів у файл"""
        try:
            async with aiofiles.open(self.storage_path, 'w', encoding='utf-8') as f:
                await f.write(json.dumps(tokens, indent=2, ensure_ascii=False))
                
        except Exception as e:
            logger.error(f"Помилка збереження токенів: {e}")
            raise
    
    def _calculate_expiry(self, tokens: Dict[str, Any]) -> Optional[str]:
        """Розрахунок терміну дії токенів"""
        try:
            # За замовчуванням токени дійсні 2 години
            expires_in = tokens.get('expires_in', 7200)  # 2 години в секундах
            expiry_time = datetime.now() + timedelta(seconds=expires_in)
            return expiry_time.isoformat()
            
        except Exception:
            return None
    
    def _is_expired(self, token_data: Dict[str, Any], buffer_hours: int = 1) -> bool:
        """Перевірка чи прострочені токени"""
        try:
            expires_at = token_data.get('expires_at')
            if not expires_at:
                return False  # Якщо немає дати закінчення, вважаємо дійсними
            
            expiry_time = datetime.fromisoformat(expires_at)
            buffer_time = datetime.now() + timedelta(hours=buffer_hours)
            
            return buffer_time >= expiry_time
            
        except Exception:
            return False
    
    async def _refresh_account_tokens(self, account_id: str) -> bool:
        """Оновлення токенів для конкретного акаунта"""
        try:
            # TODO: Реалізувати логіку оновлення токенів
            # Це залежить від методу автентифікації
            logger.warning(f"Оновлення токенів не реалізовано для: {account_id}")
            return False
            
        except Exception as e:
            logger.error(f"Помилка оновлення токенів для {account_id}: {e}")
            return False
    
    async def _validate_tokens(self, account_id: str, tokens: Dict[str, Any]) -> bool:
        """Валідація токенів через API запит"""
        try:
            # TODO: Реалізувати валідацію через Twitter API
            logger.info(f"Валідація токенів для {account_id}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка валідації токенів для {account_id}: {e}")
            return False


# Глобальний екземпляр
token_manager = TokenManager()