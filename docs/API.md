# 📚 Twitter Bot Advanced API Documentation

## Основні класи та модулі

### TwitterAuth
Клас для управління автентифікацією Twitter API.

```python
from src.auth.twitter_auth import twitter_auth

# Автентифікація
await twitter_auth.authenticate_hybrid()

# Перевірка статусу
if twitter_auth.is_authenticated():
    print("Автентифікація успішна")

# Отримання API клієнта
api_v1 = twitter_auth.get_api_client("v1")
api_v2 = twitter_auth.get_api_client("v2")
```

### InteractionManager
Головний контролер для всіх взаємодій з Twitter.

```python
from src.interactions.interaction_manager import InteractionManager

manager = InteractionManager()

# Випадкові взаємодії
results = await manager.execute_random_interactions()

# Стратегія підписок
follow_results = await manager.follow_strategy({
    'max_follows_per_session': 10,
    'use_hashtags': True
})

# Стратегія взаємодій
engagement_results = await manager.engagement_strategy({
    'max_interactions_per_session': 20,
    'enable_likes': True,
    'enable_retweets': True,
    'enable_comments': False
})
```

### FollowEngine
Двигун для управління підписками.

```python
from src.interactions.follow_engine import FollowEngine

follow_engine = FollowEngine()

# Підписка на користувача
target = {'username': 'example_user', 'id': '12345'}
result = await follow_engine.follow_user(target)

# Відписка
result = await follow_engine.unfollow_user(target)

# Перевірка взаємної підписки
follow_back = await follow_engine.check_follow_back(target)

# Очищення старих підписок
cleanup_results = await follow_engine.cleanup_old_follows(days_threshold=7)
```

### LikeEngine
Двигун для управління лайками.

```python
from src.interactions.like_engine import LikeEngine

like_engine = LikeEngine()

# Лайк поста
post = {'id': '1234567890', 'text': 'Example tweet'}
result = await like_engine.like_post(post)

# Видалення лайка
result = await like_engine.unlike_post(post)

# Очищення старих лайків
cleanup_results = await like_engine.cleanup_old_likes(days_threshold=30)
```

### ContentManager
Менеджер для управління контентом.

```python
from src.content.content_manager import ContentManager

content_manager = ContentManager()

# Обробка запланованого контенту
results = await content_manager.process_scheduled_content()
```

### RateLimiter
Система обмеження швидкості запитів.

```python
from src.utils.rate_limiter import rate_limiter

# Перевірка можливості виконання дії
can_proceed, wait_time = await rate_limiter.can_make_request('follow')

# Очікування якщо потрібно
await rate_limiter.wait_if_needed('follow')

# Запис виконаної дії
await rate_limiter.record_request('follow', success=True)

# Статистика
stats = await rate_limiter.get_stats()
```

### ConfigManager
Менеджер конфігурацій.

```python
from src.utils.config import config_manager

# Завантаження конфігурації
config = await config_manager.load_config('settings')

# Отримання окремого налаштування
value = await config_manager.get_setting('daily_limits.follows', default=25)

# Встановлення налаштування
await config_manager.set_setting('daily_limits.follows', 30)

# Збереження конфігурації
await config_manager.save_config('settings', config)
```

### DatabaseManager
Менеджер бази даних.

```python
from src.utils.database import get_database

db = await get_database()

# Створення акаунта
account_data = {
    'id': 'account_1',
    'username': 'example_user',
    'tokens': {'access_token': 'token'},
    'status': 'active'
}
await db.create_account(account_data)

# Отримання акаунта
account = await db.get_account('account_1')

# Логування взаємодії
interaction = {
    'account_id': 'account_1',
    'action_type': 'follow',
    'target_username': 'target_user',
    'success': True
}
await db.log_interaction(interaction)

# Оновлення статистики
stats = {
    'follows_count': 1,
    'likes_count': 5,
    'followers_gained': 2
}
await db.update_daily_stats('account_1', stats)
```

## Утиліти

### Валідатори

```python
from src.utils.validators import (
    validate_email,
    validate_twitter_username,
    validate_hashtag,
    DataValidator
)

# Валідація email
is_valid = validate_email('user@example.com')

# Валідація username
is_valid = validate_twitter_username('example_user')

# Валідація хештега
is_valid = validate_hashtag('#example')

# Детальна валідація пароля
validator = DataValidator()
result = validator.validate_password('MyPassword123!')
print(result['valid'])  # True/False
print(result['score'])  # 0-5
print(result['issues'])  # List of issues
```

### Шифрування

```python
from src.utils.encryption import encrypt_data, decrypt_data

# Шифрування даних
data = {'username': 'user', 'password': 'pass'}
encrypted = encrypt_data(data)

# Дешифрування
decrypted = decrypt_data(encrypted)
```

### Логування

```python
from src.utils.logger import get_logger, get_bot_logger

# Звичайний логгер
logger = get_logger(__name__)
logger.info('Інформаційне повідомлення')

# Спеціальний логгер для бота
bot_logger = get_bot_logger(__name__)

# Логування взаємодії
bot_logger.log_interaction('follow', '@user', True, 'Успішна підписка')

# Логування події безпеки
bot_logger.log_security_event('rate_limit', 'Перевищено ліміт', 'WARNING')

# Логування API виклику
bot_logger.log_api_call('/users/show', 'GET', 200, 150.5)
```

## Конфігурація

### Структура конфігураційних файлів

#### settings.json
```json
{
  "mode": "conservative|aggressive|engagement",
  "daily_limits": {
    "follows": 25,
    "likes": 100,
    "retweets": 50,
    "comments": 25,
    "posts": 10
  },
  "rate_limiting": {
    "enabled": true,
    "actions_per_hour": 100,
    "actions_per_minute": 5
  },
  "safety": {
    "human_behavior": true,
    "random_delays": true,
    "proxy_rotation": true
  }
}
```

#### targeting_rules.json
```json
{
  "follow_criteria": {
    "min_followers": 100,
    "max_followers": 10000,
    "min_tweets": 10,
    "account_age_days": 30
  },
  "engagement_criteria": {
    "min_likes": 1,
    "max_age_hours": 24,
    "avoid_spam": true
  }
}
```

## Події та обробники помилок

### Обробка помилок Twitter API

```python
try:
    result = await follow_engine.follow_user(target)
    if not result['success']:
        error_details = result['details']
        if 'already requested' in error_details:
            # Обробка запиту що вже відправлений
            pass
        elif 'blocked' in error_details:
            # Користувач заблокував
            pass
except Exception as e:
    logger.error(f'Критична помилка: {e}')
```

### Моніторинг rate limits

```python
# Перевірка перед виконанням дії
can_proceed, wait_time = await rate_limiter.can_make_request('follow')
if not can_proceed:
    logger.info(f'Rate limit: очікування {wait_time} секунд')
    await asyncio.sleep(wait_time)
```

## Розширення функціональності

### Створення власного engine

```python
from src.utils.logger import get_logger
from src.auth.twitter_auth import twitter_auth

class CustomEngine:
    def __init__(self):
        self.logger = get_logger(__name__)
    
    async def custom_action(self, target):
        try:
            api_client = twitter_auth.get_api_client("v1")
            # Ваша логіка
            return {'success': True, 'details': 'Дія виконана'}
        except Exception as e:
            self.logger.error(f'Помилка: {e}')
            return {'success': False, 'details': str(e)}
```

### Додавання нових валідаторів

```python
from src.utils.validators import DataValidator

class CustomValidator(DataValidator):
    @staticmethod
    def validate_custom_field(value):
        # Ваша логіка валідації
        return True
```