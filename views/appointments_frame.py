"""
Appointments frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label, Menu, messagebox, Toplevel, Text
from tkinter import ttk
from models.appointment import Appointment
from models.procedure import MedicalProcedure
from utils.constants import COLORS, FONTS


class AppointmentsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        
        # Store original appointments for filtering
        self.all_appointments = []
        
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
        
        Label(search_frame, text="🔍 Search Patient:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(side="left", padx=5)
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind('<KeyRelease>', self.on_search_change)
        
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
                       fieldbackground=COLORS['WHITE'], font=FONTS['SMALL'], rowheight=25)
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
            "Observations": ("Notes", 250),  # Increased from 150 to 250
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
        self.tree.bind("<<TreeviewSelect>>", self.on_item_select)  # Add selection event
        self.tree.bind("<Button-1>", self.on_tree_click)  # Add click event
        
        self.context_menu = Menu(self.tree, tearoff=0)
        self.context_menu.add_command(label="Edit", command=self.edit_appointment)
        self.context_menu.add_command(label="Delete", command=self.delete_appointment)
        self.context_menu.add_command(label="View Full Notes", command=self.show_full_notes)
        
        # Detail window reference
        self.detail_window = None

    def load_appointments(self):
        """Load appointments from database based on current filter"""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get filter from controller
        filter_type = getattr(self.controller, 'appointment_filter', 'all')
        
        # Get appointments from database
        self.all_appointments = Appointment.get_all(filter_type)
        
        # Display appointments
        self._display_appointments(self.all_appointments)
        
        # Update title based on filter
        self._update_title(filter_type)

    def _display_appointments(self, appointments):
        """Display appointments in the treeview"""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Insert data into treeview with color coding
        for appointment in appointments:
            # Get procedure color
            color = MedicalProcedure.get_color(appointment[5])
            
            item_id = self.tree.insert("", "end", values=appointment)
            self.tree.tag_configure(f"color_{appointment[0]}", background=color)
            self.tree.item(item_id, tags=(f"color_{appointment[0]}",))

    def on_search_change(self, event=None):
        """Handle real-time search as user types"""
        # Add a small delay to avoid searching on every keystroke
        if hasattr(self, '_search_timer'):
            self.after_cancel(self._search_timer)
        self._search_timer = self.after(300, self.search_appointments)  # 300ms delay

    def search_appointments(self):
        """Search through appointments based on patient name only"""
        search_term = self.search_entry.get().strip().lower()
        
        if not search_term:
            # If search is empty, show all appointments
            self._display_appointments(self.all_appointments)
            return
        
        # Filter appointments based on patient name only
        filtered_appointments = []
        
        for appointment in self.all_appointments:
            # Search only in patient name (index 4)
            patient_name = str(appointment[4]).lower()
            
            if search_term in patient_name:
                filtered_appointments.append(appointment)
        
        # Display filtered results
        self._display_appointments(filtered_appointments)
        
        # Show count of results
        total_count = len(self.all_appointments)
        filtered_count = len(filtered_appointments)

    def clear_search(self):
        """Clear search and show all appointments"""
        self.search_entry.delete(0, 'end')
        self._display_appointments(self.all_appointments)

    def sort_appointments(self, event=None):
        """Sort appointments by selected criteria"""
        sort_by = self.sort_combo.get()
        
        # Get current displayed appointments (either all or filtered)
        current_items = []
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            current_items.append(values)
        
        # Column mapping for sorting
        sort_columns = {
            "Date": 1,      # Date column
            "Time": 2,      # Time column  
            "Patient": 4,   # Patient column
            "Dentist": 3    # Dentist column
        }
        
        col_index = sort_columns.get(sort_by, 1)
        
        # Sort the current items
        try:
            if sort_by == "Date":
                # Special handling for date sorting
                from datetime import datetime
                current_items.sort(key=lambda x: datetime.strptime(x[col_index], "%Y-%m-%d") if x[col_index] else datetime.min)
            elif sort_by == "Time":
                # Special handling for time sorting
                from datetime import datetime
                current_items.sort(key=lambda x: datetime.strptime(x[col_index], "%H:%M") if x[col_index] else datetime.min)
            else:
                # String sorting for other fields
                current_items.sort(key=lambda x: str(x[col_index]).lower() if x[col_index] else "")
        except (ValueError, IndexError):
            # Fallback to simple string sorting if date/time parsing fails
            current_items.sort(key=lambda x: str(x[col_index]).lower() if len(x) > col_index and x[col_index] else "")
        
        # Clear and re-populate the tree with sorted data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Insert sorted data
        for appointment in current_items:
            # Get procedure color
            color = MedicalProcedure.get_color(appointment[5])
            
            item_id = self.tree.insert("", "end", values=appointment)
            self.tree.tag_configure(f"color_{appointment[0]}", background=color)
            self.tree.item(item_id, tags=(f"color_{appointment[0]}",))
    
    def on_item_select(self, event):
        """Handle item selection to show detail view for long notes"""
        selection = self.tree.selection()
        
        if selection:
            item = selection[0]
            values = self.tree.item(item, 'values')
            
            if len(values) > 6:  # Check if observations column exists
                observations = values[6]  # Notes/Observations column
                
                if observations and len(observations) > 30:  # If text is long enough
                    self.show_detail_view(values)
    
    def on_tree_click(self, event):
        """Handle clicks to manage detail view"""
        region = self.tree.identify_region(event.x, event.y)
        if region not in ("cell", "item"):
            # Clicked in empty space, close detail view
            self.close_detail_view()
    
    def show_detail_view(self, values):
        """Show detailed view of the selected appointment"""
        # Close existing detail window
        self.close_detail_view()
    
        # Create detail window
        self.detail_window = Toplevel(self)
        self.detail_window.title("Appointment Details")
        self.detail_window.geometry("600x550")
        self.detail_window.configure(bg=COLORS['WHITE'])
    
        # Make it stay on top but not modal
        self.detail_window.attributes('-topmost', True)
    
        # Header
        header_frame = Frame(self.detail_window, bg=COLORS['PRIMARY'], height=50)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
    
        Label(header_frame, text="📋 Appointment Details", 
          font=FONTS['HEADING'], bg=COLORS['PRIMARY'], fg=COLORS['WHITE']).pack(expand=True)
    
        # Content frame
        content_frame = Frame(self.detail_window, bg=COLORS['WHITE'], padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)
    
        # Two-column layout for appointment information
        info_frame = Frame(content_frame, bg=COLORS['WHITE'])
        info_frame.pack(fill="x", pady=(0, 20))
    
        # Configure grid columns to be equal width
        info_frame.grid_columnconfigure(0, weight=1)
        info_frame.grid_columnconfigure(1, weight=1)
    
        # Prepare all fields
        all_fields = [
            ("ID:", values[0]),
            ("Date:", values[1]),
            ("Time:", values[2]),
            ("Dentist:", values[3]),
            ("Patient:", values[4]),
            ("Procedure:", values[5]),
            ("Centre:", values[7] if len(values) > 7 else ""),
            ("Price:", values[8] if len(values) > 8 else ""),
            ("Paid:", values[9] if len(values) > 9 else "")
        ]
    
        # Create two columns of fields
        for i, (label, value) in enumerate(all_fields):
            # Determine which column (0 or 1)
            column = i % 2
            row = i // 2
        
            # Create field container for each item
            field_container = Frame(info_frame, bg=COLORS['WHITE'])
            field_container.grid(row=row, column=column, sticky="ew", padx=10, pady=5)
        
            # Configure the field container to expand
            field_container.grid_columnconfigure(1, weight=1)
        
            # Label and value within the container
            Label(field_container, text=label, font=FONTS['BODY'], 
                bg=COLORS['WHITE'], width=12, anchor="w").grid(row=0, column=0, sticky="w")
            Label(field_container, text=str(value), font=FONTS['SMALL'], 
                bg=COLORS['WHITE'], anchor="w", wraplength=200).grid(row=0, column=1, sticky="ew", padx=(5, 0))
    
        # Notes section (full width below the two columns)
        notes_frame = Frame(content_frame, bg=COLORS['WHITE'])
        notes_frame.pack(fill="both", expand=True, pady=(10, 0))
    
        Label(notes_frame, text="Notes:", font=FONTS['BODY'], 
            bg=COLORS['WHITE'], anchor="w").pack(anchor="w")
    
        # Text widget for notes with scrollbar
        text_frame = Frame(notes_frame, bg=COLORS['WHITE'])
        text_frame.pack(fill="both", expand=True, pady=(5, 0))
    
        notes_text = Text(text_frame, font=FONTS['SMALL'], wrap="word", 
                        height=8, bg=COLORS['LIGHT'], relief="solid", bd=1)
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=notes_text.yview)
        notes_text.configure(yscrollcommand=scrollbar.set)
    
        notes_text.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
        # Insert notes text
        notes_text.insert("1.0", values[6] if len(values) > 6 else "")
        notes_text.config(state="disabled")  # Make read-only
    
        # Close button
        close_frame = Frame(self.detail_window, bg=COLORS['WHITE'])
        close_frame.pack(fill="x", padx=20, pady=10)
    
        ttk.Button(close_frame, text="Close", 
              command=self.close_detail_view).pack(side="right")
    
        # Position window next to the main window
        self.detail_window.geometry(f"600x550+{self.winfo_rootx() + 50}+{self.winfo_rooty() + 50}")
    
    def close_detail_view(self):
        """Close the detail view window"""
        if self.detail_window:
            self.detail_window.destroy()
            self.detail_window = None
    
    def show_full_notes(self):
        """Show full notes from context menu"""
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            values = self.tree.item(item, 'values')
            self.show_detail_view(values)

    def go_back(self):
        """Navigate back based on user role and context"""
        if hasattr(self.controller, 'current_user') and self.controller.current_user:
            if self.controller.current_user['role'] == 'admin':
                # Admin goes back to dashboard
                self.clear_search()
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
    
    def destroy(self):
        """Clean up when frame is destroyed"""
        self.close_detail_view()
        super().destroy()