#!/usr/bin/env python3
"""
Автоматичне витягування X API заголовків через браузер
"""
import os
import json
import time
import requests
from datetime import datetime
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

class APIHeaderExtractor:
    """Автоматичне витягування API заголовків"""
    
    def __init__(self):
        self.captured_requests = []
        self.server_thread = None
        self.driver = None
        
    def setup_proxy_server(self):
        """Налаштування проксі сервера для перехоплення запитів"""
        
        class ProxyHandler(BaseHTTPRequestHandler):
            def do_POST(self):
                # Перехоплення POST запитів
                if 'CreateTweet' in self.path:
                    # Читання заголовків
                    headers = dict(self.headers)
                    
                    # Читання тіла запиту
                    content_length = int(self.headers.get('Content-Length', 0))
                    post_data = self.rfile.read(content_length)
                    
                    # Збереження даних
                    request_data = {
                        'url': self.path,
                        'headers': headers,
                        'payload': post_data.decode('utf-8') if post_data else ''
                    }
                    
                    self.server.extractor.captured_requests.append(request_data)
                    print(f"🎯 Перехоплено CreateTweet запит: {self.path}")
                
                # Переадресація запиту до X
                self.proxy_request()
            
            def proxy_request(self):
                # Простий проксі до X.com
                self.send_response(200)
                self.end_headers()
        
        # Запуск сервера в окремому потоці
        server = HTTPServer(('localhost', 8888), ProxyHandler)
        server.extractor = self
        
        self.server_thread = threading.Thread(target=server.serve_forever)
        self.server_thread.daemon = True
        self.server_thread.start()
        
        print("🔧 Проксі сервер запущено на localhost:8888")
        
    def setup_browser(self):
        """Налаштування браузера з перехопленням мережевих запитів"""
        
        chrome_options = Options()
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        
        # Налаштування для витягування cookies
        prefs = {
            "profile.default_content_settings.popups": 0,
            "profile.default_content_settings.cookies": 1
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        # Встановлення cookies з .env
        load_dotenv()
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✅ Браузер запущено")
            
            # Перехід на X.com
            self.driver.get("https://x.com")
            
            # Встановлення cookies
            self.set_cookies_in_browser()
            
            return True
            
        except Exception as e:
            print(f"❌ Помилка запуску браузера: {e}")
            print("💡 Встановіть ChromeDriver: https://chromedriver.chromium.org/")
            return False
    
    def set_cookies_in_browser(self):
        """Встановлення cookies в браузері"""
        
        load_dotenv()
        
        cookies_to_set = {
            'ct0': os.getenv('TWITTER_CT0'),
            'auth_token': os.getenv('TWITTER_AUTH_TOKEN'),
            'personalization_id': os.getenv('TWITTER_PERSONALIZATION_ID'),
            'guest_id': os.getenv('TWITTER_GUEST_ID'),
            'twid': os.getenv('TWITTER_TWID'),
        }
        
        for name, value in cookies_to_set.items():
            if value:
                try:
                    self.driver.add_cookie({
                        'name': name,
                        'value': value,
                        'domain': '.x.com'
                    })
                except:
                    pass  # Деякі cookies можуть не встановитися
        
        print("🍪 Cookies встановлено")
        
        # Оновлення сторінки для застосування cookies
        self.driver.refresh()
        time.sleep(3)
    
    def capture_network_requests(self):
        """Перехоплення мережевих запитів через JavaScript"""
        
        # Ін'єкція JavaScript для перехоплення fetch запитів
        intercept_script = """
        // Збереження оригінального fetch
        const originalFetch = window.fetch;
        window.capturedRequests = [];
        
        // Перевизначення fetch
        window.fetch = function(...args) {
            const [url, options] = args;
            
            // Перехоплення CreateTweet запитів
            if (url.includes('CreateTweet')) {
                const requestData = {
                    url: url,
                    method: options?.method || 'GET',
                    headers: options?.headers || {},
                    body: options?.body || null
                };
                
                window.capturedRequests.push(requestData);
                console.log('🎯 Перехоплено CreateTweet:', requestData);
            }
            
            // Виконання оригінального запиту
            return originalFetch.apply(this, args);
        };
        
        console.log('🔧 Перехоплення мережевих запитів активовано');
        """
        
        self.driver.execute_script(intercept_script)
        print("🔧 JavaScript перехоплення активовано")
    
    def auto_post_tweet(self):
        """Автоматична публікація тестового твіту"""
        
        try:
            # Перехід на сторінку створення твіту
            self.driver.get("https://x.com/compose/tweet")
            time.sleep(5)
            
            # Пошук поля для введення тексту
            tweet_selectors = [
                'div[data-testid="tweetTextarea_0"]',
                'div[role="textbox"]',
                '.public-DraftEditor-content',
                '[data-text="true"]'
            ]
            
            tweet_input = None
            for selector in tweet_selectors:
                try:
                    tweet_input = WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                    )
                    break
                except:
                    continue
            
            if not tweet_input:
                print("❌ Не знайдено поле для введення тексту")
                return False
            
            # Введення тестового тексту
            test_text = f"🤖 Auto API Test {datetime.now().strftime('%H:%M:%S')} #BotTest"
            tweet_input.click()
            time.sleep(1)
            tweet_input.send_keys(test_text)
            
            print(f"📝 Введено текст: {test_text}")
            time.sleep(2)
            
            # Пошук кнопки публікації
            post_selectors = [
                'div[data-testid="tweetButtonInline"]',
                'div[data-testid="tweetButton"]',
                'button[data-testid="tweetButtonInline"]',
                'button[data-testid="tweetButton"]'
            ]
            
            post_button = None
            for selector in post_selectors:
                try:
                    post_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    break
                except:
                    continue
            
            if not post_button:
                print("❌ Не знайдено кнопку публікації")
                return False
            
            print("🚀 Публікація твіту...")
            post_button.click()
            
            # Очікування виконання запиту
            time.sleep(5)
            
            return True
            
        except Exception as e:
            print(f"❌ Помилка автоматичної публікації: {e}")
            return False
    
    def extract_captured_data(self):
        """Витягування перехоплених даних"""
        
        # Отримання даних з JavaScript
        try:
            captured_js = self.driver.execute_script("return window.capturedRequests || [];")
            
            if captured_js:
                print(f"🎯 Знайдено {len(captured_js)} перехоплених запитів")
                
                for request in captured_js:
                    if 'CreateTweet' in request.get('url', ''):
                        return self.process_captured_request(request)
            
        except Exception as e:
            print(f"⚠️ Помилка витягування JS даних: {e}")
        
        # Альтернативний метод - аналіз логів браузера
        try:
            logs = self.driver.get_log('performance')
            for log in logs:
                message = json.loads(log['message'])
                if message.get('method') == 'Network.requestWillBeSent':
                    request_data = message.get('params', {}).get('request', {})
                    if 'CreateTweet' in request_data.get('url', ''):
                        return self.process_browser_log_request(request_data)
                        
        except Exception as e:
            print(f"⚠️ Помилка аналізу логів: {e}")
        
        return None
    
    def process_captured_request(self, request_data):
        """Обробка перехопленого запиту"""
        
        try:
            # Витягування URL та query ID
            url = request_data.get('url', '')
            query_id_match = url.split('/graphql/')[-1].split('/')[0] if '/graphql/' in url else ''
            
            # Обробка заголовків
            headers = request_data.get('headers', {})
            
            # Обробка payload
            body = request_data.get('body', '')
            try:
                payload_data = json.loads(body) if body else {}
            except:
                payload_data = {}
            
            # Створення конфігурації
            api_config = {
                "queryId": query_id_match,
                "url": url,
                "headers": headers,
                "variables_template": payload_data.get('variables', {}),
                "features": payload_data.get('features', {}),
                "created": datetime.now().isoformat(),
                "extracted_automatically": True
            }
            
            # Збереження
            with open('api_headers.json', 'w', encoding='utf-8') as f:
                json.dump(api_config, f, indent=2, ensure_ascii=False)
            
            print("✅ API конфігурація збережена в api_headers.json")
            return api_config
            
        except Exception as e:
            print(f"❌ Помилка обробки запиту: {e}")
            return None
    
    def run_automatic_extraction(self):
        """Запуск автоматичного витягування"""
        
        print("🚀 АВТОМАТИЧНЕ ВИТЯГУВАННЯ X API ЗАГОЛОВКІВ")
        print("=" * 55)
        
        # Налаштування браузера
        if not self.setup_browser():
            return False
        
        # Активація перехоплення
        self.capture_network_requests()
        
        print("\n🎯 Автоматична публікація тестового твіту...")
        
        # Автоматична публікація
        if self.auto_post_tweet():
            print("✅ Твіт опубліковано")
            
            # Витягування даних
            print("\n🔍 Витягування API даних...")
            api_config = self.extract_captured_data()
            
            if api_config:
                print("🎉 УСПІХ! API заголовки автоматично витягнуто")
                print(f"🆔 Query ID: {api_config.get('queryId')}")
                print(f"🔧 Заголовків: {len(api_config.get('headers', {}))}")
                
                return True
            else:
                print("⚠️ Не вдалося витягнути API дані автоматично")
                print("💡 Спробуйте ручний метод з parse_api_headers.py")
        else:
            print("❌ Помилка автоматичної публікації")
        
        return False
    
    def cleanup(self):
        """Очищення ресурсів"""
        if self.driver:
            self.driver.quit()
            print("🧹 Браузер закрито")

def main():
    """Головна функція"""
    
    extractor = APIHeaderExtractor()
    
    try:
        success = extractor.run_automatic_extraction()
        
        if success:
            print("\n🎯 НАСТУПНИЙ КРОК:")
            print("Запустіть: python test_api_posting.py")
        else:
            print("\n💡 АЛЬТЕРНАТИВА:")
            print("Використайте ручний метод: python parse_api_headers.py")
            
    except KeyboardInterrupt:
        print("\n⏹️ Перервано користувачем")
    except Exception as e:
        print(f"\n❌ Помилка: {e}")
    finally:
        extractor.cleanup()

if __name__ == "__main__":
    main()
