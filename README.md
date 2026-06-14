# 📱 PhotosGitControl - iPhone Sync Manager

**Smart iPhone file sync with AI assistance and date-based organization**

Sync your iPhone backup files from USB drive to local storage with intelligent duplicate detection and AI-powered recommendations.

## 🎆 Key Features

- **📅 Date-Based Organization**: Auto-organizes files into DD-MonthName-YYYY folders
- **🔍 Smart Duplicate Detection**: Never sync the same file twice
- **🤖 AI Recommendations**: GROQ-powered sync optimization
- **📊 Real-time Progress**: Live sync progress with visual feedback
- **⚙️ Easy Configuration**: Simple settings for paths and preferences

## 🚀 Quick Start

### Requirements
- Python 3.7+
- Windows (tested)

### Installation
1. Download the project
2. Double-click `run_photos_git_control.bat`
3. That's it! Dependencies install automatically.

## 📱 How to Use

### Your Workflow:
1. **Copy iPhone photos** to USB drive (`E:/iPhone`)
2. **Connect USB** to your computer
3. **Run PhotosGitControl**
4. **Click "Scan"** to analyze files
5. **Click "Sync All"** to transfer files
6. **Files organize automatically** into `D:/iPhone/11-October-2025/`

### 🎯 Smart Features:
- **Duplicate Detection**: Only syncs NEW files you don't already have
- **Date Organization**: Each sync creates a dated folder
- **AI Analysis**: Get smart recommendations for your sync
- **Progress Tracking**: See real-time sync progress

## 🔧 Settings

- **Source Path**: Where your iPhone backup is (default: `E:/iPhone`)
- **Destination Path**: Where to sync files (default: `D:/iPhone`)
- **Date Folders**: Organize files by sync date (recommended: ON)
- **AI Assistant**: Get smart sync recommendations

## 📋 Example File Structure

**After syncing, your D: drive will look like:**
```
D:/iPhone/
├── 11-October-2025/     ← Today's sync
│   ├── DCIM/
│   │   └── IMG_1234.jpg
│   └── Screenshots/
│       └── IMG_5678.png
├── 10-October-2025/     ← Yesterday's sync
└── 09-October-2025/     ← Previous syncs
```

## ❓ Troubleshooting

**"Scan Error"**: Check if your USB drive is connected and paths are correct
**"No files to sync"**: All files are already synced! 🎉
**"Python not found"**: Install Python from python.org

---

**Enjoy organizing your iPhone photos! 📱✨**

### First Time Setup

1. **Configure Paths**:
   - Go to `File > Settings`
   - Set your source path (e.g., `E:/iPhone`)
   - Set your destination path (e.g., `D:/iPhone`)
   - Click "Auto-detect" to find common locations

2. **API Configuration**:
   - The GROQ API key is pre-configured
   - To use your own key, go to AI Assistant tab in Settings
   - Test the connection with the "Test API Connection" button

## 📱 Usage Guide

### Basic Workflow

1. **Copy iPhone photos** to your USB drive (E:/iPhone)
2. **Insert USB drive** into your computer  
3. **Open PhotosGitControl** and click "Refresh" to scan for differences
4. **Review the file comparison** in the tree view:
   - 🆕 **New Files**: Files that exist only on USB drive
   - 📝 **Modified Files**: Files that have been updated on USB
   - ✅ **Synced Files**: Files that are already synchronized
   - ⚠️ **Conflicts**: Files with potential sync conflicts
   - 🗑️ **Deleted Files**: Files that were removed from USB

5. **Get AI Recommendations**:
   - Click "AI Suggest" for intelligent analysis
   - Review recommendations in the AI Assistant tab

6. **Sync Files**:
   - Click "Select All New" to select new files
   - Click "Sync Selected" to start the transfer
   - **Files are automatically organized in today's date folder** (e.g., `11-October-2025`)
   - Monitor progress in the status bar and progress indicator

### 📅 Date-Based Organization

By default, PhotosGitControl organizes your synced files by date:
- Each sync creates a folder named with today's date (DD-MonthName-YYYY)
- Example: Files synced today go to `D:/iPhone/11-October-2025/`
- This prevents overwrites and creates a clean chronological backup
- You can disable this feature in Settings > Sync Options if needed

### 🔍 Smart Duplicate Detection

**Never sync the same file twice!** PhotosGitControl intelligently scans within your iPhone folder:

**How it works:**
- Scans **ONLY within `D:/iPhone`** and its date subfolders
- Checks file content using hash comparison (not just names)
- Scans across iPhone date folders: `09-October-2025/`, `10-October-2025/`, etc.
- Only syncs truly NEW files that don't exist in iPhone folders
- Shows you exactly where duplicates are located within iPhone organization

**Example scenario:**
```
USB Drive (E:/iPhone):
├── DCIM/IMG_1001.jpg  ← Already synced on 09-October-2025
├── DCIM/IMG_1002.jpg  ← Already synced on 10-October-2025
└── DCIM/IMG_1003.jpg  ← NEW file (will sync)

Result: Only IMG_1003.jpg gets synced to today's folder!
```

**Benefits:**
- 💾 **Saves storage space** - no duplicate files within iPhone folder
- ⚡ **Faster syncs** - skips files you already have in iPhone folders  
- 🗓️ **Clean organization** - maintains iPhone date structure
- 🧠 **Smart detection** - works within iPhone folder structure
- 🎯 **Precise scope** - scans only iPhone folder, not entire D: drive
- 🚀 **Efficient** - limited scope means faster scanning

### Advanced Features

#### File Filtering
- Configure which file types to include/exclude
- Set custom file extensions
- Control sync behavior for different scenarios

#### AI Assistant
- Get recommendations on sync priority
- Identify potential issues before syncing
- Smart organization suggestions

#### Sync History
- Track all sync sessions
- View statistics and metrics
- Analyze sync patterns over time

## 🔧 Configuration Options

### Paths Tab
- **Source Path**: iPhone backup location (usually on pendrive)
- **Destination Path**: Local storage location
- **Auto-detect**: Automatically find common iPhone locations

### Sync Options Tab
- **File Filters**: Choose which file types to sync
- **Sync Behavior**: Configure overwrite, backup, and verification settings

### AI Assistant Tab
- **API Key**: Configure GROQ API access
- **Auto-analyze**: Automatically analyze files on scan
- **Model Selection**: Choose AI model for analysis

### Advanced Tab
- **Performance**: Adjust concurrent operations and buffer sizes
- **Logging**: Control application logging
- **Interface**: Theme and UI preferences

## 🤖 AI Integration

PhotosGitControl uses the GROQ API to provide intelligent recommendations:

- **File Analysis**: Identifies file types and patterns
- **Sync Prioritization**: Suggests optimal sync order
- **Issue Detection**: Warns about potential problems
- **Organization Tips**: Recommends folder structure improvements

### Using Your Own API Key
1. Sign up at [GROQ Console](https://console.groq.com)
2. Generate an API key
3. Enter it in Settings > AI Assistant tab
4. Test the connection

## 📊 Understanding the Interface

### Main Window Layout
- **Left Panel**: File tree with sync status
- **Right Panel**: Details, AI recommendations, and statistics
- **Toolbar**: Quick actions (Refresh, Sync, Select All, AI Suggest)
- **Status Bar**: Current operation status
- **Progress Bar**: Sync progress indicator

### File Status Icons
- 🆕 New files that need to be copied
- 📝 Modified files that need updating
- ✅ Files that are already in sync
- ⚠️ Conflicts that need resolution
- 🗑️ Files deleted from source

### Context Menu Options
- **Sync This File**: Sync individual file
- **View Details**: Show file information
- **Mark as Synced**: Update sync status

## 🛡️ Safety Features

- **Backup Creation**: Automatically backup overwritten files
- **Checksum Verification**: Verify file integrity after copying
- **Dry Run Mode**: Preview changes before executing
- **Operation Logging**: Track all file operations
- **Cancel Support**: Stop sync operations mid-process

## 🔍 Troubleshooting

### Common Issues

**"Source path does not exist"**
- Check if your iPhone/drive is properly connected
- Try the "Auto-detect" feature in Settings
- Manually browse to the correct location

**"AI analysis unavailable"**
- Check your internet connection
- Verify the API key is correct
- Test the API connection in Settings

**"Sync failed"**
- Ensure destination has enough free space
- Check file permissions
- Review error logs in the application

**Slow sync performance**
- Reduce concurrent operations in Advanced settings
- Close other applications using the drive
- Check for drive errors

### Performance Tips
- Keep source and destination on different drives when possible
- Use SSD storage for better performance
- Regularly clean up old sync logs and backups
- Monitor system resources during large syncs

## 🤝 Contributing

This project is designed to be extensible. Key areas for contribution:

- **New AI Models**: Add support for other AI services
- **Additional File Types**: Extend file type recognition
- **UI Improvements**: Enhance the interface design
- **Platform Support**: Improve cross-platform compatibility
- **Performance Optimizations**: Speed up file operations

## 📝 License

This project is provided as-is for educational and personal use. Please respect the terms of service for any AI APIs used.

## 🙏 Acknowledgments

- Built with Python tkinter for cross-platform GUI
- Powered by GROQ API for AI functionality
- Inspired by Git's approach to change tracking
- Designed for iPhone users who need better sync tools

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the settings configuration
3. Test with a small number of files first
4. Check the application logs for detailed error information

---

**Happy syncing! 📱✨💻**