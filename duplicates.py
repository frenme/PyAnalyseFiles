import os
from file_utils import calculate_hash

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