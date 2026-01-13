import json
import os

class AuthManager:
    def __init__(self):
        self.auth_file = 'authorized_users.json'
        self.load_users()
    
    def load_users(self):
        if os.path.exists(self.auth_file):
            with open(self.auth_file, 'r') as f:
                self.authorized_users = set(json.load(f))
        else:
            self.authorized_users = set()
            from config import Config
            if Config.ADMIN_ID:
                self.authorized_users.add(Config.ADMIN_ID)
            self.save_users()
    
    def save_users(self):
        with open(self.auth_file, 'w') as f:
            json.dump(list(self.authorized_users), f)
    
    def is_authorized(self, user_id):
        return user_id in self.authorized_users
    
    def add_authorized_user(self, user_id):
        self.authorized_users.add(user_id)
        self.save_users()
    
    def remove_authorized_user(self, user_id):
        if user_id in self.authorized_users:
            self.authorized_users.remove(user_id)
            self.save_users()
    
    def get_all_users(self):
        return list(self.authorized_users)
