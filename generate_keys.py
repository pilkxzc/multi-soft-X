#!/usr/bin/env python3
"""
Generate Encryption Key for Twitter Bot Advanced
Генерація ключа шифрування для Twitter Bot Advanced
"""

import secrets
import string

def generate_encryption_key(length: int = 32) -> str:
    """Генерація безпечного ключа шифрування"""
    # Використовуємо alphanumeric символи для надійності
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

def main():
    print("🔐 Генератор ключів шифрування для Twitter Bot Advanced")
    print("=" * 55)
    
    # Генерація ключа для бази даних
    db_key = generate_encryption_key(32)
    print(f"📊 Ключ для бази даних (DATABASE_ENCRYPTION_KEY):")
    print(f"   {db_key}")
    print()
    
    # Генерація загального секретного ключа
    secret_key = generate_encryption_key(64)
    print(f"🔑 Загальний секретний ключ (SECRET_KEY):")
    print(f"   {secret_key}")
    print()
    
    print("💾 Додайте ці ключі до вашого .env файлу:")
    print(f"DATABASE_ENCRYPTION_KEY={db_key}")
    print(f"SECRET_KEY={secret_key}")
    print()
    print("⚠️  Зберігайте ці ключі в безпеці! Не діліться ними з нікими.")

if __name__ == "__main__":
    main()
