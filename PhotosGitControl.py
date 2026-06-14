#!/usr/bin/env python3
"""
PhotosGitControl - Simple Clean UI Version
Functional iPhone sync manager with clean, minimal interface
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import os
import json
import hashlib
import shutil
import threading
from datetime import datetime
from pathlib import Path
import requests
from typing import Dict, List, Optional, Tuple
from file_sync import FileSyncManager, SyncHistory, create_sync_operations, estimate_sync_time, format_duration, format_bytes
from settings_dialog import SettingsDialog

# Configuration
CONFIG_FILE = "pgc_config.json"
STATE_FILE = "pgc_state.json"
GROQ_API_KEY = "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"
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

class FileStatus:
    """Enum-like class for file statuses"""
    NEW = "new"
    MODIFIED = "modified"
    SYNCED = "synced"
    DELETED = "deleted"
    CONFLICT = "conflict"

class AIAssistant:
    """Handle GROQ API interactions for AI assistance"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def analyze_files(self, file_info: Dict, use_date_folders: bool = True) -> str:
        """Analyze files and provide AI recommendations"""
        try:
            date_info = ""
            if use_date_folders:
                today = datetime.now().strftime("%d-%B-%Y")
                date_info = f"Files will be organized in date folder: {today}\n"
            
            duplicate_info = ""
            synced_files = file_info.get('synced_files', [])
            if synced_files:
                duplicate_info = f"Already synced files: {len(synced_files)} (smart duplicate detection active)\n"
            
            prompt = f"""
            Analyze this iPhone file sync situation with smart duplicate detection:
            
            New files to sync: {len(file_info.get('new_files', []))} files (never synced before)
            Modified files: {len(file_info.get('modified_files', []))} files
            {duplicate_info}Potential conflicts: {len(file_info.get('conflicts', []))} files
            
            File types present: {', '.join(file_info.get('file_types', []))}
            {date_info}
            Note: System scans ONLY within iPhone folder to prevent duplicates across date folders.
            
            Please provide:
            1. Priority recommendations for syncing these iPhone photos/videos
            2. Storage optimization tips (the system prevents duplicates automatically)
            3. Organization suggestions for date-based iPhone media management
            
            Keep response concise and actionable.
            """
            
            payload = {
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "model": "llama-3.1-8b-instant",
                "max_tokens": 500
            }
            
            response = requests.post(GROQ_API_URL, headers=self.headers, json=payload, timeout=10)
            
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            else:
                return f"AI analysis unavailable (Status: {response.status_code})"
                
        except Exception as e:
            return f"AI analysis error: {str(e)}"

class FileManager:
    """Handle file operations and comparisons"""
    
    def __init__(self):
        self.source_path = "E:/iPhone"
        self.dest_path = "D:/iPhone"
        
    def get_file_hash(self, filepath: str) -> str:
        """Calculate MD5 hash of a file"""
        try:
            hash_md5 = hashlib.md5()
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception:
            return ""
    
    def scan_directory(self, path: str) -> Dict:
        """Scan directory and return file information"""
        files_info = {}
        try:
            if not os.path.exists(path):
                return files_info
                
            for root, dirs, files in os.walk(path):
                for file in files:
                    filepath = os.path.join(root, file)
                    relative_path = os.path.relpath(filepath, path)
                    
                    try:
                        stat = os.stat(filepath)
                        files_info[relative_path] = {
                            'size': stat.st_size,
                            'modified': stat.st_mtime,
                            'hash': self.get_file_hash(filepath),
                            'full_path': filepath
                        }
                    except Exception as e:
                        print(f"Error scanning {filepath}: {e}")
                        
        except Exception as e:
            print(f"Error scanning directory {path}: {e}")
            
        return files_info
    
    def scan_all_date_folders(self, dest_path: str) -> Dict:
        """Scan ONLY the iPhone folder and its date subfolders to find existing files"""
        all_files = {}
        
        try:
            if not os.path.exists(dest_path):
                return all_files
            
            # First, scan files directly in the iPhone folder (non-date organized files)
            direct_files = self.scan_directory(dest_path)
            for rel_path, file_info in direct_files.items():
                # Skip if this is a date folder (YYYY-MM-DD pattern)
                if not self.is_date_folder_path(rel_path):
                    all_files[rel_path] = file_info
                    file_info['location_type'] = 'direct'
                    file_info['full_path'] = os.path.join(dest_path, rel_path)
            
            # Then scan ONLY date folders within the iPhone directory
            for item in os.listdir(dest_path):
                item_path = os.path.join(dest_path, item)
                if os.path.isdir(item_path) and self.is_date_folder_name(item):
                    # This is a date folder within iPhone directory, scan its contents
                    date_folder_files = self.scan_directory(item_path)
                    for rel_path, file_info in date_folder_files.items():
                        # Store with original relative path (without date folder prefix)
                        if rel_path not in all_files:  # Prefer first occurrence
                            all_files[rel_path] = file_info
                            # Store metadata about where we found it
                            file_info['date_folder'] = item
                            file_info['location_type'] = 'date_folder'
                            file_info['full_path'] = os.path.join(item_path, rel_path)
                        
        except Exception as e:
            print(f"Error scanning iPhone date folders in {dest_path}: {e}")
            
        return all_files
    
    def is_date_folder_name(self, folder_name: str) -> bool:
        """Check if a folder name matches DD-MonthName-YYYY pattern"""
        import re
        # Pattern for DD-MonthName-YYYY (e.g., 11-October-2025)
        pattern = r'^\d{2}-(January|February|March|April|May|June|July|August|September|October|November|December)-\d{4}$'
        return bool(re.match(pattern, folder_name))
    
    def is_date_folder_path(self, rel_path: str) -> bool:
        """Check if relative path starts with a date folder"""
        parts = rel_path.split(os.sep)
        if parts:
            return self.is_date_folder_name(parts[0])
        return False
    
    def find_file_in_dest(self, rel_path: str, source_info: Dict, dest_files_all: Dict) -> Optional[Dict]:
        """Find if a file exists anywhere in destination folders"""
        # Direct path match
        if rel_path in dest_files_all:
            return dest_files_all[rel_path]
        
        # Check by hash for duplicate detection (same content, different name/location)
        source_hash = source_info.get('hash', '')
        if source_hash:
            for dest_rel_path, dest_info in dest_files_all.items():
                if dest_info.get('hash', '') == source_hash:
                    # Same file content found, even if path is different
                    dest_info['duplicate_of'] = rel_path
                    return dest_info
        
        return None
    
    def compare_directories(self) -> Dict:
        """Compare source and destination directories with date folder awareness"""
        source_files = self.scan_directory(self.source_path)
        dest_files_all = self.scan_all_date_folders(self.dest_path)
        
        comparison = {
            'new_files': [],
            'modified_files': [],
            'synced_files': [],
            'deleted_files': [],
            'conflicts': [],
            'file_types': set()
        }
        
        # Check for new and modified files
        for rel_path, source_info in source_files.items():
            file_ext = Path(rel_path).suffix.lower()
            comparison['file_types'].add(file_ext)
            
            # Check if this file exists anywhere in destination (including date folders)
            existing_file = self.find_file_in_dest(rel_path, source_info, dest_files_all)
            
            if not existing_file:
                # Truly new file - doesn't exist anywhere in destination
                comparison['new_files'].append({
                    'path': rel_path,
                    'size': source_info['size'],
                    'modified': source_info['modified'],
                    'status': FileStatus.NEW
                })
            else:
                dest_info = existing_file
                if source_info['hash'] != dest_info['hash']:
                    if source_info['modified'] > dest_info['modified']:
                        comparison['modified_files'].append({
                            'path': rel_path,
                            'size': source_info['size'],
                            'modified': source_info['modified'],
                            'status': FileStatus.MODIFIED,
                            'existing_location': dest_info.get('full_path', '')
                        })
                    else:
                        comparison['conflicts'].append({
                            'path': rel_path,
                            'size': source_info['size'],
                            'modified': source_info['modified'],
                            'status': FileStatus.CONFLICT,
                            'existing_location': dest_info.get('full_path', '')
                        })
                else:
                    comparison['synced_files'].append({
                        'path': rel_path,
                        'size': source_info['size'],
                        'modified': source_info['modified'],
                        'status': FileStatus.SYNCED,
                        'existing_location': dest_info.get('full_path', '')
                    })
        
        comparison['file_types'] = list(comparison['file_types'])
        return comparison

class SimplePhotoApp:
    """Simple, clean UI for PhotosGitControl"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("PhotosGitControl - iPhone Sync Manager")
        self.root.geometry("1100x700")
        
        # Initialize components
        self.file_manager = FileManager()
        self.ai_assistant = AIAssistant(GROQ_API_KEY)
        self.comparison_data = {}
        self.selected_files = set()
        self.sync_manager = FileSyncManager(
            progress_callback=self.on_sync_progress,
            status_callback=self.on_sync_status
        )
        self.sync_history = SyncHistory()
        self.config = {}
        
        # Load configuration
        self.load_config()
        
        # Create simple, clean GUI
        self.create_simple_ui()
        
        # Initial setup
        self.show_welcome()
        
    def load_config(self):
        """Load application configuration"""
        try:
            if os.path.exists(CONFIG_FILE):
                with open(CONFIG_FILE, 'r') as f:
                    self.config = json.load(f)
            else:
                self.config = self.get_default_config()
            
            # Update file manager paths
            self.file_manager.source_path = self.config.get('source_path', 'E:/iPhone')
            self.file_manager.dest_path = self.config.get('dest_path', 'D:/iPhone')
            
            # Update AI assistant API key
            ai_settings = self.config.get('ai_settings', {})
            api_key = ai_settings.get('api_key', GROQ_API_KEY)
            if api_key:
                self.ai_assistant = AIAssistant(api_key)
                
        except Exception as e:
            print(f"Error loading config: {e}")
            self.config = self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """Get default configuration"""
        return {
            'source_path': 'E:/iPhone',
            'dest_path': 'D:/iPhone',
            'file_filters': {
                'include_photos': True,
                'include_videos': True,
                'include_documents': False,
                'include_all': False,
                'custom_extensions': ''
            },
            'sync_behavior': {
                'overwrite_newer': False,
                'create_backups': True,
                'verify_checksums': True,
                'preserve_timestamps': True,
                'use_date_folders': True
            },
            'ai_settings': {
                'api_key': GROQ_API_KEY,
                'auto_analyze': True,
                'smart_suggestions': True,
                'conflict_resolution': False,
                'model': 'llama-3.1-8b-instant'
            },
            'advanced': {
                'max_workers': 4,
                'buffer_size_kb': 64,
                'enable_logging': True,
                'verbose_logging': False,
                'log_to_file': True,
                'theme': 'default',
                'auto_refresh': False
            }
        }
    
    def create_simple_ui(self):
        """Create simple, clean interface"""
        
        # Top toolbar - simple and clean
        toolbar = tk.Frame(self.root, bg='#f0f0f0', height=60)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        toolbar.pack_propagate(False)
        
        # Title
        title = tk.Label(toolbar, text="📱 PhotosGitControl", 
                        font=('Arial', 14, 'bold'), 
                        bg='#f0f0f0')
        title.pack(side=tk.LEFT, padx=10, pady=15)
        
        # Simple buttons
        tk.Button(toolbar, text="⚙️ Settings", 
                 command=self.show_settings,
                 font=('Arial', 10),
                 padx=15).pack(side=tk.RIGHT, padx=5, pady=15)
        
        tk.Button(toolbar, text="🤖 AI Help", 
                 command=self.get_ai_analysis,
                 font=('Arial', 10),
                 padx=15).pack(side=tk.RIGHT, padx=5, pady=15)
        
        tk.Button(toolbar, text="🔄 Sync All", 
                 command=self.sync_selected_files,
                 font=('Arial', 10, 'bold'),
                 bg='#4CAF50', fg='white',
                 padx=20).pack(side=tk.RIGHT, padx=5, pady=15)
        
        tk.Button(toolbar, text="🔍 Scan", 
                 command=self.refresh_comparison,
                 font=('Arial', 10),
                 bg='#2196F3', fg='white',
                 padx=20).pack(side=tk.RIGHT, padx=5, pady=15)
        
        # Main content area
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5)
        
        # Left panel - File list
        left_frame = tk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        tk.Label(left_frame, text="📁 Files Comparison", 
                font=('Arial', 12, 'bold')).pack(pady=5)
        
        # Simple treeview
        tree_frame = tk.Frame(left_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        self.tree = ttk.Treeview(tree_frame, columns=('Size', 'Status'), show='tree headings')
        self.tree.heading('#0', text='File/Folder')
        self.tree.heading('Size', text='Size')
        self.tree.heading('Status', text='Status')
        
        self.tree.column('#0', width=400)
        self.tree.column('Size', width=100)
        self.tree.column('Status', width=100)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Right panel - Details
        right_frame = tk.Frame(main_frame, width=300)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        right_frame.pack_propagate(False)
        
        tk.Label(right_frame, text="📊 Information", 
                font=('Arial', 12, 'bold')).pack(pady=5)
        
        self.info_text = scrolledtext.ScrolledText(right_frame, height=20, width=40)
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Status bar - simple
        status_frame = tk.Frame(self.root, bg='#e0e0e0', height=30)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        
        self.status_label = tk.Label(status_frame, textvariable=self.status_var,
                                   bg='#e0e0e0', font=('Arial', 9))
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var,
                                          length=200, maximum=100)
        self.progress_bar.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # Bind events
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
    
    def show_welcome(self):
        """Show simple welcome message"""
        welcome = """Welcome to PhotosGitControl!

Simple iPhone sync manager with smart features:

📱 Connect your iPhone backup drive (E:/iPhone)
💾 Sync to organized folders (D:/iPhone/DD-MonthName-YYYY/)
🔍 Smart duplicate detection
🤖 AI-powered recommendations

Click "🔍 Scan" to start!"""
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, welcome)
    
    def refresh_comparison(self):
        """Refresh file comparison"""
        self.status_var.set("Scanning directories...")
        self.progress_var.set(25)
        self.root.update()
        
        try:
            self.comparison_data = self.file_manager.compare_directories()
            self.progress_var.set(75)
            self.populate_tree()
            self.update_info()
            self.progress_var.set(100)
            
            new_count = len(self.comparison_data.get('new_files', []))
            modified_count = len(self.comparison_data.get('modified_files', []))
            synced_count = len(self.comparison_data.get('synced_files', []))
            
            self.status_var.set(f"Found: {new_count} new, {modified_count} modified, {synced_count} synced")
            
            # Reset progress after 2 seconds
            self.root.after(2000, lambda: self.progress_var.set(0))
            
        except Exception as e:
            self.progress_var.set(0)
            self.status_var.set(f"Scan error: {str(e)}")
            messagebox.showerror("Error", f"Scanning failed:\n\n{e}")
    
    def populate_tree(self):
        """Populate tree with files"""
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        categories = [
            ("🆕 New Files", self.comparison_data.get('new_files', [])),
            ("📝 Modified Files", self.comparison_data.get('modified_files', [])),
            ("✅ Already Synced", self.comparison_data.get('synced_files', [])),
            ("⚠️ Conflicts", self.comparison_data.get('conflicts', [])),
        ]
        
        for category_name, files in categories:
            if not files:
                continue
            
            category_id = self.tree.insert("", tk.END, text=f"{category_name} ({len(files)})",
                                         values=("", ""), open=True)
            
            for file_info in files:
                file_path = file_info['path']
                size = self.format_file_size(file_info['size'])
                status = file_info['status'].title()
                
                self.tree.insert(category_id, tk.END, text=file_path,
                               values=(size, status))
    
    def format_file_size(self, size_bytes):
        """Format file size"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        import math
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        return f"{s} {size_names[i]}"
    
    def on_tree_select(self, event):
        """Handle tree selection"""
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            self.show_item_details(item)
    
    def show_item_details(self, item):
        """Show details for selected item"""
        item_text = self.tree.item(item, 'text')
        item_values = self.tree.item(item, 'values')
        
        if len(item_values) == 2 and item_values[0]:  # It's a file
            details = f"File: {item_text}\n"
            details += f"Size: {item_values[0]}\n"
            details += f"Status: {item_values[1]}\n\n"
            
            # Add paths
            source_path = os.path.join(self.file_manager.source_path, item_text)
            
            sync_behavior = self.config.get('sync_behavior', {})
            use_date_folders = sync_behavior.get('use_date_folders', True)
            
            if use_date_folders:
                today_folder = datetime.now().strftime("%d-%B-%Y")
                dest_path = os.path.join(self.file_manager.dest_path, today_folder, item_text)
            else:
                dest_path = os.path.join(self.file_manager.dest_path, item_text)
            
            details += f"From: {source_path}\n"
            details += f"To: {dest_path}\n"
            
        else:
            details = f"Category: {item_text}\n\nSelect a file to view details."
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, details)
    
    def update_info(self):
        """Update information panel"""
        if not self.comparison_data:
            return
        
        info = "=== SYNC OVERVIEW ===\n\n"
        info += f"📱 Source: {self.file_manager.source_path}\n"
        info += f"💾 Destination: {self.file_manager.dest_path}\n\n"
        
        new_count = len(self.comparison_data.get('new_files', []))
        modified_count = len(self.comparison_data.get('modified_files', []))
        synced_count = len(self.comparison_data.get('synced_files', []))
        conflicts = len(self.comparison_data.get('conflicts', []))
        
        info += f"🆕 New files: {new_count}\n"
        info += f"📝 Modified files: {modified_count}\n"
        info += f"✅ Already synced: {synced_count}\n"
        info += f"⚠️ Conflicts: {conflicts}\n\n"
        
        if new_count > 0 or modified_count > 0:
            info += "Click '🔄 Sync All' to start syncing!\n\n"
        
        # File types
        file_types = self.comparison_data.get('file_types', [])
        if file_types:
            info += "File types found:\n"
            for ext in sorted(file_types):
                if ext:
                    info += f"  • {ext}\n"
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, info)
    
    def sync_selected_files(self):
        """Start sync process"""
        if not self.comparison_data:
            messagebox.showwarning("Warning", "Please scan first!")
            return
        
        files_to_sync = []
        files_to_sync.extend(self.comparison_data.get('new_files', []))
        files_to_sync.extend(self.comparison_data.get('modified_files', []))
        
        if not files_to_sync:
            messagebox.showinfo("Info", "No files need syncing!")
            return
        
        # Get sync settings
        sync_behavior = self.config.get('sync_behavior', {})
        use_date_folders = sync_behavior.get('use_date_folders', True)
        
        # Calculate sync info
        total_size = sum(f['size'] for f in files_to_sync)
        estimated_time = estimate_sync_time(create_sync_operations(
            files_to_sync, self.file_manager.dest_path, self.file_manager.source_path, use_date_folders))
        
        # Show confirmation with details
        message = f"Ready to sync {len(files_to_sync)} files\n"
        message += f"Total size: {format_bytes(total_size)}\n"
        message += f"Estimated time: {format_duration(estimated_time)}\n\n"
        
        if use_date_folders:
            today_folder = datetime.now().strftime("%d-%B-%Y")
            message += f"Files will be organized in: {self.file_manager.dest_path}\\{today_folder}\n\n"
        
        message += "Continue with sync?"
        
        if messagebox.askyesno("Confirm Sync", message):
            self.start_sync_process(files_to_sync)
    
    def start_sync_process(self, files_to_sync: list):
        """Actually start the sync process"""
        try:
            # Get date folders setting
            sync_behavior = self.config.get('sync_behavior', {})
            use_date_folders = sync_behavior.get('use_date_folders', True)
            
            # Create sync operations
            operations = create_sync_operations(
                files_to_sync, 
                self.file_manager.dest_path, 
                self.file_manager.source_path,
                use_date_folders
            )
            
            # Add operations to sync manager
            self.sync_manager.add_sync_operations(operations)
            
            # Start sync
            if self.sync_manager.start_sync():
                self.status_var.set("Starting synchronization...")
            else:
                messagebox.showwarning("Warning", "Sync already in progress")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error starting sync: {e}")
            self.status_var.set("Sync failed")
    
    def get_ai_analysis(self):
        """Get AI analysis"""
        if not self.comparison_data:
            messagebox.showwarning("Warning", "Please scan first!")
            return
        
        self.status_var.set("Getting AI analysis...")
        
        def run_analysis():
            try:
                sync_behavior = self.config.get('sync_behavior', {})
                use_date_folders = sync_behavior.get('use_date_folders', True)
                
                analysis = self.ai_assistant.analyze_files(self.comparison_data, use_date_folders)
                
                self.root.after(0, lambda: self.show_ai_result(analysis))
            except Exception as e:
                self.root.after(0, lambda: self.show_ai_result(f"AI Error: {e}"))
        
        threading.Thread(target=run_analysis, daemon=True).start()
    
    def show_ai_result(self, analysis):
        """Show AI analysis result"""
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, f"🤖 AI ANALYSIS\n{'-'*30}\n\n{analysis}")
        self.status_var.set("AI analysis complete")
    
    def show_settings(self):
        """Show settings dialog"""
        dialog = SettingsDialog(self.root, self.config, self.save_config)
        result = dialog.show()
        
        if result == "ok":
            self.status_var.set("Settings updated")
    
    def save_config(self, new_config: Optional[Dict] = None):
        """Save configuration"""
        try:
            if new_config:
                self.config.update(new_config)
                # Update file manager paths
                self.file_manager.source_path = self.config.get('source_path', 'E:/iPhone')
                self.file_manager.dest_path = self.config.get('dest_path', 'D:/iPhone')
            
            self.config['last_updated'] = datetime.now().isoformat()
            
            with open(CONFIG_FILE, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def on_sync_progress(self, progress_info: Dict):
        """Handle sync progress"""
        overall_progress = progress_info.get('overall_progress', 0)
        self.progress_var.set(overall_progress)
        
        current_file = progress_info.get('current_operation', '')
        if current_file:
            filename = os.path.basename(current_file)
            self.status_var.set(f"Syncing: {filename}")
    
    def on_sync_status(self, status_message: str):
        """Handle sync status"""
        self.status_var.set(status_message)
        
        # If sync completed, refresh and show success
        if "completed successfully" in status_message.lower():
            self.root.after(1000, self.on_sync_completed)
        elif "cancelled" in status_message.lower() or "error" in status_message.lower():
            self.progress_var.set(0)
    
    def on_sync_completed(self):
        """Handle sync completion"""
        try:
            # Reset progress bar
            self.progress_var.set(0)
            
            # Show success message
            messagebox.showinfo("Success", "File synchronization completed successfully!")
            
            # Refresh the comparison to show updated status
            self.refresh_comparison()
            
        except Exception as e:
            print(f"Error handling sync completion: {e}")

def main():
    """Main entry point"""
    root = tk.Tk()
    app = SimplePhotoApp(root)
    
    def on_closing():
        app.save_config()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()