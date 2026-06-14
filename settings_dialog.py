#!/usr/bin/env python3
"""
Settings dialog and configuration management for PhotosGitControl
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from typing import Dict, Optional, Callable

class SettingsDialog:
    """Settings configuration dialog"""
    
    def __init__(self, parent, current_config: Dict, save_callback: Optional[Callable] = None):
        self.parent = parent
        self.current_config = current_config.copy()
        self.save_callback = save_callback
        self.result = None
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("PhotosGitControl Settings")
        self.dialog.geometry("600x500")
        self.dialog.resizable(False, False)
        
        # Center the dialog
        self.center_dialog()
        
        # Make it modal
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Create widgets
        self.create_widgets()
        self.load_current_settings()
        
        # Handle window closing
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_cancel)
        
    def center_dialog(self):
        """Center the dialog on screen"""
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f'{width}x{height}+{x}+{y}')
        
    def create_widgets(self):
        """Create all dialog widgets"""
        # Create notebook for tabbed interface
        self.notebook = ttk.Notebook(self.dialog)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Paths tab
        self.create_paths_tab()
        
        # Sync options tab
        self.create_sync_tab()
        
        # AI settings tab
        self.create_ai_tab()
        
        # Advanced tab
        self.create_advanced_tab()
        
        # Button frame
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        # Buttons
        ttk.Button(button_frame, text="Cancel", command=self.on_cancel).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Apply", command=self.on_apply).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="OK", command=self.on_ok).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Reset to Defaults", command=self.reset_defaults).pack(side=tk.LEFT)
        
    def create_paths_tab(self):
        """Create paths configuration tab"""
        self.paths_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.paths_frame, text="Paths")
        
        # Source path
        ttk.Label(self.paths_frame, text="Source Path (iPhone Backup)", 
                 font=('Arial', 10, 'bold')).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        source_frame = ttk.Frame(self.paths_frame)
        source_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.source_path_var = tk.StringVar()
        self.source_entry = ttk.Entry(source_frame, textvariable=self.source_path_var, width=60)
        self.source_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(source_frame, text="Browse", 
                  command=lambda: self.browse_directory(self.source_path_var)).pack(side=tk.RIGHT)
        
        ttk.Label(self.paths_frame, text="Typically E:/iPhone or similar pendrive location", 
                 foreground="gray").pack(anchor=tk.W, padx=10)
        
        # Destination path
        ttk.Label(self.paths_frame, text="Destination Path (Local Storage)", 
                 font=('Arial', 10, 'bold')).pack(anchor=tk.W, padx=10, pady=(20, 5))
        
        dest_frame = ttk.Frame(self.paths_frame)
        dest_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.dest_path_var = tk.StringVar()
        self.dest_entry = ttk.Entry(dest_frame, textvariable=self.dest_path_var, width=60)
        self.dest_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(dest_frame, text="Browse", 
                  command=lambda: self.browse_directory(self.dest_path_var)).pack(side=tk.RIGHT)
        
        ttk.Label(self.paths_frame, text="Typically D:/iPhone or similar local directory", 
                 foreground="gray").pack(anchor=tk.W, padx=10)
        
        # Auto-detect button
        ttk.Button(self.paths_frame, text="Auto-detect iPhone Backup Locations", 
                  command=self.auto_detect_paths).pack(pady=20)
        
        # Path validation
        self.path_status_label = ttk.Label(self.paths_frame, text="", foreground="green")
        self.path_status_label.pack(anchor=tk.W, padx=10)
        
    def create_sync_tab(self):
        """Create sync options tab"""
        self.sync_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.sync_frame, text="Sync Options")
        
        # File filters
        ttk.Label(self.sync_frame, text="File Type Filters", 
                 font=('Arial', 10, 'bold')).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        filter_frame = ttk.LabelFrame(self.sync_frame, text="Include File Types", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Checkboxes for common file types
        self.include_photos_var = tk.BooleanVar(value=True)
        self.include_videos_var = tk.BooleanVar(value=True)
        self.include_documents_var = tk.BooleanVar(value=False)
        self.include_all_var = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(filter_frame, text="Photos (.jpg, .png, .heic, .raw)", 
                       variable=self.include_photos_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(filter_frame, text="Videos (.mp4, .mov, .avi)", 
                       variable=self.include_videos_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(filter_frame, text="Documents (.pdf, .doc, .txt)", 
                       variable=self.include_documents_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(filter_frame, text="All file types", 
                       variable=self.include_all_var).pack(anchor=tk.W, pady=2)
        
        # Custom extensions
        ttk.Label(filter_frame, text="Custom file extensions (comma-separated):").pack(anchor=tk.W, pady=(10, 2))
        self.custom_extensions_var = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.custom_extensions_var, width=50).pack(fill=tk.X, pady=2)
        
        # Sync behavior
        behavior_frame = ttk.LabelFrame(self.sync_frame, text="Sync Behavior", padding=10)
        behavior_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.overwrite_newer_var = tk.BooleanVar(value=False)
        self.create_backups_var = tk.BooleanVar(value=True)
        self.verify_checksums_var = tk.BooleanVar(value=True)
        self.preserve_timestamps_var = tk.BooleanVar(value=True)
        self.use_date_folders_var = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(behavior_frame, text="Overwrite newer destination files", 
                       variable=self.overwrite_newer_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(behavior_frame, text="Create backup copies of overwritten files", 
                       variable=self.create_backups_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(behavior_frame, text="Verify file integrity with checksums", 
                       variable=self.verify_checksums_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(behavior_frame, text="Preserve original timestamps", 
                       variable=self.preserve_timestamps_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(behavior_frame, text="Organize files in date folders (YYYY-MM-DD)", 
                       variable=self.use_date_folders_var).pack(anchor=tk.W, pady=2)
        
    def create_ai_tab(self):
        """Create AI settings tab"""
        self.ai_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.ai_frame, text="AI Assistant")
        
        # API settings
        ttk.Label(self.ai_frame, text="GROQ API Configuration", 
                 font=('Arial', 10, 'bold')).pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        api_frame = ttk.LabelFrame(self.ai_frame, text="API Settings", padding=10)
        api_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(api_frame, text="API Key:").pack(anchor=tk.W, pady=2)
        self.api_key_var = tk.StringVar()
        self.api_key_entry = ttk.Entry(api_frame, textvariable=self.api_key_var, width=60, show="*")
        self.api_key_entry.pack(fill=tk.X, pady=2)
        
        # Show/hide API key
        self.show_api_key_var = tk.BooleanVar()
        ttk.Checkbutton(api_frame, text="Show API key", variable=self.show_api_key_var, 
                       command=self.toggle_api_key_visibility).pack(anchor=tk.W, pady=5)
        
        ttk.Button(api_frame, text="Test API Connection", 
                  command=self.test_api_connection).pack(pady=5)
        
        # AI behavior
        behavior_frame = ttk.LabelFrame(self.ai_frame, text="AI Behavior", padding=10)
        behavior_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.auto_analyze_var = tk.BooleanVar(value=True)
        self.smart_suggestions_var = tk.BooleanVar(value=True)
        self.conflict_resolution_var = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(behavior_frame, text="Automatically analyze files on scan", 
                       variable=self.auto_analyze_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(behavior_frame, text="Enable smart sync suggestions", 
                       variable=self.smart_suggestions_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(behavior_frame, text="AI-assisted conflict resolution", 
                       variable=self.conflict_resolution_var).pack(anchor=tk.W, pady=2)
        
        # Model settings
        ttk.Label(behavior_frame, text="AI Model:").pack(anchor=tk.W, pady=(10, 2))
        self.ai_model_var = tk.StringVar(value="llama-3.1-8b-instant")
        model_combo = ttk.Combobox(behavior_frame, textvariable=self.ai_model_var, 
                                  values=["llama-3.1-8b-instant", "llama-3.1-70b-versatile", "mixtral-8x7b-32768"])
        model_combo.pack(fill=tk.X, pady=2)
        
    def create_advanced_tab(self):
        """Create advanced settings tab"""
        self.advanced_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.advanced_frame, text="Advanced")
        
        # Performance settings
        perf_frame = ttk.LabelFrame(self.advanced_frame, text="Performance", padding=10)
        perf_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(perf_frame, text="Max concurrent file operations:").pack(anchor=tk.W, pady=2)
        self.max_workers_var = tk.StringVar(value="4")
        ttk.Spinbox(perf_frame, from_=1, to=16, textvariable=self.max_workers_var, width=10).pack(anchor=tk.W, pady=2)
        
        ttk.Label(perf_frame, text="File buffer size (KB):").pack(anchor=tk.W, pady=(10, 2))
        self.buffer_size_var = tk.StringVar(value="64")
        ttk.Spinbox(perf_frame, from_=16, to=1024, increment=16, textvariable=self.buffer_size_var, width=10).pack(anchor=tk.W, pady=2)
        
        # Logging settings
        log_frame = ttk.LabelFrame(self.advanced_frame, text="Logging", padding=10)
        log_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.enable_logging_var = tk.BooleanVar(value=True)
        self.verbose_logging_var = tk.BooleanVar(value=False)
        self.log_to_file_var = tk.BooleanVar(value=True)
        
        ttk.Checkbutton(log_frame, text="Enable logging", variable=self.enable_logging_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(log_frame, text="Verbose logging", variable=self.verbose_logging_var).pack(anchor=tk.W, pady=2)
        ttk.Checkbutton(log_frame, text="Log to file", variable=self.log_to_file_var).pack(anchor=tk.W, pady=2)
        
        # Interface settings
        interface_frame = ttk.LabelFrame(self.advanced_frame, text="Interface", padding=10)
        interface_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Label(interface_frame, text="Theme:").pack(anchor=tk.W, pady=2)
        self.theme_var = tk.StringVar(value="default")
        theme_combo = ttk.Combobox(interface_frame, textvariable=self.theme_var, 
                                  values=["default", "dark", "light"])
        theme_combo.pack(fill=tk.X, pady=2)
        
        self.auto_refresh_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(interface_frame, text="Auto-refresh file comparison", 
                       variable=self.auto_refresh_var).pack(anchor=tk.W, pady=5)
        
    def browse_directory(self, path_var):
        """Browse for directory"""
        current_path = path_var.get()
        if not current_path or not os.path.exists(current_path):
            current_path = os.path.expanduser("~")
            
        directory = filedialog.askdirectory(
            title="Select Directory",
            initialdir=current_path
        )
        
        if directory:
            path_var.set(directory)
            self.validate_paths()
            
    def auto_detect_paths(self):
        """Auto-detect common iPhone backup locations"""
        # Common iPhone backup locations
        possible_sources = [
            "E:/iPhone", "F:/iPhone", "G:/iPhone",  # Common USB drive letters
            "E:/DCIM", "F:/DCIM", "G:/DCIM",        # iPhone camera folder
        ]
        
        possible_destinations = [
            "D:/iPhone", "C:/Users/" + os.getenv("USERNAME", "") + "/iPhone",
            "C:/iPhone", "D:/Photos/iPhone"
        ]
        
        # Find existing source
        found_source = None
        for path in possible_sources:
            if os.path.exists(path):
                found_source = path
                break
                
        # Find or suggest destination
        found_dest = None
        for path in possible_destinations:
            if os.path.exists(path):
                found_dest = path
                break
        
        if not found_dest:
            found_dest = possible_destinations[0]  # Default suggestion
            
        if found_source:
            self.source_path_var.set(found_source)
            messagebox.showinfo("Auto-detect", f"Found iPhone backup at: {found_source}")
        else:
            messagebox.showwarning("Auto-detect", "Could not find iPhone backup. Please select manually.")
            
        self.dest_path_var.set(found_dest)
        self.validate_paths()
        
    def validate_paths(self):
        """Validate selected paths"""
        source = self.source_path_var.get()
        dest = self.dest_path_var.get()
        
        status_messages = []
        
        if source:
            if os.path.exists(source):
                file_count = sum(len(files) for _, _, files in os.walk(source))
                status_messages.append(f"✓ Source: {file_count} files found")
            else:
                status_messages.append("✗ Source path does not exist")
                
        if dest:
            if os.path.exists(dest):
                status_messages.append("✓ Destination path exists")
            else:
                status_messages.append("⚠ Destination will be created")
                
        self.path_status_label.config(text=" | ".join(status_messages))
        
    def toggle_api_key_visibility(self):
        """Toggle API key visibility"""
        if self.show_api_key_var.get():
            self.api_key_entry.config(show="")
        else:
            self.api_key_entry.config(show="*")
            
    def test_api_connection(self):
        """Test GROQ API connection"""
        api_key = self.api_key_var.get().strip()
        if not api_key:
            messagebox.showwarning("Warning", "Please enter an API key first")
            return
            
        # Test the API connection
        try:
            import requests
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            # Simple test request
            payload = {
                "messages": [{"role": "user", "content": "Hello, please respond with 'API test successful'"}],
                "model": self.ai_model_var.get(),
                "max_tokens": 10
            }
            
            response = requests.post("https://api.groq.com/openai/v1/chat/completions", 
                                   headers=headers, json=payload, timeout=10)
            
            if response.status_code == 200:
                messagebox.showinfo("Success", "✅ API connection successful!")
            else:
                messagebox.showerror("Error", f"API test failed: {response.status_code}\n{response.text}")
                
        except Exception as e:
            messagebox.showerror("Error", f"API test failed: {str(e)}")
            
    def load_current_settings(self):
        """Load current settings into the dialog"""
        # Paths
        self.source_path_var.set(self.current_config.get('source_path', 'E:/iPhone'))
        self.dest_path_var.set(self.current_config.get('dest_path', 'D:/iPhone'))
        
        # File filters
        filters = self.current_config.get('file_filters', {})
        self.include_photos_var.set(filters.get('include_photos', True))
        self.include_videos_var.set(filters.get('include_videos', True))
        self.include_documents_var.set(filters.get('include_documents', False))
        self.include_all_var.set(filters.get('include_all', False))
        self.custom_extensions_var.set(filters.get('custom_extensions', ''))
        
        # Sync behavior
        sync_behavior = self.current_config.get('sync_behavior', {})
        self.overwrite_newer_var.set(sync_behavior.get('overwrite_newer', False))
        self.create_backups_var.set(sync_behavior.get('create_backups', True))
        self.verify_checksums_var.set(sync_behavior.get('verify_checksums', True))
        self.preserve_timestamps_var.set(sync_behavior.get('preserve_timestamps', True))
        self.use_date_folders_var.set(sync_behavior.get('use_date_folders', True))
        
        # AI settings
        ai_settings = self.current_config.get('ai_settings', {})
        self.api_key_var.set(ai_settings.get('api_key', ''))
        self.auto_analyze_var.set(ai_settings.get('auto_analyze', True))
        self.smart_suggestions_var.set(ai_settings.get('smart_suggestions', True))
        self.conflict_resolution_var.set(ai_settings.get('conflict_resolution', False))
        self.ai_model_var.set(ai_settings.get('model', 'llama-3.1-8b-instant'))
        
        # Advanced settings
        advanced = self.current_config.get('advanced', {})
        self.max_workers_var.set(str(advanced.get('max_workers', 4)))
        self.buffer_size_var.set(str(advanced.get('buffer_size_kb', 64)))
        self.enable_logging_var.set(advanced.get('enable_logging', True))
        self.verbose_logging_var.set(advanced.get('verbose_logging', False))
        self.log_to_file_var.set(advanced.get('log_to_file', True))
        self.theme_var.set(advanced.get('theme', 'default'))
        self.auto_refresh_var.set(advanced.get('auto_refresh', False))
        
        # Validate paths
        self.validate_paths()
        
    def get_settings(self) -> Dict:
        """Get current settings from the dialog"""
        return {
            'source_path': self.source_path_var.get().strip(),
            'dest_path': self.dest_path_var.get().strip(),
            'file_filters': {
                'include_photos': self.include_photos_var.get(),
                'include_videos': self.include_videos_var.get(),
                'include_documents': self.include_documents_var.get(),
                'include_all': self.include_all_var.get(),
                'custom_extensions': self.custom_extensions_var.get().strip()
            },
            'sync_behavior': {
                'overwrite_newer': self.overwrite_newer_var.get(),
                'create_backups': self.create_backups_var.get(),
                'verify_checksums': self.verify_checksums_var.get(),
                'preserve_timestamps': self.preserve_timestamps_var.get(),
                'use_date_folders': self.use_date_folders_var.get()
            },
            'ai_settings': {
                'api_key': self.api_key_var.get().strip(),
                'auto_analyze': self.auto_analyze_var.get(),
                'smart_suggestions': self.smart_suggestions_var.get(),
                'conflict_resolution': self.conflict_resolution_var.get(),
                'model': self.ai_model_var.get()
            },
            'advanced': {
                'max_workers': int(self.max_workers_var.get()),
                'buffer_size_kb': int(self.buffer_size_var.get()),
                'enable_logging': self.enable_logging_var.get(),
                'verbose_logging': self.verbose_logging_var.get(),
                'log_to_file': self.log_to_file_var.get(),
                'theme': self.theme_var.get(),
                'auto_refresh': self.auto_refresh_var.get()
            }
        }
        
    def reset_defaults(self):
        """Reset all settings to defaults"""
        if messagebox.askyesno("Reset Settings", "Reset all settings to default values?"):
            self.current_config = self.get_default_config()
            self.load_current_settings()
            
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
                'api_key': '',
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
        
    def on_ok(self):
        """Handle OK button"""
        if self.apply_settings():
            self.result = "ok"
            self.dialog.destroy()
            
    def on_apply(self):
        """Handle Apply button"""
        self.apply_settings()
        
    def on_cancel(self):
        """Handle Cancel button"""
        self.result = "cancel"
        self.dialog.destroy()
        
    def apply_settings(self) -> bool:
        """Apply current settings"""
        try:
            settings = self.get_settings()
            
            # Validate required fields
            if not settings['source_path']:
                messagebox.showerror("Error", "Source path is required")
                self.notebook.select(0)  # Switch to paths tab
                return False
                
            if not settings['dest_path']:
                messagebox.showerror("Error", "Destination path is required")
                self.notebook.select(0)  # Switch to paths tab
                return False
                
            # Validate paths
            if not os.path.exists(settings['source_path']):
                if not messagebox.askyesno("Warning", f"Source path does not exist: {settings['source_path']}\n\nContinue anyway?"):
                    return False
                    
            # Create destination directory if it doesn't exist
            if not os.path.exists(settings['dest_path']):
                try:
                    os.makedirs(settings['dest_path'], exist_ok=True)
                except Exception as e:
                    messagebox.showerror("Error", f"Cannot create destination directory: {e}")
                    return False
                    
            # Save settings
            if self.save_callback:
                self.save_callback(settings)
                
            messagebox.showinfo("Success", "Settings applied successfully")
            return True
            
        except Exception as e:
            messagebox.showerror("Error", f"Error applying settings: {e}")
            return False
            
    def show(self):
        """Show the dialog and return result"""
        self.dialog.wait_window()
        return self.result