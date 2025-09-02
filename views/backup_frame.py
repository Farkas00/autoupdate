from tkinter import Frame, Label, messagebox, filedialog, StringVar
from tkinter import ttk
import os
import shutil
import threading
from datetime import datetime
from utils.constants import COLORS, FONTS

# Import Google Drive backup if available
try:
    from utils.gdrive_backup import GoogleDriveBackup
    GDRIVE_AVAILABLE = True
except ImportError:
    GDRIVE_AVAILABLE = False


class BackupFrame(Frame):
    def __init__(self, parent, controller):
        Frame.__init__(self, parent, bg=COLORS['LIGHT'])
        self.controller = controller
        self.selected_path = ""
        self.backup_history = []
        
        # Initialize Google Drive backup if available
        if GDRIVE_AVAILABLE:
            self.gdrive_backup = GoogleDriveBackup()
        else:
            self.gdrive_backup = None
        
        self._setup_ui()
        self._load_backup_history()
        
        # Load previously saved backup path
        self._load_saved_path()
    
    def _setup_ui(self):
        """Setup the user interface"""
        main_container = Frame(self, bg=COLORS['LIGHT'])
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header
        self._create_header(main_container)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_container)
        notebook.pack(fill="both", expand=True, pady=(0, 10))
        
        # Local backup tab
        local_tab = Frame(notebook, bg=COLORS['LIGHT'])
        notebook.add(local_tab, text="💾 Local Backup")
        self._create_local_backup_section(local_tab)
        
        # Google Drive tab (only if available)
        if GDRIVE_AVAILABLE and self.gdrive_backup.available:
            gdrive_tab = Frame(notebook, bg=COLORS['LIGHT'])
            notebook.add(gdrive_tab, text="☁️ Google Drive Backup")
            self._create_gdrive_backup_section(gdrive_tab)
        
        # Backup management tab
        manage_tab = Frame(notebook, bg=COLORS['LIGHT'])
        notebook.add(manage_tab, text="📋 Manage Backups")
        self._create_manage_section(manage_tab)
    
    def _create_header(self, parent):
        header_frame = Frame(parent, bg=COLORS['PRIMARY'], height=60)
        header_frame.pack(fill="x", pady=(0, 20))
        header_frame.pack_propagate(False)
        
        header_content = Frame(header_frame, bg=COLORS['PRIMARY'])
        header_content.pack(expand=True, fill="both")
        
        Label(header_content, text="💾 Database Backup & Restore", 
              font=FONTS.get('TITLE', ('Arial', 18, 'bold')), 
              bg=COLORS['PRIMARY'], fg=COLORS['WHITE']).pack(side="left", padx=20, pady=15)
        
        self.back_button = ttk.Button(header_content, text="🔙 Back", command=self.go_back)
        self.back_button.pack(side="right", padx=20, pady=10)
    
    def _create_local_backup_section(self, parent):
        backup_frame = Frame(parent, bg=COLORS['WHITE'], relief="ridge", bd=2, padx=20, pady=20)
        backup_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        backup_title = Label(backup_frame, text="Create Local Database Backup", 
                            font=FONTS.get('SUBTITLE', ('Arial', 14, 'bold')),
                            bg=COLORS['WHITE'], fg=COLORS.get('DARK', 'black'))
        backup_title.pack(pady=(0, 10))
        
        desc_text = ("Select a destination folder to save your database backup.\n"
                    "This will copy the complete dental_clinic.db file to your chosen location.")
        desc_label = Label(backup_frame, text=desc_text, font=FONTS.get('TEXT', ('Arial', 10)),
                          bg=COLORS['WHITE'], fg=COLORS.get('DARK', 'black'), justify="center")
        desc_label.pack(pady=(0, 20))
        
        # Path selection frame
        path_frame = Frame(backup_frame, bg=COLORS['WHITE'])
        path_frame.pack(fill="x", pady=10)
        
        Label(path_frame, text="Selected Path:", font=FONTS.get('TEXT', ('Arial', 10, 'bold')),
              bg=COLORS['WHITE'], fg=COLORS.get('DARK', 'black')).pack(anchor="w")
        
        self.path_var = StringVar(value="No path selected")
        self.path_label = Label(path_frame, textvariable=self.path_var, 
                               font=FONTS.get('TEXT', ('Arial', 9)),
                               bg=COLORS['WHITE'], fg=COLORS.get('PRIMARY', 'blue'),
                               wraplength=500, justify="left")
        self.path_label.pack(anchor="w", pady=(5, 15))
        
        # Buttons frame
        buttons_frame = Frame(backup_frame, bg=COLORS['WHITE'])
        buttons_frame.pack(pady=10)
        
        self.select_btn = ttk.Button(buttons_frame, text="📁 Select Backup Location", 
                                    command=self.select_backup_path)
        self.select_btn.pack(side="left", padx=(0, 15))
        
        self.backup_btn = ttk.Button(buttons_frame, text="💾 Create Local Backup", 
                                    command=self.create_local_backup, state="disabled")
        self.backup_btn.pack(side="left")
        
        # Status frame
        status_frame = Frame(backup_frame, bg=COLORS['WHITE'])
        status_frame.pack(fill="x", pady=(20, 0))
        
        self.status_var = StringVar(value="Ready to backup")
        self.status_label = Label(status_frame, textvariable=self.status_var,
                                 font=FONTS.get('TEXT', ('Arial', 9, 'italic')),
                                 bg=COLORS['WHITE'], fg=COLORS.get('SECONDARY', 'gray'))
        self.status_label.pack()
    
    def _create_gdrive_backup_section(self, parent):
        gdrive_frame = Frame(parent, bg=COLORS['WHITE'], relief="ridge", bd=2, padx=20, pady=20)
        gdrive_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        gdrive_title = Label(gdrive_frame, text="Google Drive Cloud Backup", 
                            font=FONTS.get('SUBTITLE', ('Arial', 14, 'bold')),
                            bg=COLORS['WHITE'], fg=COLORS.get('SUCCESS', 'green'))
        gdrive_title.pack(pady=(0, 10))
        
        # Status frame
        status_frame = Frame(gdrive_frame, bg=COLORS['WHITE'])
        status_frame.pack(fill="x", pady=(0, 15))
        
        self.gdrive_status_var = StringVar(value="Checking Google Drive connection...")
        self.gdrive_status_label = Label(status_frame, textvariable=self.gdrive_status_var,
                                        font=FONTS.get('TEXT', ('Arial', 10)),
                                        bg=COLORS['WHITE'], fg=COLORS.get('SECONDARY', 'gray'))
        self.gdrive_status_label.pack()
        
        # Description
        desc_text = ("Automatically backup your database to Google Drive.\n"
                    "Requires credentials.json file from Google Cloud Console.")
        desc_label = Label(gdrive_frame, text=desc_text, font=FONTS.get('TEXT', ('Arial', 10)),
                          bg=COLORS['WHITE'], fg=COLORS.get('DARK', 'black'), justify="center")
        desc_label.pack(pady=(0, 20))
        
        # Google Drive controls
        controls_frame = Frame(gdrive_frame, bg=COLORS['WHITE'])
        controls_frame.pack(pady=10)
        
        # Authentication button
        self.auth_btn = ttk.Button(controls_frame, text="🔑 Authenticate Google Drive", 
                                  command=self.authenticate_gdrive)
        self.auth_btn.pack(side="left", padx=(0, 15))
        
        # Backup to Drive button
        self.gdrive_backup_btn = ttk.Button(controls_frame, text="☁️ Backup to Google Drive", 
                                           command=self.create_gdrive_backup, state="disabled")
        self.gdrive_backup_btn.pack(side="left")
        
        # Progress frame (initially hidden)
        self.progress_frame = Frame(gdrive_frame, bg=COLORS['WHITE'])
        
        self.progress_label = Label(self.progress_frame, text="", 
                                   font=FONTS.get('TEXT', ('Arial', 9)),
                                   bg=COLORS['WHITE'], fg=COLORS.get('PRIMARY', 'blue'))
        self.progress_label.pack()
        
        self.progress_bar = ttk.Progressbar(self.progress_frame, mode='indeterminate')
        self.progress_bar.pack(fill="x", pady=(5, 0))
        
        # Check initial status
        self._check_gdrive_status()
    
    def _create_manage_section(self, parent):
        manage_frame = Frame(parent, bg=COLORS['WHITE'], relief="ridge", bd=2, padx=20, pady=20)
        manage_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        manage_title = Label(manage_frame, text="Backup Management", 
                            font=FONTS.get('SUBTITLE', ('Arial', 14, 'bold')),
                            bg=COLORS['WHITE'], fg=COLORS.get('WARNING', 'orange'))
        manage_title.pack(pady=(0, 15))
        
        # Recent backups list
        list_frame = Frame(manage_frame, bg=COLORS['WHITE'])
        list_frame.pack(fill="both", expand=True)
        
        Label(list_frame, text="Recent Backups:", font=FONTS.get('TEXT', ('Arial', 11, 'bold')),
              bg=COLORS['WHITE'], fg=COLORS.get('DARK', 'black')).pack(anchor="w", pady=(0, 10))
        
        # Treeview for backup list
        columns = ("Type", "Name", "Date", "Size", "Location")
        self.backup_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.backup_tree.heading(col, text=col)
            if col == "Name":
                self.backup_tree.column(col, width=200)
            elif col == "Location":
                self.backup_tree.column(col, width=200)
            elif col == "Date":
                self.backup_tree.column(col, width=150)
            else:
                self.backup_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.backup_tree.yview)
        self.backup_tree.configure(yscrollcommand=scrollbar.set)
        
        self.backup_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Management buttons
        manage_buttons = Frame(manage_frame, bg=COLORS['WHITE'])
        manage_buttons.pack(fill="x", pady=(15, 0))
        
        ttk.Button(manage_buttons, text="🔄 Refresh List", 
                  command=self.refresh_backup_list).pack(side="left", padx=(0, 10))
        ttk.Button(manage_buttons, text="📂 Open Location", 
                  command=self.open_backup_location).pack(side="left", padx=(0, 10))
        ttk.Button(manage_buttons, text="🌐 Open Google Drive", 
                  command=self.open_gdrive_folder).pack(side="left")
    
    def _check_gdrive_status(self):
        """Check Google Drive availability"""
        if not GDRIVE_AVAILABLE:
            self.gdrive_status_var.set("❌ Google API libraries not installed")
            self.auth_btn.config(state="disabled")
            return
        
        if not self.gdrive_backup.available:
            self.gdrive_status_var.set("❌ Google API libraries not available")
            self.auth_btn.config(state="disabled")
            return
        
        if os.path.exists('credentials.json'):
            if os.path.exists('token.json'):
                self.gdrive_status_var.set("✅ Google Drive authenticated")
                self.gdrive_backup_btn.config(state="normal")
            else:
                self.gdrive_status_var.set("🔑 Ready to authenticate")
        else:
            self.gdrive_status_var.set("⚠️ credentials.json file missing")
    
    def authenticate_gdrive(self):
        """Authenticate with Google Drive"""
        def auth_thread():
            self.gdrive_status_var.set("🔄 Authenticating...")
            self.auth_btn.config(state="disabled")
            
            if self.gdrive_backup.authenticate():
                self.gdrive_status_var.set("✅ Google Drive authenticated successfully!")
                self.gdrive_backup_btn.config(state="normal")
            else:
                self.gdrive_status_var.set("❌ Authentication failed")
                if not os.path.exists('credentials.json'):
                    messagebox.showerror(
                        "Setup Required",
                        "Google Drive backup requires credentials.json file:\n\n"
                        "1. Go to Google Cloud Console\n"
                        "2. Create project and enable Drive API\n"
                        "3. Create OAuth 2.0 credentials\n" 
                        "4. Download as 'credentials.json'\n"
                        "5. Place in app folder"
                    )
            
            self.auth_btn.config(state="normal")
        
        threading.Thread(target=auth_thread, daemon=True).start()
    
    def create_gdrive_backup(self):
        """Create backup and upload to Google Drive"""
        def backup_thread():
            try:
                # Show progress
                self.progress_frame.pack(fill="x", pady=(15, 0))
                self.progress_label.config(text="Creating backup...")
                self.progress_bar.start()
                self.gdrive_backup_btn.config(state="disabled")
                
                # Check if database exists
                db_source = "dental_clinic.db"
                if not os.path.exists(db_source):
                    raise FileNotFoundError("Database file not found!")
                
                # Upload to Google Drive
                self.progress_label.config(text="Uploading to Google Drive...")
                
                success, result = self.gdrive_backup.upload_backup(db_source)
                
                if success:
                    self.progress_label.config(text="✅ Backup uploaded: {}".format(result['name']))
                    
                    # Add to local history for tracking
                    backup_info = {
                        'name': result['name'],
                        'path': result['url'],
                        'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'size': result['size'],
                        'type': 'Google Drive'
                    }
                    self.backup_history.append(backup_info)
                    self._save_backup_history()
                    
                    messagebox.showinfo("Success", 
                                      "Backup uploaded successfully!\n\n"
                                      "File: {}\n"
                                      "Size: {}\n\n"
                                      "View in Drive: {}".format(
                                          result['name'], result['size'], result['url']))
                    
                    # Auto-cleanup old backups
                    deleted = self.gdrive_backup.delete_old_backups(keep_count=5)
                    if deleted > 0:
                        print("Cleaned up {} old backups".format(deleted))
                        
                    self.refresh_backup_list()
                else:
                    self.progress_label.config(text="❌ Upload failed: {}".format(result))
                    messagebox.showerror("Error", "Backup upload failed:\n{}".format(result))
                
            except Exception as e:
                self.progress_label.config(text="❌ Error: {}".format(str(e)))
                messagebox.showerror("Error", "Backup failed:\n{}".format(str(e)))
            
            finally:
                self.progress_bar.stop()
                self.gdrive_backup_btn.config(state="normal")
                # Hide progress after 3 seconds
                self.after(3000, lambda: self.progress_frame.pack_forget())
        
        threading.Thread(target=backup_thread, daemon=True).start()
    
    def _load_saved_path(self):
        """Load previously saved backup path"""
        try:
            if os.path.exists('backup_settings.txt'):
                with open('backup_settings.txt', 'r') as f:
                    saved_path = f.read().strip()
                    if saved_path and os.path.exists(saved_path):
                        self.selected_path = saved_path
                        self.path_var.set(saved_path)
                        self.backup_btn.config(state="normal")
                        self.status_var.set("Previously used path loaded.")
                        return True
        except Exception as e:
            print(f"Error loading saved path: {e}")
        return False

    def _save_backup_path(self, path):
        """Save backup path for future use"""
        try:
            with open('backup_settings.txt', 'w') as f:
                f.write(path)
        except Exception as e:
            print(f"Error saving backup path: {e}")

    def select_backup_path(self):
        """Open file dialog to select backup destination"""
        # Start from previously saved path if available
        initial_dir = self.selected_path if self.selected_path and os.path.exists(self.selected_path) else None
        
        selected_dir = filedialog.askdirectory(
            title="Select Backup Destination Folder",
            mustexist=True,
            initialdir=initial_dir
        )
        
        if selected_dir:
            self.selected_path = selected_dir
            self.path_var.set(selected_dir)
            self.backup_btn.config(state="normal")
            self.status_var.set("Path selected. Ready to create backup.")
            
            # Save the path for future use
            self._save_backup_path(selected_dir)
        else:
            self.status_var.set("No path selected.")
    
    def create_local_backup(self):
        """Create local backup of the database"""
        if not self.selected_path:
            messagebox.showerror("Error", "Please select a backup destination first.")
            return
        
        try:
            db_source = "dental_clinic.db"
            
            if not os.path.exists(db_source):
                messagebox.showerror("Error", "Database file '{}' not found!".format(db_source))
                return
            
            # Create backup filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = "dental_clinic_backup_{}.db".format(timestamp)
            backup_destination = os.path.join(self.selected_path, backup_filename)
            
            self.status_var.set("Creating backup...")
            self.update()
            
            # Copy the database file
            shutil.copy2(db_source, backup_destination)
            
            # Add to backup history
            backup_info = {
                'name': backup_filename,
                'path': backup_destination,
                'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'size': self._get_file_size(backup_destination),
                'type': 'Local'
            }
            self.backup_history.append(backup_info)
            self._save_backup_history()
            
            self.status_var.set("Backup created successfully: {}".format(backup_filename))
            messagebox.showinfo("Success", 
                              "Database backup created successfully!\n\n"
                              "Location: {}\n\n"
                              "File size: {}".format(backup_destination, backup_info['size']))
            
            self.refresh_backup_list()
            
        except PermissionError:
            messagebox.showerror("Error", 
                               "Permission denied. Please check if you have write access to the selected folder.")
            self.status_var.set("Backup failed: Permission denied")
        except Exception as e:
            messagebox.showerror("Error", "Failed to create backup:\n{}".format(str(e)))
            self.status_var.set("Backup failed")
    
    def refresh_backup_list(self):
        """Refresh the backup list"""
        # Clear existing items
        for item in self.backup_tree.get_children():
            self.backup_tree.delete(item)
        
        # Add backups from history
        for backup in self.backup_history:
            backup_type = backup.get('type', 'Local')
            
            if backup_type == 'Local':
                # Check if local file still exists
                status_icon = "✓" if os.path.exists(backup['path']) else "✗"
                location = os.path.dirname(backup['path']) if backup_type == 'Local' else "Google Drive"
            else:
                status_icon = "☁️"
                location = "Google Drive"
            
            self.backup_tree.insert("", "end", values=(
                backup_type,
                backup['name'],
                backup['date'], 
                backup['size'],
                location
            ))
        
        # Add Google Drive backups if authenticated
        if (GDRIVE_AVAILABLE and self.gdrive_backup and 
            os.path.exists('token.json')):
            self._load_gdrive_backups()
    
    def _load_gdrive_backups(self):
        """Load backups from Google Drive"""
        def load_thread():
            try:
                if self.gdrive_backup.authenticate():
                    backups = self.gdrive_backup.list_backups(limit=10)
                    for backup in backups:
                        # Avoid duplicates
                        existing = [b for b in self.backup_history if b['name'] == backup['name']]
                        if not existing:
                            created_dt = datetime.fromisoformat(backup['created'].replace('Z', '+00:00'))
                            date_str = created_dt.strftime("%Y-%m-%d %H:%M:%S")
                            
                            self.backup_tree.insert("", "end", values=(
                                "Google Drive",
                                backup['name'],
                                date_str,
                                backup['size'],
                                "Google Drive"
                            ))
            except Exception as e:
                print("Error loading Google Drive backups: {}".format(e))
        
        threading.Thread(target=load_thread, daemon=True).start()
    
    def open_backup_location(self):
        """Open the backup location"""
        selection = self.backup_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a backup first.")
            return
        
        item = selection[0]
        values = self.backup_tree.item(item, 'values')
        backup_type = values[0]
        location = values[4]
        
        try:
            if backup_type == "Google Drive":
                # Find the backup in history to get URL
                backup_name = values[1]
                for backup in self.backup_history:
                    if backup['name'] == backup_name and backup.get('type') == 'Google Drive':
                        import webbrowser
                        webbrowser.open(backup['path'])  # URL for Google Drive
                        return
                messagebox.showinfo("Info", "Google Drive backup - open your Google Drive in browser")
            else:
                # Local backup
                if os.name == 'nt':  # Windows
                    os.startfile(location)
                elif os.name == 'posix':  # macOS and Linux
                    os.system('open "{}"'.format(location))
        except Exception as e:
            messagebox.showerror("Error", "Failed to open location:\n{}".format(str(e)))
    
    def open_gdrive_folder(self):
        """Open Google Drive backup folder in browser"""
        try:
            import webbrowser
            if (self.gdrive_backup and hasattr(self.gdrive_backup, 'backup_folder_id') and 
                self.gdrive_backup.backup_folder_id):
                url = "https://drive.google.com/drive/folders/{}".format(self.gdrive_backup.backup_folder_id)
                webbrowser.open(url)
            else:
                webbrowser.open("https://drive.google.com")
                messagebox.showinfo("Info", "Opened Google Drive. Look for 'Dental Clinic Backups' folder.")
        except Exception as e:
            messagebox.showerror("Error", "Failed to open Google Drive:\n{}".format(str(e)))
    
    def _load_backup_history(self):
        """Load backup history from file"""
        try:
            if os.path.exists('backup_history.txt'):
                with open('backup_history.txt', 'r') as f:
                    lines = f.readlines()
                    for line in lines:
                        parts = line.strip().split('|')
                        if len(parts) >= 5:
                            backup_info = {
                                'name': parts[0],
                                'path': parts[1], 
                                'date': parts[2],
                                'size': parts[3],
                                'type': parts[4] if len(parts) > 4 else 'Local'
                            }
                            self.backup_history.append(backup_info)
        except Exception as e:
            print("Error loading backup history: {}".format(e))
    
    def _save_backup_history(self):
        """Save backup history to file"""
        try:
            with open('backup_history.txt', 'w') as f:
                for backup in self.backup_history:
                    f.write("{}|{}|{}|{}|{}\n".format(
                        backup['name'],
                        backup['path'],
                        backup['date'], 
                        backup['size'],
                        backup.get('type', 'Local')
                    ))
        except Exception as e:
            print("Error saving backup history: {}".format(e))
    
    def _get_file_size(self, filepath):
        """Get human-readable file size"""
        try:
            size_bytes = os.path.getsize(filepath)
            if size_bytes < 1024:
                return "{} bytes".format(size_bytes)
            elif size_bytes < 1024 * 1024:
                return "{:.1f} KB".format(size_bytes / 1024)
            else:
                return "{:.1f} MB".format(size_bytes / (1024 * 1024))
        except:
            return "Unknown size"
    
    def go_back(self):
        """Handle back button click"""
        self.controller.show_frame("DashboardFrame")
    
    def tkraise(self, aboveThis=None):
        """Refresh backup list when frame is shown"""
        super().tkraise(aboveThis)
        self.refresh_backup_list()