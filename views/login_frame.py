"""
Login frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label, END
from tkinter import ttk
from models.user import User
from utils.constants import COLORS, FONTS


class LoginFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['DARK'])
        self.controller = controller
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Modern login container
        login_container = Frame(self, bg=COLORS['LIGHT'], padx=40, pady=40)
        login_container.grid(row=0, column=0)
        
        # Styling
        title_style = {"font": FONTS['TITLE'], "bg": COLORS['LIGHT'], "fg": COLORS['DARK']}
        label_style = {"font": FONTS['BODY'], "bg": COLORS['LIGHT'], "fg": "#34495e"}
        
        # Title with dental icon
        Label(login_container, text="🦷 Cabinet de libera practica,\n de tehnica dentară\n Pascaru Ștefan", **title_style).pack(pady=(0, 30))
        
        # Username field
        Label(login_container, text="Username:", **label_style).pack(anchor="w", pady=(0, 5))
        self.username_entry = ttk.Entry(login_container, width=30, font=FONTS['BODY'])
        self.username_entry.pack(pady=(0, 15))
        
        # Password field
        Label(login_container, text="Password:", **label_style).pack(anchor="w", pady=(0, 5))
        self.password_entry = ttk.Entry(login_container, width=30, show="*", font=FONTS['BODY'])
        self.password_entry.pack(pady=(0, 20))
        
        # Login button with modern styling
        style = ttk.Style()
        style.configure("Login.TButton", font=FONTS['BUTTON'])
        
        ttk.Button(login_container, text="Login", style="Login.TButton",
                command=self.verify_login).pack(pady=(0, 5))

        ttk.Button(login_container, text="Reset your Password", style="Login.TButton",
                command=self.reset_password).pack(pady=(0, 0))

        self.error_label = Label(login_container, text="", fg=COLORS['DANGER'], 
                                bg=COLORS['LIGHT'], font=FONTS['SMALL'])
        self.error_label.pack()
        
        # Smart Enter key bindings
        self.username_entry.bind('<Return>', self._on_username_enter)
        self.password_entry.bind('<Return>', self._on_password_enter)

    def _on_username_enter(self, event):
        """Handle Enter key press on username field - move to password field"""
        self.password_entry.focus()

    def _on_password_enter(self, event):
        """Handle Enter key press on password field - attempt login"""
        self.verify_login()
    
    def reset_password(self):
        self.clear_fields()
        self.controller.show_frame("ResetPasswordFrame")
    
    def verify_login(self):
        """Verify user login credentials"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            self.error_label.config(text="Please enter both username and password")
            return
        
        # Authenticate user
        user = User.authenticate(username, password)
        
        if user:
            self.controller.current_user = user.to_dict()
            
            # Route based on role - only admin sees dashboard, others see appointments
            if user.is_admin():
                self.controller.show_frame("DashboardFrame")
            else:
                self.controller.appointment_filter = "all"  # Show all appointments for dentists
                self.controller.show_frame("AppointmentsFrame")
            
            self.clear_fields()
        else:
            self.error_label.config(text="Invalid username or password")
    
    def clear_fields(self):
        """Clear form fields"""
        self.username_entry.delete(0, END)
        self.password_entry.delete(0, END)
        self.error_label.config(text="")
    
    def clear_messages(self):
        """Clear error messages when switching frames"""
        self.error_label.config(text="")