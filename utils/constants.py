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
    ("Curățare dentară", "#3498db"),
    ("Plombă", "#e74c3c"),
    ("Extracție", "#e67e22"),
    ("Albire dentară", "#f1c40f"),
    ("Canal radicular", "#9b59b6"),
    ("Coroană dentară", "#1abc9c"),
    ("Detartraj", "#2ecc71"),
    ("Implant dentar", "#34495e"),
    ("Proteză dentară", "#95a5a6"),
    ("Tratament gingival", "#27ae60"),
    ("Radiografie dentară", "#f39c12"),
    ("Consultație", "#16a085")
]

# Time slots for appointments
TIME_SLOTS = [f"{hour:02d}:{minute}" 
              for hour in range(8, 19) 
              for minute in ["00", "15", "30", "45"]]

# Color options for procedures
PROCEDURE_COLORS = [
    "#3498db", "#e74c3c", "#2ecc71", "#f39c12", "#9b59b6",
    "#1abc9c", "#34495e", "#e67e22", "#95a5a6", "#f1c40f"
]