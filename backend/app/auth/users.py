import json
import os
from typing import List, Dict, Any, Optional

def get_users() -> List[Dict[str, Any]]:
    """Load users from the JSON file"""
    users_file = os.path.join(os.path.dirname(__file__), "users.json")
    try:
        with open(users_file, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading users file: {e}")
        return []

def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    """Get a user by username"""
    users = get_users()
    for user in users:
        if user["username"] == username:
            return user
    return None

def validate_user(username: str, password: str) -> Optional[Dict[str, Any]]:
    """Validate a user's credentials"""
    user = get_user_by_username(username)
    if user and user["password"] == password:
        return user
    return None

def is_admin(username: str) -> bool:
    """Check if a user is an admin"""
    user = get_user_by_username(username)
    return user is not None and user["role"] == "admin"
