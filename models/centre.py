"""
Medical Centre model for the Dental Clinic Management System
"""

import sqlite3
from utils.constants import DATABASE_NAME


class MedicalCentre:
    def __init__(self, centre_id=None, name=None):
        self.id = centre_id
        self.name = name
    
    @staticmethod
    def get_all():
        """
        Get all medical centres
        
        Returns:
            list: List of centre tuples (name,)
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM medical_centres ORDER BY name")
            centres = cursor.fetchall()
            conn.close()
            return centres
            
        except sqlite3.Error as e:
            print(f"Error loading centres: {e}")
            return []
    
    @staticmethod
    def get_names():
        """
        Get list of centre names only
        
        Returns:
            list: List of centre names
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM medical_centres ORDER BY name")
            centres = [row[0] for row in cursor.fetchall()]
            conn.close()
            return centres
            
        except sqlite3.Error as e:
            print(f"Error loading centre names: {e}")
            return []
    
    @staticmethod
    def create(name):
        """
        Create a new medical centre
        
        Args:
            name (str): Centre name
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO medical_centres (name) VALUES (?)", (name,))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.IntegrityError:
            print(f"Centre '{name}' already exists")
            return False
        except sqlite3.Error as e:
            print(f"Error creating centre: {e}")
            return False
    
    @staticmethod
    def delete(name):
        """
        Delete a medical centre
        
        Args:
            name (str): Centre name
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM medical_centres WHERE name = ?", (name,))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error deleting centre: {e}")
            return False