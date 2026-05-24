import os

def find_brave():
    paths = [
        os.path.join(os.environ.get('LOCALAPPDATA', ''), 'BraveSoftware', 'Brave-Browser', 'Application', 'brave.exe'),
        os.path.join(os.environ.get('ProgramFiles', 'C:\\Program Files'), 'BraveSoftware', 'Brave-Browser', 'Application', 'brave.exe'),
        os.path.join(os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)'), 'BraveSoftware', 'Brave-Browser', 'Application', 'brave.exe'),
    ]
    
    print("Checking standard paths:")
    for p in paths:
        exists = os.path.exists(p)
        print(f"{p}: {'FOUND' if exists else 'NOT FOUND'}")
        if exists:
            return p
            
    print("\nSearching common parent directories...")
    search_roots = [
        os.environ.get('LOCALAPPDATA', ''),
        os.environ.get('ProgramFiles', 'C:\\Program Files'),
        os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)')
    ]
    
    for root in search_roots:
        if not root: continue
        print(f"Searching in {root}...")
        for dirpath, dirnames, filenames in os.walk(root):
            if 'brave.exe' in filenames:
                full_path = os.path.join(dirpath, 'brave.exe')
                print(f"FOUND: {full_path}")
                return full_path
            # Optimization: don't go too deep or into unrelated folders
            if len(dirpath.split(os.sep)) > len(root.split(os.sep)) + 5:
                # Still, Brave is usually in AppData\Local\BraveSoftware or Program Files\BraveSoftware
                if 'BraveSoftware' not in dirpath:
                    dirnames[:] = [] # stop recursion
    
    return None

path = find_brave()
if path:
    print(f"\nFinal Brave Path: {path}")
else:
    print("\nBrave NOT FOUND on this system.")
