import os
import hashlib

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

def get_file_info(filepath):
    stat = os.stat(filepath)
    return {
        'path': filepath,
        'size': stat.st_size,
        'created': stat.st_ctime,
        'modified': stat.st_mtime
    }

def format_size(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024**2:
        return f"{size_bytes/1024:.1f} KB"
    elif size_bytes < 1024**3:
        return f"{size_bytes/(1024**2):.1f} MB"
    else:
        return f"{size_bytes/(1024**3):.1f} GB"