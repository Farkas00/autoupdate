"""
Dashboard frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label
from datetime import datetime
from models.appointment import Appointment
from utils.constants import COLORS, FONTS


class DashboardFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Modern dashboard container
        dashboard_container = Frame(self, bg=COLORS['LIGHT'])
        dashboard_container.grid(row=0, column=0, padx=30, pady=30)
        
        # Header with gradient-like effect
        header_frame = Frame(dashboard_container, bg=COLORS['PRIMARY'], height=80)
        header_frame.pack(fill="x", pady=(0, 30))
        header_frame.pack_propagate(False)
        
        # Welcome message
        welcome_text = "🏥 Admin Dashboard"
        if hasattr(self.controller, 'current_user') and self.controller.current_user:
            welcome_text = f"🏥 Welcome, {self.controller.current_user['username']}!"
        
        Label(header_frame, text=welcome_text, font=FONTS['TITLE'], 
              bg=COLORS['PRIMARY'], fg=COLORS['WHITE']).pack(expand=True)
        
        # Today's info
        self.today_info_frame = Frame(dashboard_container, bg=COLORS['LIGHT'])
        self.today_info_frame.pack(pady=(0, 20))
        
        # Action buttons in cards
        actions_frame = Frame(dashboard_container, bg=COLORS['LIGHT'])
        actions_frame.pack()
        
        # Create action cards
        self._create_action_cards(actions_frame)
        
        self.load_today_info()
    
    def _create_action_cards(self, parent):
        """Create action cards for navigation"""
        cards = [
            ("👨‍⚕️ Dentist1 Appointments", self.view_dentist1_appointments, COLORS['PRIMARY']),
            ("👩‍⚕️ Dentist2 Appointments", self.view_dentist2_appointments, COLORS['INFO']),
            ("👑 Admin Appointments", self.view_admin_appointments, COLORS['SECONDARY']),
            ("👥 Manage Patients", self.manage_patients, "#27ae60"),
            ("📊 Reports & Analytics", self.view_reports, COLORS['WARNING']),
            ("⚙️ Settings", self.open_settings, COLORS['SECONDARY']),
            ("🚪 Logout", lambda: self.controller.show_frame("LoginFrame"), COLORS['DANGER'])
        ]
        
        # Arrange cards in a grid using Labels for better color support on macOS
        for i, (text, command, color) in enumerate(cards):
            row = i // 3
            col = i % 3
            
            card_label = Label(parent, text=text, font=FONTS['SUBHEADING'],
                              bg=color, fg=COLORS['WHITE'], cursor="hand2",
                              relief="flat", padx=20, pady=15)
            card_label.grid(row=row, column=col, padx=15, pady=15, sticky="ew")
            
            # Bind click event to the label
            card_label.bind("<Button-1>", lambda event, cmd=command: cmd())
            
            # Add hover effects for better UX
            self._add_hover_effects(card_label, color)
        
        # Configure grid weights for equal column widths
        for i in range(3):
            parent.grid_columnconfigure(i, weight=1)
    
    def _add_hover_effects(self, label, original_color):
        """Add hover effects to action cards"""
        hover_colors = {
            COLORS['PRIMARY']: "#2980b9",
            COLORS['INFO']: "#27ae60", 
            COLORS['SECONDARY']: "#8e44ad",
            "#27ae60": "#229954",
            COLORS['WARNING']: "#e67e22",
            COLORS['DANGER']: "#c0392b"
        }
        
        def on_enter(event):
            label.config(bg=hover_colors.get(original_color, original_color))
        
        def on_leave(event):
            label.config(bg=original_color)
        
        label.bind("<Enter>", on_enter)
        label.bind("<Leave>", on_leave)
    
    def load_today_info(self):
        """Load today's appointment info"""
        # Clear previous info
        for widget in self.today_info_frame.winfo_children():
            widget.destroy()
        
        today_count = Appointment.get_today_count()
        current_time = datetime.now()
        
        info_text = (f"📅 Appointments left today: {today_count} | "
                    f"📆 {current_time.strftime('%A, %B %d, %Y')} | "
                    f"🕐 {current_time.strftime('%H:%M')}")
        
        Label(self.today_info_frame, text=info_text, font=FONTS['SUBHEADING'],
              bg=COLORS['LIGHT'], fg=COLORS['DARK']).pack()
    
    def tkraise(self, aboveThis=None):
        """Override tkraise to refresh data when frame is shown"""
        super().tkraise(aboveThis)
        self.load_today_info()
    
    def view_dentist1_appointments(self):
        """View dentist1 appointments"""
        self.controller.appointment_filter = "dentist1"
        self.controller.show_frame("AppointmentsFrame")
    
    def view_dentist2_appointments(self):
        """View dentist2 appointments"""
        self.controller.appointment_filter = "dentist2"
        self.controller.show_frame("AppointmentsFrame")
    
    def view_admin_appointments(self):
        """View admin appointments"""
        self.controller.appointment_filter = "admin"
        self.controller.show_frame("AppointmentsFrame")
    
    def manage_patients(self):
        """Open patient management"""
        self.controller.show_frame("ManagePatientsFrame")
    
    def view_reports(self):
        """Open reports and analytics"""
        self.controller.show_frame("ReportsFrame")
    
    def open_settings(self):
        """Open settings"""
        self.controller.show_frame("SettingsFrame")