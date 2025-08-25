"""
Login frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label, END
from tkinter import ttk
from models.user import User
from utils.constants import COLORS, FONTS


class ResetPasswordFrame(Frame):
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
        Label(login_container, text="🦷 Dental Clinic", **title_style).pack(pady=(0, 30))
        
        # Username field
        Label(login_container, text="Username:", **label_style).pack(anchor="w", pady=(0, 5))
        self.username_entry = ttk.Entry(login_container, width=30, font=FONTS['BODY'])
        self.username_entry.pack(pady=(0, 15))

        # Password field
        Label(login_container, text="New Password:", **label_style).pack(anchor="w", pady=(0, 5))
        self.password_entry = ttk.Entry(login_container, width=30, show="*", font=FONTS['BODY'])
        self.password_entry.pack(pady=(0, 15))

        # Repeat Password field
        Label(login_container, text="Repeat New Password:", **label_style).pack(anchor="w", pady=(0, 5))
        self.repeat_password_entry = ttk.Entry(login_container, width=30, show="*", font=FONTS['BODY'])
        self.repeat_password_entry.pack(pady=(0, 15))
        
        # Reset Password field
        Label(login_container, text="Reset Password Code:", **label_style).pack(anchor="w", pady=(0, 5))
        self.code_entry = ttk.Entry(login_container, width=30, show="*", font=FONTS['BODY'])
        self.code_entry.pack(pady=(0, 20))

        # Login button with modern styling
        style = ttk.Style()
        style.configure("Login.TButton", font=FONTS['BUTTON'])

        ttk.Button(login_container, text="Reset Password", style="Login.TButton",
                command=self.reset_password).pack(pady=(0, 5))
        
        ttk.Button(login_container, text="Back", style="Login.TButton",
                command=self.go_back).pack(pady=(0, 0))

        self.error_label = Label(login_container, text="", fg=COLORS['DANGER'], 
                                bg=COLORS['LIGHT'], font=FONTS['SMALL'])
        self.error_label.pack()
        self.good_label = Label(
            login_container, 
            text="", 
            fg="green",
            bg=COLORS['LIGHT'], 
            font=FONTS['SMALL']
        )

        self.good_label.pack()


    def go_back(self):
        self.clear_fields()
        self.controller.show_frame("LoginFrame")
    
    def reset_password(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        repeat_password = self.repeat_password_entry.get()
        code = self.code_entry.get()
        
        if not username or not password or not repeat_password or not code:
            self.error_label.config(text="Please enter all fields")
            return

        user = User.verify_user(username)
        if user:
            self.controller.current_user = user.to_dict()
            if User.verify_code(user.username, code):
                if User.reset_password(username, password):
                    self.good_label.config(text="Password reseted")
            else:
                self.error_label.config(text="Wrong code")

        else:
            self.error_label.config(text="Invalid username")
    

    def clear_fields(self):
        """Clear form fields"""
        self.username_entry.delete(0, END)
        self.password_entry.delete(0, END)
        self.repeat_password_entry.delete(0, END)
        self.code_entry.delete(0,END)
        self.error_label.config(text="")
        self.good_label.config(text="")