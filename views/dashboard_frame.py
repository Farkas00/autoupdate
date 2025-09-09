"""
Dashboard frame for the Dental Clinic Management System
Modified version with integrated auto-update system
"""

import sys
import os
from tkinter import Frame, Label, messagebox
from datetime import datetime
from models.appointment import Appointment
from utils.constants import COLORS, FONTS
import threading

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import update manager
try:
    from update_manager import UpdateManager, UpdateDialog
    UPDATES_AVAILABLE = True
except ImportError as e:
    UPDATES_AVAILABLE = False
    print(f"Update system not available - {e}")


class DashboardFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        
        # Initialize update manager
        if UPDATES_AVAILABLE:
            self.update_manager = UpdateManager(
                current_version="1.0.0",  # UPDATE THIS FOR EACH RELEASE
                github_repo="Qycsy/Dental-Clinique-Updates",  # REPLACE WITH YOUR GITHUB REPO
                app_name="DentalClinic"
            )
        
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
            welcome_text = "🏥 Welcome, {}!".format(self.controller.current_user['username'])
        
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
        
        # Auto-check for updates on startup (only for admin)
        if (UPDATES_AVAILABLE and 
            hasattr(self.controller, 'current_user') and 
            self.controller.current_user and 
            self.controller.current_user['role'] == 'admin'):
            # Check for updates in background after 2 seconds
            self.after(2000, self.auto_check_updates)
    
    def _create_action_cards(self, parent):
        """Create action cards for navigation"""
        # Base cards - same as before
        cards = [
            ("📅 All Appointments", self.view_all_appointments, COLORS['PRIMARY']),
            ("📊 Reports & Analytics", self.view_reports, COLORS['WARNING']),
            ("⚙️ Settings", self.open_settings, COLORS['SECONDARY']),
            ("💾 Backup", self.open_backup, COLORS['INFO']),
            ("🔄 Check for Updates", self.check_for_updates_manual, COLORS['SUCCESS'])
        ]
        
        # Add update card only if updates are available and user is admin
        #if (UPDATES_AVAILABLE and 
        #    hasattr(self.controller, 'current_user') and 
        #    self.controller.current_user and 
        #    self.controller.current_user['role'] == 'admin'):
        #    cards.append(("🔄 Check for Updates", self.check_for_updates_manual, COLORS['SUCCESS']))
        
        # Add logout
        cards.append(("🚪 Logout", lambda: self.controller.show_frame("LoginFrame"), COLORS['DANGER']))
        
        # Arrange cards in a grid using Labels for better color support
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
            COLORS['DANGER']: "#c0392b",
            COLORS['SUCCESS']: "#229954"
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
        
        info_text = ("📅 Appointments left today: {} | "
                    "📆 {} | "
                    "🕘 {} | "
                    "📱 Version: 1.0.0").format(
                        today_count,
                        current_time.strftime('%A, %B %d, %Y'),
                        current_time.strftime('%H:%M')
                    )
        
        Label(self.today_info_frame, text=info_text, font=FONTS['SUBHEADING'],
              bg=COLORS['LIGHT'], fg=COLORS['DARK']).pack()
    
    def auto_check_updates(self):
        """Automatically check for updates in background (non-intrusive)"""
        if not UPDATES_AVAILABLE:
            return
        
        def check_updates_background():
            try:
                update_info = self.update_manager.check_for_updates()
                
                if update_info.get('available', False):
                    # Show subtle notification
                    self.after(0, lambda: self.show_update_notification(update_info))
                else:
                    print("No updates available")
                    
            except Exception as e:
                print(f"Background update check failed: {e}")
        
        # Run in background thread so it doesn't block the UI
        threading.Thread(target=check_updates_background, daemon=True).start()
    
    def show_update_notification(self, update_info):
        """Show a subtle update notification"""
        # Add a small notification to the today info
        notification_text = f"🆕 Update available: v{update_info['version']} - Click 'Check for Updates' to install"
        
        notification_label = Label(self.today_info_frame, text=notification_text, 
                                 font=FONTS['SMALL'], bg=COLORS['SUCCESS'], 
                                 fg=COLORS['WHITE'], cursor="hand2", 
                                 padx=10, pady=5)
        notification_label.pack(pady=(10, 0))
        
        # Make notification clickable
        notification_label.bind("<Button-1>", lambda e: self.check_for_updates_manual())
    
    def check_for_updates_manual(self):
        """Manual update check triggered by user"""
        if not UPDATES_AVAILABLE:
            messagebox.showerror("Error", "Update system not available")
            return
    
        def check_updates_thread():
            try:
                # Show checking message
                self.after(0, lambda: messagebox.showinfo(
                    "Checking Updates",
                    "Checking for updates..."
                ))
            
                update_info = self.update_manager.check_for_updates()
            
                if update_info.get('available', False):
                    # Show update dialog
                    self.after(0, lambda: UpdateDialog(
                        self.controller.root,
                        self.update_manager
                    ).show_update_dialog(update_info))
                else:
                    self.after(0, lambda: messagebox.showinfo(
                        "No Updates",
                        "You are running the latest version."
                    ))
                
            except Exception as e:
                # Capture the error message immediately
                error_message = f"Could not check for updates: {str(e)}"
                self.after(0, lambda msg=error_message: messagebox.showerror(
                    "Update Error",
                    msg
                ))
    
        # Run in separate thread to avoid freezing UI
        threading.Thread(target=check_updates_thread, daemon=True).start()
    
    def tkraise(self, aboveThis=None):
        """Override tkraise to refresh data when frame is shown"""
        super().tkraise(aboveThis)
        self.load_today_info()
    
    def view_all_appointments(self):
        """View all appointments"""
        self.controller.appointment_filter = "all"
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

    def open_backup(self):
        self.controller.show_frame("BackupFrame")