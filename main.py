from tkinter import *
from tkinter import ttk

class DentalApp:
    def __init__(self):
        self.root = Tk()
        self.root.title("Dental Clinic")
        self.root.geometry("1000x700")
        
        # Container for all frames
        self.container = Frame(self.root)
        self.container.pack(fill="both", expand=True)

        # Configure container grid to allow centering
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Dictionary to store frames
        self.frames = {}
        
        # Create all frames
        for FrameClass in (LoginFrame, DashboardFrame, AppointmentsFrame):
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
                  command=lambda: controller.show_frame("DashboardFrame")).pack(pady=20)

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
        columns = ("ID", "Date", "Time", "Dentist", "Patient", "Intervention", "Color", "Observations", "Centre", "Price", "Paid")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Define column headings and widths
        self.tree.heading("ID", text="ID")
        self.tree.heading("Date", text="Data")
        self.tree.heading("Time", text="Ora")
        self.tree.heading("Dentist", text="Nume Doctor")
        self.tree.heading("Patient", text="Nume Pacient")
        self.tree.heading("Intervention", text="Tip Lucrare")
        self.tree.heading("Color", text="Culoare")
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
        self.tree.column("Color", width=150)
        self.tree.column("Observations", width=150)
        self.tree.column("Price", width=80)
        self.tree.column("Centre", width=100)
        self.tree.column("Paid", width=50)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack table and scrollbar
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")


        ttk.Button(self, text="Back to Dashboard", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack()

if __name__ == "__main__":
    app = DentalApp()
    app.root.mainloop()