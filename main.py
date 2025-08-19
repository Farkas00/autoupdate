# Move these imports to the top of the file
from tkinter import *
from tkinter import ttk
from tkinter import Frame, messagebox
import sqlite3
from datetime import datetime, timedelta
import calendar
import bcrypt

def check_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))


class DentalApp:
    def __init__(self):
        self.root = Tk()
        self.root.title("Dental Clinic")
        self.root.geometry("1400x800")
        self.root.configure(bg="#f5f5f5")
        
        # Container for all frames
        self.container = Frame(self.root, bg="#f5f5f5")
        self.container.pack(fill="both", expand=True)

        # Configure container grid to allow centering
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Initialize appointment filter
        self.appointment_filter = "all"
        self.current_user = None
        
        # Dictionary to store frames
        self.frames = {}
        
        # Create all frames
        for FrameClass in (LoginFrame, DashboardFrame, AppointmentsFrame, AddAppointmentFrame, 
                          ReportsFrame, SettingsFrame, ManagePatientsFrame, EditAppointmentFrame):
            frame = FrameClass(self.container, self)
            self.frames[FrameClass.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")
        
        # Initialize database
        self.init_database()
        
        # Show login frame first
        self.show_frame("LoginFrame")
    
    def init_database(self):
        """Initialize database with default data"""
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    role TEXT DEFAULT 'dentist'
                )
            """)
            
            # Add default users if none exist
            cursor.execute("SELECT COUNT(*) FROM users")
            if cursor.fetchone()[0] == 0:
                users = [
                    ('admin', 'admin123', 'admin'),
                    ('dentist1', 'pass123', 'dentist'),
                    ('dentist2', 'pass123', 'dentist')
                ]
                cursor.executemany("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", users)
            
            # Check if medical_procedures table exists and add color column if missing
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
                # Add default procedures
                default_procedures = [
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
                cursor.executemany("INSERT INTO medical_procedures (name, color) VALUES (?, ?)", default_procedures)
            elif 'color' not in columns:  # Table exists but no color column
                cursor.execute("ALTER TABLE medical_procedures ADD COLUMN color TEXT DEFAULT '#3498db'")
                print("Added color column to existing medical_procedures table")
            
            # Create patients table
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
            
            # Check if appointments table exists and add procedure_color column if missing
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
                        observations TEXT,
                        centre TEXT,
                        price TEXT,
                        paid TEXT,
                        procedure_color TEXT DEFAULT '#3498db'
                    )
                """)
            elif 'procedure_color' not in apt_columns:  # Table exists but no procedure_color column
                cursor.execute("ALTER TABLE appointments ADD COLUMN procedure_color TEXT DEFAULT '#3498db'")
                print("Added procedure_color column to existing appointments table")
            
            conn.commit()
            conn.close()
        except sqlite3.Error as e:
            print(f"Database initialization error: {e}")
    
    def show_frame(self, frame_name):
        frame = self.frames[frame_name]
        frame.tkraise()
        
        # Clear any messages when switching frames
        if hasattr(frame, 'clear_messages'):
            frame.clear_messages()

class LoginFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg="#2c3e50")
        self.controller = controller
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Modern login container
        login_container = Frame(self, bg="#ecf0f1", padx=40, pady=40)
        login_container.grid(row=0, column=0)
        
        # Styling
        title_style = {"font": ("Segoe UI", 24, "bold"), "bg": "#ecf0f1", "fg": "#2c3e50"}
        label_style = {"font": ("Segoe UI", 11), "bg": "#ecf0f1", "fg": "#34495e"}
        
        # Title with dental icon
        Label(login_container, text="🦷 Dental Clinic", **title_style).pack(pady=(0, 30))
        
        # Username field
        Label(login_container, text="Username:", **label_style).pack(anchor="w", pady=(0, 5))
        self.username_entry = ttk.Entry(login_container, width=30, font=("Segoe UI", 11))
        self.username_entry.pack(pady=(0, 15))
        
        # Password field
        Label(login_container, text="Password:", **label_style).pack(anchor="w", pady=(0, 5))
        self.password_entry = ttk.Entry(login_container, width=30, show="*", font=("Segoe UI", 11))
        self.password_entry.pack(pady=(0, 20))
        
        # Login button with modern styling
        style = ttk.Style()
        style.configure("Login.TButton", font=("Segoe UI", 11, "bold"))
        
        ttk.Button(login_container, text="Login", style="Login.TButton",
                  command=self.verify_login).pack(pady=(0, 15))

        self.error_label = Label(login_container, text="", fg="#e74c3c", bg="#ecf0f1", font=("Segoe UI", 10))
        self.error_label.pack()
        
        # Bind Enter key
        self.username_entry.bind('<Return>', lambda e: self.verify_login())
        self.password_entry.bind('<Return>', lambda e: self.verify_login())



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
                SELECT user_id, username, password_hash, role FROM users 
                WHERE username = ?
            """, (username,))
            
            user = cursor.fetchone()
            
            if user is not None:
                user_id, db_username, stored_hash, role = user
                if check_password(password, stored_hash):
                    self.controller.current_user = {
                        'id': user_id, 
                        'username': db_username, 
                        'role': role
                    }
                    
                    # Route based on role
                    if role == 'admin':
                        self.controller.show_frame("DashboardFrame")
                    else:
                        self.controller.appointment_filter = db_username
                        self.controller.show_frame("AppointmentsFrame")
                    
                    self.clear_fields()
                else:
                    self.error_label.config(text="Invalid username or password")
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
    
    def clear_messages(self):
        self.error_label.config(text="")

# Complete DashboardFrame class with macOS fix
# Complete DashboardFrame class with macOS fix
class DashboardFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg="#ecf0f1")
        self.controller = controller
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Modern dashboard container
        dashboard_container = Frame(self, bg="#ecf0f1")
        dashboard_container.grid(row=0, column=0, padx=30, pady=30)
        
        # Header with gradient-like effect
        header_frame = Frame(dashboard_container, bg="#3498db", height=80)
        header_frame.pack(fill="x", pady=(0, 30))
        header_frame.pack_propagate(False)
        
        # Welcome message
        welcome_text = "🏥 Admin Dashboard"
        if hasattr(controller, 'current_user') and controller.current_user:
            welcome_text = f"🏥 Welcome, {controller.current_user['username']}!"
        
        Label(header_frame, text=welcome_text, font=("Segoe UI", 18, "bold"), 
              bg="#3498db", fg="white").pack(expand=True)
        
        # Today's info
        self.today_info_frame = Frame(dashboard_container, bg="#ecf0f1")
        self.today_info_frame.pack(pady=(0, 20))
        
        # Action buttons in cards
        actions_frame = Frame(dashboard_container, bg="#ecf0f1")
        actions_frame.pack()
        
        # Create action cards - FIXED VERSION
        cards = [
            ("👨‍⚕️ Dentist1 Appointments", self.view_dentist1_appointments, "#3498db"),
            ("👩‍⚕️ Dentist2 Appointments", self.view_dentist2_appointments, "#2ecc71"),
            ("👑 Admin Appointments", self.view_admin_appointments, "#9b59b6"),
            ("👥 Manage Patients", self.manage_patients, "#27ae60"),
            ("📊 Reports & Analytics", self.view_reports, "#f39c12"),
            ("⚙️ Settings", self.open_settings, "#9b59b6"),
            ("🚪 Logout", lambda: controller.show_frame("LoginFrame"), "#e74c3c")
        ]
        
        # Arrange cards in a grid - FIXED for macOS using Labels
        for i, (text, command, color) in enumerate(cards):
            row = i // 3
            col = i % 3
            
            # Use Label instead of Button for better color support on macOS
            card_label = Label(actions_frame, text=text, font=("Segoe UI", 12, "bold"),
                              bg=color, fg="white", cursor="hand2",
                              relief="flat", padx=20, pady=15)
            card_label.grid(row=row, column=col, padx=15, pady=15, sticky="ew")
            
            # Bind click event to the label
            card_label.bind("<Button-1>", lambda event, cmd=command: cmd())
            
            # Add hover effects for better UX
            def on_enter(event, label=card_label, original_color=color):
                # Slightly darker shade for hover
                hover_colors = {
                    "#3498db": "#2980b9",
                    "#2ecc71": "#27ae60", 
                    "#9b59b6": "#8e44ad",
                    "#27ae60": "#229954",
                    "#f39c12": "#e67e22",
                    "#e74c3c": "#c0392b"
                }
                label.config(bg=hover_colors.get(original_color, original_color))
            
            def on_leave(event, label=card_label, original_color=color):
                label.config(bg=original_color)
            
            card_label.bind("<Enter>", on_enter)
            card_label.bind("<Leave>", on_leave)
        
        # Configure grid weights for equal column widths
        for i in range(3):
            actions_frame.grid_columnconfigure(i, weight=1)
        
        self.load_today_info()
    
    def load_today_info(self):
        """Load today's appointment info"""
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            today = datetime.now().strftime('%Y-%m-%d')
            cursor.execute("SELECT COUNT(*) FROM appointments WHERE date = ?", (today,))
            today_count = cursor.fetchone()[0]
            
            conn.close()
            
            # Clear previous info
            for widget in self.today_info_frame.winfo_children():
                widget.destroy()
            
            info_text = f"📅 Appointments left today: {today_count} | 📆 {datetime.now().strftime('%A, %B %d, %Y')} | 🕐 {datetime.now().strftime('%H:%M')}"
            Label(self.today_info_frame, text=info_text, font=("Segoe UI", 12),
                  bg="#ecf0f1", fg="#2c3e50").pack()
                  
        except sqlite3.Error as e:
            print(f"Error loading today info: {e}")
    
    def tkraise(self, aboveThis=None):
        super().tkraise(aboveThis)
        self.load_today_info()
    
    def view_dentist1_appointments(self):
        self.controller.appointment_filter = "dentist1"
        self.controller.show_frame("AppointmentsFrame")
    
    def view_dentist2_appointments(self):
        self.controller.appointment_filter = "dentist2"
        self.controller.show_frame("AppointmentsFrame")
    
    def view_admin_appointments(self):
        self.controller.appointment_filter = "admin"
        self.controller.show_frame("AppointmentsFrame")
    
    def manage_patients(self):
        self.controller.show_frame("ManagePatientsFrame")
    
    def view_reports(self):
        self.controller.show_frame("ReportsFrame")
    
    def open_settings(self):
        self.controller.show_frame("SettingsFrame")

class AppointmentsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg="#ecf0f1")
        self.controller = controller
        
        # Main container with padding
        main_container = Frame(self, bg="#ecf0f1")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = Frame(main_container, bg="#3498db", height=60)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # Header content
        header_content = Frame(header_frame, bg="#3498db")
        header_content.pack(expand=True, fill="both")
        
        self.title_label = Label(header_content, text="📅 Appointments", 
                                font=("Segoe UI", 16, "bold"), bg="#3498db", fg="white")
        self.title_label.pack(side="left", padx=20, pady=15)
        
        # Action buttons in header
        btn_frame = Frame(header_content, bg="#3498db")
        btn_frame.pack(side="right", padx=20, pady=10)
        
        ttk.Button(btn_frame, text="➕ New Appointment",
                  command=lambda: controller.show_frame("AddAppointmentFrame")).pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="✏️ Edit Appointment",
                  command=self.edit_appointment).pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="🗑️ Delete Appointment",
                  command=self.delete_appointment).pack(side="left", padx=5)
        
        # Back button logic - will be updated dynamically
        self.back_button = ttk.Button(btn_frame, text="🔙 Back", command=self.go_back)
        self.back_button.pack(side="left", padx=5)
        
        # Search and filter frame
        search_frame = Frame(main_container, bg="#ecf0f1")
        search_frame.pack(fill="x", pady=(0, 10))
        
        Label(search_frame, text="🔍 Search:", font=("Segoe UI", 10), bg="#ecf0f1").pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind('<KeyRelease>', self.filter_appointments)
        
        # Sort options
        Label(search_frame, text="Sort by:", font=("Segoe UI", 10), bg="#ecf0f1").pack(side="left", padx=(20, 5))
        self.sort_combo = ttk.Combobox(search_frame, values=["Date", "Time", "Patient", "Dentist"], 
                                      state="readonly", width=15)
        self.sort_combo.set("Date")
        self.sort_combo.pack(side="left", padx=5)
        self.sort_combo.bind('<<ComboboxSelected>>', self.sort_appointments)
        
        # Table frame with modern styling
        table_frame = Frame(main_container, bg="white", relief="solid", bd=1)
        table_frame.pack(fill="both", expand=True)
        
        # Treeview with custom styling
        style = ttk.Style()
        style.configure("Modern.Treeview", background="white", foreground="#2c3e50", 
                       fieldbackground="white", font=("Segoe UI", 10))
        style.configure("Modern.Treeview.Heading", font=("Segoe UI", 10, "bold"))
        
        columns = ("ID", "Date", "Time", "Dentist", "Patient", "Intervention", "Observations", "Centre", "Price", "Paid")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", 
                                height=15, style="Modern.Treeview")
        
        # Define column headings and widths
        column_config = {
            "ID": ("ID", 50),
            "Date": ("Date", 100),
            "Time": ("Time", 80),
            "Dentist": ("Dentist", 120),
            "Patient": ("Patient", 120),
            "Intervention": ("Procedure", 150),
            "Observations": ("Notes", 150),
            "Centre": ("Centre", 100),
            "Price": ("Price", 80),
            "Paid": ("Paid", 60)
        }
        
        for col_id, (heading, width) in column_config.items():
            self.tree.heading(col_id, text=heading)
            self.tree.column(col_id, width=width)

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack scrollbars and tree
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Context menu for appointments
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.tree.bind("<Double-1>", self.edit_appointment)
        
        self.context_menu = Menu(self.tree, tearoff=0)
        self.context_menu.add_command(label="Edit", command=self.edit_appointment)
        self.context_menu.add_command(label="Delete", command=self.delete_appointment)
        
        # Load appointments
        self.load_appointments()
    
    def go_back(self):
        """Navigate back based on user role and context"""
        if hasattr(self.controller, 'current_user') and self.controller.current_user:
            if self.controller.current_user['role'] == 'admin':
                # Admin goes back to dashboard
                self.controller.show_frame("DashboardFrame")
            else:
                # Dentists logout
                self.controller.show_frame("LoginFrame")
        else:
            # Fallback - logout
            self.controller.show_frame("LoginFrame")
    
    def show_context_menu(self, event):
        """Show context menu on right click"""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if item:
            self.context_menu.post(event.x_root, event.y_root)
    
    def edit_appointment(self, event=None):
        """Edit selected appointment"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an appointment to edit.")
            return
        
        item = selection[0]
        values = self.tree.item(item, 'values')
        
        # Store appointment data for editing
        self.controller.edit_appointment_data = {
            'id': values[0],
            'date': values[1],
            'time': values[2],
            'dentist': values[3],
            'patient': values[4],
            'intervention': values[5],
            'observations': values[6],
            'centre': values[7],
            'price': values[8],
            'paid': values[9]
        }
        
        self.controller.show_frame("EditAppointmentFrame")
    
    def delete_appointment(self):
        """Delete selected appointment"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an appointment to delete.")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this appointment?"):
            item = selection[0]
            appointment_id = self.tree.item(item, 'values')[0]
            
            try:
                conn = sqlite3.connect('dental_clinic.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
                conn.commit()
                conn.close()
                
                self.load_appointments()
                messagebox.showinfo("Success", "Appointment deleted successfully!")
                
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to delete appointment: {e}")
    
    def filter_appointments(self, event=None):
        """Filter appointments based on search"""
        search_term = self.search_entry.get().lower()
        
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            # Search in patient, dentist, and intervention fields
            if (search_term in values[3].lower() or  # dentist
                search_term in values[4].lower() or  # patient
                search_term in values[5].lower()):   # intervention
                self.tree.item(item, tags=())
            else:
                self.tree.item(item, tags=('hidden',))
        
        self.tree.tag_configure('hidden', foreground='gray')
    
    def sort_appointments(self, event=None):
        """Sort appointments by selected criteria"""
        sort_by = self.sort_combo.get()
        
        # Get all items
        items = [(self.tree.set(item, sort_by), item) for item in self.tree.get_children()]
        
        # Sort items
        items.sort()
        
        # Rearrange items
        for index, (val, item) in enumerate(items):
            self.tree.move(item, '', index)
    
    def load_appointments(self):
        """Load appointments from database based on current filter"""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            # Get filter from controller
            filter_type = getattr(self.controller, 'appointment_filter', 'all')
            
            if filter_type == "all":
                cursor.execute("SELECT * FROM appointments ORDER BY date, time")
            elif filter_type.startswith("patient_"):
                # Extract patient name from filter
                patient_name = filter_type.replace("patient_", "")
                cursor.execute("SELECT * FROM appointments WHERE patient LIKE ? ORDER BY date, time", 
                             (f"%{patient_name}%",))
            elif filter_type.startswith("payment_"):
                # Extract payment status from filter
                payment_status = filter_type.replace("payment_", "")
                cursor.execute("SELECT * FROM appointments WHERE paid = ? ORDER BY date, time", 
                             (payment_status,))
            else:
                # Filter by dentist username
                cursor.execute("SELECT * FROM appointments WHERE dentist LIKE ? ORDER BY date, time", 
                             (f"%{filter_type}%",))
            
            appointments = cursor.fetchall()
            
            # Insert data into treeview with color coding
            for appointment in appointments:
                # Get procedure color
                cursor.execute("SELECT color FROM medical_procedures WHERE name = ?", (appointment[5],))
                color_result = cursor.fetchone()
                color = color_result[0] if color_result else '#3498db'
                
                item_id = self.tree.insert("", "end", values=appointment)
                self.tree.tag_configure(f"color_{appointment[0]}", background=color)
                self.tree.item(item_id, tags=(f"color_{appointment[0]}",))
            
            conn.close()
            
            # Update title based on filter
            if filter_type == "all":
                title_text = "📅 All Appointments"
            elif filter_type.startswith("patient_"):
                patient_name = filter_type.replace("patient_", "")
                title_text = f"📅 {patient_name}'s Appointments"
            elif filter_type.startswith("payment_"):
                payment_status = filter_type.replace("payment_", "")
                status_text = "Paid" if payment_status == "Yes" else "Unpaid"
                title_text = f"💳 {status_text} Appointments"
            else:
                title_text = f"📅 {filter_type.title()} Appointments"
            
            self.title_label.config(text=title_text)
                    
        except sqlite3.Error as e:
            print(f"Database error: {e}")
    
    def tkraise(self, aboveThis=None):
        super().tkraise(aboveThis)
        self.load_appointments()
        
        # Update back button text based on user role
        if hasattr(self.controller, 'current_user') and self.controller.current_user:
            if self.controller.current_user['role'] == 'admin':
                self.back_button.config(text="🏠 Back to Dashboard")
            else:
                self.back_button.config(text="🚪 Logout")

class DatePickerDialog:
    def __init__(self, parent):
        self.result = None
        self.dialog = Toplevel(parent)
        self.dialog.title("Select Date")
        
        # DON'T set geometry - let tkinter calculate the size!
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        self.dialog.transient(parent)
        
        # Calendar widget
        now = datetime.now()
        self.month_var = IntVar(value=now.month)
        self.year_var = IntVar(value=now.year)
        
        # Main container
        main_frame = Frame(self.dialog, padx=20, pady=20)
        main_frame.pack()
        
        # Navigation
        nav_frame = Frame(main_frame)
        nav_frame.pack(pady=(0, 15))
        
        Button(nav_frame, text="◀", command=self.prev_month, width=3, font=("Arial", 10)).pack(side="left")
        
        self.month_label = Label(nav_frame, font=("Arial", 12, "bold"), width=20)
        self.month_label.pack(side="left", padx=10)
        
        Button(nav_frame, text="▶", command=self.next_month, width=3, font=("Arial", 10)).pack(side="left")
        
        # Calendar
        self.cal_frame = Frame(main_frame)
        self.cal_frame.pack(pady=(0, 20))
        
        # Buttons - use a clear separation
        btn_frame = Frame(main_frame)
        btn_frame.pack(pady=(10, 0))
        
        Button(btn_frame, text="OK", command=self.ok_clicked, width=12, 
               font=("Arial", 10), bg="#3498db", fg="white").pack(side="left", padx=5)
        Button(btn_frame, text="Cancel", command=self.cancel_clicked, width=12,
               font=("Arial", 10), bg="#95a5a6", fg="white").pack(side="left", padx=5)
        Button(btn_frame, text="Today", command=self.select_today, width=12,
               font=("Arial", 10), bg="#27ae60", fg="white").pack(side="left", padx=5)
        
        self.selected_day = None
        self.day_buttons = {}
        self.update_calendar()
        
        # Center after all widgets are created
        self.dialog.update_idletasks()  # Calculate the required size
        self.center_dialog(parent)
    
    def center_dialog(self, parent):
        """Center the dialog on parent"""
        # Get the required size after all widgets are packed
        req_width = self.dialog.winfo_reqwidth()
        req_height = self.dialog.winfo_reqheight()
        
        # Get parent position and size
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        # Calculate center position
        x = parent_x + (parent_width // 2) - (req_width // 2)
        y = parent_y + (parent_height // 2) - (req_height // 2)
        
        # Set the calculated size and position
        self.dialog.geometry(f"{req_width}x{req_height}+{x}+{y}")
    
    def prev_month(self):
        if self.month_var.get() == 1:
            self.month_var.set(12)
            self.year_var.set(self.year_var.get() - 1)
        else:
            self.month_var.set(self.month_var.get() - 1)
        self.update_calendar()
    
    def next_month(self):
        if self.month_var.get() == 12:
            self.month_var.set(1)
            self.year_var.set(self.year_var.get() + 1)
        else:
            self.month_var.set(self.month_var.get() + 1)
        self.update_calendar()
    
    def update_calendar(self):
        # Clear previous calendar
        for widget in self.cal_frame.winfo_children():
            widget.destroy()
        
        # Update month label
        month_name = calendar.month_name[self.month_var.get()]
        self.month_label.config(text=f"{month_name} {self.year_var.get()}")
        
        # Create calendar
        cal_data = calendar.monthcalendar(self.year_var.get(), self.month_var.get())
        
        # Day headers
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        for i, day in enumerate(days):
            Label(self.cal_frame, text=day, font=("Arial", 9, "bold"), 
                  bg="#3498db", fg="white", width=5, height=2).grid(row=0, column=i, padx=1, pady=1)
        
        # Calendar days
        self.day_buttons = {}
        today = datetime.now()
        current_year = self.year_var.get()
        current_month = self.month_var.get()
        
        for week_num, week in enumerate(cal_data):
            for day_num, day in enumerate(week):
                if day == 0:
                    Label(self.cal_frame, text="", width=5, height=2, 
                          bg="#f8f9fa").grid(row=week_num+1, column=day_num, padx=1, pady=1)
                    continue
                
                # Check if this is today
                is_today = (day == today.day and 
                           current_month == today.month and 
                           current_year == today.year)
                
                bg_color = "#e8f4fd" if is_today else "white"
                
                btn = Button(self.cal_frame, text=str(day), width=5, height=2,
                           font=("Arial", 9, "bold" if is_today else "normal"),
                           bg=bg_color, fg="#2c3e50", 
                           command=lambda d=day: self.day_clicked(d))
                btn.grid(row=week_num+1, column=day_num, padx=1, pady=1)
                self.day_buttons[day] = btn
    
    def day_clicked(self, day):
        # Reset all buttons
        today = datetime.now()
        current_year = self.year_var.get()
        current_month = self.month_var.get()
        
        for d, btn in self.day_buttons.items():
            is_today = (d == today.day and 
                       current_month == today.month and 
                       current_year == today.year)
            bg_color = "#e8f4fd" if is_today else "white"
            btn.config(bg=bg_color, fg="#2c3e50")
        
        # Highlight selected day
        self.selected_day = day
        self.day_buttons[day].config(bg="#3498db", fg="white")
    
    def select_today(self):
        """Select today's date"""
        today = datetime.now()
        if (self.month_var.get() == today.month and 
            self.year_var.get() == today.year):
            self.day_clicked(today.day)
        else:
            self.month_var.set(today.month)
            self.year_var.set(today.year)
            self.update_calendar()
            self.day_clicked(today.day)
    
    def ok_clicked(self):
        if self.selected_day:
            self.result = f"{self.year_var.get()}-{self.month_var.get():02d}-{self.selected_day:02d}"
        self.dialog.destroy()
    
    def cancel_clicked(self):
        self.result = None
        self.dialog.destroy()


class TimePickerDialog:
    def __init__(self, parent):
        self.result = None
        self.dialog = Toplevel(parent)
        self.dialog.title("Select Time")
        
        # DON'T set geometry - let tkinter calculate the size!
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        self.dialog.transient(parent)
        
        # Main container
        main_frame = Frame(self.dialog, padx=30, pady=30)
        main_frame.pack()
        
        # Title
        Label(main_frame, text="🕐 Select Appointment Time", 
              font=("Arial", 14, "bold"), fg="#3498db").pack(pady=(0, 20))
        
        # Time selection container
        time_frame = Frame(main_frame)
        time_frame.pack(pady=(0, 20))
        
        # Hour selection
        Label(time_frame, text="Hour:", font=("Arial", 11, "bold")).grid(row=0, column=0, padx=10, pady=5, sticky="e")
        self.hour_var = StringVar()
        hour_combo = ttk.Combobox(time_frame, textvariable=self.hour_var, width=10, 
                                 state="readonly", font=("Arial", 11))
        hour_combo['values'] = [f"{i:02d}" for i in range(8, 19)]
        hour_combo.set("09")
        hour_combo.grid(row=0, column=1, padx=10, pady=5)
        
        # Minute selection
        Label(time_frame, text="Minute:", font=("Arial", 11, "bold")).grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.minute_var = StringVar()
        minute_combo = ttk.Combobox(time_frame, textvariable=self.minute_var, width=10, 
                                   state="readonly", font=("Arial", 11))
        minute_combo['values'] = ["00", "15", "30", "45"]
        minute_combo.set("00")
        minute_combo.grid(row=1, column=1, padx=10, pady=5)
        
        # Preview
        preview_frame = Frame(main_frame)
        preview_frame.pack(pady=(0, 20))
        
        Label(preview_frame, text="Selected Time:", font=("Arial", 10)).pack()
        self.time_preview = Label(preview_frame, text="09:00", font=("Arial", 16, "bold"), 
                                 fg="#3498db")
        self.time_preview.pack()
        
        # Update preview when selection changes
        hour_combo.bind('<<ComboboxSelected>>', self.update_preview)
        minute_combo.bind('<<ComboboxSelected>>', self.update_preview)
        
        # Buttons
        btn_frame = Frame(main_frame)
        btn_frame.pack(pady=(10, 0))
        
        Button(btn_frame, text="✓ OK", command=self.ok_clicked, width=12,
               font=("Arial", 10), bg="#27ae60", fg="white").pack(side="left", padx=5)
        Button(btn_frame, text="✗ Cancel", command=self.cancel_clicked, width=12,
               font=("Arial", 10), bg="#e74c3c", fg="white").pack(side="left", padx=5)
        
        # Center after all widgets are created
        self.dialog.update_idletasks()  # Calculate the required size
        self.center_dialog(parent)
    
    def center_dialog(self, parent):
        """Center the dialog on parent"""
        # Get the required size after all widgets are packed
        req_width = self.dialog.winfo_reqwidth()
        req_height = self.dialog.winfo_reqheight()
        
        # Get parent position and size
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        # Calculate center position
        x = parent_x + (parent_width // 2) - (req_width // 2)
        y = parent_y + (parent_height // 2) - (req_height // 2)
        
        # Set the calculated size and position
        self.dialog.geometry(f"{req_width}x{req_height}+{x}+{y}")
    
    def update_preview(self, event=None):
        """Update the time preview"""
        time_str = f"{self.hour_var.get()}:{self.minute_var.get()}"
        self.time_preview.config(text=time_str)
    
    def ok_clicked(self):
        self.result = f"{self.hour_var.get()}:{self.minute_var.get()}"
        self.dialog.destroy()
    
    def cancel_clicked(self):
        self.result = None
        self.dialog.destroy()


class AddAppointmentFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg="#ecf0f1")
        self.controller = controller
        
        # Create scrollable frame
        canvas = Canvas(self, bg="#ecf0f1")
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg="#ecf0f1")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Main content in scrollable frame
        main_frame = Frame(scrollable_frame, bg="#ecf0f1")
        main_frame.pack(padx=30, pady=20)
        
        # Modern header
        header_frame = Frame(main_frame, bg="#27ae60", height=50)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        Label(header_frame, text="➕ Add New Appointment", font=("Segoe UI", 14, "bold"), 
              bg="#27ae60", fg="white").pack(expand=True)
        
        # Form container in two columns
        form_frame = Frame(main_frame, bg="white", padx=25, pady=25, relief="solid", bd=1)
        form_frame.pack()
        
        # Left column
        left_col = Frame(form_frame, bg="white")
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 15))
        
        # Right column  
        right_col = Frame(form_frame, bg="white")
        right_col.pack(side="left", fill="both", expand=True, padx=(15, 0))
        
        # Form fields with modern styling
        field_style = {"font": ("Segoe UI", 10), "bg": "white", "fg": "#2c3e50"}
        
        # LEFT COLUMN FIELDS
        # Dentist field
        Label(left_col, text="Dentist:", **field_style).pack(anchor="w", pady=(0, 3))
        self.dentist_entry = ttk.Entry(left_col, width=30, font=("Segoe UI", 10))
        if hasattr(controller, 'current_user') and controller.current_user:
            if controller.current_user['role'] == 'dentist':
                self.dentist_entry.insert(0, controller.current_user['username'])
        self.dentist_entry.pack(pady=(0, 10))
        
        # Patient field
        Label(left_col, text="Patient:", **field_style).pack(anchor="w", pady=(0, 3))
        self.patient_entry = ttk.Entry(left_col, width=30, font=("Segoe UI", 10))
        self.patient_entry.pack(pady=(0, 10))
        
        # Date field with picker
        Label(left_col, text="Date:", **field_style).pack(anchor="w", pady=(0, 3))
        date_input_frame = Frame(left_col, bg="white")
        date_input_frame.pack(anchor="w", pady=(0, 10))
        
        self.date_entry = ttk.Entry(date_input_frame, width=20, font=("Segoe UI", 10))
        self.date_entry.pack(side="left", padx=(0, 5))
        ttk.Button(date_input_frame, text="📅", width=3, command=self.pick_date).pack(side="left")
        
        # Time field with picker
        Label(left_col, text="Time:", **field_style).pack(anchor="w", pady=(0, 3))
        time_input_frame = Frame(left_col, bg="white")
        time_input_frame.pack(anchor="w", pady=(0, 10))
        
        self.time_entry = ttk.Entry(time_input_frame, width=20, font=("Segoe UI", 10))
        self.time_entry.pack(side="left", padx=(0, 5))
        ttk.Button(time_input_frame, text="🕐", width=3, command=self.pick_time).pack(side="left")
        
        # RIGHT COLUMN FIELDS
        # Medical Procedure
        Label(right_col, text="Medical Procedure:", **field_style).pack(anchor="w", pady=(0, 3))
        self.intervention_combo = ttk.Combobox(right_col, width=27, state="readonly", font=("Segoe UI", 10))
        self.intervention_combo.pack(pady=(0, 10))
        
        # Observations
        Label(right_col, text="Observations:", **field_style).pack(anchor="w", pady=(0, 3))
        self.observations_entry = ttk.Entry(right_col, width=30, font=("Segoe UI", 10))
        self.observations_entry.pack(pady=(0, 10))
        
        # Centre
        Label(right_col, text="Centre:", **field_style).pack(anchor="w", pady=(0, 3))
        self.centre_entry = ttk.Entry(right_col, width=30, font=("Segoe UI", 10))
        self.centre_entry.pack(pady=(0, 10))
        
        # Price
        Label(right_col, text="Price:", **field_style).pack(anchor="w", pady=(0, 3))
        self.price_entry = ttk.Entry(right_col, width=30, font=("Segoe UI", 10))
        self.price_entry.pack(pady=(0, 10))
        
        # Paid status
        Label(right_col, text="Paid:", **field_style).pack(anchor="w", pady=(0, 3))
        self.paid_combo = ttk.Combobox(right_col, width=27, values=["No", "Yes"], 
                                      state="readonly", font=("Segoe UI", 10))
        self.paid_combo.set("No")
        self.paid_combo.pack(pady=(0, 10))
        
        # Message label - spans both columns
        self.message_label = Label(form_frame, text="", fg="#e74c3c", bg="white", font=("Segoe UI", 10))
        self.message_label.pack(pady=10)
        
        # Buttons - spans both columns
        button_frame = Frame(form_frame, bg="white")
        button_frame.pack(pady=15)
        
        ttk.Button(button_frame, text="💾 Save Appointment",
                  command=self.save_appointment).pack(side="left", padx=10)
        ttk.Button(button_frame, text="🔙 Back", 
                  command=lambda: controller.show_frame("AppointmentsFrame")).pack(side="left", padx=10)
        
        # Load medical procedures
        self.load_medical_procedures()
    
    def pick_date(self):
        """Open date picker dialog"""
        picker = DatePickerDialog(self)
        self.wait_window(picker.dialog)
        if picker.result:
            self.date_entry.delete(0, END)
            self.date_entry.insert(0, picker.result)
    
    def pick_time(self):
        """Open time picker dialog"""
        picker = TimePickerDialog(self)
        self.wait_window(picker.dialog)
        if picker.result:
            self.time_entry.delete(0, END)
            self.time_entry.insert(0, picker.result)
    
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
            self.message_label.config(text="Please fill in all required fields", fg="#e74c3c")
            return
        
        # Validate price is numeric
        try:
            if price:
                float(price)
        except ValueError:
            self.message_label.config(text="Price must be a number", fg="#e74c3c")
            return
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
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
            
            self.message_label.config(text="✅ Appointment saved successfully!", fg="#27ae60")
            self.clear_form()
            
        except sqlite3.Error as e:
            self.message_label.config(text=f"❌ Database error: {str(e)}", fg="#e74c3c")
            print(f"Database error details: {e}")
    
    def clear_form(self):
        """Clear all form fields except dentist for dentist users"""
        if not (hasattr(self.controller, 'current_user') and 
                self.controller.current_user and 
                self.controller.current_user['role'] == 'dentist'):
            self.dentist_entry.delete(0, END)
        
        self.patient_entry.delete(0, END)
        self.date_entry.delete(0, END)
        self.time_entry.delete(0, END)
        self.intervention_combo.set("")
        self.observations_entry.delete(0, END)
        self.centre_entry.delete(0, END)
        self.price_entry.delete(0, END)
        self.paid_combo.set("No")
    
    def clear_messages(self):
        """Clear message when switching frames"""
        self.message_label.config(text="")

class EditAppointmentFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg="#ecf0f1")
        self.controller = controller
        
        # Create scrollable frame - same structure as AddAppointmentFrame
        canvas = Canvas(self, bg="#ecf0f1")
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg="#ecf0f1")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Main content
        main_frame = Frame(scrollable_frame, bg="#ecf0f1")
        main_frame.pack(padx=30, pady=20)
        
        # Header
        header_frame = Frame(main_frame, bg="#f39c12", height=50)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        Label(header_frame, text="✏️ Edit Appointment", font=("Segoe UI", 14, "bold"), 
              bg="#f39c12", fg="white").pack(expand=True)
        
        # Form container - same structure as AddAppointmentFrame
        form_frame = Frame(main_frame, bg="white", padx=25, pady=25, relief="solid", bd=1)
        form_frame.pack()
        
        # Left column
        left_col = Frame(form_frame, bg="white")
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 15))
        
        # Right column  
        right_col = Frame(form_frame, bg="white")
        right_col.pack(side="left", fill="both", expand=True, padx=(15, 0))
        
        field_style = {"font": ("Segoe UI", 10), "bg": "white", "fg": "#2c3e50"}
        
        # LEFT COLUMN FIELDS
        # Dentist field
        Label(left_col, text="Dentist:", **field_style).pack(anchor="w", pady=(0, 3))
        self.dentist_entry = ttk.Entry(left_col, width=30, font=("Segoe UI", 10))
        self.dentist_entry.pack(pady=(0, 10))
        
        # Patient field
        Label(left_col, text="Patient:", **field_style).pack(anchor="w", pady=(0, 3))
        self.patient_entry = ttk.Entry(left_col, width=30, font=("Segoe UI", 10))
        self.patient_entry.pack(pady=(0, 10))
        
        # Date field with picker
        Label(left_col, text="Date:", **field_style).pack(anchor="w", pady=(0, 3))
        date_input_frame = Frame(left_col, bg="white")
        date_input_frame.pack(anchor="w", pady=(0, 10))
        
        self.date_entry = ttk.Entry(date_input_frame, width=20, font=("Segoe UI", 10))
        self.date_entry.pack(side="left", padx=(0, 5))
        ttk.Button(date_input_frame, text="📅", width=3, command=self.pick_date).pack(side="left")
        
        # Time field with picker
        Label(left_col, text="Time:", **field_style).pack(anchor="w", pady=(0, 3))
        time_input_frame = Frame(left_col, bg="white")
        time_input_frame.pack(anchor="w", pady=(0, 10))
        
        self.time_entry = ttk.Entry(time_input_frame, width=20, font=("Segoe UI", 10))
        self.time_entry.pack(side="left", padx=(0, 5))
        ttk.Button(time_input_frame, text="🕐", width=3, command=self.pick_time).pack(side="left")
        
        # RIGHT COLUMN FIELDS
        # Medical Procedure
        Label(right_col, text="Medical Procedure:", **field_style).pack(anchor="w", pady=(0, 3))
        self.intervention_combo = ttk.Combobox(right_col, width=27, state="readonly", font=("Segoe UI", 10))
        self.intervention_combo.pack(pady=(0, 10))
        
        # Observations
        Label(right_col, text="Observations:", **field_style).pack(anchor="w", pady=(0, 3))
        self.observations_entry = ttk.Entry(right_col, width=30, font=("Segoe UI", 10))
        self.observations_entry.pack(pady=(0, 10))
        
        # Centre
        Label(right_col, text="Centre:", **field_style).pack(anchor="w", pady=(0, 3))
        self.centre_entry = ttk.Entry(right_col, width=30, font=("Segoe UI", 10))
        self.centre_entry.pack(pady=(0, 10))
        
        # Price
        Label(right_col, text="Price:", **field_style).pack(anchor="w", pady=(0, 3))
        self.price_entry = ttk.Entry(right_col, width=30, font=("Segoe UI", 10))
        self.price_entry.pack(pady=(0, 10))
        
        # Paid status
        Label(right_col, text="Paid:", **field_style).pack(anchor="w", pady=(0, 3))
        self.paid_combo = ttk.Combobox(right_col, width=27, values=["No", "Yes"], 
                                      state="readonly", font=("Segoe UI", 10))
        self.paid_combo.pack(pady=(0, 10))
        
        # Message label
        self.message_label = Label(form_frame, text="", fg="#e74c3c", bg="white", font=("Segoe UI", 10))
        self.message_label.pack(pady=10)
        
        # Buttons
        button_frame = Frame(form_frame, bg="white")
        button_frame.pack(pady=15)
        
        ttk.Button(button_frame, text="💾 Update Appointment",
                  command=self.update_appointment).pack(side="left", padx=10)
        ttk.Button(button_frame, text="🔙 Back", 
                  command=lambda: controller.show_frame("AppointmentsFrame")).pack(side="left", padx=10)
        
        self.load_medical_procedures()
    
    def pick_date(self):
        picker = DatePickerDialog(self)
        self.wait_window(picker.dialog)
        if picker.result:
            self.date_entry.delete(0, END)
            self.date_entry.insert(0, picker.result)
    
    def pick_time(self):
        picker = TimePickerDialog(self)
        self.wait_window(picker.dialog)
        if picker.result:
            self.time_entry.delete(0, END)
            self.time_entry.insert(0, picker.result)
    
    def load_medical_procedures(self):
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM medical_procedures ORDER BY name")
            procedures = [row[0] for row in cursor.fetchall()]
            self.intervention_combo['values'] = procedures
            conn.close()
        except sqlite3.Error as e:
            print(f"Error loading procedures: {e}")
    
    def tkraise(self, aboveThis=None):
        """Load appointment data when frame is shown"""
        super().tkraise(aboveThis)
        if hasattr(self.controller, 'edit_appointment_data'):
            data = self.controller.edit_appointment_data
            
            self.dentist_entry.delete(0, END)
            self.dentist_entry.insert(0, data['dentist'])
            
            self.patient_entry.delete(0, END)
            self.patient_entry.insert(0, data['patient'])
            
            self.date_entry.delete(0, END)
            self.date_entry.insert(0, data['date'])
            
            self.time_entry.delete(0, END)
            self.time_entry.insert(0, data['time'])
            
            self.intervention_combo.set(data['intervention'])
            
            self.observations_entry.delete(0, END)
            self.observations_entry.insert(0, data['observations'])
            
            self.centre_entry.delete(0, END)
            self.centre_entry.insert(0, data['centre'])
            
            self.price_entry.delete(0, END)
            self.price_entry.insert(0, data['price'])
            
            self.paid_combo.set(data['paid'])
    
    def update_appointment(self):
        if not hasattr(self.controller, 'edit_appointment_data'):
            self.message_label.config(text="❌ No appointment data to update", fg="#e74c3c")
            return
        
        appointment_id = self.controller.edit_appointment_data['id']
        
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
            self.message_label.config(text="Please fill in all required fields", fg="#e74c3c")
            return
        
        try:
            if price:
                float(price)
        except ValueError:
            self.message_label.config(text="Price must be a number", fg="#e74c3c")
            return
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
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
            
            self.message_label.config(text="✅ Appointment updated successfully!", fg="#27ae60")
            
        except sqlite3.Error as e:
            self.message_label.config(text=f"❌ Database error: {str(e)}", fg="#e74c3c")
    
    def clear_messages(self):
        self.message_label.config(text="")

class ManagePatientsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg="#ecf0f1")
        self.controller = controller
        
        # Main container
        main_container = Frame(self, bg="#ecf0f1")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = Frame(main_container, bg="#9b59b6", height=60)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        header_content = Frame(header_frame, bg="#9b59b6")
        header_content.pack(expand=True, fill="both")
        
        Label(header_content, text="👥 Manage Patients", 
              font=("Segoe UI", 16, "bold"), bg="#9b59b6", fg="white").pack(side="left", padx=20, pady=15)
        
        ttk.Button(header_content, text="🔙 Back to Dashboard", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack(side="right", padx=20, pady=10)
        
        # Search and filter frame
        search_frame = Frame(main_container, bg="#ecf0f1")
        search_frame.pack(fill="x", pady=(0, 10))
        
        Label(search_frame, text="🔍 Search Patient:", font=("Segoe UI", 11), bg="#ecf0f1").pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=25, font=("Segoe UI", 11))
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind('<KeyRelease>', self.search_patients)
        
        ttk.Button(search_frame, text="📅 View Appointments", 
                  command=self.view_patient_appointments).pack(side="left", padx=10)
        
        ttk.Button(search_frame, text="ℹ️ More Info", 
                  command=self.show_patient_info).pack(side="left", padx=5)
        
        # Sort options
        Label(search_frame, text="Sort by:", font=("Segoe UI", 10), bg="#ecf0f1").pack(side="left", padx=(20, 5))
        self.sort_combo = ttk.Combobox(search_frame, values=["Name", "Last Visit", "Next Appointment", "Total Visits"], 
                                      state="readonly", width=15)
        self.sort_combo.set("Name")
        self.sort_combo.pack(side="left", padx=5)
        self.sort_combo.bind('<<ComboboxSelected>>', self.sort_patients)
        
        # Patients table - simplified columns
        table_frame = Frame(main_container, bg="white", relief="solid", bd=1)
        table_frame.pack(fill="both", expand=True)
        
        columns = ("Name", "Last Visit", "Next Appointment", "Total Visits")
        self.patients_tree = ttk.Treeview(table_frame, columns=columns, show="headings", 
                                         height=20, style="Modern.Treeview")
        
        # Configure columns
        column_widths = {"Name": 200, "Last Visit": 150, "Next Appointment": 150, "Total Visits": 120}
        
        for col in columns:
            self.patients_tree.heading(col, text=col)
            self.patients_tree.column(col, width=column_widths[col])
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.patients_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.patients_tree.xview)
        self.patients_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.patients_tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Action buttons
        actions_frame = Frame(main_container, bg="#ecf0f1")
        actions_frame.pack(fill="x", pady=10)
        
        ttk.Button(actions_frame, text="🔄 Refresh", 
                  command=self.load_patients).pack(side="left", padx=5)
        
        ttk.Button(actions_frame, text="📋 Add Test Data", 
                  command=self.add_test_data).pack(side="left", padx=5)
        
        self.load_patients()
    
    def load_patients(self):
        """Load all patients with their appointment data from appointments table"""
        # Clear existing data
        for item in self.patients_tree.get_children():
            self.patients_tree.delete(item)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            # Get all patients from appointments table with their stats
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
            
            for patient in patients:
                name, last_visit, next_appointment, total_visits = patient
                
                display_data = (
                    name,
                    last_visit or "Never",
                    next_appointment or "None",
                    str(total_visits)
                )
                
                self.patients_tree.insert("", "end", values=display_data)
            
            conn.close()
            
        except sqlite3.Error as e:
            print(f"Error loading patients: {e}")
    
    def search_patients(self, event=None):
        """Filter patients based on search term"""
        search_term = self.search_entry.get().lower()
        
        for item in self.patients_tree.get_children():
            values = self.patients_tree.item(item, 'values')
            if search_term in values[0].lower():  # Search in name
                self.patients_tree.item(item, tags=())
            else:
                self.patients_tree.item(item, tags=('hidden',))
        
        self.patients_tree.tag_configure('hidden', foreground='gray')
    
    def view_patient_appointments(self):
        """View appointments for selected patient"""
        selection = self.patients_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a patient first.")
            return
        
        patient_name = self.patients_tree.item(selection[0], 'values')[0]
        
        # Set the appointment filter and switch to appointments frame
        self.controller.appointment_filter = f"patient_{patient_name}"
        self.controller.show_frame("AppointmentsFrame")
    
    def show_patient_info(self):
        """Show detailed patient information in a new window"""
        selection = self.patients_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a patient first.")
            return
        
        patient_name = self.patients_tree.item(selection[0], 'values')[0]
        self.open_patient_info_window(patient_name)
    
    def open_patient_info_window(self, patient_name):
        """Open a detailed patient information window"""
        info_window = Toplevel(self)
        info_window.title(f"Patient Information - {patient_name}")
        info_window.geometry("600x500")
        info_window.resizable(True, True)
        info_window.grab_set()
        
        # Header
        header_frame = Frame(info_window, bg="#9b59b6", height=50)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        Label(header_frame, text=f"👤 {patient_name} - Detailed Information", 
              font=("Segoe UI", 14, "bold"), bg="#9b59b6", fg="white").pack(expand=True)
        
        # Main content frame
        content_frame = Frame(info_window, bg="white", padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            # Get patient basic info from patients table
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
            total_appointments, last_visit, next_appointment, total_spent, paid_amount, outstanding, primary_dentist = stats
            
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
            
            # Display patient information
            info_text = Text(content_frame, font=("Segoe UI", 10), height=25, width=70)
            info_text.pack(fill="both", expand=True)
            
            # Build information display
            info_content = f"PATIENT INFORMATION\n"
            info_content += "=" * 50 + "\n\n"
            
            # Basic Information
            info_content += "📋 Basic Information:\n"
            if patient_data:
                info_content += f"   Name: {patient_data[1]}\n"
                info_content += f"   Phone: {patient_data[2] or 'Not provided'}\n"
                info_content += f"   Email: {patient_data[3] or 'Not provided'}\n"
                info_content += f"   Address: {patient_data[4] or 'Not provided'}\n"
                info_content += f"   Date of Birth: {patient_data[5] or 'Not provided'}\n"
                info_content += f"   Notes: {patient_data[6] or 'None'}\n"
            else:
                info_content += f"   Name: {patient_name}\n"
                info_content += f"   Phone: Not provided\n"
                info_content += f"   Email: Not provided\n"
                info_content += f"   Address: Not provided\n"
                info_content += f"   Date of Birth: Not provided\n"
                info_content += f"   Notes: Patient exists only in appointments\n"
            
            info_content += "\n"
            
            # Appointment Statistics
            info_content += "📊 Appointment Statistics:\n"
            info_content += f"   Total Appointments: {total_appointments or 0}\n"
            info_content += f"   Last Visit: {last_visit or 'Never'}\n"
            info_content += f"   Next Appointment: {next_appointment or 'None scheduled'}\n"
            info_content += f"   Primary Dentist: {primary_dentist or 'Unknown'}\n"
            info_content += "\n"
            
            # Financial Information
            info_content += "💰 Financial Information:\n"
            info_content += f"   Total Spent: ${total_spent or 0:.2f}\n"
            info_content += f"   Amount Paid: ${paid_amount or 0:.2f}\n"
            info_content += f"   Outstanding: ${outstanding or 0:.2f}\n"
            payment_status = "Paid" if (outstanding or 0) == 0 else "Has Outstanding"
            info_content += f"   Payment Status: {payment_status}\n"
            info_content += "\n"
            
            # Procedure Breakdown
            info_content += "🦷 Procedure Breakdown:\n"
            if procedures:
                for procedure, count, cost in procedures:
                    info_content += f"   {procedure}: {count} times (${cost:.2f})\n"
            else:
                info_content += "   No procedures recorded\n"
            
            # Insert the content
            info_text.insert(1.0, info_content)
            info_text.config(state='disabled')  # Make it read-only
            
            # Add scrollbar
            scrollbar = ttk.Scrollbar(content_frame, orient="vertical", command=info_text.yview)
            info_text.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side="right", fill="y")
            
            # Close button
            ttk.Button(info_window, text="Close", command=info_window.destroy).pack(pady=10)
            
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load patient information: {e}")
            info_window.destroy()
    
    def sort_patients(self, event=None):
        """Sort patients by selected criteria"""
        sort_by = self.sort_combo.get()
        
        # Column mapping
        sort_columns = {"Name": 0, "Last Visit": 1, "Next Appointment": 2, "Total Visits": 3}
        col_index = sort_columns.get(sort_by, 0)
        
        # Get all items
        items = [(self.patients_tree.set(item, self.patients_tree['columns'][col_index]), item) 
                for item in self.patients_tree.get_children()]
        
        # Sort items
        items.sort()
        
        # Rearrange items
        for index, (val, item) in enumerate(items):
            self.patients_tree.move(item, '', index)
    
    def add_test_data(self):
        """Add some test appointments to populate the patients table"""
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            # Add some test appointments with different dentists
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
            
            # Also add to patients table with contact info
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
            
            messagebox.showinfo("Success", "Test data added successfully!")
            self.load_patients()
            
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to add test data: {e}")

class ReportsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg="#ecf0f1")
        self.controller = controller
        
        # Main container
        main_container = Frame(self, bg="#ecf0f1")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = Frame(main_container, bg="#f39c12", height=60)
        header_frame.pack(fill="x", pady=(0, 30))
        header_frame.pack_propagate(False)
        
        header_content = Frame(header_frame, bg="#f39c12")
        header_content.pack(expand=True, fill="both")
        
        Label(header_content, text="📊 Reports & Analytics", 
              font=("Segoe UI", 16, "bold"), bg="#f39c12", fg="white").pack(side="left", padx=20, pady=15)
        
        ttk.Button(header_content, text="🔙 Back to Dashboard", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack(side="right", padx=20, pady=10)
        
        # Reports container
        reports_container = Frame(main_container, bg="#ecf0f1")
        reports_container.pack(fill="both", expand=True)
        
        # Left side - Report buttons
        buttons_frame = Frame(reports_container, bg="#ecf0f1")
        buttons_frame.pack(side="left", fill="y", padx=(0, 20))
        
        Label(buttons_frame, text="📋 Select Report", font=("Segoe UI", 14, "bold"), 
              bg="#ecf0f1", fg="#2c3e50").pack(pady=(0, 20))
        
        report_buttons = [
            ("💰 Monthly Revenue", self.show_monthly_revenue, "#27ae60"),
            ("👨‍⚕️ Dentist Statistics", self.show_dentist_stats, "#3498db"),
            ("🦷 Popular Procedures", self.show_popular_procedures, "#9b59b6"),
            ("💳 Payment Status", self.show_payment_status, "#e74c3c")
        ]
        
        for text, command, color in report_buttons:
            btn_frame = Frame(buttons_frame, bg=color, padx=15, pady=10)
            btn_frame.pack(fill="x", pady=5)
            
            Button(btn_frame, text=text, font=("Segoe UI", 11, "bold"),
                  bg=color, fg="white", bd=0, cursor="hand2",
                  command=command, relief="flat").pack()
        
        # Right side - Report display
        self.display_frame = Frame(reports_container, bg="white", padx=30, pady=30, relief="solid", bd=1)
        self.display_frame.pack(side="right", fill="both", expand=True)
        
        # Default report
        self.show_monthly_revenue()
    
    def clear_display(self):
        """Clear current report display"""
        for widget in self.display_frame.winfo_children():
            widget.destroy()
    
    def show_monthly_revenue(self):
        self.clear_display()
        
        Label(self.display_frame, text="💰 Monthly Revenue Report", 
              font=("Segoe UI", 16, "bold"), bg="white", fg="#27ae60").pack(pady=(0, 20))
        
        # Doctor selection
        doctor_frame = Frame(self.display_frame, bg="white")
        doctor_frame.pack(pady=(0, 15))
        
        Label(doctor_frame, text="Select Doctor:", font=("Segoe UI", 11), bg="white").pack(side="left", padx=5)
        self.doctor_combo = ttk.Combobox(doctor_frame, values=["All Doctors", "dentist1", "dentist2", "admin"], 
                                        state="readonly", width=15)
        self.doctor_combo.set("All Doctors")
        self.doctor_combo.pack(side="left", padx=5)
        
        ttk.Button(doctor_frame, text="🔄 Update Report", 
                  command=self.update_revenue_report).pack(side="left", padx=10)
        
        # Stats container
        self.stats_container = Frame(self.display_frame, bg="white")
        self.stats_container.pack(fill="x", pady=20)
        
        self.update_revenue_report()
    
    def update_revenue_report(self):
        """Update revenue report based on selected doctor"""
        # Clear previous stats
        for widget in self.stats_container.winfo_children():
            widget.destroy()
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            selected_doctor = self.doctor_combo.get()
            current_month = datetime.now().strftime('%Y-%m')
            
            if selected_doctor == "All Doctors":
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_appointments,
                        SUM(CASE WHEN price != '' AND price IS NOT NULL THEN CAST(price AS REAL) ELSE 0 END) as total_revenue,
                        SUM(CASE WHEN paid = 'Yes' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as paid_revenue,
                        SUM(CASE WHEN paid = 'No' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as outstanding
                    FROM appointments 
                    WHERE date LIKE ?
                """, (f"{current_month}%",))
            else:
                cursor.execute("""
                    SELECT 
                        COUNT(*) as total_appointments,
                        SUM(CASE WHEN price != '' AND price IS NOT NULL THEN CAST(price AS REAL) ELSE 0 END) as total_revenue,
                        SUM(CASE WHEN paid = 'Yes' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as paid_revenue,
                        SUM(CASE WHEN paid = 'No' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as outstanding
                    FROM appointments 
                    WHERE date LIKE ? AND dentist LIKE ?
                """, (f"{current_month}%", f"%{selected_doctor}%"))
            
            result = cursor.fetchone()
            total_appointments, total_revenue, paid_revenue, outstanding = result
            
            # Display statistics in cards
            stats = [
                ("Total Appointments", str(total_appointments or 0), "#3498db"),
                ("Total Revenue", f"${total_revenue or 0:.2f}", "#27ae60"),
                ("Paid Revenue", f"${paid_revenue or 0:.2f}", "#2ecc71"),
                ("Outstanding", f"${outstanding or 0:.2f}", "#e74c3c")
            ]
            
            for i, (label, value, color) in enumerate(stats):
                card = Frame(self.stats_container, bg=color, padx=20, pady=15)
                card.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="ew")
                
                Label(card, text=label, font=("Segoe UI", 10), bg=color, fg="white").pack()
                Label(card, text=value, font=("Segoe UI", 14, "bold"), bg=color, fg="white").pack()
            
            self.stats_container.grid_columnconfigure(0, weight=1)
            self.stats_container.grid_columnconfigure(1, weight=1)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.stats_container, text=f"Error loading revenue data: {e}", 
                  fg="#e74c3c", bg="white").pack()
    
    def show_dentist_stats(self):
        self.clear_display()
        
        Label(self.display_frame, text="👨‍⚕️ Dentist Statistics", 
              font=("Segoe UI", 16, "bold"), bg="white", fg="#3498db").pack(pady=(0, 20))
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT dentist, 
                       COUNT(*) as appointment_count,
                       SUM(CASE WHEN price != '' THEN CAST(price AS REAL) ELSE 0 END) as revenue,
                       AVG(CASE WHEN price != '' THEN CAST(price AS REAL) ELSE 0 END) as avg_price
                FROM appointments 
                GROUP BY dentist
                ORDER BY appointment_count DESC
            """)
            
            results = cursor.fetchall()
            
            # Create table
            table_frame = Frame(self.display_frame, bg="white")
            table_frame.pack(fill="both", expand=True, pady=20)
            
            headers = ["Dentist", "Appointments", "Revenue", "Avg Price"]
            for i, header in enumerate(headers):
                Label(table_frame, text=header, font=("Segoe UI", 11, "bold"), 
                     bg="#ecf0f1", relief="solid", bd=1, padx=10, pady=5).grid(row=0, column=i, sticky="ew")
            
            for row, (dentist, count, revenue, avg_price) in enumerate(results, 1):
                data = [dentist, str(count), f"${revenue:.2f}", f"${avg_price:.2f}"]
                for col, value in enumerate(data):
                    Label(table_frame, text=value, font=("Segoe UI", 10), 
                         bg="white", relief="solid", bd=1, padx=10, pady=5).grid(row=row, column=col, sticky="ew")
            
            for i in range(len(headers)):
                table_frame.grid_columnconfigure(i, weight=1)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.display_frame, text=f"Error loading dentist data: {e}", 
                  fg="#e74c3c", bg="white").pack()
    
    def show_popular_procedures(self):
        self.clear_display()
        
        Label(self.display_frame, text="🦷 Popular Procedures", 
              font=("Segoe UI", 16, "bold"), bg="white", fg="#9b59b6").pack(pady=(0, 20))
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT intervention, COUNT(*) as procedure_count,
                       SUM(CASE WHEN price != '' THEN CAST(price AS REAL) ELSE 0 END) as total_revenue
                FROM appointments 
                WHERE intervention != ''
                GROUP BY intervention
                ORDER BY procedure_count DESC
                LIMIT 10
            """)
            
            results = cursor.fetchall()
            
            # Create chart-like display
            chart_frame = Frame(self.display_frame, bg="white")
            chart_frame.pack(fill="both", expand=True, pady=20)
            
            max_count = max([count for _, count, _ in results]) if results else 1
            
            for i, (procedure, count, revenue) in enumerate(results):
                row_frame = Frame(chart_frame, bg="white")
                row_frame.pack(fill="x", pady=5)
                
                # Procedure name
                Label(row_frame, text=procedure, font=("Segoe UI", 10), 
                     bg="white", width=20, anchor="w").pack(side="left", padx=5)
                
                # Bar representation
                bar_width = int((count / max_count) * 200)
                bar_frame = Frame(row_frame, bg="#9b59b6", height=20, width=bar_width)
                bar_frame.pack(side="left", padx=5)
                bar_frame.pack_propagate(False)
                
                # Count and revenue
                Label(row_frame, text=f"{count} times - ${revenue:.2f}", 
                     font=("Segoe UI", 10), bg="white").pack(side="left", padx=10)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.display_frame, text=f"Error loading procedure data: {e}", 
                  fg="#e74c3c", bg="white").pack()
    
    def show_payment_status(self):
        self.clear_display()
        
        Label(self.display_frame, text="💳 Payment Status Report", 
              font=("Segoe UI", 16, "bold"), bg="white", fg="#e74c3c").pack(pady=(0, 20))
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT paid, 
                       COUNT(*) as count, 
                       SUM(CASE WHEN price != '' THEN CAST(price AS REAL) ELSE 0 END) as amount
                FROM appointments 
                WHERE price != '' AND price IS NOT NULL
                GROUP BY paid
            """)
            
            results = cursor.fetchall()
            
            # Create payment status display with action buttons
            chart_frame = Frame(self.display_frame, bg="white")
            chart_frame.pack(pady=20)
            
            colors = {"Yes": "#27ae60", "No": "#e74c3c"}
            
            for status, count, amount in results:
                status_frame = Frame(chart_frame, bg="white")
                status_frame.pack(fill="x", pady=10)
                
                # Color indicator
                color_box = Frame(status_frame, bg=colors.get(status, "#95a5a6"), 
                                width=30, height=30)
                color_box.pack(side="left", padx=10)
                color_box.pack_propagate(False)
                
                # Status info
                info_frame = Frame(status_frame, bg="white")
                info_frame.pack(side="left", fill="x", expand=True)
                
                Label(info_frame, text=f"Payment Status: {status}", 
                     font=("Segoe UI", 12, "bold"), bg="white", anchor="w").pack(anchor="w")
                Label(info_frame, text=f"{count} appointments - ${amount:.2f}", 
                     font=("Segoe UI", 10), bg="white", anchor="w").pack(anchor="w")
                
                # Action button
                btn_text = f"View All {'Paid' if status == 'Yes' else 'Unpaid'} Appointments"
                ttk.Button(status_frame, text=btn_text, 
                          command=lambda s=status: self.view_payment_appointments(s)).pack(side="right", padx=10)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.display_frame, text=f"Error loading payment data: {e}", 
                  fg="#e74c3c", bg="white").pack()
    
    def view_payment_appointments(self, payment_status):
        """View appointments filtered by payment status"""
        self.controller.appointment_filter = f"payment_{payment_status}"
        self.controller.show_frame("AppointmentsFrame")

class SettingsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg="#ecf0f1")
        self.controller = controller
        
        # Main container
        main_container = Frame(self, bg="#ecf0f1")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        header_frame = Frame(main_container, bg="#9b59b6", height=60)
        header_frame.pack(fill="x", pady=(0, 30))
        header_frame.pack_propagate(False)
        
        header_content = Frame(header_frame, bg="#9b59b6")
        header_content.pack(expand=True, fill="both")
        
        Label(header_content, text="⚙️ Settings", 
              font=("Segoe UI", 16, "bold"), bg="#9b59b6", fg="white").pack(side="left", padx=20, pady=15)
        
        ttk.Button(header_content, text="🔙 Back to Dashboard", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack(side="right", padx=20, pady=10)
        
        # Settings content
        settings_container = Frame(main_container, bg="white", padx=30, pady=30, relief="solid", bd=1)
        settings_container.pack(fill="both", expand=True)
        
        # Medical Procedures Management
        procedures_section = LabelFrame(settings_container, text="🦷 Medical Procedures Management", 
                                       font=("Segoe UI", 12, "bold"), bg="white", padx=20, pady=20)
        procedures_section.pack(fill="both", expand=True, pady=(0, 20))
        
        # Add new procedure frame
        add_frame = Frame(procedures_section, bg="white")
        add_frame.pack(fill="x", pady=(0, 20))
        
        Label(add_frame, text="Add New Procedure:", font=("Segoe UI", 11, "bold"), 
              bg="white").pack(anchor="w", pady=(0, 5))
        
        input_frame = Frame(add_frame, bg="white")
        input_frame.pack(fill="x")
        
        Label(input_frame, text="Name:", font=("Segoe UI", 10), bg="white").pack(side="left", padx=(0, 5))
        self.procedure_entry = ttk.Entry(input_frame, width=25, font=("Segoe UI", 10))
        self.procedure_entry.pack(side="left", padx=(0, 10))
        
        Label(input_frame, text="Color:", font=("Segoe UI", 10), bg="white").pack(side="left", padx=(0, 5))
        self.color_var = StringVar(value="#3498db")
        self.color_combo = ttk.Combobox(input_frame, textvariable=self.color_var, width=15, state="readonly")
        self.color_combo['values'] = [
            "#3498db",  # Blue
            "#e74c3c",  # Red
            "#2ecc71",  # Green
            "#f39c12",  # Orange
            "#9b59b6",  # Purple
            "#1abc9c",  # Turquoise
            "#34495e",  # Dark Gray
            "#e67e22",  # Carrot
            "#95a5a6",  # Silver
            "#f1c40f"   # Yellow
        ]
        self.color_combo.pack(side="left", padx=(0, 10))
        
        # Color preview
        self.color_preview = Frame(input_frame, width=30, height=20, relief="solid", bd=1)
        self.color_preview.pack(side="left", padx=(0, 10))
        self.color_preview.pack_propagate(False)
        self.color_combo.bind('<<ComboboxSelected>>', self.update_color_preview)
        
        ttk.Button(input_frame, text="➕ Add Procedure", 
                  command=self.add_procedure).pack(side="left", padx=10)
        
        # Current procedures list
        list_frame = Frame(procedures_section, bg="white")
        list_frame.pack(fill="both", expand=True)
        
        Label(list_frame, text="Current Procedures:", font=("Segoe UI", 11, "bold"), 
              bg="white").pack(anchor="w", pady=(0, 10))
        
        # Procedures table
        procedures_table_frame = Frame(list_frame, bg="white")
        procedures_table_frame.pack(fill="both", expand=True)
        
        columns = ("Name", "Color")
        self.procedures_tree = ttk.Treeview(procedures_table_frame, columns=columns, show="headings", 
                                           height=8, style="Modern.Treeview")
        
        self.procedures_tree.heading("Name", text="Procedure Name")
        self.procedures_tree.heading("Color", text="Color")
        self.procedures_tree.column("Name", width=200)
        self.procedures_tree.column("Color", width=100)
        
        proc_scrollbar = ttk.Scrollbar(procedures_table_frame, orient="vertical", command=self.procedures_tree.yview)
        self.procedures_tree.configure(yscrollcommand=proc_scrollbar.set)
        
        self.procedures_tree.pack(side="left", fill="both", expand=True)
        proc_scrollbar.pack(side="right", fill="y")
        
        # Delete button
        ttk.Button(list_frame, text="🗑️ Delete Selected Procedure", 
                  command=self.delete_procedure).pack(pady=10)
        
        # Message label
        self.message_label = Label(settings_container, text="", fg="#27ae60", bg="white", font=("Segoe UI", 11))
        self.message_label.pack(pady=10)
        
        # Initialize
        self.update_color_preview()
        self.load_procedures()
    
    def update_color_preview(self, event=None):
        """Update color preview when color is selected"""
        color = self.color_var.get()
        self.color_preview.config(bg=color)
    
    def add_procedure(self):
        procedure_name = self.procedure_entry.get().strip()
        color = self.color_var.get()
        
        if not procedure_name:
            self.message_label.config(text="❌ Please enter a procedure name", fg="#e74c3c")
            return
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO medical_procedures (name, color) VALUES (?, ?)", 
                          (procedure_name, color))
            conn.commit()
            conn.close()
            
            self.procedure_entry.delete(0, END)
            self.color_var.set("#3498db")
            self.update_color_preview()
            self.message_label.config(text="✅ Procedure added successfully!", fg="#27ae60")
            self.load_procedures()
            
        except sqlite3.IntegrityError:
            self.message_label.config(text="❌ This procedure already exists", fg="#e74c3c")
        except sqlite3.Error as e:
            self.message_label.config(text=f"❌ Database error: {e}", fg="#e74c3c")
    
    def delete_procedure(self):
        selection = self.procedures_tree.selection()
        if not selection:
            self.message_label.config(text="❌ Please select a procedure to delete", fg="#e74c3c")
            return
        
        procedure_name = self.procedures_tree.item(selection[0], 'values')[0]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{procedure_name}'?"):
            try:
                conn = sqlite3.connect('dental_clinic.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM medical_procedures WHERE name = ?", (procedure_name,))
                conn.commit()
                conn.close()
                
                self.message_label.config(text="✅ Procedure deleted successfully!", fg="#27ae60")
                self.load_procedures()
                
            except sqlite3.Error as e:
                self.message_label.config(text=f"❌ Database error: {e}", fg="#e74c3c")
    
    def load_procedures(self):
        """Load and display current procedures"""
        # Clear existing data
        for item in self.procedures_tree.get_children():
            self.procedures_tree.delete(item)
        
        try:
            conn = sqlite3.connect('dental_clinic.db')
            cursor = conn.cursor()
            cursor.execute("SELECT name, color FROM medical_procedures ORDER BY name")
            procedures = cursor.fetchall()
            
            for name, color in procedures:
                item_id = self.procedures_tree.insert("", "end", values=(name, color))
                # Color the row background
                self.procedures_tree.tag_configure(f"color_{name}", background=color)
                self.procedures_tree.item(item_id, tags=(f"color_{name}",))
            
            conn.close()
        except sqlite3.Error as e:
            print(f"Error loading procedures: {e}")
    
    def clear_messages(self):
        """Clear message when switching frames"""
        self.message_label.config(text="")

if __name__ == "__main__":
    app = DentalApp()
    app.root.mainloop()