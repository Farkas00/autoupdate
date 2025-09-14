"""
Appointments frame for the Dental Clinic Management System - UPDATED VERSION
Added Nr Elemente column and multiple procedure support
"""

from tkinter import Frame, Label, Menu, messagebox, Toplevel, Text, simpledialog
from tkinter import ttk
from models.appointment import Appointment
from models.procedure import MedicalProcedure
from models.doctor import Doctor
from utils.constants import COLORS, FONTS
from datetime import datetime


class AppointmentsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        
        # Store original appointments for filtering
        self.all_appointments = []
        self.current_sort_column = None
        self.sort_reverse = False
        self.selected_date = None
        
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
        
        # Row 1: Search and referral doctor filter
        row1 = Frame(search_frame, bg=COLORS['LIGHT'])
        row1.pack(fill="x", pady=(0, 5))
        
        Label(row1, text="🔍 Search Patient:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(side="left", padx=5)
        self.search_entry = ttk.Entry(row1, width=25)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind('<KeyRelease>', self.on_search_change)
        
        # Sort by Doctor (referral doctor)
        Label(row1, text="Sort by Doctor:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(side="left", padx=(15, 5))
        self.doctor_combo = ttk.Combobox(row1, values=["All"], state="readonly", width=12)
        self.doctor_combo.set("All")
        self.doctor_combo.pack(side="left", padx=5)
        self.doctor_combo.bind('<<ComboboxSelected>>', self.filter_by_referral_doctor)
        
        # Centre filter
        Label(row1, text="Centre:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(side="left", padx=(15, 5))
        self.centre_combo = ttk.Combobox(row1, values=["All"], state="readonly", width=12)
        self.centre_combo.set("All")
        self.centre_combo.pack(side="left", padx=5)
        self.centre_combo.bind('<<ComboboxSelected>>', self.filter_by_centre)
        
        # Date filter options
        Label(row1, text="Date Filter:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(side="left", padx=5)
        self.date_filter_combo = ttk.Combobox(row1, values=["All", "Today", "Following", "Pick Date"], 
                                             state="readonly", width=15)
        self.date_filter_combo.set("All")
        self.date_filter_combo.pack(side="left", padx=5)
        self.date_filter_combo.bind('<<ComboboxSelected>>', self.filter_by_date)
        
        # Filter by Technician 
        Label(row1, text="Technician:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(side="left", padx=(20, 5))
        self.dentist_filter_combo = ttk.Combobox(row1, values=["All", "Andreea", "Adela", "Stefan"], 
                                                state="readonly", width=15)
        self.dentist_filter_combo.set("All")
        self.dentist_filter_combo.pack(side="left", padx=5)
        self.dentist_filter_combo.bind('<<ComboboxSelected>>', self.filter_by_dentist)
    
    def _create_table(self, parent):
        """Create the appointments table"""
        table_frame = Frame(parent, bg=COLORS['WHITE'], relief="solid", bd=1)
        table_frame.pack(fill="both", expand=True)
        
        # Treeview with custom styling
        style = ttk.Style()
        style.configure("Modern.Treeview", background=COLORS['WHITE'], foreground=COLORS['DARK'], 
                       fieldbackground=COLORS['WHITE'], font=FONTS['SMALL'], rowheight=25)
        style.configure("Modern.Treeview.Heading", font=FONTS['BODY'])
        
        # UPDATED: Added Nr Elemente column
        columns = ("ID", "Date", "Time", "Technician", "Patient", "Tip Lucrare", "Culoare", "Observations", "Centre", "Price", "Paid", "Referral Doctor", "Attendance", "Nr Elemente")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", 
                                height=15, style="Modern.Treeview")
        
        # Define column headings and widths - UPDATED with Nr Elemente
        column_config = {
            "ID": ("ID", 50),
            "Date": ("Date", 100),
            "Time": ("Time", 80),
            "Technician": ("Technician", 120),
            "Patient": ("Patient", 120),
            "Tip Lucrare": ("Tip Lucrare", 150),
            "Culoare": ("Culoare", 100),
            "Observations": ("Notes", 200),
            "Centre": ("Centre", 100),
            "Price": ("Price", 80),
            "Paid": ("Paid", 60),
            "Referral Doctor": ("Ref. Doctor", 120),
            "Attendance": ("Attendance", 90),
            "Nr Elemente": ("Nr Elem.", 80)  # NEW COLUMN
        }
        
        for col_id, (heading, width) in column_config.items():
            self.tree.heading(col_id, text=heading, command=lambda col=col_id: self.sort_by_column(col))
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
        
        # Bind events - single click to select, double click for detail view
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.tree.bind("<Double-1>", self.show_detail_view_event)
        self.tree.bind("<Button-1>", self.on_single_click)
        
        self.context_menu = Menu(self.tree, tearoff=0)
        self.context_menu.add_command(label="Edit", command=self.edit_appointment)
        self.context_menu.add_command(label="Delete", command=self.delete_appointment)
        self.context_menu.add_command(label="View Full Details", command=self.show_detail_view_from_menu)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="✅ Mark Present", command=lambda: self.update_attendance("present"))
        self.context_menu.add_command(label="❌ Mark Absent", command=lambda: self.update_attendance("absent"))
        self.context_menu.add_command(label="⏳ Mark Pending", command=lambda: self.update_attendance("pending"))
        
        # Detail window reference
        self.detail_window = None

    def update_attendance(self, status):
        """Update attendance status for selected appointment"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an appointment first.")
            return
        
        item = selection[0]
        appointment_id = self.tree.item(item, 'values')[0]
        
        if Appointment.update_attendance(appointment_id, status):
            self.load_appointments()
            status_msg = {"present": "Present ✅", "absent": "Absent ❌", "pending": "Pending ⏳"}
            messagebox.showinfo("Success", f"Attendance marked as {status_msg[status]}!")
        else:
            messagebox.showerror("Error", "Failed to update attendance.")

    def sort_by_column(self, col):
        """Sort appointments by clicking column headers - FIXED to preserve colors"""
        # If clicking the same column, reverse the sort order
        if self.current_sort_column == col:
            self.sort_reverse = not self.sort_reverse
        else:
            self.sort_reverse = False
            self.current_sort_column = col
        
        # Get current displayed items WITH their original appointment data for color lookup
        items_with_data = []
        for item in self.tree.get_children():
            values = self.tree.item(item, 'values')
            # Find the original appointment data to get procedure and attendance info
            appointment_id = values[0]
            original_data = None
            for apt in self.all_appointments:
                if str(apt[0]) == str(appointment_id):
                    original_data = apt
                    break
            items_with_data.append((values, original_data))
        
        # Column index mapping - UPDATED with Nr Elemente
        col_indices = {
            "ID": 0, "Date": 1, "Time": 2, "Technician": 3, "Patient": 4,
            "Tip Lucrare": 5, "Culoare": 6, "Observations": 7, "Centre": 8, "Price": 9,
            "Paid": 10, "Referral Doctor": 11, "Attendance": 12, "Nr Elemente": 13
        }
        
        col_index = col_indices.get(col, 0)
        
        # Sort the items
        try:
            if col == "Date":
                # Special handling for date sorting
                items_with_data.sort(key=lambda x: datetime.strptime(x[0][col_index], "%d-%m-%Y") if x[0][col_index] else datetime.min, reverse=self.sort_reverse)
            elif col == "Time":
                # Special handling for time sorting
                items_with_data.sort(key=lambda x: datetime.strptime(x[0][col_index], "%H:%M") if x[0][col_index] else datetime.min, reverse=self.sort_reverse)
            elif col in ["ID", "Nr Elemente"]:
                # Numeric sorting for ID and Nr Elemente
                items_with_data.sort(key=lambda x: int(x[0][col_index]) if x[0][col_index] and str(x[0][col_index]).isdigit() else 0, reverse=self.sort_reverse)
            elif col == "Price":
                # Numeric sorting for Price
                items_with_data.sort(key=lambda x: float(x[0][col_index]) if x[0][col_index] and x[0][col_index].replace('.', '').isdigit() else 0, reverse=self.sort_reverse)
            else:
                # String sorting for other fields
                items_with_data.sort(key=lambda x: str(x[0][col_index]).lower() if len(x[0]) > col_index and x[0][col_index] else "", reverse=self.sort_reverse)
        except (ValueError, IndexError):
            # Fallback to simple string sorting if parsing fails
            items_with_data.sort(key=lambda x: str(x[0][col_index]).lower() if len(x[0]) > col_index and x[0][col_index] else "", reverse=self.sort_reverse)
        
        # Clear and re-populate the tree with sorted data AND preserve colors
        self._display_appointments_from_sorted_data(items_with_data)

    def _display_appointments_from_sorted_data(self, items_with_data):
        """Display appointments from sorted data with proper VIBRANT colors preserved"""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Insert data into treeview with BRIGHT color coding
        for display_values, original_data in items_with_data:
            if original_data:
                # Get first tip lucrare color from original data for multiple procedures
                procedure_name = original_data[5] if len(original_data) > 5 else ""
                # If multiple procedures, get first one's color
                first_procedure = procedure_name.split(',')[0].strip() if procedure_name else ""
                procedure_color = MedicalProcedure.get_color(first_procedure)
                
                # Get attendance status from original data
                attendance = original_data[12] if len(original_data) > 12 else "pending"
                
                # Color code based on attendance status - USING BRIGHT COLORS
                if attendance == "present":
                    final_color = "#90EE90"  # Light Green (brighter)
                elif attendance == "absent":
                    final_color = "#FFB6C1"  # Light Pink (brighter)
                else:
                    # If pending, use the ACTUAL tip lucrare color (bright!)
                    final_color = procedure_color
                
                appointment_id = original_data[0]
            else:
                # Fallback if no original data found
                final_color = "#ffffff"
                appointment_id = display_values[0]
            
            item_id = self.tree.insert("", "end", values=display_values)
            
            # Configure the tag with the BRIGHT color
            tag_name = f"color_{appointment_id}"
            self.tree.tag_configure(tag_name, background=final_color, foreground="black")
            self.tree.item(item_id, tags=(tag_name,))

    def filter_by_referral_doctor(self, event=None):
        """Filter appointments by selected referral doctor"""
        self.apply_all_filters()

    def filter_by_centre(self, event=None):
        """Filter appointments by selected centre"""
        self.apply_all_filters()

    def filter_by_dentist(self, event=None):
        """Filter appointments by selected technician"""
        self.apply_all_filters()

    def filter_by_date(self, event=None):
        """Filter appointments by date"""
        selected_filter = self.date_filter_combo.get()
        
        if selected_filter == "Pick Date":
            # Open date picker
            from components.date_picker import DatePickerDialog
            picker = DatePickerDialog(self)
            self.wait_window(picker.dialog)
            if picker.result:
                # picker.result is in format YYYY-MM-DD
                self.selected_date = picker.result
                self.apply_all_filters()
            else:
                # Reset to "All" if cancelled
                self.date_filter_combo.set("All")
                self.selected_date = None
                self.apply_all_filters()
        else:
            self.selected_date = None
            self.apply_all_filters()
    
    def apply_all_filters(self):
        """Apply all active filters - FIXED VERSION"""
        
        # Get filter criteria
        search_term = self.search_entry.get().strip().lower()
        selected_dentist = self.dentist_filter_combo.get()
        selected_doctor = self.doctor_combo.get()
        selected_centre = self.centre_combo.get()
        date_filter = self.date_filter_combo.get()
        
        
        # Start with appropriate appointments based on date filter
        if date_filter == "Today":
            filtered_appointments = Appointment.get_all("today")
        elif date_filter == "Following":
            filtered_appointments = Appointment.get_all("following")
        elif date_filter == "Pick Date" and hasattr(self, 'selected_date') and self.selected_date:
            filtered_appointments = Appointment.get_all("date", self.selected_date)
        else:
            filtered_appointments = self.all_appointments.copy()
        
        
        # Apply search filter
        if search_term:
            filtered_appointments = [apt for apt in filtered_appointments 
                                   if search_term in str(apt[4]).lower()]  # Patient name
        
        
        # Apply technician filter
        if selected_dentist != "All":
            filtered_appointments = [apt for apt in filtered_appointments 
                                   if len(apt) > 3 and str(apt[3]) == selected_dentist]
        
        
        # Apply referral doctor filter - FIXED INDEX
        if selected_doctor != "All":
            before_count = len(filtered_appointments)
            filtered_appointments = [apt for apt in filtered_appointments 
                                   if len(apt) > 11 and str(apt[11]).strip() == selected_doctor]
            
        
        # Apply centre filter - FIXED INDEX  
        if selected_centre != "All":
            before_count = len(filtered_appointments)
            filtered_appointments = [apt for apt in filtered_appointments 
                                   if len(apt) > 8 and str(apt[8]).strip() == selected_centre]
            
        
        
        # Display filtered results
        self._display_appointments(filtered_appointments)

    def load_appointments(self):
        """Load appointments from database based on current filter"""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get filter from controller
        filter_type = getattr(self.controller, 'appointment_filter', 'all')
        
        # Get appointments from database
        self.all_appointments = Appointment.get_all(filter_type)
        
        
        # Load all dropdown options - THIS IS THE KEY PART
        self.load_doctor_options()
        self.load_centre_options()
        
        # Display appointments
        self._display_appointments(self.all_appointments)
        
        # Update title based on filter
        self._update_title(filter_type)

    def load_doctor_options(self):
        """Load referral doctor options from database"""
        try:
            # Get actual referral doctors from appointments (the ones being used)
            import sqlite3
            from utils.constants import DATABASE_NAME
            
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Get unique referral doctors from appointments that are not empty
            cursor.execute("""
                SELECT DISTINCT COALESCE(d.name, a.referral_doctor) as doctor_name
                FROM appointments a
                LEFT JOIN doctors d ON a.referral_doctor = d.name
                WHERE COALESCE(d.name, a.referral_doctor, '') != ''
                ORDER BY doctor_name
            """)
            
            doctors = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            
            self.doctor_combo['values'] = ["All"] + doctors
            
        except Exception as e:
            # Fallback to empty list
            self.doctor_combo['values'] = ["All"]

    def load_centre_options(self):
        """Load centre options from database"""
        try:
            # Get unique centres from appointments that are not empty
            import sqlite3
            from utils.constants import DATABASE_NAME
            
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Get unique centres from appointments
            cursor.execute("""
                SELECT DISTINCT centre
                FROM appointments
                WHERE centre IS NOT NULL AND centre != ''
                ORDER BY centre
            """)
            
            centres = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            
            self.centre_combo['values'] = ["All"] + centres
            
        except Exception as e:
            print(f"DEBUG: Error loading centres: {e}")
            # Fallback to empty list
            self.centre_combo['values'] = ["All"]

    def on_single_click(self, event):
        """Handle single click to select item"""
        # This will naturally select the item, no additional action needed
        region = self.tree.identify_region(event.x, event.y)
        if region not in ("cell", "item"):
            # Clicked in empty space, close detail view
            self.close_detail_view()

    def show_detail_view_event(self, event):
        """Handle double click to show detail view"""
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            values = self.tree.item(item, 'values')
            self.show_detail_view(values)

    def show_detail_view_from_menu(self):
        """Show detail view from context menu"""
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            values = self.tree.item(item, 'values')
            self.show_detail_view(values)

    def _display_appointments(self, appointments):
        """Display appointments in the treeview with BRIGHT colors"""
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Insert data into treeview with BRIGHT color coding
        for appointment in appointments:
            # Get first tip lucrare color for multiple procedures
            procedure_name = appointment[5] if len(appointment) > 5 else ""
            # If multiple procedures, get first one's color
            first_procedure = procedure_name.split(',')[0].strip() if procedure_name else ""
            procedure_color = MedicalProcedure.get_color(first_procedure)
            
            # Get attendance status
            attendance = appointment[12] if len(appointment) > 12 else "pending"
            
            # Color code based on attendance status - USING BRIGHT COLORS
            if attendance == "present":
                final_color = "#90EE90"  # Light Green (brighter)
            elif attendance == "absent":
                final_color = "#FFB6C1"  # Light Pink (brighter) 
            else:
                # If pending, use the ACTUAL tip lucrare color (bright!)
                final_color = procedure_color
            
            # Create display values with proper attendance column AND nr_elements
            display_values = list(appointment[:14])  # All columns including nr_elements (0-13)
            
            item_id = self.tree.insert("", "end", values=display_values)
            
            # Configure the tag with the BRIGHT color
            tag_name = f"color_{appointment[0]}"
            self.tree.tag_configure(tag_name, background=final_color, foreground="black")
            self.tree.item(item_id, tags=(tag_name,))

    def on_search_change(self, event=None):
        """Handle real-time search as user types"""
        # Add a small delay to avoid searching on every keystroke
        if hasattr(self, '_search_timer'):
            self.after_cancel(self._search_timer)
        self._search_timer = self.after(300, self.apply_all_filters)  # 300ms delay

    def clear_search(self):
        """Clear search and show all appointments"""
        self.search_entry.delete(0, 'end')
        self.apply_all_filters()
    
    def show_detail_view(self, values):
        """Show detailed view of the selected appointment"""
        # Close existing detail window
        self.close_detail_view()
    
        # Create detail window
        self.detail_window = Toplevel(self)
        self.detail_window.title("Appointment Details")
        self.detail_window.geometry("600x650")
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
    
        # Prepare all fields - including attendance and nr_elements
        all_fields = [
            ("ID:", values[0] if len(values) > 0 else ""),
            ("Date:", values[1] if len(values) > 1 else ""),
            ("Time:", values[2] if len(values) > 2 else ""),
            ("Technician:", values[3] if len(values) > 3 else ""),
            ("Patient:", values[4] if len(values) > 4 else ""),
            ("Tip Lucrare:", values[5] if len(values) > 5 else ""),
            ("Culoare:", values[6] if len(values) > 6 else ""),
            ("Centre:", values[8] if len(values) > 8 else ""),
            ("Price:", values[9] if len(values) > 9 else ""),
            ("Paid:", values[10] if len(values) > 10 else ""),
            ("Referral Doctor:", values[11] if len(values) > 11 else ""),
            ("Attendance:", values[12] if len(values) > 12 else "pending"),
            ("Nr Elemente:", values[13] if len(values) > 13 else "1")  # NEW FIELD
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
        notes_text.insert("1.0", values[7] if len(values) > 7 else "")
        notes_text.config(state="disabled")  # Make read-only
    
        # Close button
        close_frame = Frame(self.detail_window, bg=COLORS['WHITE'])
        close_frame.pack(fill="x", padx=20, pady=10)
    
        ttk.Button(close_frame, text="Close", 
              command=self.close_detail_view).pack(side="right")
    
        # Position window next to the main window
        self.detail_window.geometry(f"600x650+{self.winfo_rootx() + 50}+{self.winfo_rooty() + 50}")
    
    def close_detail_view(self):
        """Close the detail view window"""
        if self.detail_window:
            self.detail_window.destroy()
            self.detail_window = None
    
    def go_back(self):
        """Navigate back based on user role and context"""
        if hasattr(self.controller, 'current_user') and self.controller.current_user:
            if self.controller.current_user['role'] == 'admin':
                # Admin goes back to dashboard
                self.clear_search()
                self.controller.show_frame("DashboardFrame")
            else:
                # Technicians logout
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
        
        # Store appointment data for editing - including attendance and nr_elements
        self.controller.edit_appointment_data = {
            'id': values[0] if len(values) > 0 else "",
            'date': values[1] if len(values) > 1 else "",
            'time': values[2] if len(values) > 2 else "",
            'dentist': values[3] if len(values) > 3 else "",
            'patient': values[4] if len(values) > 4 else "",
            'intervention': values[5] if len(values) > 5 else "",
            'color': values[6] if len(values) > 6 else "",
            'observations': values[7] if len(values) > 7 else "",
            'centre': values[8] if len(values) > 8 else "",
            'price': values[9] if len(values) > 9 else "",
            'paid': values[10] if len(values) > 10 else "",
            'referral_doctor': values[11] if len(values) > 11 else "",
            'attendance': values[12] if len(values) > 12 else "pending",
            'nr_elements': values[13] if len(values) > 13 else "1"  # NEW FIELD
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