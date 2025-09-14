"""
Appointment model for the Dental Clinic Management System
"""

import sqlite3
from datetime import datetime, timedelta
from utils.constants import DATABASE_NAME


class Appointment:
    def __init__(self, appointment_id=None, date=None, time=None, dentist=None,
                 patient=None, intervention=None, observations=None, centre=None,
                 price=None, paid=None, procedure_color=None, referral_doctor=None,
                 attendance=None, nr_elements=None):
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
        self.referral_doctor = referral_doctor
        self.attendance = attendance
        self.nr_elements = nr_elements
    
    @staticmethod
    def get_all(filter_type="all", filter_value=None):
        """
        Get all appointments with optional filtering
        Returns appointments with proper referral doctor names (not codes)
        
        Args:
            filter_type (str): Type of filter ('all', 'dentist', 'patient', 'payment', 'today', 'following', 'date')
            filter_value (str): Value to filter by
            
        Returns:
            list: List of appointment tuples with referral doctor names and nr_elements
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Base query that joins with doctors table to get actual doctor names
            # Added nr_elements to the select query
            base_query = """
                SELECT a.id, a.date, a.time, a.dentist, a.patient, a.intervention, a.color,
                       a.observations, a.centre, a.price, a.paid, 
                       COALESCE(d.name, a.referral_doctor, '') as referral_doctor_name,
                       a.attendance, COALESCE(a.nr_elements, 1) as nr_elements
                FROM appointments a
                LEFT JOIN doctors d ON a.referral_doctor = d.name
            """
            
            if filter_type == "all":
                cursor.execute(f"{base_query} ORDER BY a.date, a.time")
            elif filter_type == "today":
                # Get ALL today's appointments (no time filtering) - FIXED datetime import issue
                today_str = datetime.now().strftime('%d-%m-%Y')
                
                cursor.execute(f"""
                    {base_query}
                    WHERE a.date = ?
                    ORDER BY a.time
                """, (today_str,))
            elif filter_type == "following":
                # Get all appointments and filter in Python for better date/time handling
                now = datetime.now()
                
                # First get all appointments
                cursor.execute(f"{base_query} ORDER BY a.date, a.time")
                all_appointments = cursor.fetchall()
                
                # Filter for appointments after current time
                following_appointments = []
                for apt in all_appointments:
                    try:
                        # Convert DD-MM-YYYY to datetime object
                        apt_datetime = datetime.strptime(f"{apt[1]} {apt[2]}", "%d-%m-%Y %H:%M")
                        if apt_datetime > now:
                            following_appointments.append(apt)
                    except (ValueError, IndexError):
                        # Skip appointments with invalid date/time
                        continue
                
                conn.close()
                return following_appointments
            elif filter_type == "date" and filter_value:
                # Get appointments for specific date
                # Convert YYYY-MM-DD to DD-MM-YYYY format that's stored in database
                try:
                    # Parse YYYY-MM-DD and convert to DD-MM-YYYY
                    date_obj = datetime.strptime(filter_value, "%Y-%m-%d")
                    db_date_format = date_obj.strftime("%d-%m-%Y")
                    
                    cursor.execute(f"""
                        {base_query}
                        WHERE a.date = ?
                        ORDER BY a.time
                    """, (db_date_format,))
                except Exception as e:
                    print(f"DEBUG: Date conversion error: {e}")
                    # Fallback - try original format
                    cursor.execute(f"""
                        {base_query}
                        WHERE a.date = ?
                        ORDER BY a.time
                    """, (filter_value,))
            elif filter_type == "dentist":
                cursor.execute(f"{base_query} WHERE a.dentist LIKE ? ORDER BY a.date, a.time",
                             (f"%{filter_value}%",))
            elif filter_type.startswith("patient_"):
                patient_name = filter_type.replace("patient_", "")
                cursor.execute(f"{base_query} WHERE a.patient LIKE ? ORDER BY a.date, a.time",
                             (f"%{patient_name}%",))
            elif filter_type.startswith("payment_"):
                payment_status = filter_type.replace("payment_", "")
                cursor.execute(f"{base_query} WHERE a.paid = ? ORDER BY a.date, a.time",
                             (payment_status,))
            else:
                cursor.execute(f"{base_query} WHERE a.dentist LIKE ? ORDER BY a.date, a.time",
                             (f"%{filter_type}%",))
            
            appointments = cursor.fetchall()
            conn.close()
            return appointments
            
        except sqlite3.Error as e:
            print(f"Error fetching appointments: {e}")
            return []
    
    @staticmethod
    def create(date, time, dentist, patient, intervention, color, observations="",
               centre="", price="0", paid="No", referral_doctor="", attendance="pending", nr_elements="1"):
        """
        Create a new appointment
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Get first procedure's color for line coloring
            first_procedure = intervention.split(',')[0].strip() if intervention else ""
            cursor.execute("SELECT color FROM medical_procedures WHERE name = ?", (first_procedure,))
            color_result = cursor.fetchone()
            procedure_color = color_result[0] if color_result else '#3498db'
            
            # Insert appointment with nr_elements
            cursor.execute("""
                INSERT INTO appointments (date, time, dentist, patient, intervention, color,
                                        observations, centre, price, paid, procedure_color, 
                                        referral_doctor, attendance, nr_elements)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (date, time, dentist, patient, intervention, color, observations,
                  centre, price or 0, paid, procedure_color, referral_doctor, attendance, nr_elements or 1))
            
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
    def update(appointment_id, date, time, dentist, patient, intervention, color,
               observations="", centre="", price="0", paid="No", referral_doctor="", 
               attendance="pending", nr_elements="1"):
        """
        Update an existing appointment
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Get first procedure's color for line coloring
            first_procedure = intervention.split(',')[0].strip() if intervention else ""
            cursor.execute("SELECT color FROM medical_procedures WHERE name = ?", (first_procedure,))
            color_result = cursor.fetchone()
            procedure_color = color_result[0] if color_result else '#3498db'
            
            # Update appointment with nr_elements
            cursor.execute("""
                UPDATE appointments SET date=?, time=?, dentist=?, patient=?, intervention=?, color=?,
                observations=?, centre=?, price=?, paid=?, procedure_color=?, 
                referral_doctor=?, attendance=?, nr_elements=?
                WHERE id=?
            """, (date, time, dentist, patient, intervention, color, observations,
                  centre, price or 0, paid, procedure_color, referral_doctor, 
                  attendance, nr_elements or 1, appointment_id))
            
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error updating appointment: {e}")
            return False
    
    @staticmethod
    def update_attendance(appointment_id, attendance):
        """
        Update attendance status for an appointment
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            cursor.execute("UPDATE appointments SET attendance = ? WHERE id = ?", 
                          (attendance, appointment_id))
            conn.commit()
            conn.close()
            return True
            
        except sqlite3.Error as e:
            print(f"Error updating attendance: {e}")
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
            
            now = datetime.now()
            # Subtract 15 minutes to create the buffer
            time_threshold = now - timedelta(minutes=15)

            # Format for comparison (assuming your time column stores time as string like "09:30")
            current_date = now.strftime('%d-%m-%Y')
            current_time = time_threshold.strftime('%H:%M')

            # Query to get remaining appointments for today
            cursor.execute("""
                SELECT COUNT(*) FROM appointments 
                WHERE date = ? AND time >= ?
            """, (current_date, current_time))
            count = cursor.fetchone()[0]
            
            conn.close()
            return count
            
        except sqlite3.Error as e:
            print(f"Error getting today's appointments: {e}")
            return 0