"""
Doctor model for the Dental Clinic Management System - for referral doctors
"""

import sqlite3
from utils.constants import DATABASE_NAME


class Doctor:
    def __init__(self, doctor_id=None, name=None):
        self.id = doctor_id
        self.name = name
    
    @staticmethod
    def get_all():
        """
        Get all doctors
        
        Returns:
            list: List of doctor tuples (name,)
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM doctors ORDER BY name")
            doctors = cursor.fetchall()
            conn.close()
            return doctors
            
        except sqlite3.Error as e:
            print(f"Error loading doctors: {e}")
            return []
    
    @staticmethod
    def get_names():
        """
        Get list of doctor names only
        
        Returns:
            list: List of doctor names
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM doctors ORDER BY name")
            doctors = [row[0] for row in cursor.fetchall()]
            conn.close()
            return doctors
            
        except sqlite3.Error as e:
            print(f"Error loading doctor names: {e}")
            return []
    
    @staticmethod
    def create(name):
        """
        Create a new doctor
        
        Args:
            name (str): Doctor name
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO doctors (name) VALUES (?)", (name,))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.IntegrityError:
            print(f"Doctor '{name}' already exists")
            return False
        except sqlite3.Error as e:
            print(f"Error creating doctor: {e}")
            return False
    
    @staticmethod
    def delete(name):
        """
        Delete a doctor
        
        Args:
            name (str): Doctor name
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM doctors WHERE name = ?", (name,))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error deleting doctor: {e}")
            return False