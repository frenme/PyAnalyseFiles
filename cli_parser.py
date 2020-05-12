import argparse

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