"""
User model for the Dental Clinic Management System
"""

import sqlite3
from utils.auth import check_password
from utils.constants import DATABASE_NAME


class User:
    def __init__(self, user_id=None, username=None, role=None):
        self.user_id = user_id
        self.username = username
        self.role = role
    
    @staticmethod
    def authenticate(username: str, password: str):
        """
        Authenticate user with username and password
        
        Args:
            username (str): Username
            password (str): Password
            
        Returns:
            User: User object if authentication successful, None otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT user_id, username, password_hash, role FROM users 
                WHERE username = ?
            """, (username,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                user_id, db_username, stored_hash, role = result
                if check_password(password, stored_hash):
                    return User(user_id, db_username, role)
            
            return None
            
        except sqlite3.Error as e:
            print(f"Authentication error: {e}")
            return None
    
    def is_admin(self) -> bool:
        """Check if user has admin role"""
        return self.role == 'admin'
    
    def is_dentist(self) -> bool:
        """Check if user has dentist role"""
        return self.role == 'tehnician'
    
    def to_dict(self) -> dict:
        """Convert user to dictionary"""
        return {
            'id': self.user_id,
            'username': self.username,
            'role': self.role
        }