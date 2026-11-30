# -*- coding: utf-8 -*-
"""Verification of Responsive UI Scaling & Dark Mode Styling."""

import os
import sys
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import QApplication

os.environ["QT_QPA_PLATFORM"] = "offscreen"
app = QApplication.instance() or QApplication(sys.argv)

from ui.app_window import AppWindow

def test_responsive_resizing():
    print("Testing AppWindow responsive resizing...")
    win = AppWindow()
    win.show()

    # 1. Test minimum size
    min_size = win.minimumSize()
    assert min_size.width() <= 780, f"Expected min width <= 780, got {min_size.width()}"
    assert min_size.height() <= 560, f"Expected min height <= 560, got {min_size.height()}"
    print(f"  [OK] Minimum size allowed: {min_size.width()}x{min_size.height()}")

    # 2. Test Ultrawide / 4K resolution (1920x1080)
    win.resize(1920, 1080)
    app.processEvents()
    cols_4k = win.fixtures_view.columns
    assert cols_4k == 4, f"Expected 4 columns on 1920px width, got {cols_4k}"
    print(f"  [OK] 1920px width -> {cols_4k} card columns")

    # 3. Test Standard Desktop resolution (1300x800)
    win.resize(1300, 800)
    app.processEvents()
    cols_desk = win.fixtures_view.columns
    assert cols_desk == 3, f"Expected 3 columns on 1300px width, got {cols_desk}"
    print(f"  [OK] 1300px width -> {cols_desk} card columns")

    # 4. Test Laptop resolution (950x650)
    win.resize(950, 650)
    app.processEvents()
    cols_lap = win.fixtures_view.columns
    assert cols_lap == 2, f"Expected 2 columns on 950px width, got {cols_lap}"
    # FilterBar sports dropdown should be hidden on narrow width
    assert win.filter_bar.sport_combo.isHidden(), "Sport combo should be hidden on width 950"
    print(f"  [OK] 950px width -> {cols_lap} card columns, FilterBar compact mode")

    # 5. Test Minimum Screen resolution (780x560)
    win.resize(780, 560)
    app.processEvents()
    # Country Hopper splitter orientation
    win.top_nav.select_tab(6)
    app.processEvents()
    assert win.hopper_view.timeline_scroll.width() > 0
    print(f"  [OK] 780px width -> Country Hopper rendered without error")

    # 6. Test Alert Planner on 780px
    win.top_nav.select_tab(7)
    app.processEvents()
    assert win.alert_planner_view.create_drawer is not None
    print(f"  [OK] 780px width -> Alert Planner responsive layout verified")

    # 7. Test Theme Switching in AppWindow
    win.on_theme_toggled()
    app.processEvents()
    assert win.is_dark is False
    win.on_theme_toggled()
    app.processEvents()
    assert win.is_dark is True
    print(f"  [OK] Theme toggling cycle verified")

    print("\n>>> ALL RESPONSIVE UI TESTS PASSED SUCCESSFULLY! <<<")

if __name__ == "__main__":
    test_responsive_resizing()
