import os
import subprocess
import sys
import threading
import webbrowser
from pathlib import Path


def main():
    base_dir = Path(__file__).resolve().parent
    venv_dir = base_dir / ".venv"

    if os.name == "nt":
        venv_python = venv_dir / "Scripts" / "python.exe"
    else:
        venv_python = venv_dir / "bin" / "python"

    if not venv_python.exists():
        print("[ERROR] .venv folder not found. Please run setup_project.py first.")
        sys.exit(1)

    url = "http://127.0.0.1:8000"
    studio_url = "http://127.0.0.1:8000/studio/"

    print("\n==================================================")
    print(f"Storefront URL : {url}")
    print(f"Studio Panel   : {studio_url}")
    print("Auto-Reload    : ON (Leave this running while coding)")
    print("Stop Server    : Press Ctrl + C")
    print("==================================================\n")

    threading.Timer(2.0, lambda: webbrowser.open(url)).start()

    try:
        subprocess.run([str(venv_python), "manage.py", "runserver"], cwd=str(base_dir))
    except KeyboardInterrupt:
        print("\nServer stopped cleanly.")


if __name__ == "__main__":
    main()