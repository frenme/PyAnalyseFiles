#!/usr/bin/env python3

import os
import sys
import datetime

from cli_parser import create_parser
from file_utils import scan_directory, filter_files, format_size
from duplicates import find_duplicates
from tree_display import build_tree_structure, print_tree
from file_sorting import sort_files_by_size, sort_files_by_date
from cache_manager import load_cache, save_cache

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