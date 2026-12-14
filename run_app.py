import os
import subprocess
import sys
import threading
import time
import webbrowser

port = 8502
url = f"http://localhost:{port}"

def open_chrome_later():
    time.sleep(2.5)
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
    chrome_exe = next((p for p in chrome_paths if os.path.exists(p)), None)
    if chrome_exe:
        subprocess.Popen([chrome_exe, url])
    else:
        webbrowser.open(url)

threading.Thread(target=open_chrome_later, daemon=True).start()

subprocess.run(
    [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        "web_app.py",
        "--server.headless",
        "true",
        "--server.port",
        str(port),
    ],
    check=False,
)
