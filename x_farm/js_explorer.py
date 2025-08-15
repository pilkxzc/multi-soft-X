#!/usr/bin/env python3
"""
Исследователь JavaScript файлов X.com для поиска Query IDs
"""

import requests
import re
import json
import time
from urllib.parse import urljoin, urlparse
import random

class XJSExplorer:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Referer': 'https://x.com/',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # Паттерны для поиска различных типов Query IDs
        self.query_patterns = {
            'like': [
                r'FavoriteTweet["\']?\s*:\s*["\']([a-zA-Z0-9_-]{22})["\']',
                r'["\']([a-zA-Z0-9_-]{22})["\'][^}]*FavoriteTweet',
                r'favorite[^}]*["\']([a-zA-Z0-9_-]{22})["\']',
                r'like[^}]*["\']([a-zA-Z0-9_-]{22})["\']',
                r'FAVORITE_TWEET[^}]*["\']([a-zA-Z0-9_-]{22})["\']',
            ],
            'retweet': [
                r'CreateRetweet["\']?\s*:\s*["\']([a-zA-Z0-9_-]{22})["\']',
                r'["\']([a-zA-Z0-9_-]{22})["\'][^}]*CreateRetweet',
                r'retweet[^}]*["\']([a-zA-Z0-9_-]{22})["\']',
                r'CREATE_RETWEET[^}]*["\']([a-zA-Z0-9_-]{22})["\']',
            ],
            'follow': [
                r'CreateFollow["\']?\s*:\s*["\']([a-zA-Z0-9_-]{22})["\']',
                r'["\']([a-zA-Z0-9_-]{22})["\'][^}]*CreateFollow',
                r'follow[^}]*["\']([a-zA-Z0-9_-]{22})["\']',
                r'CREATE_FOLLOW[^}]*["\']([a-zA-Z0-9_-]{22})["\']',
            ],
            'tweet': [
                r'CreateTweet["\']?\s*:\s*["\']([a-zA-Z0-9_-]{22})["\']',
                r'["\']([a-zA-Z0-9_-]{22})["\'][^}]*CreateTweet',
                r'create.*tweet[^}]*["\']([a-zA-Z0-9_-]{22})["\']',
                r'CREATE_TWEET[^}]*["\']([a-zA-Z0-9_-]{22})["\']',
            ]
        }
    
    def get_main_page(self):
        """Получить главную страницу X.com"""
        print("🌐 Загружаем главную страницу X.com...")
        
        try:
            response = self.session.get('https://x.com/', timeout=15)
            if response.status_code == 200:
                print(f"  ✅ Страница загружена ({len(response.text)} символов)")
                return response.text
            else:
                print(f"  ❌ Ошибка загрузки: {response.status_code}")
                return None
        except Exception as e:
            print(f"  ❌ Исключение: {e}")
            return None
    
    def extract_js_urls(self, html_content):
        """Извлечь URL JS файлов из HTML"""
        print("🔍 Извлекаем JS файлы...")
        
        # Паттерны для поиска JS файлов
        patterns = [
            r'<script[^>]+src=["\']([^"\']+\.js[^"\']*)["\']',
            r'<link[^>]+href=["\']([^"\']+\.js[^"\']*)["\']',
            r'["\']([^"\']*(?:main|bundle|app|vendor|chunk)[^"\']*\.js[^"\']*)["\']',
        ]
        
        js_urls = set()
        
        for pattern in patterns:
            matches = re.findall(pattern, html_content, re.IGNORECASE)
            for match in matches:
                if match.startswith('http'):
                    js_urls.add(match)
                elif match.startswith('/'):
                    js_urls.add(f"https://x.com{match}")
                elif not match.startswith('data:'):
                    js_urls.add(f"https://x.com/{match}")
        
        # Сортируем по приоритету
        prioritized_urls = []
        priority_keywords = ['main', 'bundle', 'app', 'chunk']
        
        # Сначала приоритетные файлы
        for url in js_urls:
            if any(keyword in url.lower() for keyword in priority_keywords):
                prioritized_urls.append(url)
        
        # Потом остальные
        for url in js_urls:
            if url not in prioritized_urls and 'vendor' not in url.lower():
                prioritized_urls.append(url)
        
        print(f"  📦 Найдено {len(prioritized_urls)} JS файлов")
        return prioritized_urls[:15]  # Ограничиваем количество
    
    def download_js_file(self, url):
        """Скачать JS файл"""
        try:
            # Добавляем случайную задержку
            time.sleep(random.uniform(1, 3))
            
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                return response.text
            else:
                print(f"    ⚠️ Ошибка загрузки {url}: {response.status_code}")
                return None
        except Exception as e:
            print(f"    ⚠️ Исключение при загрузке {url}: {e}")
            return None
    
    def analyze_js_content(self, content, filename):
        """Анализ содержимого JS файла"""
        print(f"  🔬 Анализируем {filename} ({len(content)} символов)")
        
        found_queries = {}
        
        # Ищем Query IDs по паттернам
        for operation, patterns in self.query_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                if matches:
                    # Берем уникальные совпадения
                    unique_matches = list(set(matches))
                    if operation not in found_queries:
                        found_queries[operation] = []
                    found_queries[operation].extend(unique_matches)
                    print(f"    📍 {operation}: найдено {len(unique_matches)} Query IDs")
        
        # Дополнительный поиск всех возможных Query IDs
        general_pattern = r'["\']([a-zA-Z0-9_-]{22})["\']'
        all_matches = re.findall(general_pattern, content)
        
        if all_matches:
            # Фильтруем и группируем
            unique_all = list(set(all_matches))
            print(f"    🎯 Всего найдено {len(unique_all)} потенциальных Query IDs")
            
            # Ищем контекст для неопознанных ID
            unknown_ids = []
            for query_id in unique_all:
                found_in_operation = False
                for op_ids in found_queries.values():
                    if query_id in op_ids:
                        found_in_operation = True
                        break
                
                if not found_in_operation:
                    unknown_ids.append(query_id)
            
            if unknown_ids:
                found_queries['unknown'] = unknown_ids[:10]  # Ограничиваем
                print(f"    ❓ Неопознанных: {len(unknown_ids)}")
        
        return found_queries
    
    def search_context_for_id(self, content, query_id):
        """Поиск контекста для Query ID"""
        # Ищем контекст вокруг Query ID
        pattern = f'(.{{0,100}}["\']{{query_id}}["\'].{{0,100}})'
        matches = re.findall(pattern, content, re.IGNORECASE)
        
        contexts = []
        for match in matches:
            # Очищаем и сокращаем контекст
            clean_match = re.sub(r'[^a-zA-Z0-9_\s\.\-:"\'{}(),]', '', match)
            if len(clean_match) > 20:
                contexts.append(clean_match[:200])
        
        return contexts
    
    def explore_api_endpoints(self):
        """Основной метод исследования"""
        print("🚀 ЗАПУСК ИССЛЕДОВАНИЯ JS ФАЙЛОВ X.COM")
        print("=" * 60)
        
        # Получаем главную страницу
        html_content = self.get_main_page()
        if not html_content:
            print("❌ Не удалось загрузить главную страницу")
            return {}
        
        # Извлекаем JS файлы
        js_urls = self.extract_js_urls(html_content)
        if not js_urls:
            print("❌ JS файлы не найдены")
            return {}
        
        print(f"\n📂 Начинаем анализ {len(js_urls)} JS файлов...")
        
        all_found_queries = {}
        analyzed_count = 0
        
        for i, url in enumerate(js_urls, 1):
            filename = url.split('/')[-1][:50]  # Ограничиваем длину имени
            print(f"\n🧪 Файл {i}/{len(js_urls)}: {filename}")
            
            # Скачиваем файл
            content = self.download_js_file(url)
            if not content:
                continue
            
            # Анализируем содержимое
            found_queries = self.analyze_js_content(content, filename)
            
            if found_queries:
                analyzed_count += 1
                
                # Объединяем результаты
                for operation, queries in found_queries.items():
                    if operation not in all_found_queries:
                        all_found_queries[operation] = []
                    all_found_queries[operation].extend(queries)
                
                # Показываем промежуточные результаты
                total_found = sum(len(q) for q in found_queries.values())
                print(f"    ✅ Найдено {total_found} Query IDs в этом файле")
        
        print(f"\n📊 ИТОГОВЫЕ РЕЗУЛЬТАТЫ:")
        print(f"Проанализировано файлов: {analyzed_count}/{len(js_urls)}")
        
        # Убираем дубликаты и показываем результаты
        final_results = {}
        total_unique = 0
        
        for operation, queries in all_found_queries.items():
            unique_queries = list(set(queries))
            if unique_queries:
                final_results[operation] = unique_queries
                total_unique += len(unique_queries)
                print(f"  🎯 {operation}: {len(unique_queries)} уникальных ID")
        
        print(f"\n✨ Всего найдено {total_unique} уникальных Query IDs")
        
        # Сохраняем результаты
        self.save_results(final_results)
        
        return final_results
    
    def save_results(self, results):
        """Сохранить результаты исследования"""
        try:
            filename = f"js_exploration_results_{int(time.time())}.json"
            
            save_data = {
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'total_operations': len(results),
                'total_unique_ids': sum(len(queries) for queries in results.values()),
                'results': results
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, ensure_ascii=False)
            
            print(f"💾 Результаты сохранены в {filename}")
            
        except Exception as e:
            print(f"⚠️ Ошибка сохранения: {e}")

def main():
    print("🔬 JS EXPLORER ДЛЯ X.COM")
    print("=" * 40)
    
    explorer = XJSExplorer()
    results = explorer.explore_api_endpoints()
    
    if results:
        print("\n🎉 Исследование завершено успешно!")
        print("\nРекомендации:")
        print("1. Проверьте сохраненный JSON файл с результатами")
        print("2. Используйте test_query_ids.py для тестирования найденных ID")
        print("3. Обновите x_api.py с рабочими Query IDs")
    else:
        print("\n😞 Query IDs не найдены")
        print("X.com может использовать другие методы или новую структуру кода")

if __name__ == "__main__":
    main()
