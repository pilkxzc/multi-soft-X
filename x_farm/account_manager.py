#!/usr/bin/env python3
"""
Менеджер акаунтів для X Farm
"""
import json
import os
import random
from typing import List, Dict, Optional
from x_api import XAPIClient

class AccountManager:
    """Менеджер для управління множинними акаунтами"""
    
    def __init__(self, accounts_dir: str = "accounts"):
        self.accounts_dir = accounts_dir
        self.accounts: List[Dict] = []
        self.clients: List[XAPIClient] = []
        self.load_accounts()
    
    def load_accounts(self):
        """Завантаження акаунтів з файлів"""
        
        if not os.path.exists(self.accounts_dir):
            os.makedirs(self.accounts_dir)
            print(f"📁 Створено папку {self.accounts_dir}")
            return
        
        account_files = [f for f in os.listdir(self.accounts_dir) if f.endswith('.json')]
        
        for file in account_files:
            file_path = os.path.join(self.accounts_dir, file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    account_data = json.load(f)
                    self.accounts.append(account_data)
                    print(f"✅ Завантажено акаунт: {account_data.get('name', file)}")
            except Exception as e:
                print(f"❌ Помилка завантаження {file}: {e}")
        
        print(f"📊 Всього завантажено: {len(self.accounts)} акаунтів")
    
    def create_sample_account(self, name: str = "sample_account"):
        """Створення зразка файлу акаунта"""
        
        sample_data = {
            "name": name,
            "ct0": "your_csrf_token_here",
            "auth_token": "your_auth_token_here",
            "personalization_id": "your_personalization_id_here",
            "guest_id": "your_guest_id_here", 
            "twid": "your_twid_here",
            "proxy": {
                "host": "178.208.178.149",
                "port": "53063",
                "username": "RQQ6C0VF",
                "password": "MZH4VXZU"
            },
            "settings": {
                "max_likes_per_hour": 50,
                "max_retweets_per_hour": 30,
                "max_follows_per_hour": 20,
                "delay_min": 3,
                "delay_max": 10,
                "active": True
            }
        }
        
        file_path = os.path.join(self.accounts_dir, f"{name}.json")
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(sample_data, f, indent=2, ensure_ascii=False)
        
        print(f"📝 Створено зразок акаунта: {file_path}")
        print("💡 Заповніть реальні дані та перезапустіть програму")
    
    def initialize_clients(self):
        """Ініціалізація API клієнтів для всіх акаунтів"""
        
        self.clients = []
        
        for account in self.accounts:
            if account.get('settings', {}).get('active', True):
                try:
                    client = XAPIClient(account)
                    if client.test_connection():
                        self.clients.append(client)
                        print(f"✅ Клієнт готовий: {account.get('name', 'Unknown')}")
                    else:
                        print(f"❌ Помилка підключення: {account.get('name', 'Unknown')}")
                except Exception as e:
                    print(f"❌ Помилка ініціалізації {account.get('name', 'Unknown')}: {e}")
            else:
                print(f"⏸️ Акаунт неактивний: {account.get('name', 'Unknown')}")
        
        print(f"🚀 Готових клієнтів: {len(self.clients)}")
    
    def get_random_client(self) -> Optional[XAPIClient]:
        """Отримати випадковий клієнт"""
        if self.clients:
            return random.choice(self.clients)
        return None
    
    def get_all_clients(self) -> List[XAPIClient]:
        """Отримати всі клієнти"""
        return self.clients
    
    def get_client_by_name(self, name: str) -> Optional[XAPIClient]:
        """Отримати клієнт за іменем"""
        for i, account in enumerate(self.accounts):
            if account.get('name') == name and i < len(self.clients):
                return self.clients[i]
        return None
    
    def add_account_from_data(self, account_data: Dict) -> bool:
        """Додати акаунт з даних"""
        
        try:
            name = account_data.get('name', f"account_{len(self.accounts) + 1}")
            file_path = os.path.join(self.accounts_dir, f"{name}.json")
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(account_data, f, indent=2, ensure_ascii=False)
            
            self.accounts.append(account_data)
            print(f"✅ Акаунт додано: {name}")
            return True
            
        except Exception as e:
            print(f"❌ Помилка додавання акаунта: {e}")
            return False
    
    def test_all_accounts(self):
        """Тестування всіх акаунтів"""
        
        print("🧪 ТЕСТУВАННЯ ВСІХ АКАУНТІВ")
        print("=" * 40)
        
        working_count = 0
        
        for i, account in enumerate(self.accounts):
            name = account.get('name', f'Account {i+1}')
            print(f"\n🔍 Тестування: {name}")
            
            try:
                client = XAPIClient(account)
                if client.test_connection():
                    print(f"✅ {name}: Працює")
                    working_count += 1
                else:
                    print(f"❌ {name}: Не працює")
            except Exception as e:
                print(f"❌ {name}: Помилка - {e}")
        
        print(f"\n📊 РЕЗУЛЬТАТИ:")
        print(f"✅ Працюючих: {working_count}")
        print(f"❌ Не працюючих: {len(self.accounts) - working_count}")
        print(f"📈 Відсоток успіху: {(working_count/len(self.accounts))*100:.1f}%" if self.accounts else "📈 Відсоток успіху: 0%")
    
    def get_account_stats(self) -> Dict:
        """Статистика акаунтів"""
        
        total = len(self.accounts)
        active = len([acc for acc in self.accounts if acc.get('settings', {}).get('active', True)])
        working = len(self.clients)
        
        return {
            'total': total,
            'active': active,
            'working': working,
            'inactive': total - active,
            'failed': active - working
        }

def create_example_accounts():
    """Створення прикладів акаунтів"""
    
    manager = AccountManager()
    
    # Створюємо кілька зразків
    examples = [
        {
            "name": "main_account",
            "ct0": "paste_your_ct0_here",
            "auth_token": "paste_your_auth_token_here",
            "personalization_id": "paste_your_personalization_id_here",
            "guest_id": "paste_your_guest_id_here",
            "twid": "paste_your_twid_here",
            "proxy": {
                "host": "178.208.178.149",
                "port": "53063", 
                "username": "RQQ6C0VF",
                "password": "MZH4VXZU"
            },
            "settings": {
                "max_likes_per_hour": 100,
                "max_retweets_per_hour": 50,
                "max_follows_per_hour": 30,
                "delay_min": 2,
                "delay_max": 8,
                "active": True
            }
        },
        {
            "name": "backup_account",
            "ct0": "paste_your_ct0_here_2",
            "auth_token": "paste_your_auth_token_here_2", 
            "personalization_id": "paste_your_personalization_id_here_2",
            "guest_id": "paste_your_guest_id_here_2",
            "twid": "paste_your_twid_here_2",
            "proxy": {
                "host": "another_proxy_host",
                "port": "another_proxy_port",
                "username": "another_username",
                "password": "another_password"
            },
            "settings": {
                "max_likes_per_hour": 80,
                "max_retweets_per_hour": 40,
                "max_follows_per_hour": 25,
                "delay_min": 3,
                "delay_max": 12,
                "active": True
            }
        }
    ]
    
    for example in examples:
        manager.add_account_from_data(example)
    
    print("📝 Створено приклади акаунтів")
    print("💡 Відредагуйте файли в папці accounts/ з реальними даними")

if __name__ == "__main__":
    create_example_accounts()
