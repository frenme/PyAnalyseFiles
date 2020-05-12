from file_utils import get_file_info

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