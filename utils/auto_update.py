"""
Auto-update system for Dental Clinic Management System
Compatible with Python 3.6+
"""

import os
import sys
import json
import requests
import zipfile
import tempfile
import subprocess
from datetime import datetime
import shutil

class AutoUpdater:
    def __init__(self, current_version="1.0.0", update_server_url=None):
        self.current_version = current_version
        self.update_server_url = update_server_url or "https://your-update-server.com"
        self.github_repo = "your-username/dental-clinic"  # Change this to your GitHub repo
        self.version_file = "version.json"
        
    def get_current_version(self):
        """Get current version from version.json file"""
        try:
            if os.path.exists(self.version_file):
                with open(self.version_file, 'r') as f:
                    version_data = json.load(f)
                    return version_data.get('version', self.current_version)
            return self.current_version
        except Exception as e:
            print("Error reading version file: {}".format(e))
            return self.current_version
    
    def save_version(self, version):
        """Save version to version.json file"""
        try:
            version_data = {
                'version': version,
                'updated_at': datetime.now().strftime('%Y-%m-%dT%H:%M:%S'),  # Python 3.6 compatible
                'update_method': 'auto_update'
            }
            with open(self.version_file, 'w') as f:
                json.dump(version_data, f, indent=2)
            return True
        except Exception as e:
            print("Error saving version file: {}".format(e))
            return False
    
    def check_for_updates(self):
        """Check if updates are available"""
        try:
            # Method 1: Check GitHub releases
            response = requests.get(
                "https://api.github.com/repos/{}/releases/latest".format(self.github_repo),
                timeout=10
            )
            
            if response.status_code == 200:
                release_data = response.json()
                latest_version = release_data['tag_name'].lstrip('v')
                current_version = self.get_current_version()
                
                if self._is_newer_version(latest_version, current_version):
                    return {
                        'available': True,
                        'version': latest_version,
                        'current': current_version,
                        'download_url': release_data.get('zipball_url'),
                        'release_notes': release_data.get('body', 'No release notes available'),
                        'published_at': release_data.get('published_at')
                    }
            
            return {'available': False, 'current': self.get_current_version()}
            
        except requests.RequestException as e:
            print("Update check failed: {}".format(e))
            # Fallback: Try custom update server
            return self._check_custom_server()
        except Exception as e:
            print("Unexpected error during update check: {}".format(e))
            return {'available': False, 'error': str(e)}
    
    def _check_custom_server(self):
        """Fallback method using custom update server"""
        try:
            response = requests.get(
                "{}/api/check-update".format(self.update_server_url),
                params={'current_version': self.get_current_version()},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            
            return {'available': False}
            
        except Exception as e:
            print("Custom server check failed: {}".format(e))
            return {'available': False}
    
    def _is_newer_version(self, latest, current):
        """Compare version strings (assumes semantic versioning)"""
        try:
            def version_tuple(v):
                return tuple(map(int, v.split('.')))
            
            return version_tuple(latest) > version_tuple(current)
        except:
            return latest != current
    
    def download_update(self, download_url, progress_callback=None):
        """Download update package"""
        try:
            temp_dir = tempfile.mkdtemp()
            update_file = os.path.join(temp_dir, 'update.zip')
            
            response = requests.get(download_url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            with open(update_file, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if progress_callback and total_size > 0:
                            progress = (downloaded / total_size) * 100
                            progress_callback(progress)
            
            return update_file
            
        except Exception as e:
            print("Download failed: {}".format(e))
            return None
    
    def apply_update(self, update_file, new_version):
        """Apply the downloaded update"""
        try:
            # Create backup of current installation
            backup_dir = "backup_{}".format(datetime.now().strftime('%Y%m%d_%H%M%S'))
            if not self._create_backup(backup_dir):
                raise Exception("Failed to create backup")
            
            # Extract update
            extract_dir = tempfile.mkdtemp()
            with zipfile.ZipFile(update_file, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
            
            # Find the actual content directory (GitHub zipballs have a wrapper folder)
            content_dir = extract_dir
            subdirs = [d for d in os.listdir(extract_dir) if os.path.isdir(os.path.join(extract_dir, d))]
            if len(subdirs) == 1:
                content_dir = os.path.join(extract_dir, subdirs[0])
            
            # Apply update (copy new files over existing ones)
            current_dir = os.getcwd()
            
            for root, dirs, files in os.walk(content_dir):
                # Skip certain directories and files
                dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'backup_']]
                
                rel_path = os.path.relpath(root, content_dir)
                if rel_path == '.':
                    target_dir = current_dir
                else:
                    target_dir = os.path.join(current_dir, rel_path)
                
                # Create directory if it doesn't exist
                if not os.path.exists(target_dir):
                    os.makedirs(target_dir)
                
                for file in files:
                    if file.startswith('.') or file.endswith('.pyc'):
                        continue
                    
                    # Preserve certain files
                    if file in ['dental_clinic.db', 'token.json', 'credentials.json']:
                        continue
                    
                    src = os.path.join(root, file)
                    dst = os.path.join(target_dir, file)
                    
                    shutil.copy2(src, dst)
                    print("Updated: {}".format(file))
            
            # Save new version
            self.save_version(new_version)
            
            # Clean up
            shutil.rmtree(extract_dir)
            os.remove(update_file)
            
            return True
            
        except Exception as e:
            print("Update failed: {}".format(e))
            return False
    
    def _create_backup(self, backup_dir):
        """Create backup of current installation"""
        try:
            if os.path.exists(backup_dir):
                shutil.rmtree(backup_dir)
            
            current_dir = os.getcwd()
            shutil.copytree(
                current_dir, 
                backup_dir, 
                ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '.git', 'backup_*', 'temp_*')
            )
            
            print("Backup created: {}".format(backup_dir))
            return True
            
        except Exception as e:
            print("Backup failed: {}".format(e))
            return False
    
    def show_update_dialog(self, update_info):
        """Show update available dialog"""
        from tkinter import Toplevel, Label, Text, Button, Frame
        from utils.constants import COLORS, FONTS
        
        dialog = Toplevel()
        dialog.title("Update Available")
        dialog.geometry("500x400")
        dialog.resizable(False, False)
        dialog.grab_set()
        
        # Header
        header_frame = Frame(dialog, bg=COLORS['SUCCESS'], height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        Label(header_frame, text="🔄 Update Available!", 
              font=FONTS['HEADING'], bg=COLORS['SUCCESS'], fg=COLORS['WHITE']).pack(expand=True)
        
        # Content
        content_frame = Frame(dialog, bg=COLORS['WHITE'], padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)
        
        # Version info
        Label(content_frame, text="Current Version: {}".format(update_info['current']), 
              font=FONTS['BODY'], bg=COLORS['WHITE']).pack(anchor="w", pady=5)
        Label(content_frame, text="New Version: {}".format(update_info['version']), 
              font=FONTS['SUBHEADING'], bg=COLORS['WHITE'], fg=COLORS['SUCCESS']).pack(anchor="w", pady=5)
        
        # Release notes
        Label(content_frame, text="Release Notes:", 
              font=FONTS['BODY'], bg=COLORS['WHITE']).pack(anchor="w", pady=(15, 5))
        
        notes_text = Text(content_frame, height=10, wrap="word", font=FONTS['SMALL'])
        notes_text.pack(fill="both", expand=True, pady=(0, 15))
        notes_text.insert("1.0", update_info.get('release_notes', 'No release notes available'))
        notes_text.config(state="disabled")
        
        # Buttons
        btn_frame = Frame(content_frame, bg=COLORS['WHITE'])
        btn_frame.pack(fill="x")
        
        result = {'update': False}
        
        def update_now():
            result['update'] = True
            dialog.destroy()
        
        def skip_update():
            result['update'] = False
            dialog.destroy()
        
        Button(btn_frame, text="Update Now", command=update_now,
               bg=COLORS['SUCCESS'], fg=COLORS['WHITE'], font=FONTS['BODY'],
               padx=20, pady=8).pack(side="left", padx=(0, 10))
        
        Button(btn_frame, text="Skip This Update", command=skip_update,
               bg=COLORS['SECONDARY'], fg=COLORS['WHITE'], font=FONTS['BODY'],
               padx=20, pady=8).pack(side="left")
        
        dialog.wait_window()
        return result['update']
    
    def show_update_progress(self, title="Updating..."):
        """Show update progress dialog"""
        from tkinter import Toplevel, Label, Frame, StringVar
        from tkinter import ttk
        from utils.constants import COLORS, FONTS
        
        progress_dialog = Toplevel()
        progress_dialog.title("Update in Progress")
        progress_dialog.geometry("400x150")
        progress_dialog.resizable(False, False)
        progress_dialog.grab_set()
        
        content_frame = Frame(progress_dialog, bg=COLORS['WHITE'], padx=30, pady=30)
        content_frame.pack(fill="both", expand=True)
        
        Label(content_frame, text=title, font=FONTS['HEADING'], 
              bg=COLORS['WHITE']).pack(pady=(0, 20))
        
        progress_var = StringVar(value="Preparing update...")
        progress_label = Label(content_frame, textvariable=progress_var, 
                              font=FONTS['BODY'], bg=COLORS['WHITE'])
        progress_label.pack(pady=(0, 10))
        
        progress_bar = ttk.Progressbar(content_frame, mode='indeterminate')
        progress_bar.pack(fill="x", pady=(0, 10))
        progress_bar.start()
        
        return progress_dialog, progress_var, progress_bar