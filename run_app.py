import os
import subprocess
import sys
import time
import webbrowser
import socket
import sys

# Ensure we are running from the directory of this script
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def is_port_in_use(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

def kill_process_on_port(port):
    """Kills any process currently using the specified port on Windows."""
    try:
        # Get PID using netstat
        result = subprocess.check_output(f"netstat -ano | findstr :{port}", shell=True).decode()
        lines = [l.strip() for l in result.strip().split('\n') if 'LISTENING' in l]
        for line in lines:
            parts = line.split()
            if len(parts) > 4:
                pid = parts[-1]
                print(f"Cleanup: Terminating process {pid} on port {port}...")
                subprocess.run(f"taskkill /F /PID {pid}", shell=True, check=False)
                time.sleep(1)
    except Exception:
        pass

def launch_app():
    port = 8501
    host = "127.0.0.1" 
    
    print("\n" + "="*50)
    print("   CarValue Pro: Premium Launch System")
    print("="*50 + "\n")

    # Step 1: Ensure port is free
    if is_port_in_use(port):
        print(f"[!] Port {port} is busy. Attempting to clear...")
        kill_process_on_port(port)
    
    # Step 2: Verification of dependencies
    print("[1/3] Verifying environment...")
    try:
        import streamlit
        import plotly
        import joblib
    except ImportError as e:
        print(f"\n[!] CRITICAL ERROR: Missing dependency: {e}")
        print("Please run: pip install -r requirements.txt")
        sys.exit(1)

    # Step 3: Launch Browser
    url = f"http://{host}:{port}"
    print(f"[2/3] Preparing dashboard at {url}...")
    
    # Step 4: Run Streamlit
    print("[3/3] Launching Engine...")
    
    # We use '127.0.0.1' for --server.address to fix the common Windows connection refused error
    cmd = [
        sys.executable, "-m", "streamlit", "run", "app.py",
        "--server.port", str(port),
        "--server.address", host,
        "--browser.gatherUsageStats", "false",
        "--server.headless", "false"
    ]
    
    # Open browser delayed to give server time to start
    # We use a separate thread-like approach or just a small delay before Popen
    print("\nStarting server... (Press Ctrl+C to stop)")

    try:
        # Start the subprocess
        process = subprocess.Popen(cmd)

        # Wait a few seconds then open browser
        time.sleep(3)

        # Robust Brave Detection
        brave_path = None
        potential_paths = [
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'BraveSoftware', 'Brave-Browser', 'Application', 'brave.exe'),
            os.path.join(os.environ.get('ProgramFiles', 'C:\\Program Files'), 'BraveSoftware', 'Brave-Browser', 'Application', 'brave.exe'),
            os.path.join(os.environ.get('ProgramFiles(x86)', 'C:\\Program Files (x86)'), 'BraveSoftware', 'Brave-Browser', 'Application', 'brave.exe'),
        ]

        for p in potential_paths:
            if p and os.path.exists(p):
                brave_path = p
                break

        if brave_path:
            print(f"[STATUS] Brave Browser detected. Launching dashboard...")
            try:
                if ' ' in brave_path:
                    browser_cmd = f'\"{brave_path}\" %s'
                else:
                    browser_cmd = f'{brave_path} %s'

                webbrowser.register('brave', None, webbrowser.BackgroundBrowser(brave_path))
                webbrowser.get('brave').open(url)
            except Exception as e:
                print(f"[!] Warning: Failed to launch Brave via registration: {e}")
                subprocess.Popen([brave_path, url])
        else:
            print("[!] Brave Browser not found in standard locations.")
            print("[STATUS] Falling back to default system browser...")
            webbrowser.open(url)

        process.wait()
    except KeyboardInterrupt:
        print("\n\nApplication stopped by user.")
        process.terminate()
    except Exception as e:
        print(f"\n[!] CRITICAL ERROR: {e}")
        sys.exit(1)

if __name__ == "__main__":
    launch_app()
