# 🚀 Інструкція з налаштування Twitter Bot Advanced

## Передумови

- Python 3.9 або новіша версія
- Twitter Developer Account з API ключами
- Git для клонування репозиторію

## Крок 1: Клонування репозиторію

```bash
git clone https://github.com/your-username/twitter-bot-advanced.git
cd twitter-bot-advanced
```

## Крок 2: Встановлення залежностей

```bash
# Створення віртуального середовища
python -m venv venv

# Активація віртуального середовища
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Встановлення залежностей
pip install -r requirements.txt
```

## Крок 3: Налаштування змінних середовища

1. Скопіюйте файл прикладу:
```bash
cp env.example .env
```

2. Відредагуйте `.env` файл з вашими даними:

```env
# Twitter API Configuration
TWITTER_API_KEY=your_twitter_api_key_here
TWITTER_API_SECRET=your_twitter_api_secret_here
TWITTER_ACCESS_TOKEN=your_access_token_here
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret_here
TWITTER_BEARER_TOKEN=your_bearer_token_here

# Database Configuration
DATABASE_ENCRYPTION_KEY=your_32_character_encryption_key_here

# OpenAI Configuration (опціонально)
OPENAI_API_KEY=your_openai_api_key_here
```

## Крок 4: Отримання Twitter API ключів

1. Перейдіть на [Twitter Developer Portal](https://developer.twitter.com/)
2. Створіть новий проект або додаток
3. Отримайте наступні ключі:
   - API Key (Consumer Key)
   - API Secret Key (Consumer Secret)
   - Access Token
   - Access Token Secret
   - Bearer Token

## Крок 5: Налаштування конфігурації

Відредагуйте файли в папці `config/`:

### settings.json
```json
{
  "mode": "conservative",
  "daily_limits": {
    "follows": 25,
    "likes": 100,
    "retweets": 50,
    "comments": 25,
    "posts": 10
  }
}
```

## Крок 6: Запуск бота

```bash
# Перевірка налаштувань
python src/main.py --check-config

# Запуск бота
python src/main.py
```

## Крок 7: Моніторинг

Логи зберігаються в папці `logs/`:
- `main.log` - основні логи
- `errors.log` - помилки
- `interactions.log` - взаємодії з Twitter
- `security.log` - події безпеки

## Режими роботи

### Conservative (Рекомендований)
- Низька швидкість дій
- Високий рівень безпеки
- Мінімальний ризик блокування

### Aggressive
- Висока швидкість дій
- Більший ризик блокування
- Швидший ріст

### Engagement
- Фокус на взаємодії з контентом
- Менше підписок, більше лайків/коментарів

## Безпека

⚠️ **Важливо:**
- Завжди використовуйте проксі в продакшені
- Не перевищуйте ліміти Twitter API
- Регулярно робіть резервні копії
- Моніторьте стан акаунта

## Усунення неполадок

### Помилка автентифікації
- Перевірте правильність API ключів
- Переконайтесь що токени не прострочені
- Перевірте права доступу в Twitter Developer Portal

### Помилки rate limit
- Зменшіть ліміти в конфігурації
- Збільшіть затримки між діями
- Використайте режим "conservative"

### Проблеми з базою даних
- Перевірте права доступу до папки `data/`
- Переконайтесь що ключ шифрування правильний

## Підтримка

- GitHub Issues: [Повідомити про помилку](https://github.com/your-username/twitter-bot-advanced/issues)
- Email: support@example.com
- Telegram: @TwitterBotSupport