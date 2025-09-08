import json
import hashlib
import uuid
from typing import Dict, Optional

class AuthSystem:
    def __init__(self):
        self.users_auth_file = "users_auth.json"
        self.auth_users = self.load_auth_users()
    
    def load_auth_users(self) -> Dict:
        try:
            with open(self.users_auth_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
    
    def save_auth_users(self):
        with open(self.users_auth_file, 'w') as f:
            json.dump(self.auth_users, f, indent=2)
    
    def hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()
    
    def generate_unique_id(self) -> str:
        return str(uuid.uuid4())[:8].upper()
    
    def register_user(self, username: str, password: str) -> Dict:
        if username in self.auth_users:
            return {"success": False, "message": "Username already exists"}
        
        if len(password) < 6:
            return {"success": False, "message": "Password must be at least 6 characters"}
        
        unique_id = self.generate_unique_id()
        hashed_password = self.hash_password(password)
        
        self.auth_users[username] = {
            "unique_id": unique_id,
            "password": hashed_password,
            "created_date": "2024-01-01"
        }
        
        self.save_auth_users()
        return {
            "success": True, 
            "message": "Registration successful",
            "unique_id": unique_id
        }
    
    def login_user(self, username: str, password: str) -> Dict:
        if username not in self.auth_users:
            return {"success": False, "message": "Username not found"}
        
        hashed_password = self.hash_password(password)
        if self.auth_users[username]["password"] != hashed_password:
            return {"success": False, "message": "Invalid password"}
        
        return {
            "success": True,
            "message": "Login successful",
            "unique_id": self.auth_users[username]["unique_id"]
        }
    
    def get_user_by_id(self, unique_id: str) -> Optional[str]:
        for username, data in self.auth_users.items():
            if data["unique_id"] == unique_id:
                return username
        return None