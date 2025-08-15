"""
Follow Engine
Двигун для управління підписками та відписками
"""

import asyncio
import random
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

from src.utils.logger import get_logger
from src.utils.config import get_config
from src.utils.rate_limiter import rate_limiter
from src.utils.database import get_database
from src.utils.validators import validate_twitter_username
from src.auth.twitter_auth import twitter_auth

logger = get_logger(__name__)


class FollowEngine:
    """Двигун для роботи з підписками"""
    
    def __init__(self):
        self.config = None
        self.follow_history = {}  # Кеш історії підписок
        self.unfollow_queue = []  # Черга для відписок
        
        self._initialized = False
    
    async def _initialize(self):
        """Ініціалізація двигуна"""
        try:
            self.config = await get_config()
            logger.info("Follow Engine ініціалізовано")
        except Exception as e:
            logger.error(f"Помилка ініціалізації Follow Engine: {e}")
    
    async def follow_user(self, target: Dict[str, Any], account_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Підписка на користувача
        
        Args:
            target: Інформація про цільового користувача
            account_id: ID акаунта
        
        Returns:
            Dict: Результат операції
        """
        try:
            # Ініціалізація при першому використанні
            if not self._initialized:
                await self._initialize()
                self._initialized = True
                
            username = target.get('username')
            user_id = target.get('id')
            
            if not username and not user_id:
                return {'success': False, 'details': 'Відсутній username або user_id'}
            
            # Валідація username
            if username and not validate_twitter_username(username):
                return {'success': False, 'details': f'Невалідний username: {username}'}
            
            # Перевірка чи вже підписані
            if await self._is_already_following(user_id or username, account_id):
                return {'success': False, 'details': f'Вже підписані на @{username}'}
            
            # Перевірка критеріїв підписки
            if not await self._should_follow_user(target):
                return {'success': False, 'details': 'Користувач не відповідає критеріям'}
            
            # Виконання підписки
            api_client = twitter_auth.get_api_client("v1")
            if not api_client:
                return {'success': False, 'details': 'API клієнт недоступний'}
            
            try:
                if user_id:
                    result = await asyncio.to_thread(api_client.create_friendship, user_id=user_id)
                else:
                    result = await asyncio.to_thread(api_client.create_friendship, screen_name=username)
                
                if result:
                    # Успішна підписка
                    await self._record_follow(target, account_id)
                    
                    logger.info(f"✅ Підписались на @{username or user_id}")
                    
                    return {
                        'success': True,
                        'details': f'Підписка на @{username or user_id} успішна',
                        'target_info': {
                            'username': result.screen_name,
                            'followers_count': result.followers_count,
                            'following_count': result.friends_count
                        }
                    }
                else:
                    return {'success': False, 'details': 'API повернув порожній результат'}
                    
            except Exception as api_error:
                error_msg = str(api_error)
                
                # Обробка специфічних помилок Twitter API
                if 'already requested to follow' in error_msg.lower():
                    return {'success': False, 'details': 'Запит на підписку вже відправлено'}
                elif 'blocked' in error_msg.lower():
                    return {'success': False, 'details': 'Користувач заблокував вас'}
                elif 'not found' in error_msg.lower():
                    return {'success': False, 'details': 'Користувач не знайдений'}
                elif 'suspended' in error_msg.lower():
                    return {'success': False, 'details': 'Акаунт користувача заблоковано'}
                else:
                    return {'success': False, 'details': f'API помилка: {error_msg}'}
                    
        except Exception as e:
            logger.error(f"Помилка підписки на {target.get('username', 'unknown')}: {e}")
            return {'success': False, 'details': str(e)}
    
    async def unfollow_user(self, target: Dict[str, Any], account_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Відписка від користувача
        
        Args:
            target: Інформація про користувача
            account_id: ID акаунта
        
        Returns:
            Dict: Результат операції
        """
        try:
            username = target.get('username')
            user_id = target.get('id')
            
            if not username and not user_id:
                return {'success': False, 'details': 'Відсутній username або user_id'}
            
            # Перевірка чи підписані
            if not await self._is_already_following(user_id or username, account_id):
                return {'success': False, 'details': f'Не підписані на @{username}'}
            
            # Виконання відписки
            api_client = twitter_auth.get_api_client("v1")
            if not api_client:
                return {'success': False, 'details': 'API клієнт недоступний'}
            
            try:
                if user_id:
                    result = await asyncio.to_thread(api_client.destroy_friendship, user_id=user_id)
                else:
                    result = await asyncio.to_thread(api_client.destroy_friendship, screen_name=username)
                
                if result:
                    # Успішна відписка
                    await self._record_unfollow(target, account_id)
                    
                    logger.info(f"↩️ Відписались від @{username or user_id}")
                    
                    return {
                        'success': True,
                        'details': f'Відписка від @{username or user_id} успішна'
                    }
                else:
                    return {'success': False, 'details': 'API повернув порожній результат'}
                    
            except Exception as api_error:
                error_msg = str(api_error)
                
                if 'not found' in error_msg.lower():
                    return {'success': False, 'details': 'Користувач не знайдений'}
                else:
                    return {'success': False, 'details': f'API помилка: {error_msg}'}
                    
        except Exception as e:
            logger.error(f"Помилка відписки від {target.get('username', 'unknown')}: {e}")
            return {'success': False, 'details': str(e)}
    
    async def check_follow_back(self, target: Dict[str, Any], account_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Перевірка чи користувач підписався у відповідь
        
        Args:
            target: Інформація про користувача
            account_id: ID акаунта
        
        Returns:
            Dict: Результат перевірки
        """
        try:
            username = target.get('username')
            user_id = target.get('id')
            
            if not username and not user_id:
                return {'follows_back': False, 'details': 'Відсутній username або user_id'}
            
            # Отримання інформації про користувача
            api_client = twitter_auth.get_api_client("v1")
            if not api_client:
                return {'follows_back': False, 'details': 'API клієнт недоступний'}
            
            try:
                if user_id:
                    friendship = await asyncio.to_thread(api_client.get_friendship, target_id=user_id)
                else:
                    friendship = await asyncio.to_thread(api_client.get_friendship, target_screen_name=username)
                
                follows_back = friendship[1].following  # friendship[1] - це target user
                
                return {
                    'follows_back': follows_back,
                    'details': f'@{username or user_id} {"підписався" if follows_back else "не підписався"} у відповідь'
                }
                
            except Exception as api_error:
                return {'follows_back': False, 'details': f'API помилка: {str(api_error)}'}
                
        except Exception as e:
            logger.error(f"Помилка перевірки взаємної підписки: {e}")
            return {'follows_back': False, 'details': str(e)}
    
    async def get_following_list(self, account_id: Optional[str] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Отримання списку підписок
        
        Args:
            account_id: ID акаунта
            limit: Максимальна кількість записів
        
        Returns:
            List: Список користувачів на яких підписані
        """
        try:
            api_client = twitter_auth.get_api_client("v1")
            if not api_client:
                logger.error("API клієнт недоступний")
                return []
            
            following_list = []
            
            try:
                # Отримання списку підписок
                friends = await asyncio.to_thread(
                    api_client.get_friends,
                    count=min(limit, 200),  # Twitter API limit
                    skip_status=True,
                    include_user_entities=False
                )
                
                for user in friends:
                    following_list.append({
                        'id': user.id_str,
                        'username': user.screen_name,
                        'name': user.name,
                        'followers_count': user.followers_count,
                        'following_count': user.friends_count,
                        'verified': user.verified,
                        'created_at': user.created_at.isoformat() if user.created_at else None
                    })
                
                logger.info(f"Отримано {len(following_list)} підписок")
                return following_list
                
            except Exception as api_error:
                logger.error(f"API помилка отримання підписок: {api_error}")
                return []
                
        except Exception as e:
            logger.error(f"Помилка отримання списку підписок: {e}")
            return []
    
    async def cleanup_old_follows(self, account_id: Optional[str] = None, days_threshold: int = 7) -> Dict[str, Any]:
        """
        Очищення старих підписок (відписка від тих хто не підписався у відповідь)
        
        Args:
            account_id: ID акаунта
            days_threshold: Кількість днів після яких перевіряти взаємність
        
        Returns:
            Dict: Результати очищення
        """
        try:
            logger.info(f"🧹 Початок очищення підписок старше {days_threshold} днів")
            
            results = {'unfollowed': 0, 'errors': 0, 'checked': 0, 'kept': 0}
            
            # Отримання старих підписок з бази даних
            db = await get_database()
            cutoff_date = datetime.now() - timedelta(days=days_threshold)
            
            old_follows = await db.execute_query('''
                SELECT * FROM interactions 
                WHERE account_id = ? AND action_type = 'follow' 
                AND success = 1 AND timestamp < ?
                ORDER BY timestamp ASC
            ''', (account_id or 'default', cutoff_date.isoformat()))
            
            if not old_follows:
                logger.info("Не знайдено старих підписок для очищення")
                return results
            
            # Обмеження кількості відписок за раз
            max_unfollows = self.config.get('daily_limits', {}).get('unfollows', 25)
            follows_to_check = old_follows[:max_unfollows]
            
            for follow_record in follows_to_check:
                try:
                    results['checked'] += 1
                    
                    # Перевірка rate limits
                    await rate_limiter.wait_if_needed('unfollow', account_id)
                    
                    target_username = follow_record.get('target_username')
                    target_id = follow_record.get('target_id')
                    
                    if not target_username and not target_id:
                        continue
                    
                    target = {
                        'username': target_username,
                        'id': target_id
                    }
                    
                    # Перевірка взаємності підписки
                    follow_back_result = await self.check_follow_back(target, account_id)
                    
                    if not follow_back_result.get('follows_back', False):
                        # Користувач не підписався у відповідь - відписуємося
                        unfollow_result = await self.unfollow_user(target, account_id)
                        
                        if unfollow_result.get('success', False):
                            results['unfollowed'] += 1
                            logger.info(f"↩️ Відписались від @{target_username} (не підписався у відповідь)")
                        else:
                            results['errors'] += 1
                            logger.warning(f"❌ Не вдалося відписатись від @{target_username}")
                    else:
                        results['kept'] += 1
                        logger.debug(f"✅ Залишили підписку на @{target_username} (взаємна підписка)")
                    
                    # Затримка між перевірками
                    await asyncio.sleep(random.randint(30, 60))
                    
                except Exception as e:
                    logger.error(f"Помилка обробки підписки {follow_record}: {e}")
                    results['errors'] += 1
            
            logger.info(f"Очищення підписок завершено: {results['unfollowed']} відписок, "
                       f"{results['kept']} залишено, {results['errors']} помилок")
            
            return results
            
        except Exception as e:
            logger.error(f"Помилка очищення підписок: {e}")
            return {'unfollowed': 0, 'errors': 1, 'checked': 0, 'kept': 0}
    
    async def get_follow_suggestions(self, criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Отримання рекомендацій для підписки
        
        Args:
            criteria: Критерії пошуку
        
        Returns:
            List: Список рекомендованих користувачів
        """
        try:
            suggestions = []
            
            # Пошук користувачів через різні методи
            if criteria.get('by_hashtags'):
                hashtag_users = await self._find_users_by_hashtags(criteria['by_hashtags'])
                suggestions.extend(hashtag_users)
            
            if criteria.get('by_competitors'):
                competitor_followers = await self._find_competitor_followers(criteria['by_competitors'])
                suggestions.extend(competitor_followers)
            
            if criteria.get('by_keywords'):
                keyword_users = await self._find_users_by_keywords(criteria['by_keywords'])
                suggestions.extend(keyword_users)
            
            # Фільтрація та ранжування
            filtered_suggestions = await self._filter_and_rank_suggestions(suggestions, criteria)
            
            return filtered_suggestions[:criteria.get('max_suggestions', 50)]
            
        except Exception as e:
            logger.error(f"Помилка отримання рекомендацій: {e}")
            return []
    
    # Приватні методи
    
    async def _is_already_following(self, user_identifier: str, account_id: Optional[str]) -> bool:
        """Перевірка чи вже підписані на користувача"""
        try:
            # Перевірка через API
            api_client = twitter_auth.get_api_client("v1")
            if not api_client:
                return False
            
            try:
                if user_identifier.isdigit():
                    friendship = await asyncio.to_thread(api_client.get_friendship, target_id=user_identifier)
                else:
                    friendship = await asyncio.to_thread(api_client.get_friendship, target_screen_name=user_identifier)
                
                return friendship[0].following  # friendship[0] - це source user (ми)
                
            except Exception:
                return False
                
        except Exception as e:
            logger.error(f"Помилка перевірки підписки: {e}")
            return False
    
    async def _should_follow_user(self, target: Dict[str, Any]) -> bool:
        """Перевірка чи користувач відповідає критеріям для підписки"""
        try:
            if not self.config:
                return True
            
            follow_criteria = self.config.get('targeting', {}).get('follow_criteria', {})
            
            # Перевірка кількості підписників
            followers_count = target.get('followers_count', 0)
            min_followers = follow_criteria.get('min_followers', 0)
            max_followers = follow_criteria.get('max_followers', 100000)
            
            if not (min_followers <= followers_count <= max_followers):
                logger.debug(f"Користувач не відповідає критерію підписників: {followers_count}")
                return False
            
            # Перевірка кількості підписок
            following_count = target.get('following_count', 0)
            min_following = follow_criteria.get('min_following', 0)
            max_following = follow_criteria.get('max_following', 10000)
            
            if not (min_following <= following_count <= max_following):
                logger.debug(f"Користувач не відповідає критерію підписок: {following_count}")
                return False
            
            # Перевірка кількості твітів
            tweets_count = target.get('tweets_count', 0)
            min_tweets = follow_criteria.get('min_tweets', 0)
            
            if tweets_count < min_tweets:
                logger.debug(f"Користувач не відповідає критерію твітів: {tweets_count}")
                return False
            
            # Перевірка віку акаунта
            created_at = target.get('created_at')
            if created_at:
                try:
                    if isinstance(created_at, str):
                        account_age = datetime.now() - datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                    else:
                        account_age = datetime.now() - created_at
                    
                    min_age_days = follow_criteria.get('account_age_days', 0)
                    if account_age.days < min_age_days:
                        logger.debug(f"Акаунт занадто новий: {account_age.days} днів")
                        return False
                except Exception as e:
                    logger.error(f"Помилка перевірки віку акаунта: {e}")
            
            # Перевірка приватності
            is_private = target.get('protected', False)
            allow_private = follow_criteria.get('private_accounts', False)
            
            if is_private and not allow_private:
                logger.debug("Приватний акаунт не дозволений")
                return False
            
            # Перевірка верифікації
            is_verified = target.get('verified', False)
            require_verified = follow_criteria.get('verified_accounts', False)
            
            if require_verified and not is_verified:
                logger.debug("Потрібен верифікований акаунт")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Помилка перевірки критеріїв користувача: {e}")
            return False
    
    async def _record_follow(self, target: Dict[str, Any], account_id: Optional[str]):
        """Запис підписки в історію"""
        try:
            # Запис в базу даних через interaction manager
            pass
            
        except Exception as e:
            logger.error(f"Помилка запису підписки: {e}")
    
    async def _record_unfollow(self, target: Dict[str, Any], account_id: Optional[str]):
        """Запис відписки в історію"""
        try:
            # Запис в базу даних
            db = await get_database()
            
            interaction_data = {
                'account_id': account_id or 'default',
                'action_type': 'unfollow',
                'target_id': target.get('id'),
                'target_username': target.get('username'),
                'success': True,
                'details': target
            }
            
            await db.log_interaction(interaction_data)
            
        except Exception as e:
            logger.error(f"Помилка запису відписки: {e}")
    
    async def _find_users_by_hashtags(self, hashtags: List[str]) -> List[Dict[str, Any]]:
        """Пошук користувачів за хештегами"""
        try:
            # TODO: Реалізувати пошук користувачів які використовують певні хештеги
            return []
            
        except Exception as e:
            logger.error(f"Помилка пошуку за хештегами: {e}")
            return []
    
    async def _find_competitor_followers(self, competitors: List[str]) -> List[Dict[str, Any]]:
        """Пошук підписників конкурентів"""
        try:
            # TODO: Реалізувати пошук підписників конкурентів
            return []
            
        except Exception as e:
            logger.error(f"Помилка пошуку підписників конкурентів: {e}")
            return []
    
    async def _find_users_by_keywords(self, keywords: List[str]) -> List[Dict[str, Any]]:
        """Пошук користувачів за ключовими словами"""
        try:
            # TODO: Реалізувати пошук користувачів за ключовими словами в біо/твітах
            return []
            
        except Exception as e:
            logger.error(f"Помилка пошуку за ключовими словами: {e}")
            return []
    
    async def _filter_and_rank_suggestions(self, suggestions: List[Dict[str, Any]], criteria: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Фільтрація та ранжування рекомендацій"""
        try:
            # Видалення дублікатів
            unique_suggestions = []
            seen_ids = set()
            
            for suggestion in suggestions:
                user_id = suggestion.get('id')
                if user_id and user_id not in seen_ids:
                    unique_suggestions.append(suggestion)
                    seen_ids.add(user_id)
            
            # Фільтрація за критеріями
            filtered_suggestions = []
            for suggestion in unique_suggestions:
                if await self._should_follow_user(suggestion):
                    filtered_suggestions.append(suggestion)
            
            # Ранжування за релевантністю
            # TODO: Реалізувати більш складну систему ранжування
            
            return filtered_suggestions
            
        except Exception as e:
            logger.error(f"Помилка фільтрації рекомендацій: {e}")
            return suggestions