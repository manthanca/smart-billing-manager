"""
Smart Billing Manager - Main Entry Point
Auto-installs required libraries on first run (script mode only).
When frozen as a .exe by PyInstaller, skips installation entirely.
"""

import sys
import importlib


def install_packages():
    """
    Install missing packages automatically.
    Skipped when running as a frozen .exe (all packages are bundled).
    """
    # PyInstaller sets sys.frozen = True when running as .exe
    if getattr(sys, "frozen", False):
        return

    import subprocess

    REQUIRED_PACKAGES = {
        "PyQt5": "PyQt5",
        "reportlab": "reportlab",
    }

    missing = []
    for module, package in REQUIRED_PACKAGES.items():
        try:
            importlib.import_module(module)
        except ImportError:
            missing.append(package)

    if missing:
        print(f"Installing required packages: {', '.join(missing)}")
        for pkg in missing:
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", pkg, "--quiet"]
            )
        print("All packages installed. Restarting...\n")
        subprocess.Popen([sys.executable] + sys.argv)
        sys.exit(0)


# Auto-install on bare Python run
install_packages()

# Import and launch the GUI
from app.main_window import run_app

if __name__ == "__main__":
    run_app()

