from tkinter import Frame, Label, Menu, messagebox, Toplevel, Text, simpledialog, filedialog, StringVar
from tkinter import ttk
import os
import shutil
from datetime import datetime
from models.appointment import Appointment
from models.procedure import MedicalProcedure
from models.doctor import Doctor
from utils.constants import COLORS, FONTS


class BackupFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        self.selected_path = ""
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the user interface"""
        # Main container with padding
        main_container = Frame(self, bg=COLORS['LIGHT'])
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        self._create_header(main_container)
        
        # Backup section
        self._create_backup_section(main_container)
    
    def _create_header(self, parent):
        # Create header frame
        header_frame = Frame(parent, bg=COLORS['LIGHT'])
        header_frame.pack(fill="x", pady=(0, 20))
        
        # Create button frame for back button
        btn_frame = Frame(header_frame, bg=COLORS['LIGHT'])
        btn_frame.pack(side="left")
        
        # Back button logic - will be updated dynamically
        self.back_button = ttk.Button(btn_frame, text="🔙 Back", command=self.go_back)
        self.back_button.pack(side="left", padx=5)
        
        # Title
        title_label = Label(header_frame, text="Database Backup", 
                           font=FONTS.get('TITLE', ('Arial', 18, 'bold')), 
                           bg=COLORS['LIGHT'], fg=COLORS.get('DARK', 'black'))
        title_label.pack(side="left", padx=(20, 0))
    
    def _create_backup_section(self, parent):
        # Main backup container
        backup_frame = Frame(parent, bg=COLORS['LIGHT'], relief="ridge", bd=2)
        backup_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Title for backup section
        backup_title = Label(backup_frame, text="Create Database Backup", 
                            font=FONTS.get('SUBTITLE', ('Arial', 14, 'bold')),
                            bg=COLORS['LIGHT'], fg=COLORS.get('DARK', 'black'))
        backup_title.pack(pady=(15, 10))
        
        # Description
        desc_text = ("Select a destination folder to save your database backup.\n"
                    "This will copy the complete dental_clinic.db file to your chosen location.")
        desc_label = Label(backup_frame, text=desc_text, font=FONTS.get('TEXT', ('Arial', 10)),
                          bg=COLORS['LIGHT'], fg=COLORS.get('DARK', 'black'), justify="center")
        desc_label.pack(pady=(0, 20))
        
        # Path selection frame
        path_frame = Frame(backup_frame, bg=COLORS['LIGHT'])
        path_frame.pack(fill="x", padx=20, pady=10)
        
        # Selected path display
        Label(path_frame, text="Selected Path:", font=FONTS.get('TEXT', ('Arial', 10, 'bold')),
              bg=COLORS['LIGHT'], fg=COLORS.get('DARK', 'black')).pack(anchor="w")
        
        self.path_var = StringVar(value="No path selected")
        self.path_label = Label(path_frame, textvariable=self.path_var, 
                               font=FONTS.get('TEXT', ('Arial', 9)),
                               bg=COLORS['LIGHT'], fg=COLORS.get('PRIMARY', 'blue'),
                               wraplength=500, justify="left")
        self.path_label.pack(anchor="w", pady=(5, 15))
        
        # Buttons frame
        buttons_frame = Frame(backup_frame, bg=COLORS['LIGHT'])
        buttons_frame.pack(pady=20)
        
        # Select path button
        self.select_btn = ttk.Button(buttons_frame, text="📁 Select Backup Location", 
                                    command=self.select_backup_path)
        self.select_btn.pack(side="left", padx=(0, 15))
        
        # Backup button
        self.backup_btn = ttk.Button(buttons_frame, text="💾 Create Backup", 
                                    command=self.create_backup, state="disabled")
        self.backup_btn.pack(side="left")
        
        # Status frame
        status_frame = Frame(backup_frame, bg=COLORS['LIGHT'])
        status_frame.pack(fill="x", padx=20, pady=(20, 15))
        
        self.status_var = StringVar(value="Ready to backup")
        self.status_label = Label(status_frame, textvariable=self.status_var,
                                 font=FONTS.get('TEXT', ('Arial', 9, 'italic')),
                                 bg=COLORS['LIGHT'], fg=COLORS.get('SECONDARY', 'gray'))
        self.status_label.pack()
    
    def select_backup_path(self):
        """Open file dialog to select backup destination"""
        selected_dir = filedialog.askdirectory(
            title="Select Backup Destination Folder",
            mustexist=True
        )
        
        if selected_dir:
            self.selected_path = selected_dir
            self.path_var.set(selected_dir)
            self.backup_btn.config(state="normal")
            self.status_var.set("Path selected. Ready to create backup.")
        else:
            self.status_var.set("No path selected.")
    
    def create_backup(self):
        """Create backup of the database"""
        if not self.selected_path:
            messagebox.showerror("Error", "Please select a backup destination first.")
            return
        
        try:
            # Get the current database path (adjust this to your actual database path)
            db_source = "dental_clinic.db"  # Adjust this path if needed
            
            # Check if source database exists
            if not os.path.exists(db_source):
                messagebox.showerror("Error", f"Database file '{db_source}' not found!")
                return
            
            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"dental_clinic_backup_{timestamp}.db"
            backup_destination = os.path.join(self.selected_path, backup_filename)
            
            # Update status
            self.status_var.set("Creating backup...")
            self.update()  # Force GUI update
            
            # Copy the database file
            shutil.copy2(db_source, backup_destination)
            
            # Success message
            self.status_var.set(f"Backup created successfully: {backup_filename}")
            messagebox.showinfo("Success", 
                              f"Database backup created successfully!\n\n"
                              f"Location: {backup_destination}\n\n"
                              f"File size: {self._get_file_size(backup_destination)}")
            
        except PermissionError:
            messagebox.showerror("Error", 
                               "Permission denied. Please check if you have write access to the selected folder.")
            self.status_var.set("Backup failed: Permission denied")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create backup:\n{str(e)}")
            self.status_var.set("Backup failed")
    
    def _get_file_size(self, filepath):
        """Get human-readable file size"""
        try:
            size_bytes = os.path.getsize(filepath)
            if size_bytes < 1024:
                return f"{size_bytes} bytes"
            elif size_bytes < 1024 * 1024:
                return f"{size_bytes / 1024:.1f} KB"
            else:
                return f"{size_bytes / (1024 * 1024):.1f} MB"
        except:
            return "Unknown size"
    
    def go_back(self):
        """Handle back button click"""
        # Navigate back to previous frame - adjust this based on your app structure
        self.controller.show_frame("DashboardFrame")  # or whatever your main frame is called