"""
Medical Procedure model for the Dental Clinic Management System
"""

import sqlite3
from utils.constants import DATABASE_NAME


class MedicalProcedure:
    def __init__(self, procedure_id=None, name=None, color=None):
        self.id = procedure_id
        self.name = name
        self.color = color
    
    @staticmethod
    def get_all():
        """
        Get all medical procedures
        
        Returns:
            list: List of procedure tuples (name, color)
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT name, color FROM medical_procedures ORDER BY name")
            procedures = cursor.fetchall()
            conn.close()
            return procedures
            
        except sqlite3.Error as e:
            print(f"Error loading procedures: {e}")
            return []
    
    @staticmethod
    def get_names():
        """
        Get list of procedure names only
        
        Returns:
            list: List of procedure names
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM medical_procedures ORDER BY name")
            procedures = [row[0] for row in cursor.fetchall()]
            conn.close()
            return procedures
            
        except sqlite3.Error as e:
            print(f"Error loading procedure names: {e}")
            return []
    
    @staticmethod
    def create(name, color="#3498db"):
        """
        Create a new medical procedure
        
        Args:
            name (str): Procedure name
            color (str): Hex color code
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO medical_procedures (name, color) VALUES (?, ?)", 
                          (name, color))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.IntegrityError:
            print(f"Procedure '{name}' already exists")
            return False
        except sqlite3.Error as e:
            print(f"Error creating procedure: {e}")
            return False
    
    @staticmethod
    def delete(name):
        """
        Delete a medical procedure
        
        Args:
            name (str): Procedure name
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM medical_procedures WHERE name = ?", (name,))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error deleting procedure: {e}")
            return False
    
    @staticmethod
    def get_color(name):
        """
        Get color for a specific procedure
        
        Args:
            name (str): Procedure name
            
        Returns:
            str: Hex color code
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT color FROM medical_procedures WHERE name = ?", (name,))
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else '#3498db'
            
        except sqlite3.Error as e:
            print(f"Error getting procedure color: {e}")
            return '#3498db'