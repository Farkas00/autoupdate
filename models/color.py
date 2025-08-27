"""
Medical Procedure model for the Dental Clinic Management System
"""

import sqlite3
from utils.constants import DATABASE_NAME


class Color:
    def __init__(self, color_id=None, color=None):
        self.id = color_id
        self.color = color
    
    @staticmethod
    def get_all():
        """
        Get all colors
        
        Returns:
            list: List of color tuples (color,)
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT color FROM colors ORDER BY color")
            colors = cursor.fetchall()
            conn.close()
            return colors
            
        except sqlite3.Error as e:
            print(f"Error loading colors: {e}")
            return []
    
    @staticmethod
    def get_names():
        """
        Get list of color names only
        
        Returns:
            list: List of color names
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT color FROM colors ORDER BY color")
            colors = [row[0] for row in cursor.fetchall()]
            conn.close()
            return colors
            
        except sqlite3.Error as e:
            print(f"Error loading color names: {e}")
            return []
    
    @staticmethod
    def create(color):
        """
        Create a new color
        
        Args:
            color (str): Color name
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO colors (color) VALUES (?)", 
                          (color,))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.IntegrityError:
            print(f"Color '{color}' already exists")
            return False
        except sqlite3.Error as e:
            print(f"Error creating color: {e}")
            return False
    
    @staticmethod
    def delete(color):
        """
        Delete a color
        
        Args:
            color (str): Color name
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM colors WHERE color = ?", (color,))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error deleting color: {e}")
            return False
    
    @staticmethod
    def get_color(color):
        """
        Get color for a specific color name
        
        Args:
            color (str): Color name
            
        Returns:
            str: Color name or default color
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT color FROM colors WHERE color = ?", (color,))
            result = cursor.fetchone()
            conn.close()
            return result[0] if result else 'Default'
            
        except sqlite3.Error as e:
            print(f"Error getting color: {e}")
            return 'Default'