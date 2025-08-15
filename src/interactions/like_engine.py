"""
Like Engine
Двигун для управління лайками
"""

import asyncio
import random
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

from src.utils.logger import get_logger
from src.utils.config import get_config
from src.utils.rate_limiter import rate_limiter
from src.utils.database import get_database
from src.auth.twitter_auth import twitter_auth

logger = get_logger(__name__)


class LikeEngine:
    """Двигун для роботи з лайками"""
    
    def __init__(self):
        self.config = None
        self._initialized = False
    
    async def _initialize(self):
        """Ініціалізація двигуна"""
        try:
            self.config = await get_config()
            logger.info("Like Engine ініціалізовано")
        except Exception as e:
            logger.error(f"Помилка ініціалізації Like Engine: {e}")
    
    async def like_post(self, post: Dict[str, Any], account_id: Optional[str] = None) -> Dict[str, Any]:
        """Лайк поста"""
        try:
            # Ініціалізація при першому використанні
            if not self._initialized:
                await self._initialize()
                self._initialized = True
                
            post_id = post.get('id')
            if not post_id:
                return {'success': False, 'details': 'Відсутній ID поста'}
            
            # Перевірка чи вже лайкнули
            if await self._is_already_liked(post_id):
                return {'success': False, 'details': 'Пост вже лайкнутий'}
            
            # Перевірка якості поста
            if not await self._should_like_post(post):
                return {'success': False, 'details': 'Пост не відповідає критеріям'}
            
            # Виконання лайка
            api_client = twitter_auth.get_api_client("v1")
            if not api_client:
                return {'success': False, 'details': 'API клієнт недоступний'}
            
            try:
                result = await asyncio.to_thread(api_client.create_favorite, id=post_id)
                
                if result:
                    await self._record_like(post, account_id)
                    logger.info(f"❤️ Лайкнули пост {post_id}")
                    
                    return {
                        'success': True,
                        'details': f'Лайк поста {post_id} успішний',
                        'post_info': {
                            'author': post.get('author', {}).get('username'),
                            'text': post.get('text', '')[:100] + '...'
                        }
                    }
                else:
                    return {'success': False, 'details': 'API повернув порожній результат'}
                    
            except Exception as api_error:
                error_msg = str(api_error)
                if 'already favorited' in error_msg.lower():
                    return {'success': False, 'details': 'Пост вже лайкнутий'}
                else:
                    return {'success': False, 'details': f'API помилка: {error_msg}'}
                    
        except Exception as e:
            logger.error(f"Помилка лайка поста {post.get('id', 'unknown')}: {e}")
            return {'success': False, 'details': str(e)}
    
    async def unlike_post(self, post: Dict[str, Any], account_id: Optional[str] = None) -> Dict[str, Any]:
        """Видалення лайка"""
        try:
            post_id = post.get('id')
            if not post_id:
                return {'success': False, 'details': 'Відсутній ID поста'}
            
            api_client = twitter_auth.get_api_client("v1")
            if not api_client:
                return {'success': False, 'details': 'API клієнт недоступний'}
            
            try:
                result = await asyncio.to_thread(api_client.destroy_favorite, id=post_id)
                
                if result:
                    await self._record_unlike(post, account_id)
                    logger.info(f"💔 Видалили лайк з поста {post_id}")
                    
                    return {
                        'success': True,
                        'details': f'Видалення лайка з поста {post_id} успішне'
                    }
                else:
                    return {'success': False, 'details': 'API повернув порожній результат'}
                    
            except Exception as api_error:
                return {'success': False, 'details': f'API помилка: {str(api_error)}'}
                
        except Exception as e:
            logger.error(f"Помилка видалення лайка: {e}")
            return {'success': False, 'details': str(e)}
    
    async def cleanup_old_likes(self, account_id: Optional[str] = None, days_threshold: int = 30) -> Dict[str, Any]:
        """Очищення старих лайків"""
        try:
            logger.info(f"🧹 Початок очищення лайків старше {days_threshold} днів")
            
            results = {'unliked': 0, 'errors': 0}
            
            # Отримання старих лайків з бази даних
            db = await get_database()
            cutoff_date = datetime.now() - timedelta(days=days_threshold)
            
            old_likes = await db.execute_query('''
                SELECT * FROM interactions 
                WHERE account_id = ? AND action_type = 'like' 
                AND success = 1 AND timestamp < ?
                ORDER BY timestamp ASC
                LIMIT 50
            ''', (account_id or 'default', cutoff_date.isoformat()))
            
            for like_record in old_likes:
                try:
                    await rate_limiter.wait_if_needed('unlike', account_id)
                    
                    post = {
                        'id': like_record.get('target_id'),
                        'author': {'username': like_record.get('target_username')}
                    }
                    
                    unlike_result = await self.unlike_post(post, account_id)
                    
                    if unlike_result.get('success', False):
                        results['unliked'] += 1
                    else:
                        results['errors'] += 1
                    
                    await asyncio.sleep(random.randint(10, 30))
                    
                except Exception as e:
                    logger.error(f"Помилка видалення лайка: {e}")
                    results['errors'] += 1
            
            return results
            
        except Exception as e:
            logger.error(f"Помилка очищення лайків: {e}")
            return {'unliked': 0, 'errors': 1}
    
    # Приватні методи
    
    async def _is_already_liked(self, post_id: str) -> bool:
        """Перевірка чи пост вже лайкнутий"""
        try:
            # TODO: Реалізувати перевірку через API або базу даних
            return False
        except Exception:
            return False
    
    async def _should_like_post(self, post: Dict[str, Any]) -> bool:
        """Перевірка чи пост відповідає критеріям для лайка"""
        try:
            if not self.config:
                return True
            
            engagement_criteria = self.config.get('targeting', {}).get('engagement_criteria', {})
            
            # Перевірка мінімальної кількості лайків
            likes_count = post.get('favorite_count', 0)
            min_likes = engagement_criteria.get('min_likes', 0)
            
            if likes_count < min_likes:
                return False
            
            # Перевірка віку поста
            created_at = post.get('created_at')
            if created_at:
                try:
                    if isinstance(created_at, str):
                        post_age = datetime.now() - datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    else:
                        post_age = datetime.now() - created_at
                    
                    max_age_hours = engagement_criteria.get('max_age_hours', 24)
                    if post_age.total_seconds() / 3600 > max_age_hours:
                        return False
                except Exception:
                    pass
            
            # Перевірка на спам
            text = post.get('text', '').lower()
            spam_keywords = ['spam', 'bot', 'fake', 'follow back', 'f4f']
            
            if any(keyword in text for keyword in spam_keywords):
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Помилка перевірки критеріїв поста: {e}")
            return False
    
    async def _record_like(self, post: Dict[str, Any], account_id: Optional[str]):
        """Запис лайка в історію"""
        try:
            db = await get_database()
            
            interaction_data = {
                'account_id': account_id or 'default',
                'action_type': 'like',
                'target_id': post.get('id'),
                'target_username': post.get('author', {}).get('username'),
                'success': True,
                'details': post
            }
            
            await db.log_interaction(interaction_data)
            
        except Exception as e:
            logger.error(f"Помилка запису лайка: {e}")
    
    async def _record_unlike(self, post: Dict[str, Any], account_id: Optional[str]):
        """Запис видалення лайка"""
        try:
            db = await get_database()
            
            interaction_data = {
                'account_id': account_id or 'default',
                'action_type': 'unlike',
                'target_id': post.get('id'),
                'target_username': post.get('author', {}).get('username'),
                'success': True,
                'details': post
            }
            
            await db.log_interaction(interaction_data)
            
        except Exception as e:
            logger.error(f"Помилка запису видалення лайка: {e}")