# 💡 Приклади використання Twitter Bot Advanced

## Базове використання

### Запуск бота з консервативними налаштуваннями

```python
import asyncio
from src.main import TwitterBot

async def main():
    bot = TwitterBot()
    await bot.start()

if __name__ == "__main__":
    asyncio.run(main())
```

### Налаштування конфігурації перед запуском

```python
from src.utils.config import config_manager

async def setup_bot():
    # Встановлення консервативних лімітів
    await config_manager.set_setting('daily_limits.follows', 15)
    await config_manager.set_setting('daily_limits.likes', 50)
    await config_manager.set_setting('mode', 'conservative')
    
    print("Конфігурація налаштована")

asyncio.run(setup_bot())
```

## Робота з підписками

### Автоматичні підписки з фільтрацією

```python
from src.interactions.follow_engine import FollowEngine
from src.interactions.targeting import TargetingEngine

async def smart_following():
    follow_engine = FollowEngine()
    targeting_engine = TargetingEngine()
    
    # Пошук цілей для підписки
    targets = await targeting_engine.find_follow_targets({
        'max_targets': 10,
        'use_hashtags': True,
        'hashtags': ['#startup', '#tech', '#innovation']
    })
    
    # Підписка на кожну ціль
    for target in targets:
        result = await follow_engine.follow_user(target)
        if result['success']:
            print(f"✅ Підписались на @{target['username']}")
        else:
            print(f"❌ Помилка підписки: {result['details']}")
        
        # Затримка між підписками
        await asyncio.sleep(60)

asyncio.run(smart_following())
```

### Очищення неактивних підписок

```python
async def cleanup_follows():
    follow_engine = FollowEngine()
    
    # Відписка від тих хто не підписався у відповідь за тиждень
    results = await follow_engine.cleanup_old_follows(days_threshold=7)
    
    print(f"Відписались від {results['unfollowed']} користувачів")
    print(f"Залишили {results['kept']} взаємних підписок")

asyncio.run(cleanup_follows())
```

## Взаємодія з контентом

### Автоматичні лайки з фільтрацією якості

```python
from src.interactions.like_engine import LikeEngine
from src.interactions.targeting import TargetingEngine

async def quality_liking():
    like_engine = LikeEngine()
    targeting_engine = TargetingEngine()
    
    # Пошук якісного контенту
    posts = await targeting_engine.find_content_targets({
        'max_targets': 20,
        'min_likes': 5,
        'max_age_hours': 12,
        'avoid_spam': True
    })
    
    liked_count = 0
    for post in posts:
        result = await like_engine.like_post(post)
        if result['success']:
            liked_count += 1
            print(f"❤️ Лайкнули пост від @{post['author']['username']}")
        
        # Затримка між лайками
        await asyncio.sleep(30)
    
    print(f"Всього лайкнули {liked_count} постів")

asyncio.run(quality_liking())
```

### Розумні коментарі

```python
from src.interactions.comment_engine import CommentEngine

async def smart_commenting():
    comment_engine = CommentEngine()
    
    # Пост для коментування
    post = {
        'id': '1234567890',
        'text': 'Цікаві думки про майбутнє технологій!',
        'author': {'username': 'tech_guru'}
    }
    
    result = await comment_engine.comment_on_post(post)
    if result['success']:
        print(f"💬 Прокоментували: {result['comment_text']}")

asyncio.run(smart_commenting())
```

## Управління контентом

### Планування постів

```python
from src.content.content_manager import ContentManager
from src.utils.database import get_database
from datetime import datetime, timedelta

async def schedule_posts():
    db = await get_database()
    
    # Створення запланованого поста
    content_data = {
        'account_id': 'my_account',
        'content_type': 'tweet',
        'content_text': 'Цікавий факт про технології! #tech #innovation',
        'hashtags': ['#tech', '#innovation'],
        'scheduled_time': (datetime.now() + timedelta(hours=2)).isoformat(),
        'status': 'scheduled'
    }
    
    content_id = await db.save_content(content_data)
    print(f"Пост заплановано з ID: {content_id}")

asyncio.run(schedule_posts())
```

### Обробка запланованого контенту

```python
async def process_content():
    content_manager = ContentManager()
    
    # Обробка всього запланованого контенту
    results = await content_manager.process_scheduled_content()
    
    print(f"Опубліковано {results['posted']} постів")
    if results['errors'] > 0:
        print(f"Помилок: {results['errors']}")

asyncio.run(process_content())
```

## Моніторинг та аналітика

### Статистика взаємодій

```python
from src.interactions.interaction_manager import InteractionManager

async def get_stats():
    manager = InteractionManager()
    
    # Статистика поточної сесії
    stats = await manager.get_session_stats()
    
    print("📊 Статистика сесії:")
    print(f"Підписки: {stats['follows']}")
    print(f"Лайки: {stats['likes']}")
    print(f"Ретвіти: {stats['retweets']}")
    print(f"Коментарі: {stats['comments']}")
    print(f"Помилки: {stats['errors']}")
    print(f"Дій за годину: {stats['actions_per_hour']:.1f}")

asyncio.run(get_stats())
```

### Моніторинг rate limits

```python
from src.utils.rate_limiter import rate_limiter

async def check_limits():
    stats = await rate_limiter.get_stats()
    
    for action, data in stats.items():
        print(f"{action}:")
        print(f"  За годину: {data['requests_last_hour']}")
        print(f"  За хвилину: {data['requests_last_minute']}")
        print(f"  Заблоковано: {data['is_blocked']}")

asyncio.run(check_limits())
```

## Безпека та налаштування

### Перевірка стану акаунта

```python
from src.account.account_manager import AccountManager

async def health_check():
    account_manager = AccountManager()
    
    health = await account_manager.check_account_health()
    
    if health['healthy']:
        print("✅ Акаунт в нормальному стані")
    else:
        print(f"⚠️ Проблеми з акаунтом: {health['details']}")

asyncio.run(health_check())
```

### Налаштування проксі

```python
from src.utils.proxy_manager import proxy_manager

async def setup_proxies():
    # Додавання проксі
    proxy_url = "http://username:password@proxy-server.com:8080"
    success = await proxy_manager.add_proxy(proxy_url)
    
    if success:
        print("✅ Проксі додано")
    
    # Тестування всіх проксі
    results = await proxy_manager.test_all_proxies()
    print(f"Працюючих проксі: {results['working']}/{results['total']}")

asyncio.run(setup_proxies())
```

## Автоматизовані стратегії

### Стратегія органічного росту

```python
async def organic_growth_strategy():
    manager = InteractionManager()
    
    # Налаштування стратегії
    strategy_config = {
        'max_follows_per_session': 5,
        'max_interactions_per_session': 15,
        'enable_likes': True,
        'enable_retweets': False,
        'enable_comments': True,
        'focus_on_engagement': True
    }
    
    # Виконання стратегії підписок
    follow_results = await manager.follow_strategy(strategy_config)
    print(f"Нових підписок: {follow_results['followed']}")
    
    # Взаємодія з контентом
    engagement_results = await manager.engagement_strategy(strategy_config)
    print(f"Лайків: {engagement_results['likes']}")
    print(f"Коментарів: {engagement_results['comments']}")

asyncio.run(organic_growth_strategy())
```

### Стратегія на основі конкурентів

```python
async def competitor_strategy():
    # Налаштування для аналізу конкурентів
    targeting_config = {
        'competitors': ['@competitor1', '@competitor2'],
        'analyze_followers': True,
        'max_targets': 20,
        'min_followers': 100,
        'max_followers': 5000
    }
    
    follow_engine = FollowEngine()
    suggestions = await follow_engine.get_follow_suggestions(targeting_config)
    
    print(f"Знайдено {len(suggestions)} потенційних підписок")
    
    # Підписка на найкращі цілі
    for suggestion in suggestions[:10]:
        result = await follow_engine.follow_user(suggestion)
        if result['success']:
            print(f"✅ Підписались на @{suggestion['username']}")
        
        await asyncio.sleep(120)  # 2 хвилини між підписками

asyncio.run(competitor_strategy())
```

## Обробка помилок

### Надійне виконання дій з повторними спробами

```python
async def robust_action(action_func, max_retries=3):
    for attempt in range(max_retries):
        try:
            result = await action_func()
            if result['success']:
                return result
            else:
                print(f"Спроба {attempt + 1} невдала: {result['details']}")
        except Exception as e:
            print(f"Помилка в спробі {attempt + 1}: {e}")
        
        if attempt < max_retries - 1:
            await asyncio.sleep(60 * (attempt + 1))  # Експоненційна затримка
    
    return {'success': False, 'details': 'Всі спроби вичерпано'}

# Використання
async def safe_follow(target):
    follow_engine = FollowEngine()
    
    async def follow_action():
        return await follow_engine.follow_user(target)
    
    result = await robust_action(follow_action)
    return result
```

### Graceful shutdown

```python
import signal
from src.main import TwitterBot

class GracefulBot:
    def __init__(self):
        self.bot = TwitterBot()
        self.running = True
    
    def signal_handler(self, signum, frame):
        print(f"Отримано сигнал {signum}, зупиняємо бота...")
        self.running = False
        asyncio.create_task(self.bot.stop())
    
    async def run(self):
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        try:
            await self.bot.start()
        except KeyboardInterrupt:
            print("Бот зупинено користувачем")
        finally:
            await self.bot.stop()

# Запуск
graceful_bot = GracefulBot()
asyncio.run(graceful_bot.run())
```

## Інтеграція з зовнішніми сервісами

### Telegram сповіщення

```python
import telegram

async def send_telegram_notification(message):
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    if bot_token and chat_id:
        bot = telegram.Bot(token=bot_token)
        await bot.send_message(chat_id=chat_id, text=message)

# Використання в коді бота
async def notify_milestone():
    stats = await manager.get_session_stats()
    if stats['follows'] >= 10:
        await send_telegram_notification(
            f"🎉 Досягнуто 10 підписок! Загалом дій: {stats['follows'] + stats['likes']}"
        )
```

Ці приклади демонструють основні можливості Twitter Bot Advanced та показують як налаштувати різні стратегії автоматизації для безпечного та ефективного росту в Twitter.