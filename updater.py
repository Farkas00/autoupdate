#!/usr/bin/env python3
"""
Updater utility for Dental Clinic Management System
This small executable handles replacing the main application during updates
"""

import os
import sys
import time
import shutil
import subprocess
from pathlib import Path

def update_application():
    """Replace the old executable with the new one and restart"""
    try:
        # Command line args: updater.exe old_exe_path new_exe_path app_name
        if len(sys.argv) != 4:
            print("Usage: updater.exe <old_exe_path> <new_exe_path> <app_name>")
            return False
            
        old_exe_path = sys.argv[1]
        new_exe_path = sys.argv[2] 
        app_name = sys.argv[3]
        
        print(f"Updating {app_name}...")
        print(f"Old: {old_exe_path}")
        print(f"New: {new_exe_path}")
        
        # Wait a moment for the main app to close
        time.sleep(2)
        
        # Backup old executable
        backup_path = old_exe_path + ".backup"
        if os.path.exists(old_exe_path):
            shutil.copy2(old_exe_path, backup_path)
            print("Created backup")
        
        # Replace old executable with new one
        shutil.move(new_exe_path, old_exe_path)
        print("Replaced executable")
        
        # Start the updated application
        print("Starting updated application...")
        subprocess.Popen([old_exe_path])
        
        # Clean up backup after successful restart
        time.sleep(3)
        if os.path.exists(backup_path):
            os.remove(backup_path)
            print("Cleaned up backup")
            
        print("Update completed successfully!")
        return True
        
    except Exception as e:
        print(f"Update failed: {e}")
        # Restore backup if something went wrong
        if 'backup_path' in locals() and os.path.exists(backup_path) and not os.path.exists(old_exe_path):
            shutil.move(backup_path, old_exe_path)
            print("Restored backup")
        return False

if __name__ == "__main__":
    update_application()