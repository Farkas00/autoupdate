"""
Date picker dialog component for the Dental Clinic Management System
"""

import calendar
from tkinter import Toplevel, Frame, Label, Button, IntVar
from tkinter import ttk


class DatePickerDialog:
    def __init__(self, parent):
        self.result = None
        self.dialog = Toplevel(parent)
        self.dialog.title("Select Date")
        self.dialog.geometry("300x250")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        self.dialog.transient(parent)
        
        self._setup_ui()
        self.selected_day = None
        self.selected_button = None
        self.update_calendar()
    
    def _setup_ui(self):
        """Setup the user interface"""
        from datetime import datetime
        now = datetime.now()
        
        # Month/Year selector
        nav_frame = Frame(self.dialog)
        nav_frame.pack(pady=10)
        
        self.month_var = IntVar(value=now.month)
        self.year_var = IntVar(value=now.year)
        
        ttk.Button(nav_frame, text="<", command=self.prev_month).pack(side="left")
        
        self.month_label = Label(nav_frame, font=("Arial", 12, "bold"))
        self.month_label.pack(side="left", padx=20)
        
        ttk.Button(nav_frame, text=">", command=self.next_month).pack(side="left")
        
        # Calendar grid
        self.cal_frame = Frame(self.dialog)
        self.cal_frame.pack(pady=10)
        
        # Buttons
        btn_frame = Frame(self.dialog)
        btn_frame.pack(pady=10)
        
        ttk.Button(btn_frame, text="OK", command=self.ok_clicked).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.cancel_clicked).pack(side="left", padx=5)
    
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
        
        # Day headers
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        for i, day in enumerate(days):
            Label(self.cal_frame, text=day, font=("Arial", 8, "bold")).grid(row=0, column=i)
        
        # Calendar days
        self.day_buttons = {}
        for week_num, week in enumerate(cal_data):
            for day_num, day in enumerate(week):
                if day == 0:
                    continue
                
                btn = Button(self.cal_frame, text=str(day), width=3, height=2,
                           command=lambda d=day: self.day_clicked(d))
                btn.grid(row=week_num+1, column=day_num, padx=1, pady=1)
                self.day_buttons[day] = btn
    
    def day_clicked(self, day):
        """Handle day selection"""
        # Reset all buttons to default color
        for btn in self.day_buttons.values():
            btn.config(bg="SystemButtonFace", fg="black")
        
        # Highlight selected day
        self.selected_day = day
        self.day_buttons[day].config(bg="#3498db", fg="white")
    
    def ok_clicked(self):
        """Handle OK button click"""
        if self.selected_day:
            self.result = f"{self.year_var.get()}-{self.month_var.get():02d}-{self.selected_day:02d}"
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """Handle cancel button click"""
        self.result = None
        self.dialog.destroy()