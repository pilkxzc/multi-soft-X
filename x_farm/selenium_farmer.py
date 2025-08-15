#!/usr/bin/env python3
"""
Альтернативний метод лайків через Selenium (більш надійний)
"""

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

import time
import json
import os

class SeleniumXFarmer:
    def __init__(self, account_data):
        if not SELENIUM_AVAILABLE:
            raise ImportError("Selenium не встановлено. Встановіть: pip install selenium")
            
        self.account_data = account_data
        self.driver = None
        
    def setup_driver(self):
        """Налаштування браузера"""
        options = Options()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        # Можна додати headless для роботи без GUI
        # options.add_argument('--headless')
        
        self.driver = webdriver.Chrome(options=options)
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
    def login_with_cookies(self):
        """Логін через cookies"""
        if not self.driver:
            self.setup_driver()
            
        # Спочатку відкриваємо x.com
        self.driver.get("https://x.com")
        time.sleep(3)
        
        # Додаємо cookies
        cookies = [
            {"name": "auth_token", "value": self.account_data['auth_token'], "domain": ".x.com"},
            {"name": "ct0", "value": self.account_data['ct0'], "domain": ".x.com"},
        ]
        
        for cookie in cookies:
            try:
                self.driver.add_cookie(cookie)
            except Exception as e:
                print(f"⚠️ Помилка додавання cookie {cookie['name']}: {e}")
        
        # Оновлюємо сторінку
        self.driver.refresh()
        time.sleep(5)
        
        # Перевіряємо чи залогінені
        try:
            # Шукаємо елементи які є тільки для авторизованих користувачів
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[@data-testid='SideNav_AccountSwitcher_Button']"))
            )
            print("✅ Успішно авторизовані")
            return True
        except:
            print("❌ Не вдалося авторизуватися")
            return False
    
    def like_tweet_by_url(self, tweet_url):
        """Лайкнути твіт за URL"""
        if not self.driver:
            if not self.login_with_cookies():
                return False
                
        print(f"🔗 Відкриваю твіт: {tweet_url}")
        self.driver.get(tweet_url)
        time.sleep(3)
        
        try:
            # Шукаємо кнопку лайку
            like_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//div[@data-testid='like']"))
            )
            
            # Перевіряємо чи вже лайкнуто
            if "red" in like_button.get_attribute("style") or "rgb(249, 24, 128)" in like_button.get_attribute("style"):
                print("ℹ️ Твіт вже лайкнуто")
                return True
            
            # Клікаємо лайк
            like_button.click()
            time.sleep(2)
            
            print("✅ Лайк поставлено успішно!")
            return True
            
        except Exception as e:
            print(f"❌ Помилка лайку: {e}")
            return False
    
    def close(self):
        """Закрити браузер"""
        if self.driver:
            self.driver.quit()

def test_selenium_like():
    """Тест лайків через Selenium"""
    if not SELENIUM_AVAILABLE:
        print("❌ Selenium не встановлено")
        print("💡 Встановіть: pip install selenium")
        print("💡 Також потрібен ChromeDriver")
        return
        
    # Завантажуємо акаунт
    accounts_dir = "data/accounts"
    accounts = [f for f in os.listdir(accounts_dir) if f.endswith('.json')]
    if not accounts:
        print("❌ Акаунти не знайдені")
        return
        
    account_file = os.path.join(accounts_dir, accounts[0])
    with open(account_file, 'r', encoding='utf-8') as f:
        account_data = json.load(f)
    
    farmer = SeleniumXFarmer(account_data)
    
    try:
        tweet_url = input("🔗 Введіть URL твіта: ").strip()
        if not tweet_url:
            tweet_url = "https://x.com/megymin_xz/status/1955765507778601006"
            
        farmer.like_tweet_by_url(tweet_url)
        
    finally:
        farmer.close()

if __name__ == "__main__":
    test_selenium_like()
