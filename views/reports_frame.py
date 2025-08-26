"""
Reports and analytics frame for the Dental Clinic Management System
FIXED: Custom date range dialog with proper OK/Cancel buttons
FIXED: intervention options loading and filtering
FIXED: Technician stats method properly inside class
"""

from tkinter import Frame, Label, Button, Toplevel, simpledialog
from tkinter import ttk
import sqlite3
from datetime import datetime, timedelta
from utils.constants import COLORS, FONTS, DATABASE_NAME
from components.date_picker import DatePickerDialog


class ReportsFrame(Frame):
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
        
        # Single container for everything
        content_container = Frame(main_container, bg=COLORS['WHITE'], padx=20, pady=20, relief="solid", bd=1)
        content_container.pack(fill="both", expand=True)
        
        # Report selection buttons (horizontal instead of vertical)
        self._create_report_buttons(content_container)
        
        # Main display area
        self.display_frame = Frame(content_container, bg=COLORS['WHITE'])
        self.display_frame.pack(fill="both", expand=True, pady=(20, 0))
        
        # Default report
        self.show_monthly_revenue()
    
    def _create_header(self, parent):
        """Create the header section"""
        header_frame = Frame(parent, bg=COLORS['WARNING'], height=60)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        header_content = Frame(header_frame, bg=COLORS['WARNING'])
        header_content.pack(expand=True, fill="both")
        
        Label(header_content, text="📊 Reports & Analytics", 
              font=FONTS['TITLE'], bg=COLORS['WARNING'], fg=COLORS['WHITE']).pack(side="left", padx=20, pady=15)
        
        ttk.Button(header_content, text="🔙 Back to Dashboard", 
                  command=lambda: self.controller.show_frame("DashboardFrame")).pack(side="right", padx=20, pady=10)
    
    def _create_report_buttons(self, parent):
        """Create report selection buttons - HORIZONTAL layout"""
        buttons_frame = Frame(parent, bg=COLORS['WHITE'])
        buttons_frame.pack(fill="x", pady=(0, 20))
        
        Label(buttons_frame, text="📋 Select Report:", font=FONTS['BODY'], 
              bg=COLORS['WHITE'], fg=COLORS['DARK']).pack(side="left", padx=(0, 15))
        
        report_buttons = [
            ("💰 Revenue Analysis", self.show_monthly_revenue, COLORS['SUCCESS']),
            ("👨‍⚕️ Technician Stats", self.show_dentist_stats, COLORS['PRIMARY']),
            ("💳 Payment Status", self.show_payment_status, COLORS['DANGER'])
        ]
        
        for text, command, color in report_buttons:
            btn = ttk.Button(buttons_frame, text=text, command=command)
            btn.pack(side="left", padx=5)
    
    def clear_display(self):
        """Clear current report display"""
        for widget in self.display_frame.winfo_children():
            widget.destroy()
    
    def show_monthly_revenue(self):
        """Show monthly revenue report with CLEAN layout"""
        self.clear_display()
        
        # Title
        title_frame = Frame(self.display_frame, bg=COLORS['WHITE'])
        title_frame.pack(fill="x", pady=(0, 20))
        
        Label(title_frame, text="💰 Revenue Analysis", 
              font=FONTS['TITLE'], bg=COLORS['WHITE'], fg=COLORS['SUCCESS']).pack()
        
        # Filters in a compact, organized layout
        filters_container = Frame(self.display_frame, bg=COLORS['LIGHT'], padx=15, pady=15, relief="solid", bd=1)
        filters_container.pack(fill="x", pady=(0, 20))
        
        # Row 1: Person filters
        row1 = Frame(filters_container, bg=COLORS['LIGHT'])
        row1.pack(fill="x", pady=5)
        
        # Technician
        tech_frame = Frame(row1, bg=COLORS['LIGHT'])
        tech_frame.pack(side="left", padx=(0, 20))
        Label(tech_frame, text="👨‍⚕️ Technician:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(anchor="w")
        self.technician_combo = ttk.Combobox(tech_frame, values=["All", "Andreea", "Adela", "Stefan"], 
                                        state="readonly", width=12)
        self.technician_combo.set("All")
        self.technician_combo.pack()
        
        # Doctor
        doctor_frame = Frame(row1, bg=COLORS['LIGHT'])
        doctor_frame.pack(side="left", padx=(0, 20))
        Label(doctor_frame, text="👨‍⚕️ Referral Doctor:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(anchor="w")
        self.doctor_combo = ttk.Combobox(doctor_frame, state="readonly", width=12)
        self.doctor_combo.pack()

        #intervention
        intervention_frame = Frame(row1, bg=COLORS['LIGHT'])
        intervention_frame.pack(side="left", padx=(0, 20))
        Label(intervention_frame, text="🦷 intervention:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(anchor="w")
        self.intervention_combo = ttk.Combobox(intervention_frame, state="readonly", width=12)
        self.intervention_combo.pack()

        
        # Period - FIXED: Added "All" option
        period_frame = Frame(row1, bg=COLORS['LIGHT'])
        period_frame.pack(side="left", padx=(0, 20))
        Label(period_frame, text="📅 Time Period:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(anchor="w")
        self.period_combo = ttk.Combobox(period_frame, values=[
            "All", "This Month", "Last Month", "Last 3 Months", "This Year", "Custom Range"
        ], state="readonly", width=12)
        self.period_combo.set("This Month")
        self.period_combo.pack()
        self.period_combo.bind('<<ComboboxSelected>>', self.on_period_change)
        
        # Row 2: Other filters
        row2 = Frame(filters_container, bg=COLORS['LIGHT'])
        row2.pack(fill="x", pady=5)
        
        # Centre
        centre_frame = Frame(row2, bg=COLORS['LIGHT'])
        centre_frame.pack(side="left", padx=(0, 20))
        Label(centre_frame, text="🏥 Centre:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(anchor="w")
        self.centre_combo = ttk.Combobox(centre_frame, state="readonly", width=12)
        self.centre_combo.pack()
        
        # Payment Status
        payment_frame = Frame(row2, bg=COLORS['LIGHT'])
        payment_frame.pack(side="left", padx=(0, 20))
        Label(payment_frame, text="💳 Payment:", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(anchor="w")
        self.payment_combo = ttk.Combobox(payment_frame, values=["All", "Paid Only", "Unpaid Only"], 
                                         state="readonly", width=12)
        self.payment_combo.set("All")
        self.payment_combo.pack()
        
        # Update button
        update_frame = Frame(row2, bg=COLORS['LIGHT'])
        update_frame.pack(side="left", padx=20)
        Label(update_frame, text=" ", font=FONTS['SMALL'], bg=COLORS['LIGHT']).pack(anchor="w")  # Spacer
        ttk.Button(update_frame, text="🔄 Update Report", 
                  command=self.update_revenue_report).pack()
        
        # Load dropdown options
        self.load_doctor_options()
        self.load_centre_options()
        self.load_intervention_options()  # Fixed: Now loads interventions correctly
        
        # Initialize date range variables
        self.start_date = None
        self.end_date = None
        
        # Results area - ORGANIZED
        results_frame = Frame(self.display_frame, bg=COLORS['WHITE'])
        results_frame.pack(fill="both", expand=True)
        
        # Active filters info (compact)
        self.filters_info = Label(results_frame, text="", font=FONTS['SMALL'], 
                                 bg=COLORS['WHITE'], fg=COLORS['SECONDARY'])
        self.filters_info.pack(pady=(0, 15))
        
        # Stats cards - 2x2 grid
        self.stats_container = Frame(results_frame, bg=COLORS['WHITE'])
        self.stats_container.pack()
        
        self.update_revenue_report()
    
    def on_period_change(self, event=None):
        """Handle period selection changes"""
        selected_period = self.period_combo.get()
        
        if selected_period == "Custom Range":
            self.select_date_range()
        else:
            self.calculate_period_dates(selected_period)
    
    def select_date_range(self):
        """FIXED: Custom date range picker with proper OK/Cancel buttons"""
        range_window = Toplevel(self)
        range_window.title("Select Date Range")
        range_window.geometry("450x420")
        range_window.configure(bg=COLORS['WHITE'])
        range_window.grab_set()
        range_window.resizable(False, False)
        
        # Center the window
        range_window.update_idletasks()
        x = (range_window.winfo_screenwidth() // 2) - (450 // 2)
        y = (range_window.winfo_screenheight() // 2) - (400 // 2)
        range_window.geometry("450x420+{}+{}".format(x, y))
        
        # Title
        Label(range_window, text="📅 Select Date Range", 
              font=FONTS['HEADING'], bg=COLORS['WHITE'], fg=COLORS['PRIMARY']).pack(pady=20)
        
        # Date inputs container
        dates_frame = Frame(range_window, bg=COLORS['WHITE'])
        dates_frame.pack(pady=20)
        
        # From date
        from_frame = Frame(dates_frame, bg=COLORS['WHITE'])
        from_frame.pack(pady=10)
        Label(from_frame, text="From:", font=FONTS['BODY'], bg=COLORS['WHITE']).pack(side="left", padx=5)
        start_entry = ttk.Entry(from_frame, width=15)
        start_entry.pack(side="left", padx=5)
        ttk.Button(from_frame, text="📅", width=3, 
                  command=lambda: self.pick_date_for_entry(range_window, start_entry)).pack(side="left")
        
        # To date
        to_frame = Frame(dates_frame, bg=COLORS['WHITE'])
        to_frame.pack(pady=10)
        Label(to_frame, text="To:", font=FONTS['BODY'], bg=COLORS['WHITE']).pack(side="left", padx=5)
        end_entry = ttk.Entry(to_frame, width=15)
        end_entry.pack(side="left", padx=5)
        ttk.Button(to_frame, text="📅", width=3, 
                  command=lambda: self.pick_date_for_entry(range_window, end_entry)).pack(side="left")
        
        # Quick presets
        presets_frame = Frame(range_window, bg=COLORS['WHITE'])
        presets_frame.pack(pady=20)
        Label(presets_frame, text="Quick Presets:", font=FONTS['BODY'], bg=COLORS['WHITE']).pack(pady=(0, 10))
        
        presets_buttons = Frame(presets_frame, bg=COLORS['WHITE'])
        presets_buttons.pack()
        
        def set_last_30():
            end = datetime.now()
            start = end - timedelta(days=30)
            start_entry.delete(0, 'end')
            start_entry.insert(0, start.strftime("%d-%m-%Y"))
            end_entry.delete(0, 'end') 
            end_entry.insert(0, end.strftime("%d-%m-%Y"))
        
        def set_last_90():
            end = datetime.now()
            start = end - timedelta(days=90)
            start_entry.delete(0, 'end')
            start_entry.insert(0, start.strftime("%d-%m-%Y"))
            end_entry.delete(0, 'end')
            end_entry.insert(0, end.strftime("%d-%m-%Y"))
        
        ttk.Button(presets_buttons, text="Last 30 Days", command=set_last_30).pack(side="left", padx=5)
        ttk.Button(presets_buttons, text="Last 90 Days", command=set_last_90).pack(side="left", padx=5)
        
        # Error message label (initially hidden)
        error_label = Label(range_window, text="", fg=COLORS['DANGER'], 
                           bg=COLORS['WHITE'], font=FONTS['SMALL'])
        error_label.pack()
        
        # FIXED: Proper action buttons
        btn_frame = Frame(range_window, bg=COLORS['WHITE'])
        btn_frame.pack(pady=30)
        
        # Variable to track if dialog was accepted
        dialog_result = {'accepted': False}
        
        def apply_range():
            start_date = start_entry.get().strip()
            end_date = end_entry.get().strip()
            
            if not start_date or not end_date:
                error_label.config(text="❌ Please select both dates")
                return
            
            # Validate date format
            try:
                datetime.strptime(start_date, "%d-%m-%Y")
                datetime.strptime(end_date, "%d-%m-%Y")
            except ValueError:
                error_label.config(text="❌ Invalid date format. Use DD-MM-YYYY")
                return
            
            # Clear any error
            error_label.config(text="")
            
            # Set the dates
            self.start_date = start_date
            self.end_date = end_date
            dialog_result['accepted'] = True
            
            range_window.destroy()
        
        def cancel_range():
            # Reset period combo to previous value (not Custom Range)
            self.period_combo.set("This Month")
            self.calculate_period_dates("This Month")
            dialog_result['accepted'] = False
            range_window.destroy()
        
        # Styled buttons
        apply_btn = Button(btn_frame, text="✅ Apply Range", command=apply_range,
                          bg=COLORS['SUCCESS'], fg=COLORS['WHITE'], 
                          font=FONTS['BODY'], padx=20, pady=8)
        apply_btn.pack(side="left", padx=15)
        
        cancel_btn = Button(btn_frame, text="❌ Cancel", command=cancel_range,
                           bg=COLORS['DANGER'], fg=COLORS['WHITE'], 
                           font=FONTS['BODY'], padx=20, pady=8)
        cancel_btn.pack(side="left", padx=15)
        
        # Set focus and key bindings
        start_entry.focus()
        range_window.bind('<Return>', lambda e: apply_range())
        range_window.bind('<Escape>', lambda e: cancel_range())
        
        # Wait for the window to close, then update report if accepted
        range_window.wait_window()
        
        if dialog_result['accepted']:
            self.update_revenue_report()
    
    def pick_date_for_entry(self, parent, entry):
        """Pick date and insert into entry"""
        picker = DatePickerDialog(parent)
        parent.wait_window(picker.dialog)
        if picker.result:
            formatted_date = datetime.strptime(picker.result, "%Y-%m-%d").strftime("%d-%m-%Y")
            entry.delete(0, 'end')
            entry.insert(0, formatted_date)
    
    def calculate_period_dates(self, period):
        """Calculate start and end dates for predefined periods"""
        if period == "All":
            # Clear date filters to show all data
            self.start_date = None
            self.end_date = None
            return
            
        now = datetime.now()
        
        if period == "This Month":
            self.start_date = now.replace(day=1).strftime('%d-%m-%Y')
            next_month = now.replace(day=28) + timedelta(days=4)
            last_day = (next_month - timedelta(days=next_month.day)).day
            self.end_date = now.replace(day=last_day).strftime('%d-%m-%Y')
            
        elif period == "Last Month":
            first_last_month = now.replace(day=1) - timedelta(days=1)
            self.start_date = first_last_month.replace(day=1).strftime('%d-%m-%Y')
            self.end_date = first_last_month.strftime('%d-%m-%Y')
            
        elif period == "Last 3 Months":
            self.end_date = now.strftime('%d-%m-%Y')
            self.start_date = (now - timedelta(days=90)).strftime('%d-%m-%Y')
            
        elif period == "This Year":
            self.start_date = now.replace(month=1, day=1).strftime('%d-%m-%Y')
            self.end_date = now.strftime('%d-%m-%Y')
    
    def load_doctor_options(self):
        """Load referral doctor options from database"""
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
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
            self.doctor_combo.set("All")
            
        except Exception as e:
            print("Error loading doctors: {}".format(e))
            self.doctor_combo['values'] = ["All"]
            self.doctor_combo.set("All")

    def load_intervention_options(self):
        """Load intervention options from database"""
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Get all unique interventions from the appointments table
            cursor.execute("""
                SELECT DISTINCT intervention
                FROM appointments
                WHERE intervention IS NOT NULL AND intervention != '' AND TRIM(intervention) != ''
                ORDER BY intervention
            """)
            
            interventions = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            self.intervention_combo['values'] = ["All"] + interventions
            self.intervention_combo.set("All")
            
        except Exception as e:
            print("Error loading interventions: {}".format(e))
            self.intervention_combo['values'] = ["All"]
            self.intervention_combo.set("All")
    
    def load_centre_options(self):
        """Load centre options from database"""
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT DISTINCT centre
                FROM appointments
                WHERE centre IS NOT NULL AND centre != ''
                ORDER BY centre
            """)
            
            centres = [row[0] for row in cursor.fetchall()]
            conn.close()
            
            self.centre_combo['values'] = ["All"] + centres
            self.centre_combo.set("All")
            
        except Exception as e:
            print("Error loading centres: {}".format(e))
            self.centre_combo['values'] = ["All"]
            self.centre_combo.set("All")
    
    def update_revenue_report(self):
        """Update revenue report with CLEAN display"""
        # Clear previous stats
        for widget in self.stats_container.winfo_children():
            widget.destroy()
        
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            # Get filter values
            selected_technician = self.technician_combo.get()
            selected_doctor = self.doctor_combo.get() 
            selected_centre = self.centre_combo.get()
            selected_payment = self.payment_combo.get()
            selected_period = self.period_combo.get()
            selected_intervention = self.intervention_combo.get()  # Added intervention filter
            
            # Build query
            base_query = """
                SELECT 
                    COUNT(*) as total_appointments,
                    SUM(CASE WHEN price != '' AND price IS NOT NULL THEN CAST(price AS REAL) ELSE 0 END) as total_revenue,
                    SUM(CASE WHEN paid = 'Yes' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as paid_revenue,
                    SUM(CASE WHEN paid = 'No' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as outstanding
                FROM appointments a
                LEFT JOIN doctors d ON a.referral_doctor = d.name
                WHERE 1=1
            """
            
            params = []
            
            # Date filter - FIXED: Handle "All" option
            if selected_period != "All" and hasattr(self, 'start_date') and hasattr(self, 'end_date') and self.start_date and self.end_date:
                try:
                    start_dt = datetime.strptime(self.start_date, "%d-%m-%Y")
                    end_dt = datetime.strptime(self.end_date, "%d-%m-%Y")
                    
                    base_query += """
                        AND (
                            CASE 
                                WHEN a.date LIKE '%-%-%' THEN 
                                    date(substr(a.date, 7, 4) || '-' || 
                                         substr(a.date, 4, 2) || '-' || 
                                         substr(a.date, 1, 2))
                                ELSE date(a.date)
                            END
                        ) BETWEEN date(?) AND date(?)
                    """
                    params.extend([start_dt.strftime("%Y-%m-%d"), end_dt.strftime("%Y-%m-%d")])
                except:
                    # Fallback for invalid dates
                    if selected_period == "This Month":
                        current_month = datetime.now().strftime('%m-%Y')
                        base_query += " AND a.date LIKE ?"
                        params.append("%{}".format(current_month))
            elif selected_period == "This Month":
                current_month = datetime.now().strftime('%m-%Y')
                base_query += " AND a.date LIKE ?"
                params.append("%{}".format(current_month))
            # If "All" is selected, no date filter is applied
            
            # Apply other filters
            if selected_technician != "All":
                base_query += " AND a.dentist LIKE ?"
                params.append("%{}%".format(selected_technician))
            
            if selected_doctor != "All":
                base_query += " AND COALESCE(d.name, a.referral_doctor) LIKE ?"
                params.append("%{}%".format(selected_doctor))
            
            if selected_centre != "All":
                base_query += " AND a.centre LIKE ?"
                params.append("%{}%".format(selected_centre))
            
            # FIXED: Added intervention filter
            if selected_intervention != "All":
                base_query += " AND a.intervention LIKE ?"
                params.append("%{}%".format(selected_intervention))
            
            if selected_payment == "Paid Only":
                base_query += " AND a.paid = 'Yes'"
            elif selected_payment == "Unpaid Only":
                base_query += " AND a.paid = 'No'"
            
            cursor.execute(base_query, params)
            result = cursor.fetchone()
            total_appointments, total_revenue, paid_revenue, outstanding = result
            
            # Show active filters (compact)
            active_filters = []
            if selected_technician != "All":
                active_filters.append("Tech: {}".format(selected_technician))
            if selected_doctor != "All":
                active_filters.append("Dr: {}".format(selected_doctor))
            if selected_centre != "All":
                active_filters.append("Centre: {}".format(selected_centre))
            if selected_intervention != "All":  # Added intervention to active filters
                active_filters.append("intervention: {}".format(selected_intervention))
            if selected_payment != "All":
                active_filters.append("Payment: {}".format(selected_payment))
            
            period_text = selected_period
            if selected_period == "Custom Range" and self.start_date and self.end_date:
                period_text = "Custom ({} to {})".format(self.start_date, self.end_date)
            
            if active_filters:
                filter_text = "📅 {} | 🔍 {}".format(period_text, ', '.join(active_filters))
            else:
                filter_text = "📅 {} | 🔍 All data".format(period_text)
            
            self.filters_info.config(text=filter_text)
            
            # Stats in 2x2 grid - CLEAN design
            stats = [
                ("Total Appointments", "{}".format(total_appointments or 0), COLORS['PRIMARY']),
                ("Total Revenue", "${:.2f}".format(total_revenue or 0), COLORS['SUCCESS']),
                ("Paid Revenue", "${:.2f}".format(paid_revenue or 0), COLORS['INFO']),
                ("Outstanding", "${:.2f}".format(outstanding or 0), COLORS['DANGER'])
            ]
            
            for i, (label, value, color) in enumerate(stats):
                card = Frame(self.stats_container, bg=color, padx=20, pady=15, width=200, height=80)
                card.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="ew")
                card.pack_propagate(False)
                
                Label(card, text=label, font=FONTS['SMALL'], bg=color, fg=COLORS['WHITE']).pack()
                Label(card, text=value, font=FONTS['HEADING'], bg=color, fg=COLORS['WHITE']).pack()
            
            # Make columns equal width
            self.stats_container.grid_columnconfigure(0, weight=1)
            self.stats_container.grid_columnconfigure(1, weight=1)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.stats_container, text="❌ Error loading data: {}".format(e), 
                  fg=COLORS['DANGER'], bg=COLORS['WHITE']).pack()
    
    def show_dentist_stats(self):
        """Show technician statistics - CLEAN layout with auto-refresh"""
        self.clear_display()
        
        Label(self.display_frame, text="👨‍⚕️ Technician Statistics", 
              font=FONTS['TITLE'], bg=COLORS['WHITE'], fg=COLORS['PRIMARY']).pack(pady=(0, 20))
        
        # Refresh button
        refresh_frame = Frame(self.display_frame, bg=COLORS['WHITE'])
        refresh_frame.pack(pady=(0, 15))
        
        ttk.Button(refresh_frame, text="🔄 Refresh Data", 
                  command=self.refresh_dentist_stats).pack()
        
        # Stats container
        self.dentist_stats_frame = Frame(self.display_frame, bg=COLORS['WHITE'])
        self.dentist_stats_frame.pack(pady=20, fill="both", expand=True)
        
        # Load initial data
        self.refresh_dentist_stats()

    def refresh_dentist_stats(self):
        """Refresh technician statistics data"""
        # Clear existing widgets
        for widget in self.dentist_stats_frame.winfo_children():
            widget.destroy()
        
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT dentist, 
                       COUNT(*) as appointment_count,
                       SUM(CASE WHEN price != '' AND price IS NOT NULL THEN CAST(price AS REAL) ELSE 0 END) as revenue,
                       AVG(CASE WHEN price != '' AND price IS NOT NULL THEN CAST(price AS REAL) ELSE 0 END) as avg_price
                FROM appointments 
                WHERE dentist IS NOT NULL AND dentist != ''
                GROUP BY dentist
                ORDER BY appointment_count DESC
            """)
            
            results = cursor.fetchall()
            
            if results:
                # Clean table
                table_frame = Frame(self.dentist_stats_frame, bg=COLORS['WHITE'])
                table_frame.pack(pady=20, fill="both", expand=True)
                
                headers = ["Technician", "Appointments", "Revenue", "Avg Price"]
                for i, header in enumerate(headers):
                    Label(table_frame, text=header, font=FONTS['BODY'], 
                         bg=COLORS['PRIMARY'], fg=COLORS['WHITE'], padx=15, pady=8).grid(row=0, column=i, sticky="ew")
                
                for row, (dentist, count, revenue, avg_price) in enumerate(results, 1):
                    bg_color = COLORS['LIGHT'] if row % 2 == 0 else COLORS['WHITE']
                    data = [
                        dentist or "Unknown", 
                        str(count), 
                        "${:.2f}".format(revenue) if revenue else "$0.00", 
                        "${:.2f}".format(avg_price) if avg_price else "$0.00"
                    ]
                    for col, value in enumerate(data):
                        Label(table_frame, text=value, font=FONTS['SMALL'], 
                             bg=bg_color, padx=15, pady=8).grid(row=row, column=col, sticky="ew")
                
                for i in range(len(headers)):
                    table_frame.grid_columnconfigure(i, weight=1)
            else:
                Label(self.dentist_stats_frame, text="No technician data available", 
                      font=FONTS['BODY'], bg=COLORS['WHITE'], fg=COLORS['SECONDARY']).pack(pady=20)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.dentist_stats_frame, text="❌ Error loading data: {}".format(e), 
                  fg=COLORS['DANGER'], bg=COLORS['WHITE']).pack(pady=20)
    
    def show_payment_status(self):
        """Show payment status report - CLEAN layout"""
        self.clear_display()
        
        Label(self.display_frame, text="💳 Payment Status Report", 
              font=FONTS['TITLE'], bg=COLORS['WHITE'], fg=COLORS['DANGER']).pack(pady=(0, 20))
        
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT paid, 
                       COUNT(*) as count, 
                       SUM(CASE WHEN price != '' THEN CAST(price AS REAL) ELSE 0 END) as amount
                FROM appointments 
                WHERE price != '' AND price IS NOT NULL
                GROUP BY paid
            """)
            
            results = cursor.fetchall()
            
            # Clean cards layout
            cards_frame = Frame(self.display_frame, bg=COLORS['WHITE'])
            cards_frame.pack(pady=20)
            
            colors = {"Yes": COLORS['SUCCESS'], "No": COLORS['DANGER']}
            
            for i, (status, count, amount) in enumerate(results):
                card_color = colors.get(status, COLORS['SECONDARY'])
                
                card = Frame(cards_frame, bg=card_color, padx=30, pady=20)
                card.pack(side="left", padx=20, fill="y")
                
                status_text = "✅ PAID" if status == "Yes" else "❌ UNPAID"
                Label(card, text=status_text, font=FONTS['SUBHEADING'], 
                     bg=card_color, fg=COLORS['WHITE']).pack()
                
                Label(card, text="{} appointments".format(count), font=FONTS['BODY'], 
                     bg=card_color, fg=COLORS['WHITE']).pack()
                     
                Label(card, text="${:.2f}".format(amount), font=FONTS['HEADING'], 
                     bg=card_color, fg=COLORS['WHITE']).pack()
                
                # Action button
                btn_text = "View {}".format('Paid' if status == 'Yes' else 'Unpaid')
                ttk.Button(card, text=btn_text, 
                          command=lambda s=status: self.view_payment_appointments(s)).pack(pady=(10, 0))
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.display_frame, text="❌ Error loading data: {}".format(e), 
                  fg=COLORS['DANGER'], bg=COLORS['WHITE']).pack()
    
    def view_payment_appointments(self, payment_status):
        """View appointments filtered by payment status"""
        self.controller.appointment_filter = "payment_{}".format(payment_status)
        self.controller.show_frame("AppointmentsFrame")