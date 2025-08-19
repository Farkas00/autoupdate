"""
Settings frame for the Dental Clinic Management System
"""

from tkinter import Frame, Label, LabelFrame, StringVar, messagebox, END
from tkinter import ttk
from models.procedure import MedicalProcedure
from utils.constants import COLORS, FONTS, PROCEDURE_COLORS


class SettingsFrame(Frame):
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
        
        # Settings content
        settings_container = Frame(main_container, bg=COLORS['WHITE'], padx=30, pady=30, relief="solid", bd=1)
        settings_container.pack(fill="both", expand=True)
        
        # Medical Procedures Management
        self._create_procedures_section(settings_container)
        
        # Message label
        self.message_label = Label(settings_container, text="", fg=COLORS['SUCCESS'], 
                                  bg=COLORS['WHITE'], font=FONTS['BODY'])
        self.message_label.pack(pady=10)
        
        # Initialize
        self.load_procedures()
    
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
        """Create medical procedures management section"""
        procedures_section = LabelFrame(parent, text="🦷 Medical Procedures Management", 
                                       font=FONTS['SUBHEADING'], bg=COLORS['WHITE'], padx=20, pady=20)
        procedures_section.pack(fill="both", expand=True, pady=(0, 20))
        
        # Add new procedure frame
        self._create_add_procedure_frame(procedures_section)
        
        # Current procedures list
        self._create_procedures_list(procedures_section)
    
    def _create_add_procedure_frame(self, parent):
        """Create add new procedure form"""
        add_frame = Frame(parent, bg=COLORS['WHITE'])
        add_frame.pack(fill="x", pady=(0, 20))
        
        Label(add_frame, text="Add New Procedure:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 5))
        
        input_frame = Frame(add_frame, bg=COLORS['WHITE'])
        input_frame.pack(fill="x")
        
        # Procedure name input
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
        ttk.Button(input_frame, text="➕ Add Procedure", 
                  command=self.add_procedure).pack(side="left", padx=10)
        
        # Initialize selection
        self.select_color(PROCEDURE_COLORS[0])
    
    def _create_procedures_list(self, parent):
        """Create current procedures list"""
        list_frame = Frame(parent, bg=COLORS['WHITE'])
        list_frame.pack(fill="both", expand=True)
        
        Label(list_frame, text="Current Procedures:", font=FONTS['BODY'], 
              bg=COLORS['WHITE']).pack(anchor="w", pady=(0, 10))
        
        # Procedures table
        procedures_table_frame = Frame(list_frame, bg=COLORS['WHITE'])
        procedures_table_frame.pack(fill="both", expand=True)
        
        columns = ("Name", "Color")
        self.procedures_tree = ttk.Treeview(procedures_table_frame, columns=columns, show="headings", 
                                           height=8, style="Modern.Treeview")
        
        self.procedures_tree.heading("Name", text="Procedure Name")
        self.procedures_tree.heading("Color", text="Color")
        self.procedures_tree.column("Name", width=200)
        self.procedures_tree.column("Color", width=100)
        
        proc_scrollbar = ttk.Scrollbar(procedures_table_frame, orient="vertical", command=self.procedures_tree.yview)
        self.procedures_tree.configure(yscrollcommand=proc_scrollbar.set)
        
        self.procedures_tree.pack(side="left", fill="both", expand=True)
        proc_scrollbar.pack(side="right", fill="y")
        
        # Delete button
        ttk.Button(list_frame, text="🗑️ Delete Selected Procedure", 
                  command=self.delete_procedure).pack(pady=10)
    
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
        """Add new medical procedure"""
        procedure_name = self.procedure_entry.get().strip()
        color = self.selected_color.get()
        
        if not procedure_name:
            self.message_label.config(text="❌ Please enter a procedure name", fg=COLORS['DANGER'])
            return
        
        if MedicalProcedure.create(procedure_name, color):
            self.procedure_entry.delete(0, END)
            self.select_color(PROCEDURE_COLORS[0])  # Reset to first color
            self.message_label.config(text="✅ Procedure added successfully!", fg=COLORS['SUCCESS'])
            self.load_procedures()
        else:
            self.message_label.config(text="❌ This procedure already exists", fg=COLORS['DANGER'])
    
    def delete_procedure(self):
        """Delete selected procedure"""
        selection = self.procedures_tree.selection()
        if not selection:
            self.message_label.config(text="❌ Please select a procedure to delete", fg=COLORS['DANGER'])
            return
        
        procedure_name = self.procedures_tree.item(selection[0], 'values')[0]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{procedure_name}'?"):
            if MedicalProcedure.delete(procedure_name):
                self.message_label.config(text="✅ Procedure deleted successfully!", fg=COLORS['SUCCESS'])
                self.load_procedures()
            else:
                self.message_label.config(text="❌ Failed to delete procedure", fg=COLORS['DANGER'])
    
    def load_procedures(self):
        """Load and display current procedures"""
        # Clear existing data
        for item in self.procedures_tree.get_children():
            self.procedures_tree.delete(item)
        
        procedures = MedicalProcedure.get_all()
        
        for name, color in procedures:
            item_id = self.procedures_tree.insert("", "end", values=(name, color))
            # Color the row background
            self.procedures_tree.tag_configure(f"color_{name}", background=color)
            self.procedures_tree.item(item_id, tags=(f"color_{name}",))
    
    def clear_messages(self):
        """Clear message when switching frames"""
        self.message_label.config(text="")