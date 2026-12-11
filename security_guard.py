import os
import re
import subprocess
import urllib.parse
import webbrowser

# STRICT HARDCODED EXECUTABLES (No dynamic path guessing)
ALLOWED_APPLICATIONS = {
    "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "notepad": os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32", "notepad.exe"),
    "calculator": os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32", "calc.exe"),
    "taskmanager": os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32", "taskmgr.exe"),
    "cmd": os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32", "cmd.exe"),
    "explorer": os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "explorer.exe")
}

# DOMAIN RESTRICTION FILTER (Prevents drive-by web exploits)
APPROVED_DOMAINS = [
    "google.com",
    "www.google.com",
    "youtube.com",
    "www.youtube.com",
    "wikipedia.org",
    "en.wikipedia.org"
]

def sanitize_user_input(text: str) -> str:
    """Strips all terminal metacharacters and injection operators."""
    if not text:
        return ""
    # Retain strictly alphanumeric characters, spaces, and safe punctuation
    clean = re.sub(r'[^a-zA-Z0-9\s\.\?\-]', '', text)
    return clean.strip()

def safe_open_url(raw_url: str) -> bool:
    """Verifies URLs against approved domains before opening."""
    try:
        parsed = urllib.parse.urlparse(raw_url)
        if parsed.scheme != "https":
            print("[Security Firewall] Blocked non-HTTPS navigation request.")
            return False
        
        hostname = parsed.netloc.lower()
        if any(hostname == domain or hostname.endswith("." + domain) for domain in APPROVED_DOMAINS):
            webbrowser.open(raw_url)
            return True
        else:
            print(f"[Security Firewall] Domain rejected: {hostname}")
            return False
    except Exception as e:
        print(f"[Security Firewall Error]: {e}")
        return False

def safe_launch_process(app_alias: str) -> bool:
    """Executes pre-registered apps without shell interpretation."""
    target_binary = ALLOWED_APPLICATIONS.get(app_alias)
    if not target_binary:
        print(f"[Security Firewall] Executable '{app_alias}' rejected by allowlist.")
        return False

    if not os.path.exists(target_binary):
        print(f"[Security Firewall] Binary path not verified: {target_binary}")
        return False

    try:
        # shell=False isolates execution from cmd.exe command injection vectors
        subprocess.Popen([target_binary], shell=False)
        return True
    except Exception as e:
        print(f"[Execution Guard Failure]: {e}")
        return False