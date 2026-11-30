# -*- coding: utf-8 -*-
"""EU Hockey Weekend Radar • Groundhopper Desktop Suite
Modern desktop application for planning European hockey trips from the UK.
"""

import sys
import os
import traceback

# Ensure the root directory is on sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
from datetime import datetime

_in_exception_hook = False

def handle_uncaught_exception(exc_type, exc_value, exc_traceback):
    global _in_exception_hook
    if issubclass(exc_type, KeyboardInterrupt) or _in_exception_hook:
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    _in_exception_hook = True
    try:
        err_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
        print("CRASH DETECTED:\n" + err_msg, file=sys.stderr)
        try:
            log_path = os.path.join(os.path.dirname(__file__), "crash.log")
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"\n--- CRASH AT {datetime.now().isoformat()} ---\n{err_msg}\n")
        except Exception:
            pass
        try:
            from PyQt6.QtWidgets import QApplication, QMessageBox
            app = QApplication.instance()
            if app:
                QMessageBox.critical(None, "Application Error", f"An unexpected error occurred:\n\n{err_msg}")
        except Exception:
            pass
    finally:
        _in_exception_hook = False

sys.excepthook = handle_uncaught_exception

from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import Qt
from ui.app_window import AppWindow
from ui.theme import get_theme_stylesheet
from core import PricingEngine

def main():
    try:
        # Initialize application
        app = QApplication(sys.argv)
        app.setApplicationName("EU Hockey Weekend Radar")
        app.setOrganizationName("Groundhopper Radar")
        app.setQuitOnLastWindowClosed(True)

        # Load initial theme preference
        engine = PricingEngine()
        is_dark = (engine.config.get("theme", "dark") == "dark")
        app.setStyleSheet(get_theme_stylesheet(is_dark))

        # Create and display the main window
        window = AppWindow()
        window.show()

        code = app.exec()
        os._exit(code)
    except Exception as e:
        err_msg = traceback.format_exc()
        try:
            with open("crash.log", "w", encoding="utf-8") as f:
                f.write(err_msg)
        except Exception:
            pass
        try:
            app = QApplication.instance() or QApplication(sys.argv)
            QMessageBox.critical(None, "Startup Error", f"Fatal Error:\n{err_msg}")
        except Exception:
            pass
        sys.exit(1)

if __name__ == "__main__":
    main()
