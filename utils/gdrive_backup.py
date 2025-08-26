"""
Fully functional Google Drive backup integration for Dental Clinic Management System
Compatible with Python 3.6+
"""

import os
import json
from datetime import datetime
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    GOOGLE_API_AVAILABLE = True
except ImportError:
    GOOGLE_API_AVAILABLE = False

from tkinter import messagebox

# Scopes required for Google Drive API
SCOPES = ['https://www.googleapis.com/auth/drive.file']

class GoogleDriveBackup:
    def __init__(self):
        self.service = None
        self.credentials = None
        self.backup_folder_id = None
        self.available = GOOGLE_API_AVAILABLE
    
    def authenticate(self):
        """Authenticate with Google Drive API"""
        if not self.available:
            return False
            
        creds = None
        
        # Check if token.json exists (previous authentication)
        if os.path.exists('token.json'):
            try:
                creds = Credentials.from_authorized_user_file('token.json', SCOPES)
            except Exception:
                try:
                    os.remove('token.json')
                except:
                    pass
                creds = None
        
        # If there are no valid credentials, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print("Token refresh failed: {}".format(e))
                    try:
                        if os.path.exists('token.json'):
                            os.remove('token.json')
                    except:
                        pass
                    creds = None
            
            if not creds:
                if not os.path.exists('credentials.json'):
                    return False
                
                try:
                    flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
                    creds = flow.run_local_server(port=0)
                except Exception as e:
                    print("Authentication failed: {}".format(e))
                    return False
            
            # Save the credentials for the next run
            try:
                with open('token.json', 'w') as token:
                    token.write(creds.to_json())
            except Exception as e:
                print("Failed to save token: {}".format(e))
        
        self.credentials = creds
        try:
            self.service = build('drive', 'v3', credentials=creds)
            return True
        except Exception as e:
            print("Failed to build Drive service: {}".format(e))
            return False
    
    def create_backup_folder(self, folder_name="Dental Clinic Backups"):
        """Create or find backup folder in Google Drive"""
        try:
            # Search for existing backup folder
            results = self.service.files().list(
                q="name='{}' and mimeType='application/vnd.google-apps.folder' and trashed=false".format(folder_name),
                fields="files(id, name)"
            ).execute()
            
            folders = results.get('files', [])
            
            if folders:
                self.backup_folder_id = folders[0]['id']
                print("Found existing backup folder: {}".format(folders[0]['name']))
            else:
                # Create new backup folder
                folder_metadata = {
                    'name': folder_name,
                    'mimeType': 'application/vnd.google-apps.folder'
                }
                folder = self.service.files().create(
                    body=folder_metadata,
                    fields='id'
                ).execute()
                self.backup_folder_id = folder.get('id')
                print("Created new backup folder with ID: {}".format(self.backup_folder_id))
            
            return True
            
        except Exception as e:
            print("Error creating/finding backup folder: {}".format(e))
            return False
    
    def upload_backup(self, file_path, custom_name=None):
        """Upload database backup to Google Drive"""
        try:
            if not os.path.exists(file_path):
                raise FileNotFoundError("Backup file not found: {}".format(file_path))
            
            if not self.backup_folder_id:
                if not self.create_backup_folder():
                    return False, "Failed to create backup folder"
            
            # Generate backup filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            if custom_name:
                filename = "{}_{}".format(custom_name, timestamp) + ".db"
            else:
                filename = "dental_clinic_backup_{}.db".format(timestamp)
            
            # File metadata
            file_metadata = {
                'name': filename,
                'parents': [self.backup_folder_id]
            }
            
            # Upload file
            media = MediaFileUpload(file_path, mimetype='application/octet-stream')
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,name,size,createdTime'
            ).execute()
            
            # Get file size in MB
            file_size = float(file.get('size', 0)) / (1024 * 1024)
            
            return True, {
                'id': file.get('id'),
                'name': file.get('name'),
                'size': "{:.2f} MB".format(file_size),
                'created': file.get('createdTime'),
                'url': "https://drive.google.com/file/d/{}/view".format(file.get('id'))
            }
            
        except Exception as e:
            error_msg = "Upload failed: {}".format(str(e))
            print(error_msg)
            return False, error_msg
    
    def list_backups(self, limit=10):
        """List recent backups from Google Drive"""
        try:
            if not self.backup_folder_id:
                if not self.create_backup_folder():
                    return []
            
            results = self.service.files().list(
                q="parents in '{}' and trashed=false".format(self.backup_folder_id),
                orderBy='createdTime desc',
                pageSize=limit,
                fields="files(id, name, size, createdTime, modifiedTime)"
            ).execute()
            
            files = results.get('files', [])
            
            backup_list = []
            for file in files:
                file_size = float(file.get('size', 0)) / (1024 * 1024)
                backup_list.append({
                    'id': file['id'],
                    'name': file['name'],
                    'size': "{:.2f} MB".format(file_size),
                    'created': file.get('createdTime'),
                    'modified': file.get('modifiedTime'),
                    'url': "https://drive.google.com/file/d/{}/view".format(file['id'])
                })
            
            return backup_list
            
        except Exception as e:
            print("Error listing backups: {}".format(e))
            return []
    
    def delete_old_backups(self, keep_count=5):
        """Delete old backups, keeping only the most recent ones"""
        try:
            backups = self.list_backups(limit=50)
            
            if len(backups) > keep_count:
                to_delete = backups[keep_count:]
                deleted_count = 0
                
                for backup in to_delete:
                    try:
                        self.service.files().delete(fileId=backup['id']).execute()
                        deleted_count += 1
                        print("Deleted old backup: {}".format(backup['name']))
                    except Exception as e:
                        print("Failed to delete {}: {}".format(backup['name'], e))
                
                return deleted_count
            
            return 0
            
        except Exception as e:
            print("Error cleaning up old backups: {}".format(e))
            return 0