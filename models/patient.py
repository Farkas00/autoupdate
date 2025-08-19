"""
Patient model for the Dental Clinic Management System
"""

import sqlite3
from utils.constants import DATABASE_NAME


class Patient:
    def __init__(self, patient_id=None, name=None, phone=None, email=None,
                 address=None, date_of_birth=None, notes=None):
        self.id = patient_id
        self.name = name
        self.phone = phone
        self.email = email
        self.address = address
        self.date_of_birth = date_of_birth
        self.notes = notes
    
    @staticmethod
    def get_all_with_stats():
        """
        Get all patients with their appointment statistics
        
        Returns:
            list: List of patient data with stats
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT DISTINCT 
                    a.patient as name,
                    MAX(a.date) as last_visit,
                    (SELECT MIN(date) FROM appointments WHERE patient = a.patient AND date > date('now')) as next_appointment,
                    COUNT(a.id) as total_visits
                FROM appointments a
                WHERE a.patient IS NOT NULL AND a.patient != ''
                GROUP BY a.patient
                ORDER BY a.patient
            """)
            
            patients = cursor.fetchall()
            conn.close()
            return patients
            
        except sqlite3.Error as e:
            print(f"Error loading patients: {e}")
            return []
    
    @staticmethod
    def get_detailed_info(patient_name):
        """
        Get detailed information for a specific patient
        
        Args:
            patient_name (str): Name of the patient
            
        Returns:
            dict: Detailed patient information
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Get patient basic info
            cursor.execute("SELECT * FROM patients WHERE name = ?", (patient_name,))
            patient_data = cursor.fetchone()
            
            # Get comprehensive appointment statistics
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_appointments,
                    MAX(date) as last_visit,
                    MIN(CASE WHEN date > date('now') THEN date END) as next_appointment,
                    SUM(CASE WHEN price != '' AND price IS NOT NULL THEN CAST(price AS REAL) ELSE 0 END) as total_spent,
                    SUM(CASE WHEN paid = 'Yes' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as paid_amount,
                    SUM(CASE WHEN paid = 'No' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as outstanding,
                    (SELECT dentist FROM appointments WHERE patient = ? GROUP BY dentist ORDER BY COUNT(*) DESC LIMIT 1) as primary_dentist
                FROM appointments 
                WHERE patient = ?
            """, (patient_name, patient_name))
            
            stats = cursor.fetchone()
            
            # Get procedure breakdown
            cursor.execute("""
                SELECT intervention, COUNT(*) as count, 
                       SUM(CASE WHEN price != '' THEN CAST(price AS REAL) ELSE 0 END) as total_cost
                FROM appointments 
                WHERE patient = ? AND intervention IS NOT NULL
                GROUP BY intervention
                ORDER BY count DESC
            """, (patient_name,))
            procedures = cursor.fetchall()
            
            conn.close()
            
            return {
                'basic_info': patient_data,
                'stats': stats,
                'procedures': procedures
            }
            
        except sqlite3.Error as e:
            print(f"Error getting patient details: {e}")
            return None
    
    @staticmethod
    def add_test_data():
        """Add test patient and appointment data"""
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Test appointments
            test_appointments = [
                ('2024-12-20', '09:00', 'dentist1', 'Vladone', 'Consultație', 'Regular checkup', 'Center 1', '150', 'Yes'),
                ('2024-12-21', '10:30', 'dentist2', 'Alex', 'Curățare dentară', 'Deep cleaning', 'Center 2', '200', 'No'),
                ('2024-12-22', '14:00', 'dentist1', 'Maria Popescu', 'Plombă', 'Cavity filling', 'Center 1', '300', 'Yes'),
                ('2024-12-23', '11:00', 'dentist2', 'Ion Ionescu', 'Extracție', 'Wisdom tooth', 'Center 2', '250', 'No'),
                ('2024-12-24', '15:30', 'admin', 'Ana Marinescu', 'Canal radicular', 'Root canal treatment', 'Center 1', '500', 'Yes'),
                ('2025-01-15', '09:30', 'dentist1', 'Vladone', 'Curățare dentară', 'Follow-up cleaning', 'Center 1', '180', 'No'),
                ('2025-02-10', '14:00', 'dentist2', 'Maria Popescu', 'Consultație', 'Check-up appointment', 'Center 2', '120', 'No'),
            ]
            
            for appointment in test_appointments:
                cursor.execute("""
                    INSERT OR IGNORE INTO appointments (date, time, dentist, patient, intervention, observations, centre, price, paid)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, appointment)
            
            # Test patients
            test_patients = [
                ('Vladone', '+40123456789', 'vladone@email.com', 'Strada Principala 123, Oradea', '1985-03-15', 'Regular patient, prefers morning appointments'),
                ('Alex', '+40987654321', 'alex@email.com', 'Bulevardul Decebal 45, Oradea', '1992-07-22', 'New patient, dental anxiety'),
                ('Maria Popescu', '+40555123456', 'maria.popescu@email.com', 'Strada Mihai Viteazu 67, Oradea', '1978-11-30', 'Long-term patient, complex dental work'),
                ('Ion Ionescu', '+40666789012', 'ion.ionescu@email.com', 'Aleea Parcului 12, Oradea', '1995-06-18', 'Student, prefers afternoon appointments'),
                ('Ana Marinescu', '+40777345678', 'ana.marinescu@email.com', 'Bulevardul Republicii 89, Oradea', '1982-09-25', 'VIP patient, emergency contact available'),
            ]
            
            for patient in test_patients:
                cursor.execute("""
                    INSERT OR IGNORE INTO patients (name, phone, email, address, date_of_birth, notes)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, patient)
            
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error adding test data: {e}")
            return False