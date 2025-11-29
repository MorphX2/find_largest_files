#!/usr/bin/env python3
"""
Find the largest files and directories in the home directory.
Supports permission elevation using sudo when needed.
"""

import os
import sys
import subprocess
from pathlib import Path
from collections import defaultdict
import argparse


def get_size_with_sudo(path):
    """Get size of a path using sudo if regular access fails."""
    try:
        # Try without sudo first
        if os.path.isfile(path):
            return os.path.getsize(path)
        elif os.path.isdir(path):
            total = 0
            for dirpath, dirnames, filenames in os.walk(path):
                for filename in filenames:
                    filepath = os.path.join(dirpath, filename)
                    try:
                        total += os.path.getsize(filepath)
                    except (OSError, PermissionError):
                        continue
            return total
    except PermissionError:
        # Try with sudo
        try:
            result = subprocess.run(
                ['sudo', 'du', '-sk', path],
                capture_output=True,
                text=True,
                check=True
            )
            # du -sk returns size in KB, first column
            size_kb = int(result.stdout.split()[0])
            return size_kb * 1024  # Convert to bytes
        except (subprocess.CalledProcessError, ValueError, IndexError):
            return 0
    except OSError:
        return 0
    return 0


def format_size(bytes_size):
    """Convert bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} PB"


def scan_directory(root_path, max_depth=3, use_sudo=False):
    """
    Scan directory and collect file/directory sizes.
    
    Args:
        root_path: Starting directory path
        max_depth: Maximum depth to scan (default: 3)
        use_sudo: Whether to use sudo for permission issues
    
    Returns:
        tuple: (files_dict, dirs_dict) containing paths and sizes
    """
    root_path = Path(root_path).expanduser().resolve()
    files = {}
    directories = defaultdict(int)
    
    print(f"Scanning {root_path}...")
    if use_sudo:
        print("(Using sudo for permission-restricted areas)")
    
    def scan_recursive(current_path, depth=0):
        if depth > max_depth:
            return
        
        try:
            items = list(current_path.iterdir())
        except PermissionError:
            if use_sudo:
                # Try to list with sudo
                try:
                    result = subprocess.run(
                        ['sudo', 'ls', '-A', str(current_path)],
                        capture_output=True,
                        text=True,
                        check=True
                    )
                    item_names = result.stdout.strip().split('\n')
                    items = [current_path / name for name in item_names if name]
                except subprocess.CalledProcessError:
                    return
            else:
                return
        except OSError:
            return
        
        for item in items:
            try:
                # Skip symbolic links
                if item.is_symlink():
                    continue
                
                if item.is_file():
                    try:
                        size = item.stat().st_size
                    except PermissionError:
                        if use_sudo:
                            size = get_size_with_sudo(str(item))
                        else:
                            continue
                    except OSError:
                        continue
                    
                    files[str(item)] = size
                    # Add to parent directory size
                    directories[str(current_path)] += size
                
                elif item.is_dir():
                    # Recursively scan subdirectories
                    scan_recursive(item, depth + 1)
                    # Add subdirectory size to parent
                    if str(item) in directories:
                        directories[str(current_path)] += directories[str(item)]
            
            except (OSError, PermissionError):
                continue
    
    scan_recursive(root_path)
    
    return files, dict(directories)


def display_results(files, directories, top_n=20):
    """Display top N largest files and directories."""
    
    print("\n" + "="*80)
    print(f"TOP {top_n} LARGEST FILES")
    print("="*80)
    
    sorted_files = sorted(files.items(), key=lambda x: x[1], reverse=True)[:top_n]
    
    if not sorted_files:
        print("No files found.")
    else:
        for i, (path, size) in enumerate(sorted_files, 1):
            print(f"{i:3d}. {format_size(size):>12s} - {path}")
    
    print("\n" + "="*80)
    print(f"TOP {top_n} LARGEST DIRECTORIES")
    print("="*80)
    
    sorted_dirs = sorted(directories.items(), key=lambda x: x[1], reverse=True)[:top_n]
    
    if not sorted_dirs:
        print("No directories found.")
    else:
        for i, (path, size) in enumerate(sorted_dirs, 1):
            print(f"{i:3d}. {format_size(size):>12s} - {path}")


def main():
    parser = argparse.ArgumentParser(
        description="Find largest files and directories in your home directory"
    )
    parser.add_argument(
        '-p', '--path',
        default='~',
        help='Starting path (default: home directory)'
    )
    parser.add_argument(
        '-d', '--depth',
        type=int,
        default=3,
        help='Maximum depth to scan (default: 3)'
    )
    parser.add_argument(
        '-n', '--top',
        type=int,
        default=20,
        help='Number of top results to show (default: 20)'
    )
    parser.add_argument(
        '-s', '--sudo',
        action='store_true',
        help='Use sudo to access permission-restricted areas'
    )
    
    args = parser.parse_args()
    
    if args.sudo:
        # Test sudo access
        print("Testing sudo access...")
        try:
            subprocess.run(['sudo', '-v'], check=True)
        except subprocess.CalledProcessError:
            print("Failed to obtain sudo privileges. Running without sudo.")
            args.sudo = False
    
    try:
        files, directories = scan_directory(
            args.path,
            max_depth=args.depth,
            use_sudo=args.sudo
        )
        
        display_results(files, directories, top_n=args.top)
        
        print("\n" + "="*80)
        print(f"Scan complete! Found {len(files)} files and {len(directories)} directories.")
        print("="*80)
        
    except KeyboardInterrupt:
        print("\n\nScan interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
