"""
Update manager for Dental Clinic Management System
Handles checking for updates, downloading, and applying them safely
"""

import requests
import json
import os
import tempfile
import zipfile
import subprocess
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk
import threading
import sys

class UpdateManager:
    def __init__(self, current_version, github_repo, app_name):
        """
        Initialize the update manager for Dental Clinic
        
        Args:
            current_version (str): Current version like "1.0.0"
            github_repo (str): GitHub repo in format "username/repo-name"
            app_name (str): Name of your executable
        """
        self.current_version = current_version
        self.github_repo = github_repo
        self.app_name = app_name
        self.github_api_url = f"https://api.github.com/repos/{github_repo}/releases/latest"
        
    def check_for_updates(self):
        """Check if a newer version is available"""
        try:
            response = requests.get(self.github_api_url, timeout=10)
            response.raise_for_status()
            
            release_data = response.json()
            latest_version = release_data['tag_name'].lstrip('v')  # Remove 'v' prefix if present
            
            if self._is_newer_version(latest_version, self.current_version):
                return {
                    'available': True,
                    'version': latest_version,
                    'download_url': self._get_download_url(release_data),
                    'release_notes': release_data.get('body', 'No release notes available')
                }
            else:
                return {'available': False}
                
        except requests.RequestException as e:
            raise Exception(f"Failed to check for updates: {e}")
    
    def _is_newer_version(self, latest, current):
        """Compare version strings (assumes semantic versioning)"""
        def version_tuple(v):
            return tuple(map(int, v.split('.')))
        
        try:
            return version_tuple(latest) > version_tuple(current)
        except:
            return latest != current
    
    def _get_download_url(self, release_data):
        """Extract download URL for Windows executable"""
        for asset in release_data.get('assets', []):
            if asset['name'].endswith('.exe') and 'dental' in asset['name'].lower():
                return asset['browser_download_url']
        
        # Fallback to any .exe file
        for asset in release_data.get('assets', []):
            if asset['name'].endswith('.exe'):
                return asset['browser_download_url']
                
        raise Exception("No Windows executable found in latest release")
    
    def download_update(self, download_url, progress_callback=None):
        """Download the update file"""
        try:
            response = requests.get(download_url, stream=True)
            response.raise_for_status()
            
            # Create temp file
            temp_dir = tempfile.mkdtemp()
            filename = download_url.split('/')[-1]
            temp_file = os.path.join(temp_dir, filename)
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded_size = 0
            
            with open(temp_file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded_size += len(chunk)
                        
                        if progress_callback and total_size > 0:
                            progress = (downloaded_size / total_size) * 100
                            progress_callback(progress)
            
            return temp_file
            
        except Exception as e:
            raise Exception(f"Failed to download update: {e}")
    
    def apply_update(self, downloaded_file):
        """Apply the downloaded update"""
        try:
            if hasattr(sys, 'frozen'):
                # Running as executable
                current_exe = sys.executable
            else:
                # Running as script - for testing
                current_exe = os.path.abspath(__file__)
            
            current_dir = os.path.dirname(current_exe)
            
            # Handle zip files (if needed)
            if downloaded_file.endswith('.zip'):
                with zipfile.ZipFile(downloaded_file, 'r') as zip_ref:
                    # Extract to temp location
                    extract_dir = tempfile.mkdtemp()
                    zip_ref.extractall(extract_dir)
                    
                    # Find the executable in extracted files
                    for root, dirs, files in os.walk(extract_dir):
                        for file in files:
                            if file.endswith('.exe') and 'dental' in file.lower():
                                downloaded_file = os.path.join(root, file)
                                break
            
            # Path to updater
            updater_path = os.path.join(current_dir, "updater.exe")
            
            if not os.path.exists(updater_path):
                raise Exception("Updater executable not found! Make sure updater.exe is in the same folder.")
            
            # Launch updater and exit current app
            subprocess.Popen([
                updater_path,
                current_exe,
                downloaded_file,
                self.app_name
            ])
            
            return True
            
        except Exception as e:
            raise Exception(f"Failed to apply update: {e}")


class UpdateDialog:
    """GUI for the update process"""
    
    def __init__(self, parent, update_manager):
        self.parent = parent
        self.update_manager = update_manager
        self.dialog = None
        
    def show_update_dialog(self, update_info):
        """Show dialog with update information"""
        try:
            from utils.constants import COLORS, FONTS
        except ImportError:
            # Fallback if constants not available
            COLORS = {
                'PRIMARY': '#3498db',
                'SUCCESS': '#27ae60', 
                'WHITE': '#ffffff',
                'DANGER': '#e74c3c'
            }
            FONTS = {
                'HEADING': ("Arial", 14, "bold"),
                'BODY': ("Arial", 11),
                'SMALL': ("Arial", 10)
            }
        
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Update Available")
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        self.dialog.grab_set()  # Make it modal
        
        # Center the dialog
        self.dialog.transient(self.parent)
        
        # Main frame
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        # Title
        title_label = ttk.Label(
            main_frame, 
            text=f"New Version Available: {update_info['version']}", 
            font=FONTS['HEADING']
        )
        title_label.pack(pady=(0, 10))
        
        # Current version
        current_label = ttk.Label(
            main_frame,
            text=f"Current Version: {self.update_manager.current_version}",
            font=FONTS['BODY']
        )
        current_label.pack(pady=(0, 15))
        
        # Release notes
        notes_label = ttk.Label(main_frame, text="Release Notes:")
        notes_label.pack(anchor='w')
        
        notes_frame = ttk.Frame(main_frame)
        notes_frame.pack(fill='both', expand=True, pady=(5, 15))
        
        notes_text = tk.Text(notes_frame, height=8, wrap='word', font=FONTS['SMALL'])
        scrollbar = ttk.Scrollbar(notes_frame, orient='vertical', command=notes_text.yview)
        notes_text.configure(yscrollcommand=scrollbar.set)
        
        notes_text.insert('1.0', update_info['release_notes'])
        notes_text.config(state='disabled')
        
        notes_text.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Progress bar (initially hidden)
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            main_frame, 
            variable=self.progress_var, 
            maximum=100
        )
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="")
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=(10, 0))
        
        self.update_btn = ttk.Button(
            button_frame, 
            text="Update Now", 
            command=lambda: self.start_update(update_info)
        )
        self.update_btn.pack(side='right', padx=(5, 0))
        
        cancel_btn = ttk.Button(
            button_frame, 
            text="Later", 
            command=self.dialog.destroy
        )
        cancel_btn.pack(side='right')
        
    def start_update(self, update_info):
        """Start the update process in a separate thread"""
        self.update_btn.config(state='disabled')
        
        # Show progress elements
        self.progress_bar.pack(fill='x', pady=(10, 5))
        self.status_label.pack()
        
        self.status_label.config(text="Downloading update...")
        
        # Start download in separate thread
        threading.Thread(
            target=self.download_and_apply_update,
            args=(update_info,),
            daemon=True
        ).start()
    
    def download_and_apply_update(self, update_info):
        """Download and apply update (runs in separate thread)"""
        try:
            def progress_callback(progress):
                self.dialog.after(0, lambda: self.progress_var.set(progress))
            
            # Download
            downloaded_file = self.update_manager.download_update(
                update_info['download_url'], 
                progress_callback
            )
            
            # Update status
            self.dialog.after(0, lambda: self.status_label.config(text="Applying update..."))
            
            # Apply update
            success = self.update_manager.apply_update(downloaded_file)
            
            if success:
                self.dialog.after(0, lambda: messagebox.showinfo(
                    "Update", 
                    "Update is being applied. The application will restart automatically."
                ))
                self.dialog.after(0, self.dialog.destroy)
                # The updater will restart the app, so we quit
                self.dialog.after(0, self.parent.quit)
            
        except Exception as e:
            self.dialog.after(0, lambda: messagebox.showerror(
                "Update Error", 
                f"Failed to update: {str(e)}"
            ))
            self.dialog.after(0, lambda: self.update_btn.config(state='normal'))
            self.dialog.after(0, lambda: self.progress_bar.pack_forget())
            self.dialog.after(0, lambda: self.status_label.pack_forget())