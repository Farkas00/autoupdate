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
        
        ttk.Label(self, text="Login Screen", font=("Arial", 16)).pack(pady=20)
        ttk.Button(self, text="Login", 
                  command=lambda: controller.show_frame("DashboardFrame")).pack()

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