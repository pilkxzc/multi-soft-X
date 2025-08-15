"""
Retweet Engine
Двигун для управління ретвітами
"""

import asyncio
from typing import Dict, Optional, Any

from src.utils.logger import get_logger
from src.auth.twitter_auth import twitter_auth

logger = get_logger(__name__)


class RetweetEngine:
    """Двигун для роботи з ретвітами"""
    
    def __init__(self):
        pass
    
    async def retweet_post(self, post: Dict[str, Any], account_id: Optional[str] = None) -> Dict[str, Any]:
        """Ретвіт поста"""
        try:
            post_id = post.get('id')
            if not post_id:
                return {'success': False, 'details': 'Відсутній ID поста'}
            
            api_client = twitter_auth.get_api_client("v1")
            if not api_client:
                return {'success': False, 'details': 'API клієнт недоступний'}
            
            try:
                result = await asyncio.to_thread(api_client.retweet, id=post_id)
                
                if result:
                    logger.info(f"🔄 Ретвітнули пост {post_id}")
                    return {
                        'success': True,
                        'details': f'Ретвіт поста {post_id} успішний'
                    }
                else:
                    return {'success': False, 'details': 'API повернув порожній результат'}
                    
            except Exception as api_error:
                return {'success': False, 'details': f'API помилка: {str(api_error)}'}
                
        except Exception as e:
            logger.error(f"Помилка ретвіта: {e}")
            return {'success': False, 'details': str(e)}