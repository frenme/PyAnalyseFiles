#!/usr/bin/env python3

import os
import sys
import hashlib
import datetime
import json
import argparse

def calculate_hash(filepath):
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                sha256_hash.update(chunk)
        return sha256_hash.hexdigest()
    except (IOError, OSError) as e:
        print(f"Error reading file {filepath}: {e}")
        return None

def scan_directory(path):
    files = []
    for root, dirs, filenames in os.walk(path):
        for filename in filenames:
            filepath = os.path.join(root, filename)
            files.append(filepath)
    return files

def filter_files(files, exclude_ext=None, min_size=0):
    filtered = []
    exclude_set = set(ext.lower() for ext in exclude_ext) if exclude_ext else set()
    
    for filepath in files:
        try:
            if min_size > 0:
                file_size = os.path.getsize(filepath)
                if file_size < min_size:
                    continue
            
            if exclude_ext:
                _, ext = os.path.splitext(filepath)
                if ext.lower().lstrip('.') in exclude_set:
                    continue
            
            filtered.append(filepath)
        except Exception as e:
            print(f"Error filtering {filepath}: {e}")
    
    return filtered

def format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024**2:
        return f"{size_bytes/1024:.1f} KB"
    elif size_bytes < 1024**3:
        return f"{size_bytes/(1024**2):.1f} MB"
    else:
        return f"{size_bytes/(1024**3):.1f} GB"

def find_duplicates(files, cache_data=None, verbose=False):
    if cache_data is None:
        cache_data = {}
    
    hash_map = {}
    duplicates = {}
    total_files = len(files)
    
    for i, filepath in enumerate(files):
        if verbose and i % 100 == 0:
            print(f"Processing {i}/{total_files} files...")
        
        try:
            file_hash = get_cached_hash(filepath, cache_data)
            if file_hash is None:
                if verbose:
                    print(f"Hashing: {filepath}")
                file_hash = calculate_hash(filepath)
                if file_hash is None:
                    continue
                stat = os.stat(filepath)
                cache_data[filepath] = {
                    'hash': file_hash,
                    'mtime': stat.st_mtime,
                    'size': stat.st_size
                }
            
            if file_hash in hash_map:
                if file_hash not in duplicates:
                    duplicates[file_hash] = [hash_map[file_hash]]
                duplicates[file_hash].append(filepath)
            else:
                hash_map[file_hash] = filepath
        except Exception as e:
            print(f"Error processing {filepath}: {e}")
    
    return duplicates

def build_tree_structure(path):
    tree = {}
    for root, dirs, files in os.walk(path):
        rel_path = os.path.relpath(root, path)
        if rel_path == ".":
            rel_path = ""
        
        current = tree
        if rel_path:
            parts = rel_path.split(os.sep)
            for part in parts:
                if part not in current:
                    current[part] = {}
                current = current[part]
        
        for file in files:
            current[file] = None
    
    return tree

def print_tree(tree, prefix="", is_last=True):
    items = list(tree.items())
    for i, (name, subtree) in enumerate(items):
        is_last_item = i == len(items) - 1
        current_prefix = "└── " if is_last_item else "├── "
        print(f"{prefix}{current_prefix}{name}")
        
        if subtree is not None:
            next_prefix = prefix + ("    " if is_last_item else "│   ")
            print_tree(subtree, next_prefix, is_last_item)

def get_file_info(filepath):
    stat = os.stat(filepath)
    return {
        'path': filepath,
        'size': stat.st_size,
        'created': stat.st_ctime,
        'modified': stat.st_mtime
    }

def sort_files_by_size(files):
    file_info = []
    for filepath in files:
        try:
            info = get_file_info(filepath)
            file_info.append(info)
        except Exception as e:
            print(f"Error getting info for {filepath}: {e}")
    
    return sorted(file_info, key=lambda x: x['size'], reverse=True)

def sort_files_by_date(files):
    file_info = []
    for filepath in files:
        try:
            info = get_file_info(filepath)
            file_info.append(info)
        except Exception as e:
            print(f"Error getting info for {filepath}: {e}")
    
    return sorted(file_info, key=lambda x: x['created'], reverse=True)

def load_cache(cache_file=".cache.json"):
    if os.path.exists(cache_file):
        try:
            with open(cache_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading cache: {e}")
            return {}
    return {}

def save_cache(cache_data, cache_file=".cache.json"):
    try:
        with open(cache_file, 'w') as f:
            json.dump(cache_data, f, indent=2)
    except (IOError, OSError) as e:
        print(f"Error saving cache: {e}")

def get_cached_hash(filepath, cache_data):
    try:
        stat = os.stat(filepath)
        file_key = filepath
        if file_key in cache_data:
            cached_info = cache_data[file_key]
            if cached_info.get('mtime') == stat.st_mtime and cached_info.get('size') == stat.st_size:
                return cached_info.get('hash')
    except Exception:
        pass
    return None

def create_parser():
    parser = argparse.ArgumentParser(description='Directory analyzer utility')
    parser.add_argument('directory', help='Directory to analyze')
    parser.add_argument('--no-tree', action='store_true', help='Skip tree display')
    parser.add_argument('--no-duplicates', action='store_true', help='Skip duplicate detection')
    parser.add_argument('--no-sort', action='store_true', help='Skip file sorting')
    parser.add_argument('--cache-file', default='.cache.json', help='Cache file path')
    parser.add_argument('--max-files', type=int, default=10, help='Max files to show in sorted lists')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    parser.add_argument('--quiet', '-q', action='store_true', help='Quiet mode')
    parser.add_argument('--exclude-ext', nargs='*', help='File extensions to exclude')
    parser.add_argument('--min-size', type=int, default=0, help='Minimum file size in bytes')
    parser.add_argument('--tree-only', action='store_true', help='Show only directory tree')
    return parser

def main():
    parser = create_parser()
    args = parser.parse_args()
    
    directory = args.directory
    if not os.path.exists(directory):
        print(f"Directory {directory} does not exist")
        sys.exit(1)
    
    if not os.path.isdir(directory):
        print(f"{directory} is not a directory")
        sys.exit(1)
    
    if args.max_files < 1:
        print("max-files must be at least 1")
        sys.exit(1)
    
    if args.min_size < 0:
        print("min-size cannot be negative")
        sys.exit(1)
    
    cache_data = load_cache(args.cache_file)
    if not args.quiet:
        print("Cache loaded")
    
    if not args.no_tree:
        print(f"Directory structure of {directory}:")
        tree = build_tree_structure(directory)
        print_tree(tree)
    
    if args.tree_only:
        return
    
    files = scan_directory(directory)
    original_count = len(files)
    files = filter_files(files, args.exclude_ext, args.min_size)
    filtered_count = len(files)
    
    total_size = sum(os.path.getsize(f) for f in files if os.path.exists(f))
    print(f"\nFound {filtered_count} files")
    if original_count != filtered_count:
        print(f"Filtered from {original_count} total files")
    print(f"Total size: {format_size(total_size)}")
    
    if not args.no_sort:
        print("\nFiles sorted by size (largest first):")
        sorted_by_size = sort_files_by_size(files)
        for info in sorted_by_size[:args.max_files]:
            size_str = format_size(info['size'])
            print(f"  {size_str} - {info['path']}")
        
        print("\nFiles sorted by creation date (newest first):")
        sorted_by_date = sort_files_by_date(files)
        for info in sorted_by_date[:args.max_files]:
            date_str = datetime.datetime.fromtimestamp(info['created']).strftime('%Y-%m-%d %H:%M:%S')
            print(f"  {date_str} - {info['path']}")
    
    if not args.no_duplicates:
        duplicates = find_duplicates(files, cache_data, args.verbose)
        if duplicates:
            print(f"\nFound {len(duplicates)} groups of duplicate files:")
            for file_hash, file_list in duplicates.items():
                short_hash = file_hash[:16] + "..." if len(file_hash) > 16 else file_hash
                print(f"\nHash: {short_hash}")
                for file in file_list:
                    print(f"  {file}")
        else:
            print("\nNo duplicates found")
    
    save_cache(cache_data, args.cache_file)
    if not args.quiet:
        print("\nCache saved")
    
if __name__ == "__main__":
    main()