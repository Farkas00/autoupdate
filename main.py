from tkinter import *
from tkinter import ttk
from tkinter import Frame
import sqlite3
from datetime import datetime, timedelta

class DentalApp:
    def __init__(self):
        self.root = Tk()
        self.root.title("Dental Clinic")
        self.root.geometry("1280x720")
        
        # Container for all frames
        self.container = Frame(self.root)
        self.container.pack(fill="both", expand=True)

        # Configure container grid to allow centering
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Initialize appointment filter
        self.appointment_filter = "all"
        
        # Dictionary to store frames
        self.frames = {}
        
        # Create all frames - UPDATED TO INCLUDE NEW FRAMES
        for FrameClass in (LoginFrame, DashboardFrame, AppointmentsFrame, AddAppointmentFrame, ReportsFrame, SettingsFrame):
            frame = FrameClass(self.container, self)
            self.frames[FrameClass.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")
        
        # Show login frame first
        self.show_frame("LoginFrame")
    
    def show_frame(self, frame_name):
        frame = self.frames[frame_name]
        frame.tkraise()  # Bring frame to front

class LoginFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent)
        self.controller = controller
        
        # Configure the LoginFrame to expand
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Create main container frame for centering
        main_frame = Frame(self)
        main_frame.grid(row=0, column=0)
        
        # Title
        ttk.Label(main_frame, text="Login Screen", font=("Arial", 16)).pack(pady=20)
        
        # Username field
        ttk.Label(main_frame, text="Username:").pack(pady=5)
        self.username_entry = ttk.Entry(main_frame, width=30)
        self.username_entry.pack(pady=5)
        
        # Password field
        ttk.Label(main_frame, text="Password:").pack(pady=5)
        self.password_entry = ttk.Entry(main_frame, width=30, show="*")
        self.password_entry.pack(pady=5)
        
        # Login button
        ttk.Button(main_frame, text="Login",
                  command=self.verify_login).pack(pady=20)

        self.error_label = ttk.Label(main_frame, text="", foreground="red")
        self.error_label.pack(pady=5)

    def verify_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            self.error_label.config(text="Please enter both username and password")
            return
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()

            cursor.execute("""
                SELECT user_id, username, role FROM users 
                WHERE username = ? AND password_hash = ?
            """, (username, password)) 
            
            user = cursor.fetchone()
            
            if user is not None:
                user_id, username, role = user
                self.controller.current_user = {'id': user_id, 'username': username, 'role': role}
                self.controller.show_frame("DashboardFrame")
                self.clear_fields()
            else:
                self.error_label.config(text="Invalid username or password")
                
            conn.close()
                
        except sqlite3.Error as e:
            self.error_label.config(text="Database error occurred")
            print(f"Database error: {e}")
    
    def clear_fields(self):
        self.username_entry.delete(0, END)
        self.password_entry.delete(0, END)
        self.error_label.config(text="")

class DashboardFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent)
        self.controller = controller
        
        # Configure the DashboardFrame to expand
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Create main container frame for centering
        main_frame = Frame(self, bg="#f0f8ff")
        main_frame.grid(row=0, column=0, padx=20, pady=20)
        
        # Welcome message
        welcome_text = "Welcome to Dental Clinic"
        if hasattr(controller, 'current_user') and controller.current_user:
            welcome_text = f"Welcome, {controller.current_user['username']}!"
        
        ttk.Label(main_frame, text=welcome_text, font=("Arial", 16, "bold"), 
                 background="#f0f8ff", foreground="#2c3e50").pack(pady=(10, 20))
        
        # Quick stats in a more compact format
        self.stats_frame = Frame(main_frame, bg="#f0f8ff")
        self.stats_frame.pack(pady=(0, 15))
        
        # Create two-line stats display for better fit
        self.stats_line1 = ttk.Label(self.stats_frame, text="📊 Loading statistics...", 
                 font=("Arial", 10), background="#f0f8ff", foreground="#7f8c8d")
        self.stats_line1.pack()
        
        self.stats_line2 = ttk.Label(self.stats_frame, text="", 
                 font=("Arial", 9), background="#f0f8ff", foreground="#7f8c8d")
        self.stats_line2.pack()
        
        # Create 2-column layout for buttons
        buttons_container = Frame(main_frame, bg="#f0f8ff")
        buttons_container.pack()
        
        # Left column - Appointments
        left_frame = Frame(buttons_container, bg="#f0f8ff")
        left_frame.pack(side="left", padx=(0, 30))
        
        ttk.Label(left_frame, text="📅 Appointments", font=("Arial", 12, "bold"), 
                 background="#f0f8ff", foreground="#2980b9").pack(pady=(0, 10))
        
        button_style = {"width": 22}
        
        ttk.Button(left_frame, text="👨‍⚕️ Dentist1", 
                  command=self.view_dentist1_appointments, **button_style).pack(pady=4)
        
        ttk.Button(left_frame, text="👩‍⚕️ Dentist2", 
                  command=self.view_dentist2_appointments, **button_style).pack(pady=4)
        
        ttk.Button(left_frame, text="📋 Your Appointments", 
                  command=self.view_user_appointments, **button_style).pack(pady=4)
        
        ttk.Button(left_frame, text="➕ New Appointment", 
                  command=lambda: controller.show_frame("AddAppointmentFrame"), **button_style).pack(pady=4)
        
        # Right column - Management
        right_frame = Frame(buttons_container, bg="#f0f8ff")
        right_frame.pack(side="left")
        
        ttk.Label(right_frame, text="🏥 Management", font=("Arial", 12, "bold"), 
                 background="#f0f8ff", foreground="#27ae60").pack(pady=(0, 10))
        
        ttk.Button(right_frame, text="👥 Manage Patients", 
                  command=self.manage_patients, **button_style).pack(pady=4)
        
        ttk.Button(right_frame, text="📊 Reports & Analytics", 
                  command=self.view_reports, **button_style).pack(pady=4)
        
        ttk.Button(right_frame, text="⚙️ Settings", 
                  command=self.open_settings, **button_style).pack(pady=4)
        
        ttk.Button(right_frame, text="🚪 Logout", 
                  command=lambda: controller.show_frame("LoginFrame"), **button_style).pack(pady=4)
        
        # Load real statistics
        self.load_dashboard_stats()
    
    def load_dashboard_stats(self):
        """Load real statistics from database"""
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            # Get today's date
            today = datetime.now().strftime('%Y-%m-%d')
            
            # Get this week's date range (Monday to Sunday)
            current_date = datetime.now()
            days_since_monday = current_date.weekday()
            monday = current_date - timedelta(days=days_since_monday)
            week_start = monday.strftime('%Y-%m-%d')
            
            # Count today's appointments
            cursor.execute("SELECT COUNT(*) FROM appointments WHERE date = ?", (today,))
            today_count = cursor.fetchone()[0]
            
            # Count this week's appointments
            cursor.execute("SELECT COUNT(*) FROM appointments WHERE date >= ?", (week_start,))
            week_count = cursor.fetchone()[0]
            
            # Count total appointments
            cursor.execute("SELECT COUNT(*) FROM appointments")
            total_count = cursor.fetchone()[0]
            
            # Calculate revenue this month
            current_month = datetime.now().strftime('%Y-%m')
            cursor.execute("""
                SELECT SUM(CAST(price AS REAL)) 
                FROM appointments 
                WHERE date LIKE ? AND price != '' AND price IS NOT NULL
            """, (f"{current_month}%",))
            
            monthly_revenue = cursor.fetchone()[0] or 0
            
            conn.close()
            
            # Update with two-line compact format
            stats_line1 = f"📊 Today: {today_count}  |  This Week: {week_count}  |  Total: {total_count}"
            stats_line2 = f"💰 Monthly Revenue: ${monthly_revenue:.2f}"
            
            self.stats_line1.config(text=stats_line1)
            self.stats_line2.config(text=stats_line2)
            
        except sqlite3.Error as e:
            print(f"Error loading dashboard stats: {e}")
            self.stats_line1.config(text="📊 Error loading statistics")
            self.stats_line2.config(text="")
    
    def tkraise(self, aboveThis=None):
        """Override tkraise to reload stats when frame is shown"""
        super().tkraise(aboveThis)
        self.load_dashboard_stats()
    
    def view_dentist1_appointments(self):
        self.controller.appointment_filter = "dentist1"
        self.controller.show_frame("AppointmentsFrame")
    
    def view_dentist2_appointments(self):
        self.controller.appointment_filter = "dentist2"
        self.controller.show_frame("AppointmentsFrame")
    
    def view_user_appointments(self):
        self.controller.appointment_filter = "user"
        self.controller.show_frame("AppointmentsFrame")
    
    def manage_patients(self):
        print("Opening Patient Management...")
    
    def view_reports(self):
        self.controller.show_frame("ReportsFrame")
    
    def open_settings(self):
        self.controller.show_frame("SettingsFrame")

class AppointmentsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent)
        self.controller = controller
        
        ttk.Label(self, text="Appointments", font=("Arial", 16)).pack(pady=20)
        table_frame = Frame(self)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        columns = ("ID", "Date", "Time", "Dentist", "Patient", "Intervention", "Observations", "Centre", "Price", "Paid")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Define column headings and widths
        self.tree.heading("ID", text="ID")
        self.tree.heading("Date", text="Data")
        self.tree.heading("Time", text="Ora")
        self.tree.heading("Dentist", text="Nume Doctor")
        self.tree.heading("Patient", text="Nume Pacient")
        self.tree.heading("Intervention", text="Tip Lucrare")
        self.tree.heading("Observations", text="Observatii")
        self.tree.heading("Centre", text="Centru Frezaj")
        self.tree.heading("Price", text="Pret")
        self.tree.heading("Paid", text="Achitat")
        
        # Set column widths
        self.tree.column("ID", width=50)
        self.tree.column("Date", width=100)
        self.tree.column("Time", width=80)
        self.tree.column("Dentist", width=120)
        self.tree.column("Patient", width=120)
        self.tree.column("Intervention", width=150)
        self.tree.column("Observations", width=150)
        self.tree.column("Price", width=80)
        self.tree.column("Centre", width=100)
        self.tree.column("Paid", width=50)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack table and scrollbar
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Button frame
        button_frame = Frame(self)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text="Refresh Data", 
                  command=self.load_appointments).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Add an Appointment",
                command=lambda: controller.show_frame("AddAppointmentFrame")).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Back to Dashboard", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack(side="left", padx=5)

        # Load appointments when frame is created
        self.load_appointments()
    
    def load_appointments(self):
        """Load appointments from database based on current filter"""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            # Create appointments table if it doesn't exist
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT,
                    time TEXT,
                    dentist TEXT,
                    patient TEXT,
                    intervention TEXT,
                    observations TEXT,
                    centre TEXT,
                    price TEXT,
                    paid TEXT
                )
            """)
            
            # Get filter from controller
            filter_type = getattr(self.controller, 'appointment_filter', 'all')
            
            if filter_type == "dentist1":
                # You can customize the dentist name here
                cursor.execute("SELECT * FROM appointments WHERE dentist LIKE ? ORDER BY date, time", ("%Dentist1%",))
            elif filter_type == "dentist2":
                cursor.execute("SELECT * FROM appointments WHERE dentist LIKE ? ORDER BY date, time", ("%Dentist2%",))
            elif filter_type == "user":
                # Show appointments for current user (you can modify this logic)
                if hasattr(self.controller, 'current_user') and self.controller.current_user:
                    username = self.controller.current_user['username']
                    cursor.execute("SELECT * FROM appointments WHERE patient LIKE ? OR dentist LIKE ? ORDER BY date, time", 
                                 (f"%{username}%", f"%{username}%"))
                else:
                    cursor.execute("SELECT * FROM appointments ORDER BY date, time")
            else:  # "all" or any other value
                cursor.execute("SELECT * FROM appointments ORDER BY date, time")
            
            appointments = cursor.fetchall()
            
            # Insert data into treeview
            for appointment in appointments:
                self.tree.insert("", "end", values=appointment)
            
            conn.close()
            
            # Update title based on filter
            if hasattr(self, 'title_label'):
                self.title_label.destroy()
            
            title_text = "All Appointments"
            if filter_type == "dentist1":
                title_text = "Dentist 1 Appointments"
            elif filter_type == "dentist2":
                title_text = "Dentist 2 Appointments"
            elif filter_type == "user":
                title_text = "Your Appointments"
            
            # Update the title (we need to access the label)
            for widget in self.winfo_children():
                if isinstance(widget, ttk.Label):
                    widget.config(text=title_text)
                    break
                    
        except sqlite3.Error as e:
            print(f"Database error: {e}")
    
    def tkraise(self, aboveThis=None):
        """Override tkraise to reload data when frame is shown"""
        super().tkraise(aboveThis)
        self.load_appointments()

class AddAppointmentFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent)
        self.controller = controller
        
        # Configure for centering
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Create scrollable frame
        main_frame = Frame(self)
        main_frame.grid(row=0, column=0)
        
        # Title
        ttk.Label(main_frame, text="Add New Appointment", font=("Arial", 16, "bold")).pack(pady=20)
        
        # Form fields
        ttk.Label(main_frame, text="Dentist:").pack(pady=5)
        self.dentist_entry = ttk.Entry(main_frame, width=30)
        self.dentist_entry.pack(pady=5)
        
        ttk.Label(main_frame, text="Patient:").pack(pady=5)
        self.patient_entry = ttk.Entry(main_frame, width=30)
        self.patient_entry.pack(pady=5)
        
        ttk.Label(main_frame, text="Date (YYYY-MM-DD):").pack(pady=5)
        self.date_entry = ttk.Entry(main_frame, width=30)
        self.date_entry.pack(pady=5)
        
        ttk.Label(main_frame, text="Time (HH:MM):").pack(pady=5)
        self.time_entry = ttk.Entry(main_frame, width=30)
        self.time_entry.pack(pady=5)
        
        ttk.Label(main_frame, text="Medical Procedure:").pack(pady=5)
        self.intervention_combo = ttk.Combobox(main_frame, width=27, state="readonly")
        self.intervention_combo.pack(pady=5)
        
        ttk.Label(main_frame, text="Observations:").pack(pady=5)
        self.observations_entry = ttk.Entry(main_frame, width=30)
        self.observations_entry.pack(pady=5)
        
        ttk.Label(main_frame, text="Centre:").pack(pady=5)
        self.centre_entry = ttk.Entry(main_frame, width=30)
        self.centre_entry.pack(pady=5)
        
        ttk.Label(main_frame, text="Price:").pack(pady=5)
        self.price_entry = ttk.Entry(main_frame, width=30)
        self.price_entry.pack(pady=5)
        
        ttk.Label(main_frame, text="Paid (Yes/No):").pack(pady=5)
        self.paid_combo = ttk.Combobox(main_frame, width=27, values=["No", "Yes"], state="readonly")
        self.paid_combo.set("No")
        self.paid_combo.pack(pady=5)
        
        # Error/Success message
        self.message_label = ttk.Label(main_frame, text="", foreground="red")
        self.message_label.pack(pady=10)
        
        # Buttons
        button_frame = Frame(main_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Save Appointment", 
                  command=self.save_appointment).pack(side="left", padx=10)
        ttk.Button(button_frame, text="Back", 
                  command=lambda: controller.show_frame("AppointmentsFrame")).pack(side="left", padx=10)
        
        # Create tables and load medical procedures on frame creation
        self.create_procedures_table()
        self.load_medical_procedures()
    
    def create_procedures_table(self):
        """Create medical procedures table if it doesn't exist"""
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS medical_procedures (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL
                )
            """)
            
            # Check if table is empty and add default procedures
            cursor.execute("SELECT COUNT(*) FROM medical_procedures")
            count = cursor.fetchone()[0]
            
            if count == 0:
                # Add default medical procedures
                default_procedures = [
                    "Curățare dentară",
                    "Plombă",
                    "Extracție",
                    "Albire dentară",
                    "Canal radicular",
                    "Coroană dentară",
                    "Detartraj",
                    "Implant dentar",
                    "Proteză dentară",
                    "Tratament gingival",
                    "Radiografie dentară",
                    "Consultație"
                ]
                
                for procedure in default_procedures:
                    cursor.execute("INSERT OR IGNORE INTO medical_procedures (name) VALUES (?)", (procedure,))
                
                print("Added default medical procedures to database")
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Error creating table: {e}")
    
    def load_medical_procedures(self):
        """Load medical procedures from database"""
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM medical_procedures ORDER BY name")
            procedures = [row[0] for row in cursor.fetchall()]
            self.intervention_combo['values'] = procedures
            conn.close()
        except sqlite3.Error as e:
            print(f"Error loading procedures: {e}")
    
    def save_appointment(self):
        # Get form data
        dentist = self.dentist_entry.get().strip()
        patient = self.patient_entry.get().strip()
        date = self.date_entry.get().strip()
        time = self.time_entry.get().strip()
        intervention = self.intervention_combo.get()
        observations = self.observations_entry.get().strip()
        centre = self.centre_entry.get().strip()
        price = self.price_entry.get().strip()
        paid = self.paid_combo.get()
        
        # Validate required fields
        if not all([dentist, patient, date, time, intervention]):
            self.message_label.config(text="Please fill in all required fields", foreground="red")
            return
        
        # Validate price is numeric
        try:
            if price:
                float(price)
        except ValueError:
            self.message_label.config(text="Price must be a number", foreground="red")
            return
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            # First, let's check what columns exist in the appointments table
            cursor.execute("PRAGMA table_info(appointments)")
            columns_info = cursor.fetchall()
            column_names = [column[1] for column in columns_info]
            
            print(f"Existing columns in appointments table: {column_names}")
            
            # If table doesn't exist or has wrong structure, recreate it
            if not column_names or 'date' not in column_names:
                # Drop existing table if it has wrong structure
                cursor.execute("DROP TABLE IF EXISTS appointments")
                
                # Create new table with correct structure
                cursor.execute("""
                    CREATE TABLE appointments (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        date TEXT,
                        time TEXT,
                        dentist TEXT,
                        patient TEXT,
                        intervention TEXT,
                        observations TEXT,
                        centre TEXT,
                        price TEXT,
                        paid TEXT
                    )
                """)
                print("Recreated appointments table with correct structure")
            
            # Insert appointment
            cursor.execute("""
                INSERT INTO appointments (date, time, dentist, patient, intervention, 
                                        observations, centre, price, paid)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (date, time, dentist, patient, intervention, observations, 
                  centre, price or 0, paid))
            
            conn.commit()
            conn.close()
            
            self.message_label.config(text="Appointment saved successfully!", foreground="green")
            self.clear_form()
            
        except sqlite3.Error as e:
            self.message_label.config(text=f"Database error: {str(e)}", foreground="red")
            print(f"Database error details: {e}")
    
    def clear_form(self):
        """Clear all form fields"""
        self.dentist_entry.delete(0, END)
        self.patient_entry.delete(0, END)
        self.date_entry.delete(0, END)
        self.time_entry.delete(0, END)
        self.intervention_combo.set("")
        self.observations_entry.delete(0, END)
        self.centre_entry.delete(0, END)
        self.price_entry.delete(0, END)
        self.paid_combo.set("No")

class ReportsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent)
        self.controller = controller
        
        # Configure for centering
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        main_frame = Frame(self)
        main_frame.grid(row=0, column=0, padx=20, pady=20)
        
        # Title
        ttk.Label(main_frame, text="📊 Reports & Analytics", font=("Arial", 16, "bold")).pack(pady=20)
        
        # Stats display frame
        self.stats_frame = Frame(main_frame)
        self.stats_frame.pack(pady=20, fill="x")
        
        # Buttons for different reports
        button_frame = Frame(main_frame)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Monthly Revenue Report", 
                  command=self.show_monthly_revenue, width=25).pack(pady=5)
        ttk.Button(button_frame, text="Appointments by Dentist", 
                  command=self.show_dentist_stats, width=25).pack(pady=5)
        ttk.Button(button_frame, text="Popular Procedures", 
                  command=self.show_popular_procedures, width=25).pack(pady=5)
        ttk.Button(button_frame, text="Payment Status Report", 
                  command=self.show_payment_status, width=25).pack(pady=5)
        
        ttk.Button(main_frame, text="Back to Dashboard", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack(pady=20)
        
        # Load initial stats
        self.show_monthly_revenue()
    
    def clear_stats(self):
        """Clear current stats display"""
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
    
    def show_monthly_revenue(self):
        self.clear_stats()
        ttk.Label(self.stats_frame, text="💰 Monthly Revenue Report", 
                 font=("Arial", 14, "bold")).pack(pady=10)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            # Get total revenue this month
            cursor.execute("""
                SELECT SUM(CAST(price AS REAL)) as total_revenue,
                       COUNT(*) as total_appointments,
                       SUM(CASE WHEN paid = 'Yes' THEN CAST(price AS REAL) ELSE 0 END) as paid_revenue
                FROM appointments 
                WHERE date LIKE ? AND price != ''
            """, (f"{datetime.now().strftime('%Y-%m')}%",))
            
            result = cursor.fetchone()
            total_revenue = result[0] or 0
            total_appointments = result[1] or 0
            paid_revenue = result[2] or 0
            
            ttk.Label(self.stats_frame, text=f"Total Appointments: {total_appointments}").pack()
            ttk.Label(self.stats_frame, text=f"Total Revenue: ${total_revenue:.2f}").pack()
            ttk.Label(self.stats_frame, text=f"Paid Revenue: ${paid_revenue:.2f}").pack()
            ttk.Label(self.stats_frame, text=f"Outstanding: ${total_revenue - paid_revenue:.2f}").pack()
            
            conn.close()
        except sqlite3.Error as e:
            ttk.Label(self.stats_frame, text=f"Error: {e}").pack()
    
    def show_dentist_stats(self):
        self.clear_stats()
        ttk.Label(self.stats_frame, text="👨‍⚕️ Appointments by Dentist", 
                 font=("Arial", 14, "bold")).pack(pady=10)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT dentist, COUNT(*) as appointment_count,
                       SUM(CAST(price AS REAL)) as revenue
                FROM appointments 
                WHERE price != ''
                GROUP BY dentist
                ORDER BY appointment_count DESC
            """)
            
            results = cursor.fetchall()
            for dentist, count, revenue in results:
                ttk.Label(self.stats_frame, 
                         text=f"{dentist}: {count} appointments, ${revenue:.2f} revenue").pack()
            
            conn.close()
        except sqlite3.Error as e:
            ttk.Label(self.stats_frame, text=f"Error: {e}").pack()
    
    def show_popular_procedures(self):
        self.clear_stats()
        ttk.Label(self.stats_frame, text="🦷 Popular Procedures", 
                 font=("Arial", 14, "bold")).pack(pady=10)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT intervention, COUNT(*) as procedure_count
                FROM appointments 
                WHERE intervention != ''
                GROUP BY intervention
                ORDER BY procedure_count DESC
                LIMIT 10
            """)
            
            results = cursor.fetchall()
            for procedure, count in results:
                ttk.Label(self.stats_frame, text=f"{procedure}: {count} times").pack()
            
            conn.close()
        except sqlite3.Error as e:
            ttk.Label(self.stats_frame, text=f"Error: {e}").pack()
    
    def show_payment_status(self):
        self.clear_stats()
        ttk.Label(self.stats_frame, text="💳 Payment Status Report", 
                 font=("Arial", 14, "bold")).pack(pady=10)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT paid, COUNT(*) as count, SUM(CAST(price AS REAL)) as amount
                FROM appointments 
                WHERE price != ''
                GROUP BY paid
            """)
            
            results = cursor.fetchall()
            for status, count, amount in results:
                ttk.Label(self.stats_frame, 
                         text=f"{status}: {count} appointments, ${amount:.2f}").pack()
            
            conn.close()
        except sqlite3.Error as e:
            ttk.Label(self.stats_frame, text=f"Error: {e}").pack()

class SettingsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent)
        self.controller = controller
        
        # Configure for centering
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        main_frame = Frame(self)
        main_frame.grid(row=0, column=0, padx=20, pady=20)
        
        # Title
        ttk.Label(main_frame, text="⚙️ Settings", font=("Arial", 16, "bold")).pack(pady=20)
        
        # Medical Procedures Management
        procedures_frame = LabelFrame(main_frame, text="Medical Procedures Management")
        procedures_frame.pack(pady=20, fill="both", expand=True, padx=20)
        
        # Add padding inside the LabelFrame
        inner_frame = Frame(procedures_frame)
        inner_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Add new procedure
        ttk.Label(inner_frame, text="Add New Medical Procedure:").pack(pady=5)
        self.procedure_entry = ttk.Entry(inner_frame, width=40)
        self.procedure_entry.pack(pady=5)
        
        ttk.Button(inner_frame, text="Add Procedure", 
                  command=self.add_procedure).pack(pady=10)
        
        # List of current procedures
        ttk.Label(inner_frame, text="Current Procedures:").pack(pady=(20, 5))
        
        # Listbox with scrollbar
        list_frame = Frame(inner_frame)
        list_frame.pack(pady=10, fill="both", expand=True)
        
        self.procedures_listbox = Listbox(list_frame, height=8)
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.procedures_listbox.yview)
        self.procedures_listbox.configure(yscrollcommand=scrollbar.set)
        
        self.procedures_listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Delete button
        ttk.Button(inner_frame, text="Delete Selected Procedure", 
                  command=self.delete_procedure).pack(pady=10)
        
        # Message label
        self.message_label = ttk.Label(inner_frame, text="", foreground="green")
        self.message_label.pack(pady=5)
        
        # Back button
        ttk.Button(main_frame, text="Back to Dashboard", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack(pady=20)
        
        # Create table first, then load procedures
        self.create_procedures_table()
        self.load_procedures()
    
    def create_procedures_table(self):
        """Create medical procedures table if it doesn't exist"""
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS medical_procedures (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL
                )
            """)
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Error creating table: {e}")
    
    def add_procedure(self):
        procedure_name = self.procedure_entry.get().strip()
        
        if not procedure_name:
            self.message_label.config(text="Please enter a procedure name", foreground="red")
            return
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO medical_procedures (name) VALUES (?)", (procedure_name,))
            conn.commit()
            conn.close()
            
            self.procedure_entry.delete(0, END)
            self.message_label.config(text="Procedure added successfully!", foreground="green")
            self.load_procedures()
            
        except sqlite3.IntegrityError:
            self.message_label.config(text="This procedure already exists", foreground="red")
        except sqlite3.Error as e:
            self.message_label.config(text=f"Database error: {e}", foreground="red")
    
    def delete_procedure(self):
        selection = self.procedures_listbox.curselection()
        if not selection:
            self.message_label.config(text="Please select a procedure to delete", foreground="red")
            return
        
        procedure_name = self.procedures_listbox.get(selection[0])
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            cursor.execute("DELETE FROM medical_procedures WHERE name = ?", (procedure_name,))
            conn.commit()
            conn.close()
            
            self.message_label.config(text="Procedure deleted successfully!", foreground="green")
            self.load_procedures()
            
        except sqlite3.Error as e:
            self.message_label.config(text=f"Database error: {e}", foreground="red")
    
    def load_procedures(self):
        """Load and display current procedures"""
        self.procedures_listbox.delete(0, END)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM medical_procedures ORDER BY name")
            procedures = cursor.fetchall()
            
            for procedure in procedures:
                self.procedures_listbox.insert(END, procedure[0])
            
            conn.close()
        except sqlite3.Error as e:
            print(f"Error loading procedures: {e}")

if __name__ == "__main__":
    app = DentalApp()
    app.root.mainloop()