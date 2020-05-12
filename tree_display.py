import os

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