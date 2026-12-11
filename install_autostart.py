import os
import sys

def install_to_startup():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    pythonw_path = os.path.join(project_dir, "venv", "Scripts", "pythonw.exe")
    script_path = os.path.join(project_dir, "mark_core.py")

    if not os.path.exists(pythonw_path):
        pythonw_path = sys.executable.replace("python.exe", "pythonw.exe")

    startup_dir = os.path.join(
        os.environ["APPDATA"],
        r"Microsoft\Windows\Start Menu\Programs\Startup"
    )

    batch_path = os.path.join(startup_dir, "Launch_Mark_AI.bat")

    batch_script = f"""@echo off
cd /d "{project_dir}"
start "" "{pythonw_path}" "{script_path}"
exit
"""

    with open(batch_path, "w") as f:
        f.write(batch_script)

    print("==================================================")
    print("SUCCESS: Mark is securely registered to Windows Startup!")
    print(f"Startup Script: {batch_path}")
    print("Mark will run silently in the background on every PC boot.")
    print("==================================================")

if __name__ == "__main__":
    install_to_startup()