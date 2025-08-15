# 🚜 X Farm - Автоматизація Накручування в X (Twitter)

Повноцінна система автоматизації лайків, ретвітів, підписок та переглядів в X (Twitter) через `requests` бібліотеку.

## 🎯 Можливості

- **Багатоакаунтова робота** - Необмежена кількість акаунтів
- **Проксі підтримка** - Унікальний проксі для кожного акаунта  
- **Повний функціонал**:
  - 👍 Лайки твітів
  - 🔄 Ретвіти
  - 👥 Підписки на користувачів
  - 👀 Перегляди твітів
  - 🔍 Пошук та накручування за хештегами
- **Безпека**:
  - Випадкові затримки
  - Імітація людської поведінки
  - Розподіл навантаження між акаунтами
  - Автоматичне rate limiting

## 📦 Швидкий старт

### 1. Встановлення залежностей
```bash
pip install -r requirements.txt
```

### 2. Налаштування акаунтів

Створіть файл акаунта в папці `accounts/`:

```json
{
    "name": "account1",
    "auth_token": "YOUR_AUTH_TOKEN",
    "ct0": "YOUR_CT0_TOKEN", 
    "proxy": {
        "http": "http://user:pass@proxy:port",
        "https": "http://user:pass@proxy:port"
    },
    "settings": {
        "active": true,
        "max_actions_per_hour": 30,
        "delays": {
            "min": 10,
            "max": 30
        }
    }
}
```

### 3. Запуск

```bash
python x_farm.py
```

## 🔧 Конфігурація

### config/farm_config.json
```json
{
    "farm_settings": {
        "cycles_count": 10,
        "cycle_delay": 300,
        "actions_per_cycle": 5,
        "max_tweets_per_search": 20
    },
    "safety": {
        "min_delay_between_actions": 5,
        "max_delay_between_actions": 15,
        "rate_limit_pause": 900
    },
    "targets": {
        "hashtags": ["#crypto", "#nft"],
        "users_to_follow": ["@username1", "@username2"]
    }
}
```

## 🛠️ Отримання токенів

1. Відкрийте X.com у браузері
2. Увійдіть в акаунт
3. Відкрийте Developer Tools (F12)
4. Перейдіть на вкладку Network
5. Знайдіть будь-який запит до twitter.com
6. В Headers знайдіть:
   - `authorization: Bearer ...` (це auth_token)
   - `x-csrf-token: ...` (це ct0)

## 📊 Режими роботи

### Автоматичний фарм
```bash
python x_farm.py
# Оберіть "1" - Авто фарм
```

### Ручне тестування
```bash
python demo.py  # Швидке демо з реальними токенами
python test_farm.py  # Тест системи
```

### Кастомний фарм
```python
from x_farm import XFarm

farm = XFarm()

# Лайкнути конкретний твіт
farm.like_tweet("1234567890")

# Фарм за хештегом
farm.farm_by_hashtag("#crypto", actions=10)

# Підписатися на користувача
farm.follow_user("username")
```

## 📁 Структура проекту

```
x_farm/
├── x_api.py           # Основний API клієнт
├── account_manager.py # Управління акаунтами
├── x_farm.py         # Головна логіка ферми
├── demo.py           # Швидке демо
├── test_farm.py      # Тести системи
├── requirements.txt  # Залежності
├── accounts/         # Файли акаунтів (.json)
├── config/          # Конфігурації ферми
└── logs/            # Логи роботи
```

## 🔒 Безпека

- **Проксі**: Обов'язково використовуйте унікальні проксі для кожного акаунта
- **Затримки**: Не зменшуйте мінімальні затримки між діями
- **Rate Limiting**: Система автоматично контролює ліміти запитів
- **Розподіл**: Дії розподіляються між усіма активними акаунтами

## 📈 Моніторинг

Логи зберігаються в папці `logs/`:
- `x_farm_YYYYMMDD.log` - Основні логи ферми
- Статистика в реальному часі в консолі

## ⚠️ Важливо

- Використовуйте тільки власні акаунти
- Дотримуйтесь правил X.com
- Не перевищуйте ліміти активності
- Регулярно оновлюйте токени

## 🚀 Приклади використання

### Базовий фарм лайків
```python
# Лайки за хештегом
farm.farm_by_hashtag("#bitcoin", actions=50)
```

### Комплексний фарм
```python
# Лайки + ретвіти + підписки
farm.comprehensive_farm(
    hashtags=["#crypto", "#web3"], 
    likes=30, 
    retweets=10, 
    follows=5
)
```

### Фарм конкретних твітів
```python
tweet_ids = ["1234567890", "0987654321"]
for tweet_id in tweet_ids:
    farm.like_tweet(tweet_id)
    farm.retweet(tweet_id)
```

---

## 📞 Підтримка

Для питань та підтримки створіть issue в репозиторії.

**X Farm - професійна накрутка з максимальною безпекою! 🚀**
