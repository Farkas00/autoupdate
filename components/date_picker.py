"""
Date picker dialog component for the Dental Clinic Management System
"""

import calendar
from tkinter import Toplevel, Frame, Label, Button, IntVar
from tkinter import ttk
from datetime import datetime


class DatePickerDialog:
    def __init__(self, parent, width=600, height=500):
        self.result = None
        self.dialog = Toplevel(parent)
        self.dialog.title("Select Date")
        
        # Store desired dimensions
        self.dialog_width = width
        self.dialog_height = height
        
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        self.dialog.transient(parent)
        
        # Calendar widget
        now = datetime.now()
        
        # Month/Year selector
        nav_frame = Frame(self.dialog)
        nav_frame.pack(pady=10)
        
        self.month_var = IntVar(value=now.month)
        self.year_var = IntVar(value=now.year)
        
        # Main container
        main_frame = Frame(self.dialog, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Navigation
        nav_frame = Frame(main_frame)
        nav_frame.pack(pady=(0, 15))
        
        Button(nav_frame, text="◀", command=self.prev_month, width=3, font=("Arial", 12)).pack(side="left")
        
        self.month_label = Label(nav_frame, font=("Arial", 14, "bold"), width=20)
        self.month_label.pack(side="left", padx=15)
        
        Button(nav_frame, text="▶", command=self.next_month, width=3, font=("Arial", 12)).pack(side="left")
        
        # Calendar - make it expandable
        self.cal_frame = Frame(main_frame)
        self.cal_frame.pack(pady=(0, 20), expand=True, fill='both')
        
        # Buttons - use a clear separation
        btn_frame = Frame(main_frame)
        btn_frame.pack(pady=(10, 0))
        
        Button(btn_frame, text="OK", command=self.ok_clicked, width=12, 
               font=("Arial", 11), bg="#3498db", fg="white").pack(side="left", padx=8)
        Button(btn_frame, text="Cancel", command=self.cancel_clicked, width=12,
               font=("Arial", 11), bg="#95a5a6", fg="white").pack(side="left", padx=8)
        Button(btn_frame, text="Today", command=self.select_today, width=12,
               font=("Arial", 11), bg="#27ae60", fg="white").pack(side="left", padx=8)
        
        self.selected_day = None
        self.day_buttons = {}
        self.update_calendar()
        
        # Set size and center AFTER creating widgets
        self.dialog.update_idletasks()
        # self.center_dialog(parent)
    
    def center_dialog(self, parent):
        """Center the dialog on parent with custom size"""
        # Use the custom dimensions instead of calculated ones
        width = self.dialog_width
        height = self.dialog_height
        
        # Get parent position and size
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        # Calculate center position
        x = parent_x + (parent_width // 2) - (width // 2)
        y = parent_y + (parent_height // 2) - (height // 2)
        
        # Set the size and position
        self.dialog.geometry(f"{width}x{height}+{x}+{y}")
    
    def prev_month(self):
        """Navigate to previous month"""
        if self.month_var.get() == 1:
            self.month_var.set(12)
            self.year_var.set(self.year_var.get() - 1)
        else:
            self.month_var.set(self.month_var.get() - 1)
        self.update_calendar()
    
    def next_month(self):
        """Navigate to next month"""
        if self.month_var.get() == 12:
            self.month_var.set(1)
            self.year_var.set(self.year_var.get() + 1)
        else:
            self.month_var.set(self.month_var.get() + 1)
        self.update_calendar()
    
    def update_calendar(self):
        """Update calendar display"""
        # Clear previous calendar
        for widget in self.cal_frame.winfo_children():
            widget.destroy()
        
        # Update month label
        month_name = calendar.month_name[self.month_var.get()]
        self.month_label.config(text=f"{month_name} {self.year_var.get()}")
        
        # Create calendar
        cal_data = calendar.monthcalendar(self.year_var.get(), self.month_var.get())
        
        # Day headers - made larger
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        for i, day in enumerate(days):
            Label(self.cal_frame, text=day, font=("Arial", 11, "bold"), 
                  bg="#3498db", fg="white", width=6, height=2).grid(row=0, column=i, padx=2, pady=2)
        
        # Calendar days - made larger
        self.day_buttons = {}
        today = datetime.now()
        current_year = self.year_var.get()
        current_month = self.month_var.get()
        
        for week_num, week in enumerate(cal_data):
            for day_num, day in enumerate(week):
                if day == 0:
                    Label(self.cal_frame, text="", width=6, height=3, 
                          bg="#f8f9fa").grid(row=week_num+1, column=day_num, padx=2, pady=2)
                    continue
                
                # Check if this is today
                is_today = (day == today.day and 
                           current_month == today.month and 
                           current_year == today.year)
                
                bg_color = "#e8f4fd" if is_today else "white"
                
                btn = Button(self.cal_frame, text=str(day), width=6, height=3,
                           font=("Arial", 10, "bold" if is_today else "normal"),
                           bg=bg_color, fg="#2c3e50", 
                           command=lambda d=day: self.day_clicked(d))
                btn.grid(row=week_num+1, column=day_num, padx=2, pady=2)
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
        """Handle OK button click"""
        if self.selected_day:
            self.result = f"{self.year_var.get()}-{self.month_var.get():02d}-{self.selected_day:02d}"
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """Handle cancel button click"""
        self.result = None
        self.dialog.destroy()