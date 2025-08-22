from tkinter import Toplevel, Frame, Label, Button, StringVar
from tkinter import ttk
from datetime import datetime


class TimePickerDialog:
    def __init__(self, parent):
        self.result = None
        self.dialog = Toplevel(parent)
        self.dialog.title("Select Time")
        
        # DON'T set geometry - let tkinter calculate the size!
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        self.dialog.transient(parent)
        
        # Main container
        main_frame = Frame(self.dialog, padx=30, pady=30)
        main_frame.pack()
        
        # Title
        Label(main_frame, text="🕐 Select Appointment Time", 
              font=("Arial", 14, "bold"), fg="#3498db").pack(pady=(0, 20))
        
        # Time selection container
        time_frame = Frame(main_frame)
        time_frame.pack(pady=(0, 20))
        
        # Hour selection
        Label(time_frame, text="Hour:", font=("Arial", 11, "bold")).grid(row=0, column=0, padx=10, pady=5, sticky="e")
        self.hour_var = StringVar()
        hour_combo = ttk.Combobox(time_frame, textvariable=self.hour_var, width=10, 
                                 state="readonly", font=("Arial", 11))
        hour_combo['values'] = [f"{i:02d}" for i in range(8, 19)]
        hour_combo.set("09")
        hour_combo.grid(row=0, column=1, padx=10, pady=5)
        
        # Minute selection
        Label(time_frame, text="Minute:", font=("Arial", 11, "bold")).grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.minute_var = StringVar()
        minute_combo = ttk.Combobox(time_frame, textvariable=self.minute_var, width=10, 
                                   state="readonly", font=("Arial", 11))
        minute_combo['values'] = ["00", "15", "30", "45"]
        minute_combo.set("00")
        minute_combo.grid(row=1, column=1, padx=10, pady=5)
        
        # Preview
        preview_frame = Frame(main_frame)
        preview_frame.pack(pady=(0, 20))
        
        Label(preview_frame, text="Selected Time:", font=("Arial", 10)).pack()
        self.time_preview = Label(preview_frame, text="09:00", font=("Arial", 16, "bold"), 
                                 fg="#3498db")
        self.time_preview.pack()
        
        # Update preview when selection changes
        hour_combo.bind('<<ComboboxSelected>>', self.update_preview)
        minute_combo.bind('<<ComboboxSelected>>', self.update_preview)
        
        # Buttons
        btn_frame = Frame(main_frame)
        btn_frame.pack(pady=(10, 0))
        
        Button(btn_frame, text="✓ OK", command=self.ok_clicked, width=12,
               font=("Arial", 10), bg="#27ae60", fg="white").pack(side="left", padx=5)
        Button(btn_frame, text="✗ Cancel", command=self.cancel_clicked, width=12,
               font=("Arial", 10), bg="#e74c3c", fg="white").pack(side="left", padx=5)
        Button(btn_frame, text="🕐 Now", command=self.select_current_time, width=12,
               font=("Arial", 10), bg="#3498db", fg="white").pack(side="left", padx=5)
        
        # Center after all widgets are created
        self.dialog.update_idletasks()  # Calculate the required size
        # self.center_dialog(parent)
    
    def center_dialog(self, parent):
        """Center the dialog on parent"""
        # Get the required size after all widgets are packed
        req_width = self.dialog.winfo_reqwidth()
        req_height = self.dialog.winfo_reqheight()
        
        # Get parent position and size
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        # Calculate center position
        x = parent_x + (parent_width // 2) - (req_width // 2)
        y = parent_y + (parent_height // 2) - (req_height // 2)
        
        # Set the calculated size and position
        self.dialog.geometry(f"{req_width}x{req_height}+{x}+{y}")
    
    def update_preview(self, event=None):
        """Update the time preview"""
        time_str = f"{self.hour_var.get()}:{self.minute_var.get()}"
        self.time_preview.config(text=time_str)
    
    def select_current_time(self):
        """Select current time rounded to nearest 15 minutes"""
        now = datetime.now()
        hour = now.hour
        minute = now.minute
        
        # Round to nearest 15 minutes
        rounded_minute = ((minute + 7) // 15) * 15
        if rounded_minute == 60:
            hour += 1
            rounded_minute = 0
        
        # Make sure hour is within business hours (8-18)
        if hour < 8:
            hour = 8
            rounded_minute = 0
        elif hour >= 19:
            hour = 18
            rounded_minute = 45
        
        self.hour_var.set(f"{hour:02d}")
        self.minute_var.set(f"{rounded_minute:02d}")
        self.update_preview()
    
    def ok_clicked(self):
        """Handle OK button click"""
        self.result = f"{self.hour_var.get()}:{self.minute_var.get()}"
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """Handle cancel button click"""
        self.result = None
        self.dialog.destroy()