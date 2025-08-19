"""
Time picker dialog component for the Dental Clinic Management System
"""

from tkinter import Toplevel, Frame, Label, StringVar
from tkinter import ttk


class TimePickerDialog:
    def __init__(self, parent):
        self.result = None
        self.dialog = Toplevel(parent)
        self.dialog.title("Select Time")
        self.dialog.geometry("200x300")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        self.dialog.transient(parent)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Title
        Label(self.dialog, text="Select Time:", font=("Arial", 12, "bold")).pack(pady=10)
        
        # Time selection frame
        time_frame = Frame(self.dialog)
        time_frame.pack(pady=20)
        
        # Hour selection
        Label(time_frame, text="Hour:").grid(row=0, column=0, padx=5)
        self.hour_var = StringVar()
        hour_combo = ttk.Combobox(time_frame, textvariable=self.hour_var, width=5, state="readonly")
        hour_combo['values'] = [f"{i:02d}" for i in range(8, 19)]  # 8 AM to 6 PM
        hour_combo.set("09")
        hour_combo.grid(row=0, column=1, padx=5)
        
        # Minute selection
        Label(time_frame, text="Minute:").grid(row=1, column=0, padx=5, pady=10)
        self.minute_var = StringVar()
        minute_combo = ttk.Combobox(time_frame, textvariable=self.minute_var, width=5, state="readonly")
        minute_combo['values'] = ["00", "15", "30", "45"]
        minute_combo.set("00")
        minute_combo.grid(row=1, column=1, padx=5, pady=10)
        
        # Action buttons
        btn_frame = Frame(self.dialog)
        btn_frame.pack(pady=20)
        
        ttk.Button(btn_frame, text="OK", command=self.ok_clicked).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.cancel_clicked).pack(side="left", padx=5)
    
    def ok_clicked(self):
        """Handle OK button click"""
        self.result = f"{self.hour_var.get()}:{self.minute_var.get()}"
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """Handle cancel button click"""
        self.result = None
        self.dialog.destroy()