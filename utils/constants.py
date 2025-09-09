"""
Constants for the Dental Clinic Management System
"""

# Database configuration
DATABASE_NAME = 'dental_clinic.db'

# UI Styling
COLORS = {
    'PRIMARY': '#3498db',
    'SUCCESS': '#27ae60',
    'WARNING': '#f39c12',
    'DANGER': '#e74c3c',
    'INFO': '#2ecc71',
    'SECONDARY': '#9b59b6',
    'DARK': '#2c3e50',
    'LIGHT': '#ecf0f1',
    'WHITE': '#ffffff'
}

FONTS = {
    'TITLE': ("Segoe UI", 16, "bold"),
    'HEADING': ("Segoe UI", 14, "bold"),
    'SUBHEADING': ("Segoe UI", 12, "bold"),
    'BODY': ("Segoe UI", 11),
    'SMALL': ("Segoe UI", 10),
    'BUTTON': ("Segoe UI", 11, "bold")
}

# Default medical procedures with colors
DEFAULT_PROCEDURES = [
    
]

# Time slots for appointments
TIME_SLOTS = [f"{hour:02d}:{minute}" 
              for hour in range(8, 19) 
              for minute in ["00", "15", "30", "45"]]

# Color options for procedures
PROCEDURE_COLORS = [
    "#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6",
    "#1abc9c", "#E7FC5D", "#e67e22", "#95a5a6", "#f1c40f"
]