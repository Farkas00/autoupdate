#!/usr/bin/env python3
"""
Build script for Dental Clinic Management System
Creates distribution-ready executables with auto-update capability
"""

import subprocess
import os
import shutil
from pathlib import Path
import sys
import json
from datetime import datetime

def install_requirements():
    """Install required packages"""
    print("Installing requirements...")
    packages = [
        'requests==2.31.0',
        'pyinstaller==6.1.0',
        'bcrypt==4.0.1'
    ]
    
    for package in packages:
        try:
            subprocess.run([sys.executable, '-m', 'pip', 'install', package], check=True)
            print(f"✅ Installed {package}")
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install {package}: {e}")

def build_main_app():
    """Build the main Dental Clinic application executable"""
    print("Building main Dental Clinic application...")
    
    # PyInstaller command for main app
    cmd = [
        'pyinstaller',
        '--onefile',  # Single executable
        '--windowed',  # No console window (for GUI)
        '--name', 'DentalClinic',
        # Hidden imports for all your modules
        '--hidden-import', 'tkinter',
        '--hidden-import', 'tkinter.ttk',
        '--hidden-import', 'tkinter.messagebox',
        '--hidden-import', 'tkinter.simpledialog',
        '--hidden-import', 'sqlite3',
        '--hidden-import', 'bcrypt',
        '--hidden-import', 'requests',
        '--hidden-import', 'json',
        '--hidden-import', 'datetime',
        '--hidden-import', 'threading',
        '--hidden-import', 'tempfile',
        '--hidden-import', 'zipfile',
        '--hidden-import', 'shutil',
        '--hidden-import', 'subprocess',
        '--hidden-import', 'pathlib',
        '--hidden-import', 'calendar',
        # Exclude unnecessary modules to reduce size
        '--exclude-module', 'matplotlib',
        '--exclude-module', 'numpy',
        '--exclude-module', 'scipy',
        '--exclude-module', 'pandas',
        'main.py'
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Main application built successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to build main application: {e}")
        print(f"Error output: {e.stderr}")
        return False

def build_updater():
    """Build the updater utility"""
    print("Building updater utility...")
    
    cmd = [
        'pyinstaller',
        '--onefile',
        '--console',  # Keep console for debugging updates
        '--name', 'updater',
        '--hidden-import', 'shutil',
        '--hidden-import', 'subprocess',
        '--hidden-import', 'pathlib',
        'updater.py'
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("✅ Updater built successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to build updater: {e}")
        print(f"Error output: {e.stderr}")
        return False

def create_distribution():
    """Create final distribution folder"""
    print("Creating distribution package...")
    
    dist_dir = Path('distribution')
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    dist_dir.mkdir()
    
    # On macOS, executables don't have .exe extension
    main_exe = 'dist/DentalClinic.exe' if os.name == 'nt' else 'dist/DentalClinic'
    updater_exe = 'dist/updater.exe' if os.name == 'nt' else 'dist/updater'
    
    # Copy main executable
    if os.path.exists(main_exe):
        shutil.copy(main_exe, dist_dir)
        print("✅ Copied DentalClinic")
    else:
        print(f"❌ Main executable not found at {main_exe}")
        return False
    
    # Copy updater
    if os.path.exists(updater_exe):
        shutil.copy(updater_exe, dist_dir)
        print("✅ Copied updater")
    else:
        print(f"❌ Updater executable not found at {updater_exe}")
        return False
    
    # Copy additional files that should be distributed
    files_to_copy = [
        ('dental_clinic.db', 'Initial database (optional)'),
        ('version.json', 'Version information')
    ]
    
    for file, description in files_to_copy:
        if os.path.exists(file):
            shutil.copy(file, dist_dir)
            print(f"✅ Copied {file} - {description}")
    
    # Create README for installation
    create_installation_readme(dist_dir)
    
    print(f"✅ Distribution created in: {dist_dir.absolute()}")
    return True

def create_installation_readme(dist_dir):
    """Create installation instructions"""
    readme_content = """# Dental Clinic Management System - Installation Guide

## First Time Installation

1. **Create Application Folder**
   - Create a new folder: `C:\\DentalApp\\` (Windows) or `/Applications/DentalApp/` (macOS)
   - Copy ALL files from this distribution folder to your chosen location

2. **Required Files**
   Your folder should contain:
   - DentalClinic (main application)
   - updater (update utility)  
   - dental_clinic.db (database - will be created on first run if missing)

3. **First Run**
   - Double-click the DentalClinic application
   - Log in with your credentials
   - The application will create any missing files automatically

## Updates

When updates are available:
1. Open the application
2. Go to the admin dashboard
3. Click "Check for Updates"
4. If an update is available, click "Update Now"
5. The application will update automatically and restart

## Important Notes

- **NEVER DELETE the updater file** - it's needed for updates
- **Your data is safe** - updates only replace the application, never your database
- If something goes wrong, you can always download the latest version manually
- Keep this folder backed up regularly

## Troubleshooting

**Update fails:**
- Check internet connection
- Make sure both application files are in the same folder
- Try running as administrator (Windows) or with elevated permissions (macOS)

**Application won't start:**
- Make sure all files are in the same folder
- Check security settings haven't blocked the files
- On macOS, you may need to right-click and select "Open" the first time

## Contact

If you need help, contact the developer who gave you this application.

Version: 1.0.0
"""
    
    readme_path = dist_dir / 'README_INSTALLATION.txt'
    with open(readme_path, 'w') as f:
        f.write(readme_content)
    print("✅ Created installation README")

def update_version_file():
    """Update version.json with current information"""
    version_data = {
        "version": "1.0.0",  # UPDATE THIS FOR EACH RELEASE
        "updated_at": datetime.now().isoformat(),
        "update_method": "build_script"
    }
    
    with open('version.json', 'w') as f:
        json.dump(version_data, f, indent=2)
    
    print("✅ Updated version.json")

def clean_build_files():
    """Clean up build artifacts"""
    print("Cleaning up build files...")
    
    dirs_to_clean = ['build', 'dist']
    files_to_clean = ['*.spec']
    
    for dir_name in dirs_to_clean:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"✅ Cleaned {dir_name}")
    
    import glob
    for pattern in files_to_clean:
        for file in glob.glob(pattern):
            os.remove(file)
            print(f"✅ Cleaned {file}")

def main():
    """Main build process"""
    print("=" * 50)
    print("Building Dental Clinic Management System")
    print("=" * 50)
    
    try:
        # Update version file first
        update_version_file()
        
        # Install requirements
        install_requirements()
        
        # Clean previous builds
        clean_build_files()
        
        # Build main application
        if not build_main_app():
            print("❌ Build failed at main application step")
            return False
        
        # Build updater
        if not build_updater():
            print("❌ Build failed at updater step")
            return False
        
        # Create distribution
        if not create_distribution():
            print("❌ Build failed at distribution step")
            return False
        
        print("\n" + "=" * 50)
        print("✅ BUILD COMPLETED SUCCESSFULLY!")
        print("=" * 50)
        print("Next steps:")
        print("1. Test the application in the 'distribution' folder")
        print("2. Create a GitHub release with the built files")
        print("3. Update the GitHub repo name in dashboard_frame.py")
        print("4. Your friend can download and install the application")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Build failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    main()