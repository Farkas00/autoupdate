"""
Procedure picker dialog component for selecting multiple medical procedures
"""

from tkinter import Toplevel, Frame, Label, Button, Listbox, Scrollbar, SINGLE, END
from models.procedure import MedicalProcedure


class ProcedurePickerDialog:
    def __init__(self, parent, selected_procedures=None):
        self.result = None
        self.selected_procedures = selected_procedures or []
        self.all_procedures = []
        
        self.dialog = Toplevel(parent)
        self.dialog.title("Select Medical Procedures")
        self.dialog.geometry("450x550")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()
        self.dialog.transient(parent)
        
        self.setup_ui()
        self.load_procedures()
        self.center_dialog(parent)
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main container
        main_frame = Frame(self.dialog, bg="white")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = Label(main_frame, text="Select Medical Procedures", 
                           font=("Arial", 14, "bold"), fg="#3498db", bg="white")
        title_label.pack(pady=(0, 15))
        
        # Instructions
        inst_label = Label(main_frame, text="Click to select/unselect procedures:", 
                          font=("Arial", 10), fg="#7f8c8d", bg="white")
        inst_label.pack(pady=(0, 10))
        
        # Listbox frame
        list_frame = Frame(main_frame, bg="white")
        list_frame.pack(fill="both", expand=True, pady=(0, 15))
        
        # Scrollbar
        scrollbar = Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        # Listbox
        self.listbox = Listbox(list_frame, selectmode=SINGLE, 
                              font=("Arial", 11), height=12,
                              yscrollcommand=scrollbar.set,
                              bg="white", fg="black",
                              selectbackground="#3498db",
                              selectforeground="white")
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        # Bind click event
        self.listbox.bind('<Button-1>', self.on_click)
        
        # Selection preview
        preview_frame = Frame(main_frame, bg="white")
        preview_frame.pack(fill="x", pady=(0, 15))
        
        Label(preview_frame, text="Selected:", font=("Arial", 10, "bold"), 
              bg="white", fg="black").pack(anchor="w")
        
        self.selection_label = Label(preview_frame, text="None selected", 
                                    font=("Arial", 10), fg="#7f8c8d", bg="white",
                                    wraplength=400, justify="left")
        self.selection_label.pack(anchor="w", pady=(5, 0))
        
        # Buttons frame
        btn_frame = Frame(main_frame, bg="white")
        btn_frame.pack(pady=(10, 0))
        
        # OK Button
        ok_btn = Button(btn_frame, text="OK", command=self.ok_clicked, 
                       width=12, font=("Arial", 10), bg="#27ae60", fg="white")
        ok_btn.pack(side="left", padx=5)
        
        # Cancel Button
        cancel_btn = Button(btn_frame, text="Cancel", command=self.cancel_clicked, 
                           width=12, font=("Arial", 10), bg="#e74c3c", fg="white")
        cancel_btn.pack(side="left", padx=5)
        
        # Clear Button
        clear_btn = Button(btn_frame, text="Clear All", command=self.clear_selection, 
                          width=12, font=("Arial", 10), bg="#95a5a6", fg="white")
        clear_btn.pack(side="left", padx=5)
    
    def center_dialog(self, parent):
        """Center the dialog on parent"""
        try:
            parent_x = parent.winfo_rootx()
            parent_y = parent.winfo_rooty()
            parent_width = parent.winfo_width()
            parent_height = parent.winfo_height()
            
            dialog_width = 450
            dialog_height = 550
            x = parent_x + (parent_width // 2) - (dialog_width // 2)
            y = parent_y + (parent_height // 2) - (dialog_height // 2)
            
            self.dialog.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
        except:
            pass  # If centering fails, just use default position
    
    def load_procedures(self):
        """Load medical procedures into listbox"""
        try:
            self.all_procedures = MedicalProcedure.get_names()
            
            for procedure in self.all_procedures:
                self.listbox.insert(END, procedure)
            
            self.update_display()
        except Exception as e:
            print(f"Error loading procedures: {e}")
            # Add a test item if database fails
            self.all_procedures = ["Test Procedure"]
            self.listbox.insert(END, "Test Procedure")
    
    def on_click(self, event):
        """Handle click on listbox item - toggle selection"""
        try:
            # Get the index of clicked item
            index = self.listbox.nearest(event.y)
            if index < 0 or index >= len(self.all_procedures):
                return
            
            procedure_name = self.all_procedures[index]
            
            # Toggle selection
            if procedure_name in self.selected_procedures:
                self.selected_procedures.remove(procedure_name)
            else:
                self.selected_procedures.append(procedure_name)
            
            self.update_display()
            
        except Exception as e:
            print(f"Error in on_click: {e}")
    
    def update_display(self):
        """Update the visual display"""
        # Clear current selection highlighting
        self.listbox.selection_clear(0, END)
        
        # Highlight selected procedures
        for i, procedure in enumerate(self.all_procedures):
            if procedure in self.selected_procedures:
                self.listbox.selection_set(i)
        
        # Update preview text
        if not self.selected_procedures:
            self.selection_label.config(text="None selected", fg="#7f8c8d")
        else:
            preview_text = ", ".join(self.selected_procedures)
            self.selection_label.config(text=preview_text, fg="#2c3e50")
    
    def clear_selection(self):
        """Clear all selections"""
        self.selected_procedures = []
        self.update_display()
    
    def ok_clicked(self):
        """Handle OK button click"""
        self.result = self.selected_procedures.copy()
        self.dialog.destroy()
    
    def cancel_clicked(self):
        """Handle cancel button click"""
        self.result = None
        self.dialog.destroy()