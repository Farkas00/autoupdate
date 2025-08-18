from tkinter import *
from tkinter import ttk
import sqlite3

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
        
        # Dictionary to store frames
        self.frames = {}
        
        # Create all frames
        for FrameClass in (LoginFrame, DashboardFrame, AppointmentsFrame, AddAppointmentFrame):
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
        
        ttk.Label(self, text="Dashboard", font=("Arial", 16)).pack(pady=20)
        ttk.Button(self, text="View Appointments", 
                  command=lambda: controller.show_frame("AppointmentsFrame")).pack()
        ttk.Button(self, text="Logout", 
                  command=lambda: controller.show_frame("LoginFrame")).pack()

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

        ttk.Button(self, text="Add an Appointment",
                command=lambda: controller.show_frame("AddAppointmentFrame")).pack()

        ttk.Button(self, text="Back to Dashboard", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack()

class AddAppointmentFrame(Frame):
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
        ttk.Label(main_frame, text="Add Appointment Screen", font=("Arial", 16)).pack(pady=20)

        ttk.Label(main_frame, text="Dentist:").pack(pady=5)
        self.username_entry = ttk.Entry(main_frame, width=30)
        self.username_entry.pack(pady=5)

        ttk.Label(main_frame, text="Pacient:").pack(pady=5)
        self.password_entry = ttk.Entry(main_frame, width=30)
        self.password_entry.pack(pady=5)

        ttk.Label(main_frame, text="Date:").pack(pady=5)
        self.password_entry = ttk.Entry(main_frame, width=30)
        self.password_entry.pack(pady=5)

        ttk.Label(main_frame, text="Time:").pack(pady=5)
        self.password_entry = ttk.Entry(main_frame, width=30)
        self.password_entry.pack(pady=5)
     
        ttk.Button(main_frame, text="Back",
                  command=lambda: controller.show_frame("AppointmentsFrame")).pack(pady=20)

if __name__ == "__main__":
    app = DentalApp()
    app.root.mainloop()