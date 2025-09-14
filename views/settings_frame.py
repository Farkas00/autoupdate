"""
Settings frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label, LabelFrame, StringVar, messagebox, END, Canvas
from tkinter import ttk
from models.procedure import MedicalProcedure
from models.color import Color
from models.doctor import Doctor
from models.centre import MedicalCentre
from utils.constants import COLORS, FONTS, PROCEDURE_COLORS


class SettingsFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the user interface with scrollable content"""
        # Main container
        main_container = Frame(self, bg=COLORS['LIGHT'])
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header (fixed at top)
        self._create_header(main_container)
        
        # Create scrollable frame for settings content
        canvas = Canvas(main_container, bg=COLORS['LIGHT'])
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        scrollable_frame = Frame(canvas, bg=COLORS['LIGHT'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Settings content in scrollable frame
        settings_container = Frame(scrollable_frame, bg=COLORS['WHITE'], padx=30, pady=30, relief="solid", bd=1)
        settings_container.pack(fill="both", expand=True)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(settings_container)
        notebook.pack(fill="both", expand=True)
        
        # Tip Lucrare tab
        procedures_tab = Frame(notebook, bg=COLORS['WHITE'])
        notebook.add(procedures_tab, text="🦷 Tip Lucrare")
        self._create_procedures_section(procedures_tab)

        # Culori tab
        colors_tab = Frame(notebook, bg=COLORS['WHITE'])
        notebook.add(colors_tab, text="🎨 Culori")
        self._create_colors_section(colors_tab)
        
        # Doctors tab
        doctors_tab = Frame(notebook, bg=COLORS['WHITE'])
        notebook.add(doctors_tab, text="👨‍⚕️ Referral Doctors")
        self._create_doctors_section(doctors_tab)
        
        # Medical Centres tab
        centres_tab = Frame(notebook, bg=COLORS['WHITE'])
        notebook.add(centres_tab, text="🏥 Medical Centres")
        self._create_centres_section(centres_tab)
        
        # Message label
        self.message_label = Label(settings_container, text="", fg=COLORS['SUCCESS'], 
                                  bg=COLORS['WHITE'], font=FONTS['BODY'])
        self.message_label.pack(pady=10)
        
        # Bind mousewheel to canvas for scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", on_mousewheel)
        
        # Initialize
        self.load_procedures()
        self.load_colors()
        self.load_doctors()
        self.load_centres()
    
    def _create_header(self, parent):
        """Create the header section"""
        header_frame = Frame(parent, bg=COLORS['SECONDARY'], height=60)
        header_frame.pack(fill="x", pady=(0, 30))
        header_frame.pack_propagate(False)
        
        header_content = Frame(header_frame, bg=COLORS['SECONDARY'])
        header_content.pack(expand=True, fill="both")
        
        Label(header_content, text="⚙️ Settings", 
              font=FONTS['TITLE'], bg=COLORS['SECONDARY'], fg=COLORS['WHITE']).pack(side="left", padx=20, pady=15)
        
        ttk.Button(header_content, text="🔙 Back to Dashboard", 
                  command=lambda: self.controller.show_frame("DashboardFrame")).pack(side="right", padx=20, pady=10)
    
    def _create_procedures_section(self, parent):
        """Create tip lucrare management section"""
        procedures_section = LabelFrame(parent, text="🦷 Tip Lucrare Management", 
                                       font=FONTS['SUBHEADING'], bg=COLORS['WHITE'], padx=20, pady=20)
        procedures_section.pack(fill="both", expand=True, pady=(0, 20))
        
        # Add new tip lucrare frame
        self._create_add_procedure_frame(procedures_section)
        
        # Current tip lucrare list
        self._create_procedures_list(procedures_section)

    def _create_colors_section(self, parent):
        """Create colors management section"""
        colors_section = LabelFrame(parent, text="🎨 Colors Management", 
                                   font=FONTS['SUBHEADING'], bg=COLORS['WHITE'], padx=20, pady=20)
        colors_section.pack(fill="both", expand=True, pady=(0, 20))
        
        # Add new color frame
        self._create_add_color_frame(colors_section)
        
        # Current colors list
        self._create_colors_list(colors_section)
    
    def _create_add_procedure_frame(self, parent):
        """Create add new tip lucrare form"""
        add_frame = Frame(parent, bg=COLORS['WHITE'])
        add_frame.pack(fill="x", pady=(0, 20))
        
        Label(add_frame, text="Add New Tip Lucrare:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 5))
        
        input_frame = Frame(add_frame, bg=COLORS['WHITE'])
        input_frame.pack(fill="x")
        
        # Tip Lucrare name input
        Label(input_frame, text="Name:", font=FONTS['SMALL'], bg=COLORS['WHITE']).pack(side="left", padx=(0, 5))
        self.procedure_entry = ttk.Entry(input_frame, width=25, font=FONTS['SMALL'])
        self.procedure_entry.pack(side="left", padx=(0, 20))
        
        # Color selection with visual swatches
        Label(input_frame, text="Color:", font=FONTS['SMALL'], bg=COLORS['WHITE']).pack(side="left", padx=(0, 5))
        
        # Create color picker frame
        color_picker_frame = Frame(input_frame, bg=COLORS['WHITE'])
        color_picker_frame.pack(side="left", padx=(0, 20))
        
        self.selected_color = StringVar(value=PROCEDURE_COLORS[0])
        self.color_buttons = {}
        
        # Create clickable color swatches in a grid
        for i, color in enumerate(PROCEDURE_COLORS):
            row = i // 5  # 5 colors per row
            col = i % 5
            
            color_btn = Frame(color_picker_frame, bg=color, width=25, height=25, 
                            relief="raised", bd=2, cursor="hand2")
            color_btn.grid(row=row, column=col, padx=2, pady=2)
            color_btn.pack_propagate(False)
            
            # Bind click event
            color_btn.bind("<Button-1>", lambda e, c=color: self.select_color(c))
            self.color_buttons[color] = color_btn
        
        # Selected color display
        selected_frame = Frame(input_frame, bg=COLORS['WHITE'])
        selected_frame.pack(side="left", padx=(0, 20))
        
        Label(selected_frame, text="Selected:", font=FONTS['SMALL'], bg=COLORS['WHITE']).pack()
        self.selected_color_display = Frame(selected_frame, width=40, height=30, 
                                          relief="solid", bd=2)
        self.selected_color_display.pack()
        self.selected_color_display.pack_propagate(False)
        
        # Add button
        ttk.Button(input_frame, text="➕ Add Tip Lucrare", 
                  command=self.add_procedure).pack(side="left", padx=10)
        
        # Initialize selection
        self.select_color(PROCEDURE_COLORS[0])
    
    def _create_add_color_frame(self, parent):
        """Create add new color form"""
        add_frame = Frame(parent, bg=COLORS['WHITE'])
        add_frame.pack(fill="x", pady=(0, 20))
        
        Label(add_frame, text="Add New Color:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 15))
        
        # Centered input frame
        input_container = Frame(add_frame, bg=COLORS['WHITE'])
        input_container.pack()
        
        input_frame = Frame(input_container, bg=COLORS['WHITE'])
        input_frame.pack()
        
        # Color name input
        Label(input_frame, text="Color Name:", font=FONTS['SMALL'], bg=COLORS['WHITE']).pack(side="left", padx=(0, 10))
        self.color_entry = ttk.Entry(input_frame, width=30, font=FONTS['SMALL'])
        self.color_entry.pack(side="left", padx=(0, 20))
        
        # Add button
        ttk.Button(input_frame, text="+ Add Color", 
                  command=self.add_color).pack(side="left")
    
    def _create_add_doctor_frame(self, parent):
        """Create add new doctor form"""
        add_frame = Frame(parent, bg=COLORS['WHITE'])
        add_frame.pack(fill="x", pady=(0, 20))
        
        Label(add_frame, text="Add New Referral Doctor:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 15))
        
        # Centered input frame
        input_container = Frame(add_frame, bg=COLORS['WHITE'])
        input_container.pack()
        
        input_frame = Frame(input_container, bg=COLORS['WHITE'])
        input_frame.pack()
        
        # Doctor name input
        Label(input_frame, text="Name:", font=FONTS['SMALL'], bg=COLORS['WHITE']).pack(side="left", padx=(0, 10))
        self.doctor_entry = ttk.Entry(input_frame, width=35, font=FONTS['SMALL'])
        self.doctor_entry.pack(side="left", padx=(0, 20))
        
        # Add button
        ttk.Button(input_frame, text="+ Add Doctor", 
                  command=self.add_doctor).pack(side="left")
    
    def _create_add_centre_frame(self, parent):
        """Create add new centre form"""
        add_frame = Frame(parent, bg=COLORS['WHITE'])
        add_frame.pack(fill="x", pady=(0, 20))
        
        Label(add_frame, text="Add New Medical Centre:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 15))
        
        # Centered input frame
        input_container = Frame(add_frame, bg=COLORS['WHITE'])
        input_container.pack()
        
        input_frame = Frame(input_container, bg=COLORS['WHITE'])
        input_frame.pack()
        
        # Centre name input
        Label(input_frame, text="Name:", font=FONTS['SMALL'], bg=COLORS['WHITE']).pack(side="left", padx=(0, 10))
        self.centre_entry = ttk.Entry(input_frame, width=35, font=FONTS['SMALL'])
        self.centre_entry.pack(side="left", padx=(0, 20))
        
        # Add button
        ttk.Button(input_frame, text="+ Add Centre", 
                  command=self.add_centre).pack(side="left")
    
    def _create_colors_list(self, parent):
        """Create current colors list"""
        list_frame = Frame(parent, bg=COLORS['WHITE'])
        list_frame.pack(fill="both", expand=True)
        
        Label(list_frame, text="Current Colors:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 10))
        
        # Colors table
        colors_table_frame = Frame(list_frame, bg=COLORS['WHITE'])
        colors_table_frame.pack(fill="both", expand=True)
        
        columns = ("Color Name",)
        self.colors_tree = ttk.Treeview(colors_table_frame, columns=columns, show="headings", 
                                       height=6, style="Modern.Treeview")  # Reduced height
        
        self.colors_tree.heading("Color Name", text="Color Name")
        self.colors_tree.column("Color Name", width=200)
        
        color_scrollbar = ttk.Scrollbar(colors_table_frame, orient="vertical", command=self.colors_tree.yview)
        self.colors_tree.configure(yscrollcommand=color_scrollbar.set)
        
        self.colors_tree.pack(side="left", fill="both", expand=True)
        color_scrollbar.pack(side="right", fill="y")
        
        # Delete button
        ttk.Button(list_frame, text="🗑️ Delete Selected Color", 
                  command=self.delete_color).pack(pady=10)
    
    def _create_procedures_list(self, parent):
        """Create current tip lucrare list"""
        list_frame = Frame(parent, bg=COLORS['WHITE'])
        list_frame.pack(fill="both", expand=True)
        
        Label(list_frame, text="Current Tip Lucrare:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 10))
        
        # Tip Lucrare table
        procedures_table_frame = Frame(list_frame, bg=COLORS['WHITE'])
        procedures_table_frame.pack(fill="both", expand=True)
        
        columns = ("Name", "Color")
        self.procedures_tree = ttk.Treeview(procedures_table_frame, columns=columns, show="headings", 
                                           height=6, style="Modern.Treeview")  # Reduced height
        
        self.procedures_tree.heading("Name", text="Tip Lucrare Name")
        self.procedures_tree.heading("Color", text="Color")
        self.procedures_tree.column("Name", width=200)
        self.procedures_tree.column("Color", width=100)
        
        proc_scrollbar = ttk.Scrollbar(procedures_table_frame, orient="vertical", command=self.procedures_tree.yview)
        self.procedures_tree.configure(yscrollcommand=proc_scrollbar.set)
        
        self.procedures_tree.pack(side="left", fill="both", expand=True)
        proc_scrollbar.pack(side="right", fill="y")
        
        # Delete button
        ttk.Button(list_frame, text="🗑️ Delete Selected Tip Lucrare", 
                  command=self.delete_procedure).pack(pady=10)
    
    def _create_doctors_section(self, parent):
        """Create doctors management section"""
        doctors_section = LabelFrame(parent, text="👨‍⚕️ Referral Doctors Management", 
                                    font=FONTS['SUBHEADING'], bg=COLORS['WHITE'], padx=20, pady=20)
        doctors_section.pack(fill="both", expand=True, pady=(0, 20))
        
        # Add new doctor frame
        self._create_add_doctor_frame(doctors_section)
        
        # Current doctors list
        self._create_doctors_list(doctors_section)
    
    def _create_add_doctor_frame(self, parent):
        """Create add new doctor form"""
        add_frame = Frame(parent, bg=COLORS['WHITE'])
        add_frame.pack(fill="x", pady=(0, 20))
        
        Label(add_frame, text="Add New Referral Doctor:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 5))
        
        input_frame = Frame(add_frame, bg=COLORS['WHITE'])
        input_frame.pack(fill="x")
        
        # Doctor name input
        Label(input_frame, text="Name:", font=FONTS['SMALL'], bg=COLORS['WHITE']).pack(side="left", padx=(0, 5))
        self.doctor_entry = ttk.Entry(input_frame, width=30, font=FONTS['SMALL'])
        self.doctor_entry.pack(side="left", padx=(0, 20))
        
        # Add button
        ttk.Button(input_frame, text="➕ Add Doctor", 
                  command=self.add_doctor).pack(side="left", padx=10)
    
    def _create_doctors_list(self, parent):
        """Create current doctors list"""
        list_frame = Frame(parent, bg=COLORS['WHITE'])
        list_frame.pack(fill="both", expand=True)
        
        Label(list_frame, text="Current Referral Doctors:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 10))
        
        # Doctors table
        doctors_table_frame = Frame(list_frame, bg=COLORS['WHITE'])
        doctors_table_frame.pack(fill="both", expand=True)
        
        columns = ("Name",)
        self.doctors_tree = ttk.Treeview(doctors_table_frame, columns=columns, show="headings", 
                                        height=6, style="Modern.Treeview")  # Reduced height
        
        self.doctors_tree.heading("Name", text="Doctor Name")
        self.doctors_tree.column("Name", width=300)
        
        doc_scrollbar = ttk.Scrollbar(doctors_table_frame, orient="vertical", command=self.doctors_tree.yview)
        self.doctors_tree.configure(yscrollcommand=doc_scrollbar.set)
        
        self.doctors_tree.pack(side="left", fill="both", expand=True)
        doc_scrollbar.pack(side="right", fill="y")
        
        # Delete button
        ttk.Button(list_frame, text="🗑️ Delete Selected Doctor", 
                  command=self.delete_doctor).pack(pady=10)
    
    def _create_centres_section(self, parent):
        """Create medical centres management section"""
        centres_section = LabelFrame(parent, text="🏥 Medical Centres Management", 
                                    font=FONTS['SUBHEADING'], bg=COLORS['WHITE'], padx=20, pady=20)
        centres_section.pack(fill="both", expand=True, pady=(0, 20))
        
        # Add new centre frame
        self._create_add_centre_frame(centres_section)
        
        # Current centres list
        self._create_centres_list(centres_section)
    
    def _create_add_centre_frame(self, parent):
        """Create add new centre form"""
        add_frame = Frame(parent, bg=COLORS['WHITE'])
        add_frame.pack(fill="x", pady=(0, 20))
        
        Label(add_frame, text="Add New Medical Centre:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 5))
        
        input_frame = Frame(add_frame, bg=COLORS['WHITE'])
        input_frame.pack(fill="x")
        
        # Centre name input
        Label(input_frame, text="Name:", font=FONTS['SMALL'], bg=COLORS['WHITE']).pack(side="left", padx=(0, 5))
        self.centre_entry = ttk.Entry(input_frame, width=30, font=FONTS['SMALL'])
        self.centre_entry.pack(side="left", padx=(0, 20))
        
        # Add button
        ttk.Button(input_frame, text="➕ Add Centre", 
                  command=self.add_centre).pack(side="left", padx=10)
    
    def _create_centres_list(self, parent):
        """Create current centres list"""
        list_frame = Frame(parent, bg=COLORS['WHITE'])
        list_frame.pack(fill="both", expand=True)
        
        Label(list_frame, text="Current Medical Centres:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 10))
        
        # Centres table
        centres_table_frame = Frame(list_frame, bg=COLORS['WHITE'])
        centres_table_frame.pack(fill="both", expand=True)
        
        columns = ("Name",)
        self.centres_tree = ttk.Treeview(centres_table_frame, columns=columns, show="headings", 
                                        height=6, style="Modern.Treeview")  # Reduced height
        
        self.centres_tree.heading("Name", text="Centre Name")
        self.centres_tree.column("Name", width=300)
        
        centre_scrollbar = ttk.Scrollbar(centres_table_frame, orient="vertical", command=self.centres_tree.yview)
        self.centres_tree.configure(yscrollcommand=centre_scrollbar.set)
        
        self.centres_tree.pack(side="left", fill="both", expand=True)
        centre_scrollbar.pack(side="right", fill="y")
        
        # Delete button
        ttk.Button(list_frame, text="🗑️ Delete Selected Centre", 
                  command=self.delete_centre).pack(pady=10)
    
    def select_color(self, color):
        """Handle color selection"""
        # Reset all color buttons to normal state
        for btn_color, btn in self.color_buttons.items():
            btn.config(relief="raised", bd=2)
        
        # Highlight selected color button
        if color in self.color_buttons:
            self.color_buttons[color].config(relief="sunken", bd=3)
        
        # Update selected color
        self.selected_color.set(color)
        self.selected_color_display.config(bg=color)
    
    def add_procedure(self):
        """Add new tip lucrare"""
        procedure_name = self.procedure_entry.get().strip()
        color = self.selected_color.get()
        
        if not procedure_name:
            self.message_label.config(text="❌ Please enter a tip lucrare name", fg=COLORS['DANGER'])
            return
        
        if MedicalProcedure.create(procedure_name, color):
            self.procedure_entry.delete(0, END)
            self.select_color(PROCEDURE_COLORS[0])  # Reset to first color
            self.message_label.config(text="✅ Tip Lucrare added successfully!", fg=COLORS['SUCCESS'])
            self.load_procedures()
        else:
            self.message_label.config(text="❌ This tip lucrare already exists", fg=COLORS['DANGER'])
    
    def add_color(self):
        """Add new color"""
        color_name = self.color_entry.get().strip()
        
        if not color_name:
            self.message_label.config(text="❌ Please enter a color name", fg=COLORS['DANGER'])
            return
        
        if Color.create(color_name):
            self.color_entry.delete(0, END)
            self.message_label.config(text="✅ Color added successfully!", fg=COLORS['SUCCESS'])
            self.load_colors()
        else:
            self.message_label.config(text="❌ This color already exists", fg=COLORS['DANGER'])
    
    def delete_procedure(self):
        """Delete selected tip lucrare"""
        selection = self.procedures_tree.selection()
        if not selection:
            self.message_label.config(text="❌ Please select a tip lucrare to delete", fg=COLORS['DANGER'])
            return
        
        procedure_name = self.procedures_tree.item(selection[0], 'values')[0]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{procedure_name}'?"):
            if MedicalProcedure.delete(procedure_name):
                self.message_label.config(text="✅ Tip Lucrare deleted successfully!", fg=COLORS['SUCCESS'])
                self.load_procedures()
            else:
                self.message_label.config(text="❌ Failed to delete tip lucrare", fg=COLORS['DANGER'])
    
    def delete_color(self):
        """Delete selected color"""
        selection = self.colors_tree.selection()
        if not selection:
            self.message_label.config(text="❌ Please select a color to delete", fg=COLORS['DANGER'])
            return
        
        color_name = self.colors_tree.item(selection[0], 'values')[0]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete color '{color_name}'?"):
            if Color.delete(color_name):
                self.message_label.config(text="✅ Color deleted successfully!", fg=COLORS['SUCCESS'])
                self.load_colors()
            else:
                self.message_label.config(text="❌ Failed to delete color", fg=COLORS['DANGER'])
    
    def add_doctor(self):
        """Add new referral doctor"""
        doctor_name = self.doctor_entry.get().strip()
        
        if not doctor_name:
            self.message_label.config(text="❌ Please enter a doctor name", fg=COLORS['DANGER'])
            return
        
        if Doctor.create(doctor_name):
            self.doctor_entry.delete(0, END)
            self.message_label.config(text="✅ Doctor added successfully!", fg=COLORS['SUCCESS'])
            self.load_doctors()
        else:
            self.message_label.config(text="❌ This doctor already exists", fg=COLORS['DANGER'])
    
    def delete_doctor(self):
        """Delete selected doctor"""
        selection = self.doctors_tree.selection()
        if not selection:
            self.message_label.config(text="❌ Please select a doctor to delete", fg=COLORS['DANGER'])
            return
        
        doctor_name = self.doctors_tree.item(selection[0], 'values')[0]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{doctor_name}'?"):
            if Doctor.delete(doctor_name):
                self.message_label.config(text="✅ Doctor deleted successfully!", fg=COLORS['SUCCESS'])
                self.load_doctors()
            else:
                self.message_label.config(text="❌ Failed to delete doctor", fg=COLORS['DANGER'])
    
    def add_centre(self):
        """Add new medical centre"""
        centre_name = self.centre_entry.get().strip()
        
        if not centre_name:
            self.message_label.config(text="❌ Please enter a centre name", fg=COLORS['DANGER'])
            return
        
        if MedicalCentre.create(centre_name):
            self.centre_entry.delete(0, END)
            self.message_label.config(text="✅ Centre added successfully!", fg=COLORS['SUCCESS'])
            self.load_centres()
        else:
            self.message_label.config(text="❌ This centre already exists", fg=COLORS['DANGER'])
    
    def delete_centre(self):
        """Delete selected centre"""
        selection = self.centres_tree.selection()
        if not selection:
            self.message_label.config(text="❌ Please select a centre to delete", fg=COLORS['DANGER'])
            return
        
        centre_name = self.centres_tree.item(selection[0], 'values')[0]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{centre_name}'?"):
            if MedicalCentre.delete(centre_name):
                self.message_label.config(text="✅ Centre deleted successfully!", fg=COLORS['SUCCESS'])
                self.load_centres()
            else:
                self.message_label.config(text="❌ Failed to delete centre", fg=COLORS['DANGER'])
    
    def load_procedures(self):
        """Load and display current tip lucrare"""
        # Clear existing data
        for item in self.procedures_tree.get_children():
            self.procedures_tree.delete(item)
        
        procedures = MedicalProcedure.get_all()
        
        for name, color in procedures:
            item_id = self.procedures_tree.insert("", "end", values=(name, color))
            # Color the row background
            self.procedures_tree.tag_configure(f"color_{name}", background=color)
            self.procedures_tree.item(item_id, tags=(f"color_{name}",))
    
    def load_colors(self):
        """Load and display current colors"""
        # Clear existing data
        for item in self.colors_tree.get_children():
            self.colors_tree.delete(item)
        
        colors = Color.get_all()
        
        for (color_name,) in colors:
            self.colors_tree.insert("", "end", values=(color_name,))
    
    def load_doctors(self):
        """Load and display current doctors"""
        # Clear existing data
        for item in self.doctors_tree.get_children():
            self.doctors_tree.delete(item)
        
        doctors = Doctor.get_all()
        
        for (name,) in doctors:
            self.doctors_tree.insert("", "end", values=(name,))
    
    def load_centres(self):
        """Load and display current centres"""
        # Clear existing data
        for item in self.centres_tree.get_children():
            self.centres_tree.delete(item)
        
        centres = MedicalCentre.get_all()
        
        for (name,) in centres:
            self.centres_tree.insert("", "end", values=(name,))
    
    def clear_messages(self):
        """Clear message when switching frames"""
        self.message_label.config(text="")