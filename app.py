"""
Main application controller for the Dental Clinic Management System
"""

from tkinter import Tk, Frame
from config.database import DatabaseManager
from views.login_frame import LoginFrame
from views.dashboard_frame import DashboardFrame
from views.appointments_frame import AppointmentsFrame
from views.add_appointment_frame import AddAppointmentFrame
from views.edit_appointment_frame import EditAppointmentFrame
from views.patients_frame import ManagePatientsFrame
from views.reports_frame import ReportsFrame
from views.settings_frame import SettingsFrame
from views.reset_password import ResetPasswordFrame
from views.backup_frame import BackupFrame


class DentalApp:
    def __init__(self):
        self.root = Tk()
        self.root.title("Cabinet de libera practica de tehnica dentară Pascaru Ștefan")
        self.root.geometry("1400x800")
        self.root.configure(bg="#f5f5f5")
        
        # Container for all frames
        self.container = Frame(self.root, bg="#f5f5f5")
        self.container.pack(fill="both", expand=True)

        # Configure container grid to allow centering
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)
        
        # Initialize application state
        self.appointment_filter = "all"
        self.current_user = None
        self.edit_appointment_data = None
        
        # Dictionary to store frames
        self.frames = {}
        
        # Initialize database
        self.db_manager = DatabaseManager()
        self.db_manager.initialize_database()
        
        # Create all frames
        self._create_frames()
        
        # Show login frame first
        self.show_frame("LoginFrame")
    
    def _create_frames(self):
        """Create and configure all application frames"""
        frame_classes = [
            LoginFrame, DashboardFrame, AppointmentsFrame, AddAppointmentFrame,
            EditAppointmentFrame, ManagePatientsFrame, ReportsFrame, SettingsFrame, ResetPasswordFrame, BackupFrame
        ]
        
        for FrameClass in frame_classes:
            frame = FrameClass(self.container, self)
            self.frames[FrameClass.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")
    
    def show_frame(self, frame_name):
        """Show the specified frame"""
        frame = self.frames[frame_name]
        frame.tkraise()
        
        # Clear any messages when switching frames
        if hasattr(frame, 'clear_messages'):
            frame.clear_messages()
    
    def run(self):
        """Start the application"""
        self.root.mainloop()