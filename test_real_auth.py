#!/usr/bin/env python3
"""
Тест справжнього auth_token з DevTools
Максимально точна імітація браузера
"""

import asyncio
import aiohttp
import os
from dotenv import load_dotenv

async def test_real_auth_token():
    """Тест з справжнім auth_token, імітуючи браузер на 100%"""
    
    load_dotenv()
    
    ct0 = os.getenv('TWITTER_CT0')
    auth_token = os.getenv('TWITTER_AUTH_TOKEN')
    
    print("🔍 ТЕСТ СПРАВЖНЬОГО AUTH_TOKEN З DEVTOOLS")
    print("=" * 60)
    print(f"🍪 CT0: {ct0[:30]}... ({len(ct0)} символів)")
    print(f"🍪 AUTH_TOKEN: {auth_token[:30]}... ({len(auth_token)} символів)")
    print()
    
    # Максимально точні заголовки браузера
    headers = {
        'Accept': '*/*',
        'Accept-Encoding': 'gzip, deflate, br, zstd',
        'Accept-Language': 'uk-UA,uk;q=0.9,en;q=0.8,ru;q=0.7',
        'Authorization': f'Bearer AAAAAAAAAAAAAAAAAAAAANRILgAAAAAAnNwIzUejRCOuH5E6I8xnZz4puTs%3D1Zv7ttfk8LF81IUq16cHjhLTvJu4FA33AGWWjCpTnA',
        'Cache-Control': 'no-cache',
        'Content-Type': 'application/json',
        'DNT': '1',
        'Origin': 'https://x.com',
        'Pragma': 'no-cache',
        'Referer': 'https://x.com/home',
        'Sec-CH-UA': '"Chromium";v="128", "Not;A=Brand";v="24", "Google Chrome";v="128"',
        'Sec-CH-UA-Mobile': '?0',
        'Sec-CH-UA-Platform': '"Windows"',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
        'X-Client-Transaction-Id': 'base64encodedtransactionid',
        'X-Client-UUID': 'client-uuid-here',
        'X-CSRF-Token': ct0,
        'X-Twitter-Active-User': 'yes',
        'X-Twitter-Auth-Type': 'OAuth2Session',
        'X-Twitter-Client-Language': 'uk'
    }
    
    # Cookies точно як в браузері
    cookies = {
        'ct0': ct0,
        'auth_token': auth_token,
    }
    
    # Додаткові cookies якщо є
    twid = os.getenv('TWITTER_TWID')
    personalization_id = os.getenv('TWITTER_PERSONALIZATION_ID')
    guest_id = os.getenv('TWITTER_GUEST_ID')
    
    if twid:
        cookies['twid'] = twid
    if personalization_id:
        cookies['personalization_id'] = personalization_id
    if guest_id:
        cookies['guest_id'] = guest_id
    
    print("🧪 ТЕСТУЄМО РІЗНІ ЕНДПОІНТИ...")
    print()
    
    connector = aiohttp.TCPConnector(ssl=False)
    timeout = aiohttp.ClientTimeout(total=30)
    
    async with aiohttp.ClientSession(
        headers=headers,
        cookies=cookies,
        connector=connector,
        timeout=timeout
    ) as session:
        
        # Тест 1: Перевірка облікових даних
        print("1️⃣ Тест: Account Verify Credentials")
        try:
            async with session.get(
                'https://x.com/i/api/1.1/account/verify_credentials.json'
            ) as response:
                print(f"   📊 Статус: {response.status}")
                text = await response.text()
                if response.status == 200:
                    print("   ✅ УСПІХ! Автентифікація працює!")
                    import json
                    data = json.loads(text)
                    print(f"   👤 Користувач: @{data.get('screen_name', 'unknown')}")
                    print(f"   🆔 ID: {data.get('id_str', 'unknown')}")
                else:
                    print(f"   ❌ Помилка: {text[:200]}")
        except Exception as e:
            print(f"   💥 Виняток: {e}")
        
        print()
        
        # Тест 2: Налаштування аккаунта
        print("2️⃣ Тест: Account Settings")
        try:
            async with session.get(
                'https://x.com/i/api/1.1/account/settings.json'
            ) as response:
                print(f"   📊 Статус: {response.status}")
                text = await response.text()
                if response.status == 200:
                    print("   ✅ УСПІХ! Налаштування отримано!")
                else:
                    print(f"   ❌ Помилка: {text[:200]}")
        except Exception as e:
            print(f"   💥 Виняток: {e}")
        
        print()
        
        # Тест 3: Домашня стрічка (GraphQL)
        print("3️⃣ Тест: Home Timeline (GraphQL)")
        try:
            graphql_headers = headers.copy()
            graphql_headers.update({
                'Content-Type': 'application/json',
                'X-Twitter-Client-Version': 'Twitter-TweetDeck-React/4.0.220630115025'
            })
            
            # Простий GraphQL запит для домашньої стрічки
            graphql_data = {
                "variables": {
                    "count": 20,
                    "includePromotedContent": True,
                    "latestControlAvailable": True,
                    "requestContext": "launch"
                },
                "features": {
                    "rweb_lists_timeline_redesign_enabled": True,
                    "responsive_web_graphql_exclude_directive_enabled": True,
                    "verified_phone_label_enabled": False,
                    "creator_subscriptions_tweet_preview_api_enabled": True,
                    "responsive_web_graphql_timeline_navigation_enabled": True,
                    "responsive_web_graphql_skip_user_profile_image_extensions_enabled": False,
                    "tweetypie_unmention_optimization_enabled": True,
                    "responsive_web_edit_tweet_api_enabled": True,
                    "graphql_is_translatable_rweb_tweet_is_translatable_enabled": True,
                    "view_counts_everywhere_api_enabled": True,
                    "longform_notetweets_consumption_enabled": True,
                    "responsive_web_twitter_article_tweet_consumption_enabled": False,
                    "tweet_awards_web_tipping_enabled": False,
                    "freedom_of_speech_not_reach_fetch_enabled": True,
                    "standardized_nudges_misinfo": True,
                    "tweet_with_visibility_results_prefer_gql_limited_actions_policy_enabled": True,
                    "longform_notetweets_rich_text_read_enabled": True,
                    "longform_notetweets_inline_media_enabled": True,
                    "responsive_web_media_download_video_enabled": False,
                    "responsive_web_enhance_cards_enabled": False
                }
            }
            
            async with session.post(
                'https://x.com/i/api/graphql/V7H0Ap3_Hh2FyS75OCDO3Q/HomeTimeline',
                json=graphql_data,
                headers=graphql_headers
            ) as response:
                print(f"   📊 Статус: {response.status}")
                text = await response.text()
                if response.status == 200:
                    print("   ✅ УСПІХ! GraphQL запит працює!")
                    # Перевіряємо чи є твіти
                    if '"tweet"' in text or '"entries"' in text:
                        print("   📝 Знайдено твіти в стрічці!")
                else:
                    print(f"   ❌ Помилка: {text[:200]}")
        except Exception as e:
            print(f"   💥 Виняток: {e}")
        
        print()
        
        # Тест 4: Простий GET на головну
        print("4️⃣ Тест: Головна сторінка X")
        try:
            simple_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Language': 'uk-UA,uk;q=0.9,en;q=0.8',
                'Cache-Control': 'no-cache',
                'Pragma': 'no-cache',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Sec-Fetch-User': '?1',
                'Upgrade-Insecure-Requests': '1'
            }
            
            async with session.get(
                'https://x.com/home',
                headers=simple_headers
            ) as response:
                print(f"   📊 Статус: {response.status}")
                text = await response.text()
                if response.status == 200:
                    print("   ✅ УСПІХ! Сторінка завантажена!")
                    if 'data-testid="SideNav_AccountSwitcher_Button"' in text:
                        print("   👤 Знайдено елементи автентифікованого користувача!")
                    if '"screen_name"' in text:
                        print("   🎯 Знайдено дані користувача на сторінці!")
                else:
                    print(f"   ❌ Помилка: {text[:200]}")
        except Exception as e:
            print(f"   💥 Виняток: {e}")

if __name__ == "__main__":
    asyncio.run(test_real_auth_token())
