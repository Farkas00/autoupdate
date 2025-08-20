"""
Appointment model for the Dental Clinic Management System
"""

import sqlite3
from datetime import datetime
from utils.constants import DATABASE_NAME


class Appointment:
    def __init__(self, appointment_id=None, date=None, time=None, dentist=None,
                 patient=None, intervention=None, observations=None, centre=None,
                 price=None, paid=None, procedure_color=None):
        self.id = appointment_id
        self.date = date
        self.time = time
        self.dentist = dentist
        self.patient = patient
        self.intervention = intervention
        self.observations = observations
        self.centre = centre
        self.price = price
        self.paid = paid
        self.procedure_color = procedure_color
    
    @staticmethod
    def get_all(filter_type="all", filter_value=None):
        """
        Get all appointments with optional filtering
        
        Args:
            filter_type (str): Type of filter ('all', 'dentist', 'patient', 'payment')
            filter_value (str): Value to filter by
            
        Returns:
            list: List of appointment tuples
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            if filter_type == "all":
                cursor.execute("SELECT * FROM appointments ORDER BY date, time")
            elif filter_type == "dentist":
                cursor.execute("SELECT * FROM appointments WHERE dentist LIKE ? ORDER BY date, time",
                             (f"%{filter_value}%",))
            elif filter_type.startswith("patient_"):
                patient_name = filter_type.replace("patient_", "")
                cursor.execute("SELECT * FROM appointments WHERE patient LIKE ? ORDER BY date, time",
                             (f"%{patient_name}%",))
            elif filter_type.startswith("payment_"):
                payment_status = filter_type.replace("payment_", "")
                cursor.execute("SELECT * FROM appointments WHERE paid = ? ORDER BY date, time",
                             (payment_status,))
            else:
                cursor.execute("SELECT * FROM appointments WHERE dentist LIKE ? ORDER BY date, time",
                             (f"%{filter_type}%",))
            
            appointments = cursor.fetchall()
            conn.close()
            return appointments
            
        except sqlite3.Error as e:
            print(f"Error fetching appointments: {e}")
            return []
    
    @staticmethod
    def create(date, time, dentist, patient, intervention, observations="", 
               centre="", price="0", paid="No"):
        """
        Create a new appointment
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Get procedure color
            cursor.execute("SELECT color FROM medical_procedures WHERE name = ?", (intervention,))
            color_result = cursor.fetchone()
            procedure_color = color_result[0] if color_result else '#3498db'
            
            # Insert appointment
            cursor.execute("""
                INSERT INTO appointments (date, time, dentist, patient, intervention, 
                                        observations, centre, price, paid, procedure_color)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (date, time, dentist, patient, intervention, observations,
                  centre, price or 0, paid, procedure_color))
            
            # Add patient if not exists
            cursor.execute("SELECT COUNT(*) FROM patients WHERE name = ?", (patient,))
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO patients (name) VALUES (?)", (patient,))
            
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error creating appointment: {e}")
            return False
    
    @staticmethod
    def update(appointment_id, date, time, dentist, patient, intervention, 
               observations="", centre="", price="0", paid="No"):
        """
        Update an existing appointment
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Get procedure color
            cursor.execute("SELECT color FROM medical_procedures WHERE name = ?", (intervention,))
            color_result = cursor.fetchone()
            procedure_color = color_result[0] if color_result else '#3498db'
            
            # Update appointment
            cursor.execute("""
                UPDATE appointments SET date=?, time=?, dentist=?, patient=?, intervention=?, 
                observations=?, centre=?, price=?, paid=?, procedure_color=?
                WHERE id=?
            """, (date, time, dentist, patient, intervention, observations,
                  centre, price or 0, paid, procedure_color, appointment_id))
            
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error updating appointment: {e}")
            return False
    
    @staticmethod
    def delete(appointment_id):
        """
        Delete an appointment
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error deleting appointment: {e}")
            return False
    
    @staticmethod
    def get_today_count():
        """Get count of today's appointments"""
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            today = datetime.now().strftime('%d-%m-%Y')
            cursor.execute("SELECT COUNT(*) FROM appointments WHERE date = ?", (today,))
            count = cursor.fetchone()[0]
            
            conn.close()
            return count
            
        except sqlite3.Error as e:
            print(f"Error getting today's appointments: {e}")
            return 0