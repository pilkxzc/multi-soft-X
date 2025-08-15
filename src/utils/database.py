"""
Database Manager
Управління базою даних SQLite для зберігання даних бота
"""

import os
import asyncio
import aiosqlite
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from datetime import datetime

from .logger import get_logger
from .encryption import encrypt_data, decrypt_data

logger = get_logger(__name__)


class DatabaseManager:
    """Менеджер бази даних"""
    
    def __init__(self, db_path: str = "data/twitter_bot.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.encryption_key = os.getenv('DATABASE_ENCRYPTION_KEY')
        self._connection = None
        
        # База даних буде ініціалізована при першому використанні
        self._initialized = False
    
    async def _initialize_database(self):
        """Ініціалізація бази даних та створення таблиць"""
        try:
            async with aiosqlite.connect(self.db_path) as db:
                # Створення таблиць
                await self._create_tables(db)
                await db.commit()
                
            logger.info("База даних ініціалізована")
            
        except Exception as e:
            logger.error(f"Помилка ініціалізації бази даних: {e}")
    
    async def _create_tables(self, db: aiosqlite.Connection):
        """Створення таблиць бази даних"""
        
        # Таблиця акаунтів
        await db.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                id TEXT PRIMARY KEY,
                username TEXT UNIQUE,
                email TEXT,
                password_hash TEXT,
                tokens TEXT,  -- Зашифровані токени
                profile_data TEXT,  -- JSON з даними профілю
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_activity TIMESTAMP,
                settings TEXT  -- JSON з налаштуваннями акаунта
            )
        ''')
        
        # Таблиця дій/взаємодій
        await db.execute('''
            CREATE TABLE IF NOT EXISTS interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT,
                action_type TEXT,  -- follow, like, retweet, comment, post
                target_id TEXT,    -- ID цільового користувача/поста
                target_username TEXT,
                success BOOLEAN,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                details TEXT,      -- JSON з додатковими деталями
                FOREIGN KEY (account_id) REFERENCES accounts (id)
            )
        ''')
        
        # Таблиця контенту
        await db.execute('''
            CREATE TABLE IF NOT EXISTS content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT,
                content_type TEXT,  -- tweet, comment, bio
                content_text TEXT,
                media_urls TEXT,    -- JSON з URL медіафайлів
                hashtags TEXT,      -- JSON з хештегами
                scheduled_time TIMESTAMP,
                posted_time TIMESTAMP,
                post_id TEXT,       -- ID поста в Twitter
                status TEXT DEFAULT 'draft',  -- draft, scheduled, posted, failed
                engagement_stats TEXT,  -- JSON зі статистикою
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts (id)
            )
        ''')
        
        # Таблиця цілей для таргетингу
        await db.execute('''
            CREATE TABLE IF NOT EXISTS targets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT,
                target_type TEXT,   -- user, hashtag, keyword
                target_value TEXT,  -- username, hashtag, або keyword
                priority INTEGER DEFAULT 1,
                last_interaction TIMESTAMP,
                interaction_count INTEGER DEFAULT 0,
                success_rate REAL DEFAULT 0.0,
                status TEXT DEFAULT 'active',
                added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts (id)
            )
        ''')
        
        # Таблиця статистики
        await db.execute('''
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT,
                date DATE,
                follows_count INTEGER DEFAULT 0,
                unfollows_count INTEGER DEFAULT 0,
                likes_count INTEGER DEFAULT 0,
                retweets_count INTEGER DEFAULT 0,
                comments_count INTEGER DEFAULT 0,
                posts_count INTEGER DEFAULT 0,
                followers_gained INTEGER DEFAULT 0,
                followers_lost INTEGER DEFAULT 0,
                engagement_rate REAL DEFAULT 0.0,
                reach INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts (id),
                UNIQUE(account_id, date)
            )
        ''')
        
        # Таблиця логів безпеки
        await db.execute('''
            CREATE TABLE IF NOT EXISTS security_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id TEXT,
                event_type TEXT,    -- login, suspicious_activity, rate_limit, etc.
                severity TEXT,      -- info, warning, error, critical
                message TEXT,
                ip_address TEXT,
                user_agent TEXT,
                details TEXT,       -- JSON з додатковими деталями
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts (id)
            )
        ''')
        
        # Таблиця налаштувань
        await db.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT,
                description TEXT,
                category TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Створення індексів для оптимізації
        await db.execute('CREATE INDEX IF NOT EXISTS idx_interactions_account_id ON interactions(account_id)')
        await db.execute('CREATE INDEX IF NOT EXISTS idx_interactions_timestamp ON interactions(timestamp)')
        await db.execute('CREATE INDEX IF NOT EXISTS idx_content_account_id ON content(account_id)')
        await db.execute('CREATE INDEX IF NOT EXISTS idx_content_status ON content(status)')
        await db.execute('CREATE INDEX IF NOT EXISTS idx_targets_account_id ON targets(account_id)')
        await db.execute('CREATE INDEX IF NOT EXISTS idx_statistics_account_id ON statistics(account_id)')
        await db.execute('CREATE INDEX IF NOT EXISTS idx_statistics_date ON statistics(date)')
        await db.execute('CREATE INDEX IF NOT EXISTS idx_security_logs_account_id ON security_logs(account_id)')
        await db.execute('CREATE INDEX IF NOT EXISTS idx_security_logs_timestamp ON security_logs(timestamp)')
    
    async def get_connection(self) -> aiosqlite.Connection:
        """Отримання з'єднання з базою даних"""
        # Ініціалізація при першому використанні
        if not self._initialized:
            await self._initialize_database()
            self._initialized = True
        return await aiosqlite.connect(self.db_path)
    
    # Методи для роботи з акаунтами
    
    async def create_account(self, account_data: Dict[str, Any]) -> bool:
        """Створення нового акаунта"""
        try:
            async with await self.get_connection() as db:
                # Шифрування чутливих даних
                encrypted_tokens = encrypt_data(account_data.get('tokens', {}), self.encryption_key)
                encrypted_profile = encrypt_data(account_data.get('profile_data', {}), self.encryption_key)
                
                await db.execute('''
                    INSERT INTO accounts (id, username, email, password_hash, tokens, profile_data, status, settings)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    account_data['id'],
                    account_data.get('username'),
                    account_data.get('email'),
                    account_data.get('password_hash'),
                    encrypted_tokens,
                    encrypted_profile,
                    account_data.get('status', 'active'),
                    encrypt_data(account_data.get('settings', {}), self.encryption_key)
                ))
                
                await db.commit()
                
            logger.info(f"Акаунт створено: {account_data.get('username')}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка створення акаунта: {e}")
            return False
    
    async def get_account(self, account_id: str) -> Optional[Dict[str, Any]]:
        """Отримання даних акаунта"""
        try:
            async with await self.get_connection() as db:
                cursor = await db.execute('''
                    SELECT * FROM accounts WHERE id = ?
                ''', (account_id,))
                
                row = await cursor.fetchone()
                if not row:
                    return None
                
                # Розшифровка даних
                account = dict(row)
                account['tokens'] = decrypt_data(account['tokens'], self.encryption_key)
                account['profile_data'] = decrypt_data(account['profile_data'], self.encryption_key)
                account['settings'] = decrypt_data(account['settings'], self.encryption_key)
                
                return account
                
        except Exception as e:
            logger.error(f"Помилка отримання акаунта {account_id}: {e}")
            return None
    
    async def update_account(self, account_id: str, updates: Dict[str, Any]) -> bool:
        """Оновлення даних акаунта"""
        try:
            async with await self.get_connection() as db:
                # Підготовка оновлень
                set_clauses = []
                values = []
                
                for key, value in updates.items():
                    if key in ['tokens', 'profile_data', 'settings']:
                        value = encrypt_data(value, self.encryption_key)
                    
                    set_clauses.append(f"{key} = ?")
                    values.append(value)
                
                set_clauses.append("updated_at = CURRENT_TIMESTAMP")
                values.append(account_id)
                
                query = f"UPDATE accounts SET {', '.join(set_clauses)} WHERE id = ?"
                
                await db.execute(query, values)
                await db.commit()
                
            logger.info(f"Акаунт оновлено: {account_id}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка оновлення акаунта {account_id}: {e}")
            return False
    
    async def list_accounts(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """Отримання списку акаунтів"""
        try:
            async with await self.get_connection() as db:
                if status:
                    cursor = await db.execute('''
                        SELECT id, username, email, status, created_at, last_activity 
                        FROM accounts WHERE status = ?
                    ''', (status,))
                else:
                    cursor = await db.execute('''
                        SELECT id, username, email, status, created_at, last_activity 
                        FROM accounts
                    ''')
                
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Помилка отримання списку акаунтів: {e}")
            return []
    
    # Методи для роботи з взаємодіями
    
    async def log_interaction(self, interaction_data: Dict[str, Any]) -> bool:
        """Логування взаємодії"""
        try:
            async with await self.get_connection() as db:
                await db.execute('''
                    INSERT INTO interactions 
                    (account_id, action_type, target_id, target_username, success, details)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    interaction_data['account_id'],
                    interaction_data['action_type'],
                    interaction_data.get('target_id'),
                    interaction_data.get('target_username'),
                    interaction_data.get('success', False),
                    encrypt_data(interaction_data.get('details', {}), self.encryption_key)
                ))
                
                await db.commit()
                
            return True
            
        except Exception as e:
            logger.error(f"Помилка логування взаємодії: {e}")
            return False
    
    async def get_interactions(self, 
                             account_id: str, 
                             action_type: Optional[str] = None,
                             limit: int = 100) -> List[Dict[str, Any]]:
        """Отримання історії взаємодій"""
        try:
            async with await self.get_connection() as db:
                if action_type:
                    cursor = await db.execute('''
                        SELECT * FROM interactions 
                        WHERE account_id = ? AND action_type = ?
                        ORDER BY timestamp DESC LIMIT ?
                    ''', (account_id, action_type, limit))
                else:
                    cursor = await db.execute('''
                        SELECT * FROM interactions 
                        WHERE account_id = ?
                        ORDER BY timestamp DESC LIMIT ?
                    ''', (account_id, limit))
                
                rows = await cursor.fetchall()
                
                interactions = []
                for row in rows:
                    interaction = dict(row)
                    interaction['details'] = decrypt_data(interaction['details'], self.encryption_key)
                    interactions.append(interaction)
                
                return interactions
                
        except Exception as e:
            logger.error(f"Помилка отримання взаємодій: {e}")
            return []
    
    # Методи для роботи зі статистикою
    
    async def update_daily_stats(self, account_id: str, stats: Dict[str, Any]) -> bool:
        """Оновлення денної статистики"""
        try:
            today = datetime.now().date()
            
            async with await self.get_connection() as db:
                # Спроба оновлення існуючого запису
                await db.execute('''
                    INSERT INTO statistics (account_id, date, follows_count, unfollows_count, 
                                          likes_count, retweets_count, comments_count, posts_count,
                                          followers_gained, followers_lost, engagement_rate, reach)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(account_id, date) DO UPDATE SET
                        follows_count = follows_count + excluded.follows_count,
                        unfollows_count = unfollows_count + excluded.unfollows_count,
                        likes_count = likes_count + excluded.likes_count,
                        retweets_count = retweets_count + excluded.retweets_count,
                        comments_count = comments_count + excluded.comments_count,
                        posts_count = posts_count + excluded.posts_count,
                        followers_gained = excluded.followers_gained,
                        followers_lost = excluded.followers_lost,
                        engagement_rate = excluded.engagement_rate,
                        reach = excluded.reach
                ''', (
                    account_id, today,
                    stats.get('follows_count', 0),
                    stats.get('unfollows_count', 0),
                    stats.get('likes_count', 0),
                    stats.get('retweets_count', 0),
                    stats.get('comments_count', 0),
                    stats.get('posts_count', 0),
                    stats.get('followers_gained', 0),
                    stats.get('followers_lost', 0),
                    stats.get('engagement_rate', 0.0),
                    stats.get('reach', 0)
                ))
                
                await db.commit()
                
            return True
            
        except Exception as e:
            logger.error(f"Помилка оновлення статистики: {e}")
            return False
    
    async def get_stats(self, 
                       account_id: str, 
                       days: int = 30) -> List[Dict[str, Any]]:
        """Отримання статистики за період"""
        try:
            async with await self.get_connection() as db:
                cursor = await db.execute('''
                    SELECT * FROM statistics 
                    WHERE account_id = ? 
                    ORDER BY date DESC LIMIT ?
                ''', (account_id, days))
                
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Помилка отримання статистики: {e}")
            return []
    
    # Методи для роботи з контентом
    
    async def save_content(self, content_data: Dict[str, Any]) -> Optional[int]:
        """Збереження контенту"""
        try:
            async with await self.get_connection() as db:
                cursor = await db.execute('''
                    INSERT INTO content (account_id, content_type, content_text, media_urls,
                                       hashtags, scheduled_time, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    content_data['account_id'],
                    content_data.get('content_type', 'tweet'),
                    content_data['content_text'],
                    encrypt_data(content_data.get('media_urls', []), self.encryption_key),
                    encrypt_data(content_data.get('hashtags', []), self.encryption_key),
                    content_data.get('scheduled_time'),
                    content_data.get('status', 'draft')
                ))
                
                await db.commit()
                return cursor.lastrowid
                
        except Exception as e:
            logger.error(f"Помилка збереження контенту: {e}")
            return None
    
    async def get_scheduled_content(self, account_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Отримання запланованого контенту"""
        try:
            async with await self.get_connection() as db:
                if account_id:
                    cursor = await db.execute('''
                        SELECT * FROM content 
                        WHERE account_id = ? AND status = 'scheduled'
                        AND scheduled_time <= CURRENT_TIMESTAMP
                        ORDER BY scheduled_time ASC
                    ''', (account_id,))
                else:
                    cursor = await db.execute('''
                        SELECT * FROM content 
                        WHERE status = 'scheduled'
                        AND scheduled_time <= CURRENT_TIMESTAMP
                        ORDER BY scheduled_time ASC
                    ''')
                
                rows = await cursor.fetchall()
                
                content_list = []
                for row in rows:
                    content = dict(row)
                    content['media_urls'] = decrypt_data(content['media_urls'], self.encryption_key)
                    content['hashtags'] = decrypt_data(content['hashtags'], self.encryption_key)
                    content_list.append(content)
                
                return content_list
                
        except Exception as e:
            logger.error(f"Помилка отримання запланованого контенту: {e}")
            return []
    
    # Загальні методи
    
    async def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Виконання довільного запиту"""
        try:
            async with await self.get_connection() as db:
                cursor = await db.execute(query, params)
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Помилка виконання запиту: {e}")
            return []
    
    async def backup_database(self, backup_path: str) -> bool:
        """Створення резервної копії бази даних"""
        try:
            import shutil
            shutil.copy2(self.db_path, backup_path)
            logger.info(f"Резервна копія створена: {backup_path}")
            return True
            
        except Exception as e:
            logger.error(f"Помилка створення резервної копії: {e}")
            return False


# Глобальний екземпляр
database_manager = DatabaseManager()


async def get_database() -> DatabaseManager:
    """Отримання екземпляра менеджера бази даних"""
    return database_manager