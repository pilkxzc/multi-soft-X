# 🐦 Налаштування Twitter API

## Крок 1: Отримання API ключів

1. Перейдіть на [Twitter Developer Portal](https://developer.twitter.com)
2. Увійдіть в свій обліковий запис Twitter
3. Створіть новий проект або додаток (App)
4. Отримайте наступні ключі:
   - **API Key** (Consumer Key)
   - **API Secret** (Consumer Secret)
   - **Access Token**
   - **Access Token Secret**
   - **Bearer Token**

## Крок 2: Налаштування .env файлу

1. Скопіюйте файл `env.example` як `.env`:
   ```bash
   cp env.example .env
   ```

2. Відредагуйте `.env` файл і замініть placeholder значення:
   ```env
   # Twitter API Configuration
   TWITTER_API_KEY=ваш_api_key_тут
   TWITTER_API_SECRET=ваш_api_secret_тут
   TWITTER_ACCESS_TOKEN=ваш_access_token_тут
   TWITTER_ACCESS_TOKEN_SECRET=ваш_access_token_secret_тут
   TWITTER_BEARER_TOKEN=ваш_bearer_token_тут

   # Database Configuration
   DATABASE_ENCRYPTION_KEY=ваш_32_символьний_ключ_шифрування
   ```

## Крок 3: Генерація ключа шифрування

Для `DATABASE_ENCRYPTION_KEY` потрібен 32-символьний ключ. Можете згенерувати його:

```python
import secrets
key = secrets.token_urlsafe(32)[:32]
print(f"DATABASE_ENCRYPTION_KEY={key}")
```

## Крок 4: Перевірка налаштувань

Запустіть діагностику:
```bash
python run.py --diagnose
```

Якщо все налаштовано правильно, ви побачите:
- ✅ Конфігурація: ПРОЙДЕНО
- ✅ Twitter API: ПРОЙДЕНО
- ✅ База даних: ПРОЙДЕНО

## Проблеми та рішення

### 401 Unauthorized
- Перевірте правильність API ключів
- Переконайтеся, що токени не прострочені
- Перевірте права доступу вашого додатка

### Consumer key must be string
- Переконайтеся, що всі ключі заповнені в .env файлі
- Видаліть пробіли перед та після ключів

### Database errors
- Переконайтеся, що папка `data/` існує
- Перевірте права доступу до файлової системи
