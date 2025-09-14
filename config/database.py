"""
Database configuration and initialization for the Dental Clinic Management System
"""

import sqlite3
from utils.constants import DATABASE_NAME, DEFAULT_PROCEDURES


class DatabaseManager:
    def __init__(self, db_name=DATABASE_NAME):
        self.db_name = db_name
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_name)
    
    def initialize_database(self):
        """Initialize database with default data"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            self._create_users_table(cursor)
            self._create_medical_procedures_table(cursor)
            self._create_patients_table(cursor)
            self._create_appointments_table(cursor)
            self._create_doctors_table(cursor)
            self._create_medical_centres_table(cursor)
            self._create_colors_table(cursor)  # NEW: Colors table
            
            self._add_default_users(cursor)
            self._add_default_procedures(cursor)
            self._add_default_colors(cursor)  # NEW: Add default colors
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Database initialization error: {e}")
    
    def _create_users_table(self, cursor):
        """Create users table"""
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'dentist'
            )
        """)
    
    def _create_medical_procedures_table(self, cursor):
        """Create medical procedures table with color support"""
        cursor.execute("PRAGMA table_info(medical_procedures)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if not columns:  # Table doesn't exist
            cursor.execute("""
                CREATE TABLE medical_procedures (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    color TEXT DEFAULT '#3498db'
                )
            """)
        elif 'color' not in columns:  # Table exists but no color column
            cursor.execute("ALTER TABLE medical_procedures ADD COLUMN color TEXT DEFAULT '#3498db'")
            print("Added color column to existing medical_procedures table")
    
    def _create_patients_table(self, cursor):
        """Create patients table"""
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                date_of_birth TEXT,
                notes TEXT
            )
        """)
    
    def _create_appointments_table(self, cursor):
        """Create appointments table with all new fields including nr_elements"""
        cursor.execute("PRAGMA table_info(appointments)")
        apt_columns = [column[1] for column in cursor.fetchall()]
        
        if not apt_columns:  # Table doesn't exist
            cursor.execute("""
                CREATE TABLE appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    time TEXT,
                    dentist TEXT,
                    patient TEXT,
                    intervention TEXT,
                    color TEXT,
                    observations TEXT,
                    centre TEXT,
                    price TEXT,
                    paid TEXT,
                    procedure_color TEXT DEFAULT '#3498db',
                    referral_doctor TEXT DEFAULT '',
                    attendance TEXT DEFAULT 'pending',
                    nr_elements INTEGER DEFAULT 1
                )
            """)
        else:  # Table exists, check for missing columns
            if 'procedure_color' not in apt_columns:
                cursor.execute("ALTER TABLE appointments ADD COLUMN procedure_color TEXT DEFAULT '#3498db'")
                print("Added procedure_color column to existing appointments table")
            if 'referral_doctor' not in apt_columns:
                cursor.execute("ALTER TABLE appointments ADD COLUMN referral_doctor TEXT DEFAULT ''")
                print("Added referral_doctor column to existing appointments table")
            if 'attendance' not in apt_columns:
                cursor.execute("ALTER TABLE appointments ADD COLUMN attendance TEXT DEFAULT 'pending'")
                print("Added attendance column to existing appointments table")
            if 'nr_elements' not in apt_columns:  # NEW: Add nr_elements column
                cursor.execute("ALTER TABLE appointments ADD COLUMN nr_elements INTEGER DEFAULT 1")
                print("Added nr_elements column to existing appointments table")
            if 'color' not in apt_columns:  # Add color column if missing
                cursor.execute("ALTER TABLE appointments ADD COLUMN color TEXT DEFAULT ''")
                print("Added color column to existing appointments table")
    
    def _create_doctors_table(self, cursor):
        """Create doctors table for referral doctors"""
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        """)
    
    def _create_medical_centres_table(self, cursor):
        """Create medical centres table"""
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS medical_centres (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        """)
    
    def _create_colors_table(self, cursor):
        """Create colors table - NEW"""
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS colors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                color TEXT UNIQUE NOT NULL
            )
        """)
    
    def _add_default_users(self, cursor):
        """Add default users if none exist"""
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            users = [
                ('admin', 'admin123', 'admin'),
                ('dentist1', 'pass123', 'dentist'),
                ('dentist2', 'pass123', 'dentist')
            ]
            cursor.executemany("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", users)
    
    def _add_default_procedures(self, cursor):
        """Add default medical procedures"""
        cursor.execute("SELECT COUNT(*) FROM medical_procedures")
        if cursor.fetchone()[0] == 0:
            cursor.executemany("INSERT INTO medical_procedures (name, color) VALUES (?, ?)", DEFAULT_PROCEDURES)
    
    def _add_default_colors(self, cursor):
        """Add default colors - NEW"""
        from utils.constants import PROCEDURE_COLORS
        
        cursor.execute("SELECT COUNT(*) FROM colors")
        if cursor.fetchone()[0] == 0:
            # Convert hex colors to color names
            color_names = [
                "Albastru", "Roșu", "Verde", "Portocaliu", "Mov", 
                "Turcoaz", "Galben Deschis", "Portocaliu Închis", "Gri", "Galben",
                "Roz Aprins", "Turcoaz Închis", "Roz Deschis", "Verde Pal", "Prună",
                "Khaki", "Coral", "Albastru Cer", "Maro Deschis", "Grâu",
                "Roz Mistios", "Cyan Deschis", "Galben Auriu", "Gri Deschis", "Somon Deschis",
                "Verde Marin", "Albastru Deschis", "Galben Deschis", "Piersică", "Mov Deschis"
            ]
            
            color_data = [(name,) for name in color_names[:30]]  # First 30 colors
            cursor.executemany("INSERT INTO colors (color) VALUES (?)", color_data)