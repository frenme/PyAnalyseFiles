#!/usr/bin/env python3

import os
import sys

def scan_directory(path):
    files = []
    for root, dirs, filenames in os.walk(path):
        for filename in filenames:
            filepath = os.path.join(root, filename)
            files.append(filepath)
    return files

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <directory>")
        sys.exit(1)
    
    directory = sys.argv[1]
    if not os.path.exists(directory):
        print(f"Directory {directory} does not exist")
        sys.exit(1)
    
    files = scan_directory(directory)
    print(f"Found {len(files)} files")
    for file in files:
        print(file)
    
if __name__ == "__main__":
    main()