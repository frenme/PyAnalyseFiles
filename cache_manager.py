import json
import os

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