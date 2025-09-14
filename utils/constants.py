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

# Extended color options for procedures - 30 vibrant colors
PROCEDURE_COLORS = [
    "#3498db",  # Blue
    "#e74c3c",  # Red
    "#2ecc71",  # Green
    "#f39c12",  # Orange
    "#9b59b6",  # Purple
    "#1abc9c",  # Turquoise
    "#E7FC5D",  # Light Yellow
    "#e67e22",  # Dark Orange
    "#95a5a6",  # Gray
    "#f1c40f",  # Yellow
    "#FF69B4",  # Hot Pink
    "#00CED1",  # Dark Turquoise
    "#FFB6C1",  # Light Pink
    "#98FB98",  # Pale Green
    "#DDA0DD",  # Plum
    "#F0E68C",  # Khaki
    "#FF7F50",  # Coral
    "#87CEEB",  # Sky Blue
    "#DEB887",  # Burlywood
    "#F5DEB3",  # Wheat
    "#FFE4E1",  # Misty Rose
    "#E0FFFF",  # Light Cyan
    "#FAFAD2",  # Light Goldenrod
    "#D3D3D3",  # Light Gray
    "#FFA07A",  # Light Salmon
    "#20B2AA",  # Light Sea Green
    "#87CEFA",  # Light Sky Blue
    "#FFFF99",  # Light Yellow
    "#FFB347",  # Peach
    "#B19CD9"   # Light Purple
]