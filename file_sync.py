#!/usr/bin/env python3
"""
File synchronization module for PhotosGitControl
Handles actual file copying/syncing operations with progress tracking
"""

import os
import shutil
import threading
from pathlib import Path
from typing import List, Dict, Callable, Optional
import time
from datetime import datetime

class SyncOperation:
    """Represents a single file sync operation"""
    
    def __init__(self, source_path: str, dest_path: str, operation_type: str):
        self.source_path = source_path
        self.dest_path = dest_path
        self.operation_type = operation_type  # 'copy', 'update', 'delete'
        self.size = 0
        self.status = 'pending'  # 'pending', 'in_progress', 'completed', 'failed'
        self.error_message = None
        self.progress = 0.0
        
        try:
            if os.path.exists(source_path):
                self.size = os.path.getsize(source_path)
        except Exception:
            self.size = 0

class FileSyncManager:
    """Manages file synchronization operations with progress tracking"""
    
    def __init__(self, progress_callback: Optional[Callable] = None, 
                 status_callback: Optional[Callable] = None):
        self.progress_callback = progress_callback
        self.status_callback = status_callback
        self.is_syncing = False
        self.cancel_requested = False
        self.total_operations = 0
        self.completed_operations = 0
        self.total_bytes = 0
        self.copied_bytes = 0
        self.current_operation = None
        self.sync_thread = None
        
    def add_sync_operations(self, operations: List[SyncOperation]):
        """Add sync operations to the queue"""
        self.operations = operations
        self.total_operations = len(operations)
        self.completed_operations = 0
        self.total_bytes = sum(op.size for op in operations)
        self.copied_bytes = 0
        
    def start_sync(self):
        """Start synchronization in a background thread"""
        if self.is_syncing:
            return False
            
        self.is_syncing = True
        self.cancel_requested = False
        self.sync_thread = threading.Thread(target=self._sync_worker, daemon=True)
        self.sync_thread.start()
        return True
        
    def cancel_sync(self):
        """Cancel ongoing synchronization"""
        self.cancel_requested = True
        
    def _sync_worker(self):
        """Worker thread for synchronization"""
        try:
            for i, operation in enumerate(self.operations):
                if self.cancel_requested:
                    self._update_status("Sync cancelled by user")
                    break
                    
                self.current_operation = operation
                operation.status = 'in_progress'
                
                self._update_status(f"Processing {os.path.basename(operation.source_path)}...")
                
                try:
                    if operation.operation_type == 'copy':
                        self._copy_file(operation)
                    elif operation.operation_type == 'update':
                        self._update_file(operation)
                    elif operation.operation_type == 'delete':
                        self._delete_file(operation)
                        
                    operation.status = 'completed'
                    operation.progress = 100.0
                    
                except Exception as e:
                    operation.status = 'failed'
                    operation.error_message = str(e)
                    
                self.completed_operations += 1
                self._update_progress()
                
            if not self.cancel_requested:
                self._update_status("Synchronization completed successfully")
            
        except Exception as e:
            self._update_status(f"Sync error: {e}")
        finally:
            self.is_syncing = False
            self.current_operation = None
            
    def _copy_file(self, operation: SyncOperation):
        """Copy a file with progress tracking"""
        # Ensure destination directory exists
        dest_dir = os.path.dirname(operation.dest_path)
        os.makedirs(dest_dir, exist_ok=True)
        
        # Copy file with progress tracking
        if operation.size > 1024 * 1024:  # Files larger than 1MB get progress tracking
            self._copy_file_with_progress(operation)
        else:
            shutil.copy2(operation.source_path, operation.dest_path)
            self.copied_bytes += operation.size
            
    def _copy_file_with_progress(self, operation: SyncOperation):
        """Copy large files with progress tracking"""
        buffer_size = 64 * 1024  # 64KB buffer
        copied = 0
        
        with open(operation.source_path, 'rb') as src:
            with open(operation.dest_path, 'wb') as dst:
                while True:
                    if self.cancel_requested:
                        break
                        
                    buffer = src.read(buffer_size)
                    if not buffer:
                        break
                        
                    dst.write(buffer)
                    copied += len(buffer)
                    self.copied_bytes += len(buffer)
                    
                    # Update operation progress
                    operation.progress = (copied / operation.size) * 100
                    self._update_progress()
                    
        # Copy metadata
        if not self.cancel_requested:
            shutil.copystat(operation.source_path, operation.dest_path)
            
    def _update_file(self, operation: SyncOperation):
        """Update an existing file"""
        # Backup existing file if it exists
        if os.path.exists(operation.dest_path):
            backup_path = operation.dest_path + '.backup'
            shutil.copy2(operation.dest_path, backup_path)
            
        try:
            self._copy_file(operation)
            # Remove backup if successful
            backup_path = operation.dest_path + '.backup'
            if os.path.exists(backup_path):
                os.remove(backup_path)
        except Exception as e:
            # Restore backup if copy failed
            backup_path = operation.dest_path + '.backup'
            if os.path.exists(backup_path):
                shutil.move(backup_path, operation.dest_path)
            raise e
            
    def _delete_file(self, operation: SyncOperation):
        """Delete a file"""
        if os.path.exists(operation.dest_path):
            os.remove(operation.dest_path)
            
    def _update_progress(self):
        """Update progress callback"""
        if self.progress_callback:
            overall_progress = 0
            if self.total_bytes > 0:
                overall_progress = (self.copied_bytes / self.total_bytes) * 100
                
            progress_info = {
                'overall_progress': overall_progress,
                'completed_operations': self.completed_operations,
                'total_operations': self.total_operations,
                'copied_bytes': self.copied_bytes,
                'total_bytes': self.total_bytes,
                'current_operation': self.current_operation.source_path if self.current_operation else None
            }
            
            self.progress_callback(progress_info)
            
    def _update_status(self, message: str):
        """Update status callback"""
        if self.status_callback:
            self.status_callback(message)

class SyncHistory:
    """Manages sync history and state persistence"""
    
    def __init__(self, history_file: str = "sync_history.json"):
        self.history_file = history_file
        self.history = self.load_history()
        
    def load_history(self) -> Dict:
        """Load sync history from file"""
        try:
            import json
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading sync history: {e}")
            
        return {
            'sync_sessions': [],
            'file_hashes': {},
            'last_sync': None
        }
        
    def save_history(self):
        """Save sync history to file"""
        try:
            import json
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving sync history: {e}")
            
    def add_sync_session(self, session_info: Dict):
        """Add a sync session to history"""
        session_info['timestamp'] = datetime.now().isoformat()
        self.history['sync_sessions'].append(session_info)
        self.history['last_sync'] = session_info['timestamp']
        
        # Keep only last 50 sessions
        if len(self.history['sync_sessions']) > 50:
            self.history['sync_sessions'] = self.history['sync_sessions'][-50:]
            
        self.save_history()
        
    def update_file_hash(self, file_path: str, file_hash: str):
        """Update file hash in history"""
        self.history['file_hashes'][file_path] = {
            'hash': file_hash,
            'synced_at': datetime.now().isoformat()
        }
        self.save_history()
        
    def is_file_synced(self, file_path: str, current_hash: str) -> bool:
        """Check if a file is already synced"""
        if file_path in self.history['file_hashes']:
            stored_hash = self.history['file_hashes'][file_path]['hash']
            return stored_hash == current_hash
        return False
        
    def get_sync_statistics(self) -> Dict:
        """Get sync statistics"""
        sessions = self.history.get('sync_sessions', [])
        
        stats = {
            'total_sessions': len(sessions),
            'last_sync': self.history.get('last_sync'),
            'total_files_synced': 0,
            'total_bytes_synced': 0,
            'average_session_duration': 0
        }
        
        if sessions:
            total_files = sum(s.get('files_synced', 0) for s in sessions)
            total_bytes = sum(s.get('bytes_synced', 0) for s in sessions)
            total_duration = sum(s.get('duration_seconds', 0) for s in sessions)
            
            stats['total_files_synced'] = total_files
            stats['total_bytes_synced'] = total_bytes
            stats['average_session_duration'] = total_duration / len(sessions)
            
        return stats

def create_sync_operations(source_files: List[Dict], dest_path: str, source_path: str, use_date_folders: bool = True) -> List[SyncOperation]:
    """Create sync operations from file list"""
    operations = []
    
    # Create today's date folder if enabled
    today_folder = None
    if use_date_folders:
        from datetime import datetime
        today_folder = datetime.now().strftime("%d-%B-%Y")
    
    for file_info in source_files:
        relative_path = file_info['path']
        source_full = os.path.join(source_path, relative_path)
        
        # Determine destination path with date folder if enabled
        if use_date_folders and today_folder:
            # Create date-based folder structure
            dest_full = os.path.join(dest_path, today_folder, relative_path)
        else:
            dest_full = os.path.join(dest_path, relative_path)
        
        # Determine operation type
        if file_info['status'] == 'new':
            op_type = 'copy'
        elif file_info['status'] == 'modified':
            op_type = 'update'
        else:
            continue  # Skip other statuses for now
            
        operation = SyncOperation(source_full, dest_full, op_type)
        operations.append(operation)
        
    return operations

def estimate_sync_time(operations: List[SyncOperation], avg_speed_mbps: float = 50) -> float:
    """Estimate sync time based on file sizes and average speed"""
    total_bytes = sum(op.size for op in operations)
    total_mb = total_bytes / (1024 * 1024)
    estimated_seconds = total_mb / avg_speed_mbps
    return estimated_seconds

def format_duration(seconds: float) -> str:
    """Format duration in human readable format"""
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f} minutes"
    else:
        hours = seconds / 3600
        return f"{hours:.1f} hours"
        
def format_bytes(bytes_count: int) -> str:
    """Format bytes in human readable format"""
    if bytes_count == 0:
        return "0 B"
        
    size_names = ["B", "KB", "MB", "GB", "TB"]
    import math
    i = int(math.floor(math.log(bytes_count, 1024)))
    p = math.pow(1024, i)
    s = round(bytes_count / p, 2)
    return f"{s} {size_names[i]}"