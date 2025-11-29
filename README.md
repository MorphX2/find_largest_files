# Find Largest Files

A Python utility to identify and display the largest files and directories in your home directory or any specified path. Helps you quickly find what's consuming disk space.

## Features

- 🔍 Scans directories recursively with configurable depth
- 📊 Displays top N largest files and directories
- 🔐 Supports `sudo` for accessing permission-restricted areas
- 📏 Human-readable file size formatting (B, KB, MB, GB, TB, PB)
- ⚡ Efficient scanning with customizable depth limits
- 🛡️ Graceful handling of permission errors and symbolic links

## Requirements

- Python 3.6 or higher
- macOS, Linux, or Unix-like systems
- `sudo` privileges (optional, for scanning protected directories)

## Installation

1. Clone or download this script
2. Make it executable:
   ```bash
   chmod +x find_largest_files.py
   ```

## Usage

### Basic Usage

Scan your home directory with default settings:
```bash
./find_largest_files.py
```

or

```bash
python3 find_largest_files.py
```

### Command Line Options

```
-p, --path PATH          Starting path to scan (default: ~ home directory)
-d, --depth DEPTH        Maximum depth to scan (default: 3)
-n, --top N             Number of top results to show (default: 20)
-s, --sudo              Use sudo to access permission-restricted areas
```

### Examples

**Scan a specific directory:**
```bash
./find_largest_files.py -p /Users/username/Documents
```

**Show top 50 largest files with deeper scan (depth 5):**
```bash
./find_largest_files.py -n 50 -d 5
```

**Scan with sudo for system directories:**
```bash
./find_largest_files.py -p /var -s
```

**Comprehensive scan of home directory:**
```bash
./find_largest_files.py -d 10 -n 100 -s
```

## Output

The script displays two sections:

1. **Top N Largest Files** - Individual files sorted by size
2. **Top N Largest Directories** - Directories with cumulative sizes of all contents

Example output:
```
================================================================================
TOP 20 LARGEST FILES
================================================================================
  1.      2.54 GB - /Users/username/Movies/video.mp4
  2.      1.23 GB - /Users/username/Downloads/large_file.zip
  3.    847.32 MB - /Users/username/Documents/presentation.pptx
...

================================================================================
TOP 20 LARGEST DIRECTORIES
================================================================================
  1.     45.67 GB - /Users/username/Movies
  2.     23.45 GB - /Users/username/Library
  3.     12.34 GB - /Users/username/Downloads
...

================================================================================
Scan complete! Found 1234 files and 567 directories.
================================================================================
```

## How It Works

1. **Scanning**: Recursively walks through directories up to the specified depth
2. **Size Calculation**: 
   - For files: Uses `os.path.getsize()` or `du -sk` with sudo
   - For directories: Accumulates sizes of all contained files
3. **Permission Handling**: 
   - Without sudo: Skips inaccessible files/directories
   - With sudo: Attempts to access using elevated privileges
4. **Filtering**: Ignores symbolic links to avoid circular references
5. **Display**: Sorts and shows the top N results in human-readable format

## Tips

- Start with a lower depth (2-3) for faster scans
- Use `-s` flag carefully as it will prompt for your password
- For system-wide analysis, run with sudo on root directories like `/var`, `/usr`, or `/Library`
- Increase depth gradually if you need more detailed results
- Use specific paths to focus on areas of interest

## Troubleshooting

**"Permission denied" errors:**
- Use the `-s` flag to enable sudo access
- Or run specific scans on directories you have access to

**Slow performance:**
- Reduce the depth with `-d` option
- Scan specific subdirectories instead of entire home directory

**Symbolic link warnings:**
- These are intentionally skipped to prevent circular scanning

## License

This script is provided as-is for personal and educational use.

## Contributing

Feel free to modify and enhance this script for your needs. Suggestions for improvements:
- Add filtering by file type or extension
- Export results to CSV or JSON
- Add progress bar for large scans
- Include modification date in results
- Add duplicate file detection
