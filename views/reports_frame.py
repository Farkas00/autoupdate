"""
Reports and analytics frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label, Button
from tkinter import ttk
import sqlite3
from datetime import datetime
from utils.constants import COLORS, FONTS, DATABASE_NAME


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
        
        # Reports container
        reports_container = Frame(main_container, bg=COLORS['LIGHT'])
        reports_container.pack(fill="both", expand=True)
        
        # Left side - Report buttons
        self._create_report_buttons(reports_container)
        
        # Right side - Report display
        self.display_frame = Frame(reports_container, bg=COLORS['WHITE'], padx=30, pady=30, relief="solid", bd=1)
        self.display_frame.pack(side="right", fill="both", expand=True)
        
        # Default report
        self.show_monthly_revenue()
    
    def _create_header(self, parent):
        """Create the header section"""
        header_frame = Frame(parent, bg=COLORS['WARNING'], height=60)
        header_frame.pack(fill="x", pady=(0, 30))
        header_frame.pack_propagate(False)
        
        header_content = Frame(header_frame, bg=COLORS['WARNING'])
        header_content.pack(expand=True, fill="both")
        
        Label(header_content, text="📊 Reports & Analytics", 
              font=FONTS['TITLE'], bg=COLORS['WARNING'], fg=COLORS['WHITE']).pack(side="left", padx=20, pady=15)
        
        ttk.Button(header_content, text="🔙 Back to Dashboard", 
                  command=lambda: self.controller.show_frame("DashboardFrame")).pack(side="right", padx=20, pady=10)
    
    def _create_report_buttons(self, parent):
        """Create report selection buttons"""
        buttons_frame = Frame(parent, bg=COLORS['LIGHT'])
        buttons_frame.pack(side="left", fill="y", padx=(0, 20))
        
        Label(buttons_frame, text="📋 Select Report", font=FONTS['HEADING'], 
              bg=COLORS['LIGHT'], fg=COLORS['DARK']).pack(pady=(0, 20))
        
        report_buttons = [
            ("💰 Monthly Revenue", self.show_monthly_revenue, COLORS['SUCCESS']),
            ("👨‍⚕️ Technician Statistics", self.show_dentist_stats, COLORS['PRIMARY']),
            ("🦷 Popular Tip Lucrare", self.show_popular_procedures, COLORS['SECONDARY']),
            ("💳 Payment Status", self.show_payment_status, COLORS['DANGER'])
        ]
        
        for text, command, color in report_buttons:
            btn_frame = Frame(buttons_frame, bg=color, padx=15, pady=10)
            btn_frame.pack(fill="x", pady=5)
            
            btn_label = Label(btn_frame, text=text, font=FONTS['BODY'],
                            bg=color, fg=COLORS['WHITE'], cursor="hand2")
            btn_label.pack()
            btn_label.bind("<Button-1>", lambda e, cmd=command: cmd())
    
    def clear_display(self):
        """Clear current report display"""
        for widget in self.display_frame.winfo_children():
            widget.destroy()
    
    def show_monthly_revenue(self):
        """Show monthly revenue report"""
        self.clear_display()
        
        Label(self.display_frame, text="💰 Monthly Revenue Report", 
              font=FONTS['TITLE'], bg=COLORS['WHITE'], fg=COLORS['SUCCESS']).pack(pady=(0, 20))
        
        # Controls frame
        controls_frame = Frame(self.display_frame, bg=COLORS['WHITE'])
        controls_frame.pack(pady=(0, 15))
        
        # Technician selection
        Label(controls_frame, text="Select Technician:", font=FONTS['BODY'], bg=COLORS['WHITE']).pack(side="left", padx=5)
        self.technician_combo = ttk.Combobox(controls_frame, values=["All Technicians", "Andreea", "Adela", "Stefan"], 
                                        state="readonly", width=15)
        self.technician_combo.set("All Technicians")
        self.technician_combo.pack(side="left", padx=5)
        
        # Doctor selection (NEW)
        Label(controls_frame, text="Select Doctor:", font=FONTS['BODY'], bg=COLORS['WHITE']).pack(side="left", padx=(15, 5))
        self.doctor_combo = ttk.Combobox(controls_frame, state="readonly", width=15)
        self.doctor_combo.pack(side="left", padx=5)
        
        # Load doctor options
        self.load_doctor_options()
        
        ttk.Button(controls_frame, text="🔄 Update Report", 
                  command=self.update_revenue_report).pack(side="left", padx=10)
        
        # Stats container
        self.stats_container = Frame(self.display_frame, bg=COLORS['WHITE'])
        self.stats_container.pack(fill="x", pady=20)
        
        self.update_revenue_report()
    
    def load_doctor_options(self):
        """Load referral doctor options from database"""
        try:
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
            
            self.doctor_combo['values'] = ["All Doctors"] + doctors
            self.doctor_combo.set("All Doctors")
            
        except Exception as e:
            print(f"Error loading doctors: {e}")
            self.doctor_combo['values'] = ["All Doctors"]
            self.doctor_combo.set("All Doctors")
    
    def update_revenue_report(self):
        """Update revenue report based on selected technician and doctor"""
        # Clear previous stats
        for widget in self.stats_container.winfo_children():
            widget.destroy()
        
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            selected_technician = self.technician_combo.get()
            selected_doctor = self.doctor_combo.get()
            current_month = datetime.now().strftime('%m-%Y')
            
            # Build query based on selections
            base_query = """
                SELECT 
                    COUNT(*) as total_appointments,
                    SUM(CASE WHEN price != '' AND price IS NOT NULL THEN CAST(price AS REAL) ELSE 0 END) as total_revenue,
                    SUM(CASE WHEN paid = 'Yes' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as paid_revenue,
                    SUM(CASE WHEN paid = 'No' AND price != '' THEN CAST(price AS REAL) ELSE 0 END) as outstanding
                FROM appointments a
                LEFT JOIN doctors d ON a.referral_doctor = d.name
                WHERE date LIKE ?
            """
            
            params = [f"%{current_month}"]
            
            if selected_technician != "All Technicians":
                base_query += " AND a.dentist LIKE ?"
                params.append(f"%{selected_technician}%")
            
            if selected_doctor != "All Doctors":
                base_query += " AND COALESCE(d.name, a.referral_doctor) LIKE ?"
                params.append(f"%{selected_doctor}%")
            
            cursor.execute(base_query, params)
            result = cursor.fetchone()
            total_appointments, total_revenue, paid_revenue, outstanding = result
            
            # Display statistics in cards
            stats = [
                ("Total Appointments", str(total_appointments or 0), COLORS['PRIMARY']),
                ("Total Revenue", f"${total_revenue or 0:.2f}", COLORS['SUCCESS']),
                ("Paid Revenue", f"${paid_revenue or 0:.2f}", COLORS['INFO']),
                ("Outstanding", f"${outstanding or 0:.2f}", COLORS['DANGER'])
            ]
            
            for i, (label, value, color) in enumerate(stats):
                card = Frame(self.stats_container, bg=color, padx=20, pady=15)
                card.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="ew")
                
                Label(card, text=label, font=FONTS['SMALL'], bg=color, fg=COLORS['WHITE']).pack()
                Label(card, text=value, font=FONTS['HEADING'], bg=color, fg=COLORS['WHITE']).pack()
            
            self.stats_container.grid_columnconfigure(0, weight=1)
            self.stats_container.grid_columnconfigure(1, weight=1)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.stats_container, text=f"Error loading revenue data: {e}", 
                  fg=COLORS['DANGER'], bg=COLORS['WHITE']).pack()
    
    def show_dentist_stats(self):
        """Show technician statistics"""
        self.clear_display()
        
        Label(self.display_frame, text="👨‍⚕️ Technician Statistics", 
              font=FONTS['TITLE'], bg=COLORS['WHITE'], fg=COLORS['PRIMARY']).pack(pady=(0, 20))
        
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT dentist, 
                       COUNT(*) as appointment_count,
                       SUM(CASE WHEN price != '' THEN CAST(price AS REAL) ELSE 0 END) as revenue,
                       AVG(CASE WHEN price != '' THEN CAST(price AS REAL) ELSE 0 END) as avg_price
                FROM appointments 
                GROUP BY dentist
                ORDER BY appointment_count DESC
            """)
            
            results = cursor.fetchall()
            
            # Create table
            table_frame = Frame(self.display_frame, bg=COLORS['WHITE'])
            table_frame.pack(fill="both", expand=True, pady=20)
            
            headers = ["Technician", "Appointments", "Revenue", "Avg Price"]
            for i, header in enumerate(headers):
                Label(table_frame, text=header, font=FONTS['BODY'], 
                     bg=COLORS['LIGHT'], relief="solid", bd=1, padx=10, pady=5).grid(row=0, column=i, sticky="ew")
            
            for row, (dentist, count, revenue, avg_price) in enumerate(results, 1):
                data = [dentist, str(count), f"${revenue:.2f}", f"${avg_price:.2f}"]
                for col, value in enumerate(data):
                    Label(table_frame, text=value, font=FONTS['SMALL'], 
                         bg=COLORS['WHITE'], relief="solid", bd=1, padx=10, pady=5).grid(row=row, column=col, sticky="ew")
            
            for i in range(len(headers)):
                table_frame.grid_columnconfigure(i, weight=1)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.display_frame, text=f"Error loading technician data: {e}", 
                  fg=COLORS['DANGER'], bg=COLORS['WHITE']).pack()
    
    def show_popular_procedures(self):
        """Show popular tip lucrare report"""
        self.clear_display()
        
        Label(self.display_frame, text="🦷 Popular Tip Lucrare", 
              font=FONTS['TITLE'], bg=COLORS['WHITE'], fg=COLORS['SECONDARY']).pack(pady=(0, 20))
        
        try:
            conn = sqlite3.connect(DATABASE_NAME)
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT intervention, COUNT(*) as procedure_count,
                       SUM(CASE WHEN price != '' THEN CAST(price AS REAL) ELSE 0 END) as total_revenue
                FROM appointments 
                WHERE intervention != ''
                GROUP BY intervention
                ORDER BY procedure_count DESC
                LIMIT 10
            """)
            
            results = cursor.fetchall()
            
            # Create chart-like display
            chart_frame = Frame(self.display_frame, bg=COLORS['WHITE'])
            chart_frame.pack(fill="both", expand=True, pady=20)
            
            max_count = max([count for _, count, _ in results]) if results else 1
            
            for i, (procedure, count, revenue) in enumerate(results):
                row_frame = Frame(chart_frame, bg=COLORS['WHITE'])
                row_frame.pack(fill="x", pady=5)
                
                # Tip Lucrare name
                Label(row_frame, text=procedure, font=FONTS['SMALL'], 
                     bg=COLORS['WHITE'], width=20, anchor="w").pack(side="left", padx=5)
                
                # Bar representation
                bar_width = int((count / max_count) * 200)
                bar_frame = Frame(row_frame, bg=COLORS['SECONDARY'], height=20, width=bar_width)
                bar_frame.pack(side="left", padx=5)
                bar_frame.pack_propagate(False)
                
                # Count and revenue
                Label(row_frame, text=f"{count} times - ${revenue:.2f}", 
                     font=FONTS['SMALL'], bg=COLORS['WHITE']).pack(side="left", padx=10)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.display_frame, text=f"Error loading tip lucrare data: {e}", 
                  fg=COLORS['DANGER'], bg=COLORS['WHITE']).pack()
    
    def show_payment_status(self):
        """Show payment status report"""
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
            
            # Create payment status display with action buttons
            chart_frame = Frame(self.display_frame, bg=COLORS['WHITE'])
            chart_frame.pack(pady=20)
            
            colors = {"Yes": COLORS['SUCCESS'], "No": COLORS['DANGER']}
            
            for status, count, amount in results:
                status_frame = Frame(chart_frame, bg=COLORS['WHITE'])
                status_frame.pack(fill="x", pady=10)
                
                # Color indicator
                color_box = Frame(status_frame, bg=colors.get(status, "#95a5a6"), 
                                width=30, height=30)
                color_box.pack(side="left", padx=10)
                color_box.pack_propagate(False)
                
                # Status info
                info_frame = Frame(status_frame, bg=COLORS['WHITE'])
                info_frame.pack(side="left", fill="x", expand=True)
                
                Label(info_frame, text=f"Payment Status: {status}", 
                     font=FONTS['SUBHEADING'], bg=COLORS['WHITE'], anchor="w").pack(anchor="w")
                Label(info_frame, text=f"{count} appointments - ${amount:.2f}", 
                     font=FONTS['SMALL'], bg=COLORS['WHITE'], anchor="w").pack(anchor="w")
                
                # Action button
                btn_text = f"View All {'Paid' if status == 'Yes' else 'Unpaid'} Appointments"
                ttk.Button(status_frame, text=btn_text, 
                          command=lambda s=status: self.view_payment_appointments(s)).pack(side="right", padx=10)
            
            conn.close()
            
        except sqlite3.Error as e:
            Label(self.display_frame, text=f"Error loading payment data: {e}", 
                  fg=COLORS['DANGER'], bg=COLORS['WHITE']).pack()
    
    def view_payment_appointments(self, payment_status):
        """View appointments filtered by payment status"""
        self.controller.appointment_filter = f"payment_{payment_status}"
        self.controller.show_frame("AppointmentsFrame")