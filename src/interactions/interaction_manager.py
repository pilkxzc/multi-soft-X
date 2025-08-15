"""
Interaction Manager
Головний контролер для всіх взаємодій з Twitter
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

from .follow_engine import FollowEngine
from .like_engine import LikeEngine
from .retweet_engine import RetweetEngine
from .comment_engine import CommentEngine
from .targeting import TargetingEngine

logger = get_logger(__name__)


class InteractionManager:
    """Менеджер взаємодій - координує всі дії з Twitter"""
    
    def __init__(self):
        self.config = None
        
        # Ініціалізація engine'ів
        self.follow_engine = FollowEngine()
        self.like_engine = LikeEngine()
        self.retweet_engine = RetweetEngine()
        self.comment_engine = CommentEngine()
        self.targeting_engine = TargetingEngine()
        
        # Статистика сесії
        self.session_stats = {
            'follows': 0,
            'unfollows': 0,
            'likes': 0,
            'retweets': 0,
            'comments': 0,
            'errors': 0,
            'session_start': datetime.now()
        }
        
        # Стан роботи
        self.is_running = False
        self.current_account_id = None
        
        self._initialized = False
    
    async def _initialize(self):
        """Ініціалізація менеджера"""
        try:
            self.config = await get_config()
            logger.info("Interaction Manager ініціалізовано")
        except Exception as e:
            logger.error(f"Помилка ініціалізації Interaction Manager: {e}")
    
    async def execute_random_interactions(self, account_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Виконання випадкових взаємодій згідно з конфігурацією
        
        Args:
            account_id: ID акаунта (опціонально)
        
        Returns:
            Dict: Результати виконаних дій
        """
        try:
            # Ініціалізація при першому використанні
            if not self._initialized:
                await self._initialize()
                self._initialized = True
            
            if not self.config:
                self.config = await get_config()
            
            logger.info("🎲 Початок випадкових взаємодій")
            
            # Отримання налаштувань
            mode = self.config.get('mode', 'conservative')
            daily_limits = self.config.get('daily_limits', {})
            
            results = {
                'actions_performed': [],
                'success_count': 0,
                'error_count': 0,
                'skipped_count': 0
            }
            
            # Визначення дій для виконання
            available_actions = await self._get_available_actions(daily_limits, account_id)
            
            if not available_actions:
                logger.info("Немає доступних дій для виконання")
                return results
            
            # Випадковий вибір дій
            actions_to_perform = self._select_random_actions(available_actions, mode)
            
            logger.info(f"Обрано {len(actions_to_perform)} дій для виконання")
            
            # Виконання дій
            for action_type in actions_to_perform:
                try:
                    # Перевірка rate limits
                    can_proceed, wait_time = await rate_limiter.can_make_request(action_type, account_id)
                    
                    if not can_proceed:
                        logger.info(f"Rate limit для {action_type}: очікування {wait_time:.1f}с")
                        results['skipped_count'] += 1
                        continue
                    
                    # Виконання дії
                    action_result = await self._execute_action(action_type, account_id)
                    
                    if action_result.get('success', False):
                        results['success_count'] += 1
                        self.session_stats[action_type + 's'] += 1
                    else:
                        results['error_count'] += 1
                        self.session_stats['errors'] += 1
                    
                    results['actions_performed'].append({
                        'action': action_type,
                        'success': action_result.get('success', False),
                        'details': action_result.get('details', ''),
                        'timestamp': datetime.now().isoformat()
                    })
                    
                    # Запис rate limit
                    await rate_limiter.record_request(action_type, account_id, action_result.get('success', False))
                    
                    # Випадкова затримка між діями
                    await self._random_delay()
                    
                except Exception as e:
                    logger.error(f"Помилка виконання дії {action_type}: {e}")
                    results['error_count'] += 1
                    self.session_stats['errors'] += 1
            
            # Логування результатів
            logger.info(f"Взаємодії завершено: {results['success_count']} успішних, "
                       f"{results['error_count']} помилок, {results['skipped_count']} пропущено")
            
            return results
            
        except Exception as e:
            logger.error(f"Помилка виконання випадкових взаємодій: {e}")
            return {'actions_performed': [], 'success_count': 0, 'error_count': 1, 'skipped_count': 0}
    
    async def follow_strategy(self, strategy_config: Dict[str, Any], account_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Виконання стратегії підписок
        
        Args:
            strategy_config: Конфігурація стратегії
            account_id: ID акаунта
        
        Returns:
            Dict: Результати стратегії
        """
        try:
            logger.info("👥 Запуск стратегії підписок")
            
            # Пошук цілей для підписки
            targets = await self.targeting_engine.find_follow_targets(strategy_config)
            
            if not targets:
                logger.info("Не знайдено цілей для підписки")
                return {'followed': 0, 'errors': 0}
            
            results = {'followed': 0, 'errors': 0, 'targets_processed': []}
            
            # Обмеження кількості підписок за раз
            max_follows = strategy_config.get('max_follows_per_session', 10)
            targets_to_process = targets[:max_follows]
            
            for target in targets_to_process:
                try:
                    # Перевірка rate limits
                    await rate_limiter.wait_if_needed('follow', account_id)
                    
                    # Виконання підписки
                    follow_result = await self.follow_engine.follow_user(target, account_id)
                    
                    if follow_result.get('success', False):
                        results['followed'] += 1
                        logger.info(f"✅ Підписались на @{target.get('username')}")
                    else:
                        results['errors'] += 1
                        logger.warning(f"❌ Не вдалося підписатись на @{target.get('username')}")
                    
                    results['targets_processed'].append({
                        'username': target.get('username'),
                        'success': follow_result.get('success', False),
                        'details': follow_result.get('details', '')
                    })
                    
                    # Запис в базу даних
                    await self._log_interaction('follow', target, follow_result.get('success', False), account_id)
                    
                    # Затримка між підписками
                    await self._random_delay(min_delay=30, max_delay=90)
                    
                except Exception as e:
                    logger.error(f"Помилка підписки на {target.get('username', 'unknown')}: {e}")
                    results['errors'] += 1
            
            logger.info(f"Стратегія підписок завершена: {results['followed']} підписок, {results['errors']} помилок")
            return results
            
        except Exception as e:
            logger.error(f"Помилка стратегії підписок: {e}")
            return {'followed': 0, 'errors': 1}
    
    async def engagement_strategy(self, strategy_config: Dict[str, Any], account_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Стратегія взаємодії (лайки, ретвіти, коментарі)
        
        Args:
            strategy_config: Конфігурація стратегії
            account_id: ID акаунта
        
        Returns:
            Dict: Результати стратегії
        """
        try:
            logger.info("💬 Запуск стратегії взаємодії")
            
            # Пошук контенту для взаємодії
            content_targets = await self.targeting_engine.find_content_targets(strategy_config)
            
            if not content_targets:
                logger.info("Не знайдено контенту для взаємодії")
                return {'likes': 0, 'retweets': 0, 'comments': 0, 'errors': 0}
            
            results = {'likes': 0, 'retweets': 0, 'comments': 0, 'errors': 0, 'processed': []}
            
            # Обмеження кількості взаємодій
            max_interactions = strategy_config.get('max_interactions_per_session', 20)
            targets_to_process = content_targets[:max_interactions]
            
            for content in targets_to_process:
                try:
                    # Визначення типу взаємодії
                    interaction_types = self._determine_interaction_types(content, strategy_config)
                    
                    content_results = {'likes': 0, 'retweets': 0, 'comments': 0, 'errors': 0}
                    
                    for interaction_type in interaction_types:
                        try:
                            # Перевірка rate limits
                            await rate_limiter.wait_if_needed(interaction_type, account_id)
                            
                            # Виконання взаємодії
                            interaction_result = await self._execute_content_interaction(
                                interaction_type, content, account_id
                            )
                            
                            if interaction_result.get('success', False):
                                content_results[interaction_type + 's'] += 1
                                results[interaction_type + 's'] += 1
                            else:
                                content_results['errors'] += 1
                                results['errors'] += 1
                            
                            # Логування
                            await self._log_interaction(interaction_type, content, 
                                                      interaction_result.get('success', False), account_id)
                            
                            # Затримка між взаємодіями з одним постом
                            await self._random_delay(min_delay=5, max_delay=15)
                            
                        except Exception as e:
                            logger.error(f"Помилка взаємодії {interaction_type}: {e}")
                            content_results['errors'] += 1
                            results['errors'] += 1
                    
                    results['processed'].append({
                        'content_id': content.get('id'),
                        'author': content.get('author', {}).get('username'),
                        'results': content_results
                    })
                    
                    # Затримка між постами
                    await self._random_delay(min_delay=15, max_delay=45)
                    
                except Exception as e:
                    logger.error(f"Помилка обробки контенту {content.get('id', 'unknown')}: {e}")
                    results['errors'] += 1
            
            logger.info(f"Стратегія взаємодії завершена: {results['likes']} лайків, "
                       f"{results['retweets']} ретвітів, {results['comments']} коментарів")
            return results
            
        except Exception as e:
            logger.error(f"Помилка стратегії взаємодії: {e}")
            return {'likes': 0, 'retweets': 0, 'comments': 0, 'errors': 1}
    
    async def cleanup_interactions(self, account_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Очищення старих взаємодій (відписки, видалення лайків)
        
        Args:
            account_id: ID акаунта
        
        Returns:
            Dict: Результати очищення
        """
        try:
            logger.info("🧹 Початок очищення взаємодій")
            
            results = {'unfollowed': 0, 'unliked': 0, 'errors': 0}
            
            # Очищення підписок
            unfollow_results = await self.follow_engine.cleanup_old_follows(account_id)
            results['unfollowed'] = unfollow_results.get('unfollowed', 0)
            results['errors'] += unfollow_results.get('errors', 0)
            
            # Очищення лайків
            unlike_results = await self.like_engine.cleanup_old_likes(account_id)
            results['unliked'] = unlike_results.get('unliked', 0)
            results['errors'] += unlike_results.get('errors', 0)
            
            logger.info(f"Очищення завершено: {results['unfollowed']} відписок, {results['unliked']} видалених лайків")
            return results
            
        except Exception as e:
            logger.error(f"Помилка очищення взаємодій: {e}")
            return {'unfollowed': 0, 'unliked': 0, 'errors': 1}
    
    async def get_session_stats(self) -> Dict[str, Any]:
        """Отримання статистики поточної сесії"""
        try:
            session_duration = datetime.now() - self.session_stats['session_start']
            
            return {
                **self.session_stats,
                'session_duration_minutes': int(session_duration.total_seconds() / 60),
                'actions_per_hour': self._calculate_actions_per_hour()
            }
            
        except Exception as e:
            logger.error(f"Помилка отримання статистики: {e}")
            return {}
    
    # Приватні методи
    
    async def _get_available_actions(self, daily_limits: Dict[str, int], account_id: Optional[str]) -> List[str]:
        """Визначення доступних дій згідно з лімітами"""
        try:
            available_actions = []
            
            # Перевірка кожної дії
            actions_to_check = ['follow', 'like', 'retweet', 'comment']
            
            for action in actions_to_check:
                # Перевірка денного ліміту
                daily_limit = daily_limits.get(f"{action}s", 0)
                if daily_limit <= 0:
                    continue
                
                # Перевірка поточної кількості дій за день
                # TODO: Реалізувати перевірку через базу даних
                
                # Перевірка rate limits
                can_proceed, _ = await rate_limiter.can_make_request(action, account_id)
                if can_proceed:
                    available_actions.append(action)
            
            return available_actions
            
        except Exception as e:
            logger.error(f"Помилка визначення доступних дій: {e}")
            return []
    
    def _select_random_actions(self, available_actions: List[str], mode: str) -> List[str]:
        """Випадковий вибір дій для виконання"""
        try:
            if not available_actions:
                return []
            
            # Ваги для різних режимів
            mode_weights = {
                'aggressive': {'follow': 0.3, 'like': 0.4, 'retweet': 0.2, 'comment': 0.1},
                'conservative': {'follow': 0.2, 'like': 0.5, 'retweet': 0.2, 'comment': 0.1},
                'engagement': {'follow': 0.1, 'like': 0.3, 'retweet': 0.3, 'comment': 0.3}
            }
            
            weights = mode_weights.get(mode, mode_weights['conservative'])
            
            # Кількість дій для виконання
            if mode == 'aggressive':
                num_actions = random.randint(3, 5)
            elif mode == 'conservative':
                num_actions = random.randint(1, 3)
            else:
                num_actions = random.randint(2, 4)
            
            # Вибір дій з урахуванням ваг
            selected_actions = []
            for _ in range(min(num_actions, len(available_actions))):
                weighted_actions = [action for action in available_actions 
                                  if action in weights and action not in selected_actions]
                
                if not weighted_actions:
                    break
                
                action_weights = [weights[action] for action in weighted_actions]
                selected_action = random.choices(weighted_actions, weights=action_weights)[0]
                selected_actions.append(selected_action)
            
            return selected_actions
            
        except Exception as e:
            logger.error(f"Помилка вибору випадкових дій: {e}")
            return []
    
    async def _execute_action(self, action_type: str, account_id: Optional[str]) -> Dict[str, Any]:
        """Виконання конкретної дії"""
        try:
            if action_type == 'follow':
                targets = await self.targeting_engine.find_follow_targets({'max_targets': 1})
                if targets:
                    return await self.follow_engine.follow_user(targets[0], account_id)
            
            elif action_type == 'like':
                targets = await self.targeting_engine.find_content_targets({'max_targets': 1, 'content_type': 'likeable'})
                if targets:
                    return await self.like_engine.like_post(targets[0], account_id)
            
            elif action_type == 'retweet':
                targets = await self.targeting_engine.find_content_targets({'max_targets': 1, 'content_type': 'retweetable'})
                if targets:
                    return await self.retweet_engine.retweet_post(targets[0], account_id)
            
            elif action_type == 'comment':
                targets = await self.targeting_engine.find_content_targets({'max_targets': 1, 'content_type': 'commentable'})
                if targets:
                    return await self.comment_engine.comment_on_post(targets[0], account_id)
            
            return {'success': False, 'details': f'Не знайдено цілей для {action_type}'}
            
        except Exception as e:
            logger.error(f"Помилка виконання дії {action_type}: {e}")
            return {'success': False, 'details': str(e)}
    
    async def _execute_content_interaction(self, interaction_type: str, content: Dict, account_id: Optional[str]) -> Dict[str, Any]:
        """Виконання взаємодії з контентом"""
        try:
            if interaction_type == 'like':
                return await self.like_engine.like_post(content, account_id)
            elif interaction_type == 'retweet':
                return await self.retweet_engine.retweet_post(content, account_id)
            elif interaction_type == 'comment':
                return await self.comment_engine.comment_on_post(content, account_id)
            else:
                return {'success': False, 'details': f'Невідомий тип взаємодії: {interaction_type}'}
                
        except Exception as e:
            logger.error(f"Помилка взаємодії {interaction_type}: {e}")
            return {'success': False, 'details': str(e)}
    
    def _determine_interaction_types(self, content: Dict, strategy_config: Dict) -> List[str]:
        """Визначення типів взаємодій для контенту"""
        try:
            interactions = []
            
            # Базова логіка вибору взаємодій
            if strategy_config.get('enable_likes', True):
                interactions.append('like')
            
            if (strategy_config.get('enable_retweets', True) and 
                content.get('retweet_count', 0) > 0):
                interactions.append('retweet')
            
            if (strategy_config.get('enable_comments', False) and 
                random.random() < 0.3):  # 30% шанс коментарю
                interactions.append('comment')
            
            return interactions
            
        except Exception as e:
            logger.error(f"Помилка визначення типів взаємодій: {e}")
            return ['like']  # За замовчуванням тільки лайк
    
    async def _log_interaction(self, action_type: str, target: Dict, success: bool, account_id: Optional[str]):
        """Логування взаємодії в базу даних"""
        try:
            db = await get_database()
            
            interaction_data = {
                'account_id': account_id or 'default',
                'action_type': action_type,
                'target_id': target.get('id'),
                'target_username': target.get('username') or target.get('author', {}).get('username'),
                'success': success,
                'details': target
            }
            
            await db.log_interaction(interaction_data)
            
        except Exception as e:
            logger.error(f"Помилка логування взаємодії: {e}")
    
    async def _random_delay(self, min_delay: int = 30, max_delay: int = 120):
        """Випадкова затримка для імітації людської поведінки"""
        try:
            delay = random.randint(min_delay, max_delay)
            logger.debug(f"Затримка: {delay}с")
            await asyncio.sleep(delay)
            
        except Exception as e:
            logger.error(f"Помилка затримки: {e}")
    
    def _calculate_actions_per_hour(self) -> float:
        """Розрахунок кількості дій за годину"""
        try:
            session_duration = datetime.now() - self.session_stats['session_start']
            hours = session_duration.total_seconds() / 3600
            
            if hours == 0:
                return 0
            
            total_actions = (self.session_stats['follows'] + 
                           self.session_stats['likes'] + 
                           self.session_stats['retweets'] + 
                           self.session_stats['comments'])
            
            return total_actions / hours
            
        except Exception as e:
            logger.error(f"Помилка розрахунку дій за годину: {e}")
            return 0