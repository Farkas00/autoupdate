"""
Appointments frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label, Menu, messagebox
from tkinter import ttk
from models.appointment import Appointment
from models.procedure import MedicalProcedure
from utils.constants import COLORS, FONTS


class AppointmentsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Main container with padding
        main_container = Frame(self, bg=COLORS['LIGHT'])
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        self._create_header(main_container)
        
        # Search and filter frame
        self._create_search_frame(main_container)
        
        # Table frame with modern styling
        self._create_table(main_container)
        
        # Load appointments
        self.load_appointments()
    
    def _create_header(self, parent):
        """Create the header section"""
        header_frame = Frame(parent, bg=COLORS['PRIMARY'], height=60)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # Header content
        header_content = Frame(header_frame, bg=COLORS['PRIMARY'])
        header_content.pack(expand=True, fill="both")
        
        self.title_label = Label(header_content, text="📅 Appointments", 
                                font=FONTS['TITLE'], bg=COLORS['PRIMARY'], fg=COLORS['WHITE'])
        self.title_label.pack(side="left", padx=20, pady=15)
        
        # Action buttons in header
        btn_frame = Frame(header_content, bg=COLORS['PRIMARY'])
        btn_frame.pack(side="right", padx=20, pady=10)
        
        ttk.Button(btn_frame, text="➕ New Appointment",
                  command=lambda: self.controller.show_frame("AddAppointmentFrame")).pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="✏️ Edit Appointment",
                  command=self.edit_appointment).pack(side="left", padx=5)
        
        ttk.Button(btn_frame, text="🗑️ Delete Appointment",
                  command=self.delete_appointment).pack(side="left", padx=5)
        
        # Back button logic - will be updated dynamically
        self.back_button = ttk.Button(btn_frame, text="🔙 Back", command=self.go_back)
        self.back_button.pack(side="left", padx=5)
    
    def _create_search_frame(self, parent):
        """Create search and filter controls"""
        search_frame = Frame(parent, bg=COLORS['LIGHT'])
        search_frame.pack(fill="x", pady=(0, 10))
        
        Label(search_frame, text="🔍 Search:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind('<KeyRelease>', self.filter_appointments)
        
        # Sort options
        Label(search_frame, text="Sort by:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(side="left", padx=(20, 5))
        self.sort_combo = ttk.Combobox(search_frame, values=["Date", "Time", "Patient", "Dentist"], 
                                      state="readonly", width=15)
        self.sort_combo.set("Date")
        self.sort_combo.pack(side="left", padx=5)
        self.sort_combo.bind('<<ComboboxSelected>>', self.sort_appointments)
    
    def _create_table(self, parent):
        """Create the appointments table"""
        table_frame = Frame(parent, bg=COLORS['WHITE'], relief="solid", bd=1)
        table_frame.pack(fill="both", expand=True)
        
        # Treeview with custom styling
        style = ttk.Style()
        style.configure("Modern.Treeview", background=COLORS['WHITE'], foreground=COLORS['DARK'], 
                       fieldbackground=COLORS['WHITE'], font=FONTS['SMALL'])
        style.configure("Modern.Treeview.Heading", font=FONTS['BODY'])
        
        columns = ("ID", "Date", "Time", "Dentist", "Patient", "Intervention", "Observations", "Centre", "Price", "Paid")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", 
                                height=15, style="Modern.Treeview")
        
        # Define column headings and widths
        column_config = {
            "ID": ("ID", 50),
            "Date": ("Date", 100),
            "Time": ("Time", 80),
            "Dentist": ("Dentist", 120),
            "Patient": ("Patient", 120),
            "Intervention": ("Procedure", 150),
            "Observations": ("Notes", 150),
            "Centre": ("Centre", 100),
            "Price": ("Price", 80),
            "Paid": ("Paid", 60)
        }
        
        for col_id, (heading, width) in column_config.items():
            self.tree.heading(col_id, text=heading)
            self.tree.column(col_id, width=width)

        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack scrollbars and tree
        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Context menu for appointments
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.tree.bind("<Double-1>", self.edit_appointment)
        
        self.context_menu = Menu(self.tree, tearoff=0)
        self.context_menu.add_command(label="Edit", command=self.edit_appointment)
        self.context_menu.add_command(label="Delete", command=self.delete_appointment)
    
    def go_back(self):
        """Navigate back based on user role and context"""
        if hasattr(self.controller, 'current_user') and self.controller.current_user:
            if self.controller.current_user['role'] == 'admin':
                # Admin goes back to dashboard
                self.controller.show_frame("DashboardFrame")
            else:
                # Dentists logout
                self.controller.show_frame("LoginFrame")
        else:
            # Fallback - logout
            self.controller.show_frame("LoginFrame")
    
    def show_context_menu(self, event):
        """Show context menu on right click"""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if item:
            self.context_menu.post(event.x_root, event.y_root)
    
    def edit_appointment(self, event=None):
        """Edit selected appointment"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an appointment to edit.")
            return
        
        item = selection[0]
        values = self.tree.item(item, 'values')
        
        # Store appointment data for editing
        self.controller.edit_appointment_data = {
            'id': values[0],
            'date': values[1],
            'time': values[2],
            'dentist': values[3],
            'patient': values[4],
            'intervention': values[5],
            'observations': values[6],
            'centre': values[7],
            'price': values[8],
            'paid': values[9]
        }
        
        self.controller.show_frame("EditAppointmentFrame")
    
    def delete_appointment(self):
        """Delete selected appointment"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an appointment to delete.")
            return
        
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this appointment?"):
            item = selection[0]
            appointment_id = self.tree.item(item, 'values')[0]
            
            if Appointment.delete(appointment_id):
                self.load_appointments()
                messagebox.showinfo("Success", "Appointment deleted successfully!")
            else:
                messagebox.showerror("Error", "Failed to delete appointment.")
    
    def filter_appointments(self, event=None):
        """Filter appointments based on search"""
        search_term = self.search_entry.get().lower()
        
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            # Search in patient, dentist, and intervention fields
            if (search_term in values[3].lower() or  # dentist
                search_term in values[4].lower() or  # patient
                search_term in values[5].lower()):   # intervention
                self.tree.item(item, tags=())
            else:
                self.tree.item(item, tags=('hidden',))
        
        self.tree.tag_configure('hidden', foreground='gray')
    
    def sort_appointments(self, event=None):
        """Sort appointments by selected criteria"""
        sort_by = self.sort_combo.get()
        
        # Column mapping
        sort_columns = {"Date": 1, "Time": 2, "Patient": 4, "Dentist": 3}
        col_index = sort_columns.get(sort_by, 1)
        
        # Get all items
        items = [(self.tree.set(item, self.tree['columns'][col_index-1]), item) 
                for item in self.tree.get_children()]
        
        # Sort items
        items.sort()
        
        # Rearrange items
        for index, (val, item) in enumerate(items):
            self.tree.move(item, '', index)
    
    def load_appointments(self):
        """Load appointments from database based on current filter"""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get filter from controller
        filter_type = getattr(self.controller, 'appointment_filter', 'all')
        
        appointments = Appointment.get_all(filter_type)
        
        # Insert data into treeview with color coding
        for appointment in appointments:
            # Get procedure color
            color = MedicalProcedure.get_color(appointment[5])
            
            item_id = self.tree.insert("", "end", values=appointment)
            self.tree.tag_configure(f"color_{appointment[0]}", background=color)
            self.tree.item(item_id, tags=(f"color_{appointment[0]}",))
        
        # Update title based on filter
        self._update_title(filter_type)
    
    def _update_title(self, filter_type):
        """Update frame title based on current filter"""
        if filter_type == "all":
            title_text = "📅 All Appointments"
        elif filter_type.startswith("patient_"):
            patient_name = filter_type.replace("patient_", "")
            title_text = f"📅 {patient_name}'s Appointments"
        elif filter_type.startswith("payment_"):
            payment_status = filter_type.replace("payment_", "")
            status_text = "Paid" if payment_status == "Yes" else "Unpaid"
            title_text = f"💳 {status_text} Appointments"
        else:
            title_text = f"📅 {filter_type.title()} Appointments"
        
        self.title_label.config(text=title_text)
    
    def tkraise(self, aboveThis=None):
        """Override tkraise to refresh data when frame is shown"""
        super().tkraise(aboveThis)
        self.load_appointments()
        
        # Update back button text based on user role
        if hasattr(self.controller, 'current_user') and self.controller.current_user:
            if self.controller.current_user['role'] == 'admin':
                self.back_button.config(text="🏠 Back to Dashboard")
            else:
                self.back_button.config(text="🚪 Logout")