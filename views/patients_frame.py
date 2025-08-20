"""
Patient management frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label, Text, Toplevel, messagebox
from tkinter import ttk
from models.patient import Patient
from utils.constants import COLORS, FONTS


class ManagePatientsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_container = Frame(self, bg=COLORS['LIGHT'])
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        self._create_header(main_container)
        
        # Search and filter frame
        self._create_search_frame(main_container)
        
        # Patients table
        self._create_patients_table(main_container)
        
        # Action buttons
        self._create_action_buttons(main_container)
        
        self.load_patients()
    
    def _create_header(self, parent):
        """Create the header section"""
        header_frame = Frame(parent, bg=COLORS['SECONDARY'], height=60)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        header_content = Frame(header_frame, bg=COLORS['SECONDARY'])
        header_content.pack(expand=True, fill="both")
        
        Label(header_content, text="👥 Manage Patients", 
              font=FONTS['TITLE'], bg=COLORS['SECONDARY'], fg=COLORS['WHITE']).pack(side="left", padx=20, pady=15)
        
        ttk.Button(header_content, text="🔙 Back to Dashboard", 
                  command=lambda: self.controller.show_frame("DashboardFrame")).pack(side="right", padx=20, pady=10)
    
    def _create_search_frame(self, parent):
        """Create search and filter controls"""
        search_frame = Frame(parent, bg=COLORS['LIGHT'])
        search_frame.pack(fill="x", pady=(0, 10))
        
        Label(search_frame, text="🔍 Search Patient:", font=FONTS['BODY'], bg=COLORS['LIGHT']).pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=25, font=FONTS['BODY'])
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind('<KeyRelease>', self.search_patients)
        
        ttk.Button(search_frame, text="📅 View Appointments", 
                  command=self.view_patient_appointments).pack(side="left", padx=10)
        
        
        # Sort options
        Label(search_frame, text="Sort by:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(side="left", padx=(20, 5))
        self.sort_combo = ttk.Combobox(search_frame, values=["Name", "Last Visit", "Next Appointment", "Total Visits"], 
                                      state="readonly", width=15)
        self.sort_combo.set("Name")
        self.sort_combo.pack(side="left", padx=5)
        self.sort_combo.bind('<<ComboboxSelected>>', self.sort_patients)
    
    def _create_patients_table(self, parent):
        """Create the patients table"""
        table_frame = Frame(parent, bg=COLORS['WHITE'], relief="solid", bd=1)
        table_frame.pack(fill="both", expand=True)
        
        columns = ("Name", "Last Visit", "Next Appointment", "Total Visits")
        self.patients_tree = ttk.Treeview(table_frame, columns=columns, show="headings", 
                                         height=20, style="Modern.Treeview")
        
        # Configure columns
        column_widths = {"Name": 200, "Last Visit": 150, "Next Appointment": 150, "Total Visits": 120}
        
        for col in columns:
            self.patients_tree.heading(col, text=col)
            self.patients_tree.column(col, width=column_widths[col])
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.patients_tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.patients_tree.xview)
        self.patients_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.patients_tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
    
    def _create_action_buttons(self, parent):
        """Create action buttons"""
        actions_frame = Frame(parent, bg=COLORS['LIGHT'])
        actions_frame.pack(fill="x", pady=10)
        
        ttk.Button(actions_frame, text="🔄 Refresh", 
                  command=self.load_patients).pack(side="left", padx=5)
        
        ttk.Button(actions_frame, text="📋 Add Test Data", 
                  command=self.add_test_data).pack(side="left", padx=5)
    
    def load_patients(self):
        """Load all patients with their appointment data"""
        # Clear existing data
        for item in self.patients_tree.get_children():
            self.patients_tree.delete(item)
    
        # Clear stored items when reloading
        if hasattr(self, 'all_patient_items'):
            delattr(self, 'all_patient_items')
    
        patients = Patient.get_all_with_stats()
    
        for patient in patients:
            name, last_visit, next_appointment, total_visits = patient
        
            display_data = (
                name,
                last_visit or "Never",
                next_appointment or "None",
                str(total_visits)
            )
        
            self.patients_tree.insert("", "end", values=display_data)
    
    
    """Filter patients based on search term"""
    def search_patients(self, event=None):
        search_term = self.search_entry.get().lower()
    
        # Store all items if not already stored
        if not hasattr(self, 'all_patient_items'):
            self.all_patient_items = []
            for item in self.patients_tree.get_children():
                values = self.patients_tree.item(item, 'values')
                self.all_patient_items.append((item, values))
    
        # Clear current tree
        for item in self.patients_tree.get_children():
            self.patients_tree.delete(item)
    
    # Re-add only matching items
        for item_id, values in self.all_patient_items:
            if not search_term or search_term in values[0].lower():  # Search in name
              self.patients_tree.insert("", "end", values=values)
    
    def view_patient_appointments(self):
        """View appointments for selected patient"""
        selection = self.patients_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a patient first.")
            return
        
        patient_name = self.patients_tree.item(selection[0], 'values')[0]
        
        # Set the appointment filter and switch to appointments frame
        self.controller.appointment_filter = f"patient_{patient_name}"
        self.controller.show_frame("AppointmentsFrame")
    
    def show_patient_info(self):
        """Show detailed patient information in a new window"""
        selection = self.patients_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a patient first.")
            return
        
        patient_name = self.patients_tree.item(selection[0], 'values')[0]
        self.open_patient_info_window(patient_name)
    
    def open_patient_info_window(self, patient_name):
        """Open a detailed patient information window"""
        info_window = Toplevel(self)
        info_window.title(f"Patient Information - {patient_name}")
        info_window.geometry("600x500")
        info_window.resizable(True, True)
        info_window.grab_set()
        
        # Header
        header_frame = Frame(info_window, bg=COLORS['SECONDARY'], height=50)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        Label(header_frame, text=f"👤 {patient_name} - Detailed Information", 
              font=FONTS['HEADING'], bg=COLORS['SECONDARY'], fg=COLORS['WHITE']).pack(expand=True)
        
        # Main content frame
        content_frame = Frame(info_window, bg=COLORS['WHITE'], padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)
        
        # Get patient data
        patient_info = Patient.get_detailed_info(patient_name)
        
        if patient_info:
            self._display_patient_info(content_frame, patient_name, patient_info)
        else:
            Label(content_frame, text="Error loading patient information", 
                  fg=COLORS['DANGER'], bg=COLORS['WHITE']).pack()
        
        # Close button
        ttk.Button(info_window, text="Close", command=info_window.destroy).pack(pady=10)
    
    def _display_patient_info(self, parent, patient_name, patient_info):
        """Display detailed patient information"""
        basic_info = patient_info['basic_info']
        stats = patient_info['stats']
        procedures = patient_info['procedures']
        
        # Create scrollable text widget
        info_text = Text(parent, font=FONTS['SMALL'], height=25, width=70)
        info_text.pack(fill="both", expand=True)
        
        # Build information display
        info_content = f"PATIENT INFORMATION\n"
        info_content += "=" * 50 + "\n\n"
        
        # Basic Information
        info_content += "📋 Basic Information:\n"
        if basic_info:
            info_content += f"   Name: {basic_info[1]}\n"
            info_content += f"   Phone: {basic_info[2] or 'Not provided'}\n"
            info_content += f"   Email: {basic_info[3] or 'Not provided'}\n"
            info_content += f"   Address: {basic_info[4] or 'Not provided'}\n"
            info_content += f"   Date of Birth: {basic_info[5] or 'Not provided'}\n"
            info_content += f"   Notes: {basic_info[6] or 'None'}\n"
        else:
            info_content += f"   Name: {patient_name}\n"
            info_content += f"   Phone: Not provided\n"
            info_content += f"   Email: Not provided\n"
            info_content += f"   Address: Not provided\n"
            info_content += f"   Date of Birth: Not provided\n"
            info_content += f"   Notes: Patient exists only in appointments\n"
        
        info_content += "\n"
        
        # Appointment Statistics
        if stats:
            total_appointments, last_visit, next_appointment, total_spent, paid_amount, outstanding, primary_dentist = stats
            
            info_content += "📊 Appointment Statistics:\n"
            info_content += f"   Total Appointments: {total_appointments or 0}\n"
            info_content += f"   Last Visit: {last_visit or 'Never'}\n"
            info_content += f"   Next Appointment: {next_appointment or 'None scheduled'}\n"
            info_content += f"   Primary Dentist: {primary_dentist or 'Unknown'}\n"
            info_content += "\n"
            
            # Financial Information
            info_content += "💰 Financial Information:\n"
            info_content += f"   Total Spent: ${total_spent or 0:.2f}\n"
            info_content += f"   Amount Paid: ${paid_amount or 0:.2f}\n"
            info_content += f"   Outstanding: ${outstanding or 0:.2f}\n"
            payment_status = "Paid" if (outstanding or 0) == 0 else "Has Outstanding"
            info_content += f"   Payment Status: {payment_status}\n"
            info_content += "\n"
        
        # Procedure Breakdown
        info_content += "🦷 Procedure Breakdown:\n"
        if procedures:
            for procedure, count, cost in procedures:
                info_content += f"   {procedure}: {count} times (${cost:.2f})\n"
        else:
            info_content += "   No procedures recorded\n"
        
        # Insert the content
        info_text.insert(1.0, info_content)
        info_text.config(state='disabled')  # Make it read-only
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=info_text.yview)
        info_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
    
    def sort_patients(self, event=None):
        """Sort patients by selected criteria"""
        sort_by = self.sort_combo.get()
        
        # Column mapping
        sort_columns = {"Name": 0, "Last Visit": 1, "Next Appointment": 2, "Total Visits": 3}
        col_index = sort_columns.get(sort_by, 0)
        
        # Get all items
        items = [(self.patients_tree.set(item, self.patients_tree['columns'][col_index]), item) 
                for item in self.patients_tree.get_children()]
        
        # Sort items
        items.sort()
        
        # Rearrange items
        for index, (val, item) in enumerate(items):
            self.patients_tree.move(item, '', index)
    
    def add_test_data(self):
        """Add some test appointments to populate the patients table"""
        if Patient.add_test_data():
            messagebox.showinfo("Success", "Test data added successfully!")
            self.load_patients()
        else:
            messagebox.showerror("Error", "Failed to add test data.")