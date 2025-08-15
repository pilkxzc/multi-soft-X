"""
Comment Engine
Двигун для управління коментарями
"""

import asyncio
import random
from typing import Dict, List, Optional, Any

from src.utils.logger import get_logger
from src.utils.config import get_config
from src.auth.twitter_auth import twitter_auth

logger = get_logger(__name__)


class CommentEngine:
    """Двигун для роботи з коментарями"""
    
    def __init__(self):
        self.config = None
        self.comment_templates = []
        self._initialized = False
    
    async def _initialize(self):
        """Ініціалізація двигуна"""
        try:
            self.config = await get_config()
            content_config = await get_config('content_templates')
            self.comment_templates = content_config.get('comment_templates', [
                "Цікаво! 👍",
                "Дуже корисно, дякую!",
                "Повністю згоден з вами",
                "Чудова думка! 💡"
            ])
            logger.info("Comment Engine ініціалізовано")
        except Exception as e:
            logger.error(f"Помилка ініціалізації Comment Engine: {e}")
    
    async def comment_on_post(self, post: Dict[str, Any], account_id: Optional[str] = None) -> Dict[str, Any]:
        """Коментар до поста"""
        try:
            # Ініціалізація при першому використанні
            if not self._initialized:
                await self._initialize()
                self._initialized = True
                
            post_id = post.get('id')
            if not post_id:
                return {'success': False, 'details': 'Відсутній ID поста'}
            
            # Генерація коментарю
            comment_text = await self._generate_comment(post)
            if not comment_text:
                return {'success': False, 'details': 'Не вдалося згенерувати коментар'}
            
            api_client = twitter_auth.get_api_client("v1")
            if not api_client:
                return {'success': False, 'details': 'API клієнт недоступний'}
            
            try:
                result = await asyncio.to_thread(
                    api_client.update_status,
                    status=comment_text,
                    in_reply_to_status_id=post_id
                )
                
                if result:
                    logger.info(f"💬 Прокоментували пост {post_id}: {comment_text}")
                    return {
                        'success': True,
                        'details': f'Коментар до поста {post_id} успішний',
                        'comment_text': comment_text
                    }
                else:
                    return {'success': False, 'details': 'API повернув порожній результат'}
                    
            except Exception as api_error:
                return {'success': False, 'details': f'API помилка: {str(api_error)}'}
                
        except Exception as e:
            logger.error(f"Помилка коментування: {e}")
            return {'success': False, 'details': str(e)}
    
    async def _generate_comment(self, post: Dict[str, Any]) -> Optional[str]:
        """Генерація коментарю для поста"""
        try:
            if not self.comment_templates:
                return None
            
            # Вибір випадкового шаблону
            comment = random.choice(self.comment_templates)
            
            # TODO: Додати AI генерацію коментарів на основі контенту поста
            
            return comment
            
        except Exception as e:
            logger.error(f"Помилка генерації коментарю: {e}")
            return None