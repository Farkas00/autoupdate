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
        ttk.Button(self, text="Back to Dashboard", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack()

if __name__ == "__main__":
    app = DentalApp()
    app.root.mainloop()