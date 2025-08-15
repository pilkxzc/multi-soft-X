# 🚜 X FARM - ГОТОВА ДО ВИКОРИСТАННЯ!

## ✅ СТАТУС: СИСТЕМА ПОВНІСТЮ НАЛАШТОВАНА

X Farm успішно створена та готова до накручування лайків, ретвітів, підписок та переглядів!

## 🎯 ЩО ЗАРАЗ ПОТРІБНО ЗРОБИТИ

### 1. Отримайте реальні токени з X.com

1. **Відкрийте X.com у браузері**
2. **Увійдіть в акаунт**, який хочете використовувати
3. **Натисніть F12** для відкриття Developer Tools
4. **Перейдіть на вкладку Network**
5. **Оновіть сторінку або зробіть будь-яку дію** (лайк, коментар)
6. **Знайдіть запит до x.com** у списку Network
7. **Клікніть на запит** та знайдіть у Headers:
   - `authorization: Bearer AAAAAAAAAAAAAxxxxxxx` ← це **auth_token**
   - `x-csrf-token: abcd1234xxxxxxx` ← це **ct0**

### 2. Створіть акаунт

**Варіант А - Інтерактивно:**
```bash
cd x_farm
python token_helper.py
# Оберіть "1" - Створити новий акаунт
# Введіть реальні токени
```

**Варіант Б - Вручну:**
```bash
# Відредагуйте файл accounts/example_account.json
# Замініть YOUR_AUTH_TOKEN_HERE та YOUR_CT0_TOKEN_HERE
# Змініть "active": false на "active": true
```

### 3. Налаштуйте проксі (рекомендовано)

Для кожного акаунта додайте унікальний проксі:
```json
"proxy": {
    "http": "http://username:password@proxy_host:port",
    "https": "http://username:password@proxy_host:port"
}
```

### 4. Запустіть ферму

```bash
cd x_farm
python x_farm.py
```

## 🚀 ПРИКЛАД РОБОЧОГО АКАУНТА

```json
{
    "name": "my_account",
    "auth_token": "Bearer AAAAAAAAAAAAAAAAAAAAAMLheAAAAAAA0%2BuSeid%2BULvshlfiUYkqupbdm%2BcWrw%3DPPxLNYhfWYFn5Nts38Pu3Jsi4s8VAO0hKfUWGNFfACF3BZJhU",
    "ct0": "a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0",
    "proxy": {
        "http": "http://user123:pass456@proxy.example.com:8080",
        "https": "http://user123:pass456@proxy.example.com:8080"
    },
    "settings": {
        "active": true,
        "max_actions_per_hour": 30
    }
}
```

## 📊 МОЖЛИВОСТІ ФЕРМИ

- **👍 Лайки твітів** - автоматичне лайкання
- **🔄 Ретвіти** - автоматичні ретвіти
- **👥 Підписки** - підписка на користувачів
- **👀 Перегляди** - накручування переглядів
- **🔍 Фарм за хештегами** - пошук та накручування
- **🛡️ Безпека** - випадкові затримки, проксі, rate limiting

## 🛠️ ШВИДКІ КОМАНДИ

```bash
# Інтерактивне створення акаунта
python token_helper.py

# Виправити проблеми
python fix_accounts.py

# Тест системи
python test_farm.py

# Запуск ферми
python x_farm.py
```

## ⚠️ ВАЖЛИВО

1. **Використовуйте тільки власні акаунти**
2. **Обов'язково налаштуйте проксі** для безпеки
3. **Не перевищуйте ліміти** (30 дій на годину за замовчуванням)
4. **Регулярно оновлюйте токени** (вони можуть застаріти)

## 🎯 ГОТОВО!

Після додавання реальних токенів ваша X Farm буде готова накручувати лайки, ретвіти та інші дії на X (Twitter)!

---

**X Farm - професійна накрутка через requests бібліотеку! 🚀**
