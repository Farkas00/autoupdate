"""
Add appointment frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label, Canvas, END
from tkinter import ttk
from components.date_picker import DatePickerDialog
from components.time_picker import TimePickerDialog
from components.procedure_picker import ProcedurePickerDialog
from models.appointment import Appointment
from models.procedure import MedicalProcedure
from models.color import Color
from models.doctor import Doctor
from models.centre import MedicalCentre
from utils.constants import COLORS, FONTS
from datetime import datetime


class AddAppointmentFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        
        # Store selected procedures
        self.selected_procedures = []
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Create scrollable frame
        canvas = Canvas(self, bg=COLORS['LIGHT'])
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg=COLORS['LIGHT'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Main content in scrollable frame
        main_frame = Frame(scrollable_frame, bg=COLORS['LIGHT'])
        main_frame.pack(padx=30, pady=20)
        
        # Header
        self._create_header(main_frame)
        
        # Form
        self._create_form(main_frame)
        
        # Load all dropdowns
        self.load_medical_procedures()
        self.load_doctors()
        self.load_colors()
        self.load_centres()
    
    def _create_header(self, parent):
        """Create the header section"""
        header_frame = Frame(parent, bg=COLORS['SUCCESS'], height=50)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        Label(header_frame, text="➕ Add New Appointment", font=FONTS['HEADING'], 
              bg=COLORS['SUCCESS'], fg=COLORS['WHITE']).pack(expand=True)
    
    def _create_form(self, parent):
        """Create the appointment form"""
        # Form container in two columns
        form_frame = Frame(parent, bg=COLORS['WHITE'], padx=25, pady=25, relief="solid", bd=1)
        form_frame.pack()
        
        # Left column
        left_col = Frame(form_frame, bg=COLORS['WHITE'])
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 15))
        
        # Right column  
        right_col = Frame(form_frame, bg=COLORS['WHITE'])
        right_col.pack(side="left", fill="both", expand=True, padx=(15, 0))
        
        field_style = {"font": FONTS['SMALL'], "bg": COLORS['WHITE'], "fg": COLORS['DARK']}
        
        # LEFT COLUMN FIELDS
        self._create_left_column_fields(left_col, field_style)
        
        # RIGHT COLUMN FIELDS
        self._create_right_column_fields(right_col, field_style)
        
        # Message label - spans both columns
        self.message_label = Label(form_frame, text="", fg=COLORS['DANGER'], 
                                  bg=COLORS['WHITE'], font=FONTS['SMALL'])
        self.message_label.pack(pady=10)
        
        # Buttons - spans both columns
        self._create_buttons(form_frame)
    
    def _create_left_column_fields(self, parent, field_style):
        """Create left column form fields"""
        # Technician field - dropdown
        Label(parent, text="Technician:", **field_style).pack(anchor="w", pady=(0, 3))
        self.dentist_combo = ttk.Combobox(parent, width=27, values=["Andreea", "Adela", "Stefan"], 
                                         state="readonly", font=FONTS['SMALL'])
        if hasattr(self.controller, 'current_user') and self.controller.current_user:
            if self.controller.current_user['role'] == 'tehnician':
                self.dentist_combo.set(self.controller.current_user['username'])
        self.dentist_combo.pack(pady=(0, 10))
        
        # Patient field
        Label(parent, text="Patient:", **field_style).pack(anchor="w", pady=(0, 3))
        self.patient_entry = ttk.Entry(parent, width=30, font=FONTS['SMALL'])
        self.patient_entry.pack(pady=(0, 10))
        
        # Date field with picker
        Label(parent, text="Date:", **field_style).pack(anchor="w", pady=(0, 3))
        date_input_frame = Frame(parent, bg=COLORS['WHITE'])
        date_input_frame.pack(anchor="w", pady=(0, 10))
        
        self.date_entry = ttk.Entry(date_input_frame, width=20, font=FONTS['SMALL'])
        self.date_entry.pack(side="left", padx=(0, 5))
        ttk.Button(date_input_frame, text="📅", width=3, command=self.pick_date).pack(side="left")
        
        # Time field with picker
        Label(parent, text="Time:", **field_style).pack(anchor="w", pady=(0, 3))
        time_input_frame = Frame(parent, bg=COLORS['WHITE'])
        time_input_frame.pack(anchor="w", pady=(0, 10))
        
        self.time_entry = ttk.Entry(time_input_frame, width=20, font=FONTS['SMALL'])
        self.time_entry.pack(side="left", padx=(0, 5))
        ttk.Button(time_input_frame, text="🕓", width=3, command=self.pick_time).pack(side="left")
        
        # Tip Lucrare - NEW: Multiple selection with popup
        Label(parent, text="Tip Lucrare:", **field_style).pack(anchor="w", pady=(0, 3))
        procedure_input_frame = Frame(parent, bg=COLORS['WHITE'])
        procedure_input_frame.pack(anchor="w", pady=(0, 10))
        
        self.procedures_display = ttk.Entry(procedure_input_frame, width=20, font=FONTS['SMALL'], state="readonly")
        self.procedures_display.pack(side="left", padx=(0, 5))
        ttk.Button(procedure_input_frame, text="🦷", width=3, command=self.pick_procedures).pack(side="left")
        
        # Nr Elemente - NEW field
        Label(parent, text="Nr Elemente:", **field_style).pack(anchor="w", pady=(0, 3))
        self.elements_entry = ttk.Entry(parent, width=30, font=FONTS['SMALL'])
        self.elements_entry.insert(0, "1")  # Default value
        self.elements_entry.pack(pady=(0, 10))

        # Colors
        Label(parent, text="Culoare:", **field_style).pack(anchor="w", pady=(0, 3))
        self.colors_combo = ttk.Combobox(parent, width=27, state="readonly", font=FONTS['SMALL'])
        self.colors_combo.pack(pady=(0, 10))
    
    def _create_right_column_fields(self, parent, field_style):
        """Create right column form fields"""
        # Observations
        Label(parent, text="Observations:", **field_style).pack(anchor="w", pady=(0, 3))
        self.observations_entry = ttk.Entry(parent, width=30, font=FONTS['SMALL'])
        self.observations_entry.pack(pady=(0, 10))
        
        # Centre - dropdown
        Label(parent, text="Centre:", **field_style).pack(anchor="w", pady=(0, 3))
        self.centre_combo = ttk.Combobox(parent, width=27, state="readonly", font=FONTS['SMALL'])
        self.centre_combo.pack(pady=(0, 10))
        
        # Price
        Label(parent, text="Price:", **field_style).pack(anchor="w", pady=(0, 3))
        self.price_entry = ttk.Entry(parent, width=30, font=FONTS['SMALL'])
        self.price_entry.pack(pady=(0, 10))
        
        # Paid status
        Label(parent, text="Paid:", **field_style).pack(anchor="w", pady=(0, 3))
        self.paid_combo = ttk.Combobox(parent, width=27, values=["No", "Yes"], 
                                      state="readonly", font=FONTS['SMALL'])
        self.paid_combo.set("No")
        self.paid_combo.pack(pady=(0, 10))
        
        # Referral Doctor
        Label(parent, text="Referral Doctor:", **field_style).pack(anchor="w", pady=(0, 3))
        self.referral_doctor_combo = ttk.Combobox(parent, width=27, state="readonly", font=FONTS['SMALL'])
        self.referral_doctor_combo.pack(pady=(0, 10))
    
    def _create_buttons(self, parent):
        """Create action buttons"""
        button_frame = Frame(parent, bg=COLORS['WHITE'])
        button_frame.pack(pady=15)
        
        ttk.Button(button_frame, text="💾 Save Appointment",
                  command=self.save_appointment).pack(side="left", padx=10)
        ttk.Button(button_frame, text="🔙 Back", 
                  command=lambda: self.controller.show_frame("AppointmentsFrame")).pack(side="left", padx=10)
    
    def pick_date(self):
        """Open date picker dialog"""
        picker = DatePickerDialog(self)
        self.wait_window(picker.dialog)
        if picker.result:
            formatted_date = datetime.strptime(picker.result, "%Y-%m-%d").strftime("%d-%m-%Y")
            self.date_entry.delete(0, END)
            self.date_entry.insert(0, formatted_date)
    
    def pick_time(self):
        """Open time picker dialog"""
        picker = TimePickerDialog(self)
        self.wait_window(picker.dialog)
        if picker.result:
            self.time_entry.delete(0, END)
            self.time_entry.insert(0, picker.result)
    
    def pick_procedures(self):
        """Open procedure picker dialog for multiple selection"""
        picker = ProcedurePickerDialog(self, self.selected_procedures)
        self.wait_window(picker.dialog)
        if picker.result is not None:  # Check for None to distinguish from empty list
            self.selected_procedures = picker.result
            self.update_procedures_display()
    
    def update_procedures_display(self):
        """Update the procedures display field"""
        self.procedures_display.config(state="normal")
        self.procedures_display.delete(0, END)
        
        if self.selected_procedures:
            display_text = ", ".join(self.selected_procedures)
            if len(display_text) > 25:  # Truncate if too long
                display_text = display_text[:22] + "..."
            self.procedures_display.insert(0, display_text)
        else:
            self.procedures_display.insert(0, "No procedures selected")
        
        self.procedures_display.config(state="readonly")
    
    def load_medical_procedures(self):
        """Load tip lucrare from database"""
        # No longer needed as we use popup selection
        pass
    
    def load_colors(self):
        colors = Color.get_names()
        self.colors_combo['values'] = colors
    
    def load_doctors(self):
        """Load referral doctors from database"""
        doctors = Doctor.get_names()
        self.referral_doctor_combo['values'] = doctors
    
    def load_centres(self):
        """Load medical centres from database"""
        centres = MedicalCentre.get_names()
        self.centre_combo['values'] = centres
    
    def save_appointment(self):
        """Save the appointment"""
        # Get form data
        dentist = self.dentist_combo.get()
        patient = self.patient_entry.get().strip()
        date = self.date_entry.get().strip()
        time = self.time_entry.get().strip()
        # NEW: Get selected procedures as string
        interventions = ", ".join(self.selected_procedures) if self.selected_procedures else ""
        color = self.colors_combo.get()
        observations = self.observations_entry.get().strip()
        centre = self.centre_combo.get()
        price = self.price_entry.get().strip()
        paid = self.paid_combo.get()
        referral_doctor = self.referral_doctor_combo.get()
        # NEW: Get nr elements
        nr_elements = self.elements_entry.get().strip()
        attendance = "pending"  # Default attendance for new appointments
        
        # Validate required fields
        if not all([dentist, patient, date, time]) or not self.selected_procedures:
            self.message_label.config(text="Please fill in all required fields and select at least one procedure", fg=COLORS['DANGER'])
            return
        
        # Validate price is numeric
        try:
            if price:
                float(price)
        except ValueError:
            self.message_label.config(text="Price must be a number", fg=COLORS['DANGER'])
            return
        
        # Validate nr_elements is numeric
        try:
            if nr_elements:
                int(nr_elements)
        except ValueError:
            self.message_label.config(text="Nr Elemente must be a number", fg=COLORS['DANGER'])
            return
        
        # Get first procedure color for line coloring
        first_procedure_color = "#3498db"  # Default
        if self.selected_procedures:
            first_procedure_color = MedicalProcedure.get_color(self.selected_procedures[0])
        
        # Create appointment
        if Appointment.create(date, time, dentist, patient, interventions, color,
                            observations, centre, price, paid, referral_doctor, attendance, nr_elements):
            self.message_label.config(text="✅ Appointment saved successfully!", fg=COLORS['SUCCESS'])
            self.clear_form()
        else:
            self.message_label.config(text="❌ Failed to save appointment", fg=COLORS['DANGER'])
    
    def clear_form(self):
        """Clear all form fields except technician for technician users"""
        if not (hasattr(self.controller, 'current_user') and 
                self.controller.current_user and 
                self.controller.current_user['role'] == 'tehnician'):
            self.dentist_combo.set("")
        
        self.patient_entry.delete(0, END)
        self.date_entry.delete(0, END)
        self.time_entry.delete(0, END)
        
        # Clear selected procedures
        self.selected_procedures = []
        self.update_procedures_display()
        
        self.colors_combo.set("")
        self.observations_entry.delete(0, END)
        self.centre_combo.set("")
        self.price_entry.delete(0, END)
        self.paid_combo.set("No")
        self.referral_doctor_combo.set("")
        # Clear nr elements but keep default value
        self.elements_entry.delete(0, END)
        self.elements_entry.insert(0, "1")
    
    def clear_messages(self):
        """Clear message when switching frames"""
        self.message_label.config(text="")
    
    def tkraise(self, aboveThis=None):
        """Refresh dropdowns when frame is shown"""
        super().tkraise(aboveThis)
        self.load_medical_procedures()
        self.load_doctors()
        self.load_colors()
        self.load_centres()