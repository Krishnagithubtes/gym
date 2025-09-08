import json
import hashlib
import uuid
from typing import Dict, Optional

class AuthSystem:
    def __init__(self):
        self.auth_file = "auth_data.json"
        self.users = self.load_auth_data()
    
    def load_auth_data(self) -> Dict:
        try:
            with open(self.auth_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_auth_data(self):
        with open(self.auth_file, 'w') as f:
            json.dump(self.users, f, indent=2)
    
    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def generate_unique_id(self) -> str:
        return str(uuid.uuid4())[:8]
    
    def register_user(self, username: str, password: str) -> Optional[str]:
        if username in self.users:
            return None
        
        unique_id = self.generate_unique_id()
        hashed_password = self.hash_password(password + unique_id)
        
        self.users[username] = {
            "unique_id": unique_id,
            "password_hash": hashed_password,
            "created_date": str(uuid.uuid1().time)
        }
        
        self.save_auth_data()
        return unique_id
    
    def login_user(self, username: str, password: str) -> bool:
        if username not in self.users:
            return False
        
        user_data = self.users[username]
        unique_id = user_data["unique_id"]
        stored_hash = user_data["password_hash"]
        
        input_hash = self.hash_password(password + unique_id)
        return input_hash == stored_hash
    
    def get_user_id(self, username: str) -> Optional[str]:
        if username in self.users:
            return self.users[username]["unique_id"]
        return None
    
    def user_exists(self, username: str) -> bool:
        return username in self.users