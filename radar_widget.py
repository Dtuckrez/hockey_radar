# -*- coding: utf-8 -*-
"""EU Hockey Weekend Radar — Groundhopper Desktop Suite
Integrates Multi-Airport Routing, Live Google Flights Scraping,
Interactive Europe Arena Map, Groundhopper Passport, Watchlist Price Alerts,
Total Trip Budget Estimator, and Calendar / Social Sharing.
"""

import sys
import os
import json
import ctypes
import webbrowser
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer, QDate, QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame, QStackedWidget,
    QSystemTrayIcon, QMenu, QMessageBox, QLineEdit, QDateEdit,
    QComboBox, QSpinBox, QDialog, QTextEdit, QFileDialog
)
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QAction

from trips_data import DATA_WEEKENDS, AIRPORT_COORDINATES
from pricing_engine import PricingEngine, CONFIG_PATH, CURRENCIES
from map_widget import EuropeanHockeyMapWidget
from settings_dialog import SettingsDialog
from groundhopper_passport import GroundhopperPassport
from calendar_export import generate_ics_content, format_share_text
from train_engine import TrainEngine, TRAIN_ROUTES
from budget_dialog import BudgetCustomizerDialog
from flight_matrix_dialog import FlightMatrixDialog

FLUENT_DARK_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #202020;
    color: #ffffff;
    font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
    font-size: 13px;
}

QFrame.fluentCard {
    background-color: #2b2b2b;
    border: 1px solid #383838;
    border-radius: 8px;
}

QFrame.fluentCard:hover {
    border-color: #4a4a4a;
}

QLabel#headerTitle {
    font-size: 16px;
    font-weight: 700;
    color: #ffffff;
}

QLabel#headerSub {
    font-size: 11px;
    color: #a0a0a0;
}

QLineEdit#fluentSearch {
    background-color: #1f1f1f;
    border: 1px solid #383838;
    border-bottom: 2px solid #5a5a5a;
    border-radius: 6px;
    padding: 5px 9px;
    color: #ffffff;
    font-size: 12px;
}

QLineEdit#fluentSearch:focus {
    background-color: #1a1a1a;
    border-bottom: 2px solid #60cdff;
}

QDateEdit, QComboBox, QSpinBox {
    background-color: #2b2b2b;
    border: 1px solid #383838;
    border-radius: 6px;
    padding: 3px 6px;
    color: #ffffff;
    font-size: 11px;
    font-weight: 600;
}

QComboBox::drop-down {
    border: none;
    width: 16px;
}

QPushButton.viewTab {
    background-color: #262626;
    border: 1px solid #363636;
    border-radius: 6px;
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
    color: #b0b0b0;
}

QPushButton.viewTab:hover {
    background-color: #333333;
    color: #ffffff;
}

QPushButton.viewTab:checked {
    background-color: #0078d4;
    border-color: #0078d4;
    color: #ffffff;
}

QPushButton.fluentTab {
    background-color: #252525;
    border: 1px solid #383838;
    border-radius: 6px;
    padding: 5px 10px;
    min-height: 26px;
    font-size: 11px;
    font-weight: 500;
    color: #b0b0b0;
}

QPushButton.fluentTab:hover {
    background-color: #323232;
    color: #ffffff;
}

QPushButton.fluentTab:checked {
    background-color: #0078d4;
    border-color: #0078d4;
    color: #ffffff;
    font-weight: 600;
}

QPushButton.monthBtn {
    background-color: #242424;
    border: 1px solid #333333;
    border-radius: 5px;
    padding: 4px 8px;
    min-height: 24px;
    font-size: 11px;
    color: #b0b0b0;
}

QPushButton.monthBtn:hover {
    background-color: #2e2e2e;
    color: #ffffff;
}

QPushButton.monthBtn:checked {
    background-color: #0067c0;
    border-color: #0067c0;
    color: #ffffff;
    font-weight: 600;
}

QPushButton.pillBtn {
    background-color: #242424;
    border: 1px solid #383838;
    border-radius: 5px;
    padding: 4px 10px;
    min-height: 24px;
    font-size: 11px;
    color: #d0d0d0;
}

QPushButton.pillBtn:hover {
    background-color: #303030;
    color: #ffffff;
}

QPushButton.pillBtn:checked {
    background-color: #dc2626;
    border-color: #dc2626;
    color: #ffffff;
    font-weight: 700;
}

QPushButton.fluentPrimaryBtn {
    background-color: #0067c0;
    color: #ffffff;
    border: 1px solid #1070c5;
    border-radius: 6px;
    padding: 5px 12px;
    font-size: 11px;
    font-weight: 600;
}

QPushButton.fluentPrimaryBtn:hover {
    background-color: #1984d8;
}

QPushButton.fluentSecondaryBtn {
    background-color: #2d2d2d;
    border: 1px solid #3b3b3b;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 500;
    color: #f0f0f0;
}

QPushButton.fluentSecondaryBtn:hover {
    background-color: #383838;
    border-color: #4a4a4a;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 6px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #484848;
    min-height: 24px;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #606060;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QFrame.infoBarBreak {
    background-color: #332b1d;
    border: 1px solid #59421f;
    border-radius: 8px;
    padding: 10px;
}

QFrame.infoBarSuccess {
    background-color: #1b2e23;
    border: 1px solid #235738;
    border-radius: 8px;
    padding: 10px;
}

QFrame.heroRibbon {
    background-color: #26262b;
    border: 1px solid #363640;
    border-radius: 8px;
}

QFrame.heroTile {
    background-color: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 6px;
    padding: 4px 8px;
}

QFrame.heroTile:hover {
    border-color: #60cdff;
}

QPushButton.subTab {
    background-color: #26262a;
    border: 1px solid #383842;
    border-radius: 6px;
    padding: 5px 12px;
    min-height: 25px;
    font-size: 11px;
    font-weight: 600;
    color: #b0b0b0;
}

QPushButton.subTab:hover {
    background-color: #323238;
    color: #ffffff;
}

QPushButton.subTab:checked {
    background-color: #0078d4;
    border-color: #0078d4;
    color: #ffffff;
}
"""

FLUENT_LIGHT_STYLESHEET = """
QMainWindow, QWidget {
    background-color: #f3f3f3;
    color: #1b1b1b;
    font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
    font-size: 13px;
}

QFrame.fluentCard {
    background-color: #ffffff;
    border: 1px solid #e5e5e5;
    border-radius: 8px;
}

QFrame.fluentCard:hover {
    border-color: #d0d0d0;
}

QLabel#headerTitle {
    font-size: 16px;
    font-weight: 700;
    color: #1b1b1b;
}

QLabel#headerSub {
    font-size: 11px;
    color: #5f5f5f;
}

QLineEdit#fluentSearch {
    background-color: #ffffff;
    border: 1px solid #e0e0e0;
    border-bottom: 2px solid #8a8a8a;
    border-radius: 6px;
    padding: 5px 9px;
    color: #1b1b1b;
    font-size: 12px;
}

QLineEdit#fluentSearch:focus {
    background-color: #ffffff;
    border-bottom: 2px solid #0067c0;
}

QDateEdit, QComboBox, QSpinBox {
    background-color: #ffffff;
    border: 1px solid #e0e0e0;
    border-radius: 6px;
    padding: 3px 6px;
    color: #1b1b1b;
    font-size: 11px;
    font-weight: 600;
}

QPushButton.viewTab {
    background-color: #eaeaea;
    border: 1px solid #d5d5d5;
    border-radius: 6px;
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
    color: #444444;
}

QPushButton.viewTab:hover {
    background-color: #e0e0e0;
    color: #000000;
}

QPushButton.viewTab:checked {
    background-color: #0067c0;
    border-color: #0067c0;
    color: #ffffff;
}

QPushButton.fluentTab {
    background-color: #ffffff;
    border: 1px solid #dcdcdc;
    border-radius: 6px;
    padding: 5px 10px;
    min-height: 26px;
    font-size: 11px;
    font-weight: 500;
    color: #444444;
}

QPushButton.fluentTab:hover {
    background-color: #eaeaea;
    color: #1b1b1b;
}

QPushButton.fluentTab:checked {
    background-color: #0067c0;
    border-color: #0067c0;
    color: #ffffff;
    font-weight: 600;
}

QPushButton.monthBtn {
    background-color: #ffffff;
    border: 1px solid #dcdcdc;
    border-radius: 5px;
    padding: 4px 8px;
    min-height: 24px;
    font-size: 11px;
    color: #555555;
}

QPushButton.monthBtn:hover {
    background-color: #f0f0f0;
    color: #1b1b1b;
}

QPushButton.monthBtn:checked {
    background-color: #0067c0;
    border-color: #0067c0;
    color: #ffffff;
    font-weight: 600;
}

QPushButton.pillBtn {
    background-color: #ffffff;
    border: 1px solid #dcdcdc;
    border-radius: 5px;
    padding: 4px 10px;
    min-height: 24px;
    font-size: 11px;
    color: #333333;
}

QPushButton.pillBtn:hover {
    background-color: #f0f0f0;
    color: #1b1b1b;
}

QPushButton.pillBtn:checked {
    background-color: #dc2626;
    border-color: #dc2626;
    color: #ffffff;
    font-weight: 700;
}

QPushButton.fluentPrimaryBtn {
    background-color: #0067c0;
    color: #ffffff;
    border: 1px solid #005a9e;
    border-radius: 6px;
    padding: 5px 12px;
    font-size: 11px;
    font-weight: 600;
}

QPushButton.fluentPrimaryBtn:hover {
    background-color: #1984d8;
}

QPushButton.fluentSecondaryBtn {
    background-color: #ffffff;
    border: 1px solid #d1d1d1;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 11px;
    font-weight: 500;
    color: #1b1b1b;
}

QPushButton.fluentSecondaryBtn:hover {
    background-color: #f7f7f7;
    border-color: #bebebe;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    border: none;
    background: transparent;
    width: 6px;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background: #c0c0c0;
    min-height: 24px;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #909090;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QFrame.infoBarBreak {
    background-color: #fff4ce;
    border: 1px solid #f0d075;
    border-radius: 8px;
    padding: 10px;
}

QFrame.infoBarSuccess {
    background-color: #dff6dd;
    border: 1px solid #9adbb3;
    border-radius: 8px;
    padding: 10px;
}

QFrame.heroRibbon {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
}

QFrame.heroTile {
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 4px 8px;
}

QFrame.heroTile:hover {
    border-color: #0078d4;
}

QPushButton.subTab {
    background-color: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 5px 12px;
    min-height: 25px;
    font-size: 11px;
    font-weight: 600;
    color: #475569;
}

QPushButton.subTab:hover {
    background-color: #e2e8f0;
    color: #0f172a;
}

QPushButton.subTab:checked {
    background-color: #0078d4;
    border-color: #0078d4;
    color: #ffffff;
}
"""

class LiveScanWorker(QThread):
    finished_scan = pyqtSignal(int)

    def __init__(self, pricing_engine, items):
        super().__init__()
        self.pricing_engine = pricing_engine
        self.items = items

    def run(self):
        try:
            count = self.pricing_engine.scan_all_live(self.items, max_workers=6)
            self.finished_scan.emit(count)
        except Exception:
            self.finished_scan.emit(0)


class EUHockeyRadarApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.pricing_engine = PricingEngine()
        self.passport = GroundhopperPassport()
        self.train_engine = TrainEngine()
        self.train_city_a = "Vienna"
        self.train_city_b = "Bratislava"
        self.current_theme = self.pricing_engine.config.get("theme", "dark")
        self.current_country = "ALL"
        self.current_pattern = "ALL"
        self.double_header_only = False
        self.current_sort = self.pricing_engine.config.get("sort_by", "date")
        self.max_budget = self.pricing_engine.config.get("max_budget_gbp", 500)
        self.search_term = ""
        self.scan_worker = None
        self.active_tab_index = 0 # 0: List, 1: Map, 2: Trains, 3: Passport, 4: Watchlist

        self.init_window()
        self.apply_theme(self.current_theme)
        self.setup_tray()

    def init_window(self):
        origin = self.pricing_engine.config.get("origin", "BRS")
        self.setWindowTitle(f"EU Hockey Weekend Radar • Flying from {origin}")
        self.resize(800, 880)
        self.setMinimumSize(680, 700)

        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(12, 10, 12, 10)
        root_layout.setSpacing(6)

        # 1. Header Toolbar
        header_bar = QHBoxLayout()
        header_bar.setSpacing(8)

        radar_dot = QLabel("🟢")
        radar_dot.setStyleSheet("font-size: 13px; background: transparent;")
        header_bar.addWidget(radar_dot)

        title_col = QVBoxLayout()
        title_col.setSpacing(1)
        h_title = QLabel("EU Hockey Weekend Radar")
        h_title.setObjectName("headerTitle")
        
        self.h_sub = QLabel(f"Flying from: {origin} • 45+ European Arenas • Double-Headers & Pint Index")
        self.h_sub.setObjectName("headerSub")
        title_col.addWidget(h_title)
        title_col.addWidget(self.h_sub)
        header_bar.addLayout(title_col)

        header_bar.addStretch()

        # Currency Switcher
        c_lbl = QLabel("Currency:")
        c_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#cbd5e1' if is_dark else '#334155'};")
        header_bar.addWidget(c_lbl)

        self.curr_selector = QComboBox()
        self.curr_selector.setFixedWidth(78)
        for c_code, c_data in CURRENCIES.items():
            self.curr_selector.addItem(f"{c_data['symbol']} {c_code}", c_code)
        
        curr_config = self.pricing_engine.config.get("currency", "GBP")
        idx = self.curr_selector.findData(curr_config)
        if idx >= 0:
            self.curr_selector.setCurrentIndex(idx)
        self.curr_selector.currentIndexChanged.connect(self.on_currency_changed)
        header_bar.addWidget(self.curr_selector)

        # Theme toggle
        self.theme_btn = QPushButton("☀️ Light" if self.current_theme == "dark" else "🌙 Dark")
        self.theme_btn.setProperty("class", "fluentSecondaryBtn")
        self.theme_btn.clicked.connect(self.toggle_theme)
        header_bar.addWidget(self.theme_btn)

        # Settings Dialog Button
        settings_btn = QPushButton("⚙️ Settings")
        settings_btn.setProperty("class", "fluentSecondaryBtn")
        settings_btn.setToolTip("Configure departure airport, baggage, currency, and scan intervals")
        settings_btn.clicked.connect(self.open_settings)
        header_bar.addWidget(settings_btn)

        root_layout.addLayout(header_bar)

        # 2. View Mode Tabs (Fixtures | Map | Rail Planner | Passport | Watchlist)
        view_bar = QHBoxLayout()
        view_bar.setSpacing(6)
        
        self.tab_list_btn = QPushButton("📋 Fixtures")
        self.tab_list_btn.setProperty("class", "viewTab")
        self.tab_list_btn.setCheckable(True)
        self.tab_list_btn.setChecked(True)
        self.tab_list_btn.clicked.connect(lambda: self.switch_view(0))
        view_bar.addWidget(self.tab_list_btn)

        self.tab_map_btn = QPushButton("🗺️ Europe Map")
        self.tab_map_btn.setProperty("class", "viewTab")
        self.tab_map_btn.setCheckable(True)
        self.tab_map_btn.clicked.connect(lambda: self.switch_view(1))
        view_bar.addWidget(self.tab_map_btn)

        self.tab_train_btn = QPushButton("🚆 Rail Planner")
        self.tab_train_btn.setProperty("class", "viewTab")
        self.tab_train_btn.setCheckable(True)
        self.tab_train_btn.clicked.connect(lambda: self.switch_view(2))
        view_bar.addWidget(self.tab_train_btn)

        self.tab_passport_btn = QPushButton("🛂 Passport")
        self.tab_passport_btn.setProperty("class", "viewTab")
        self.tab_passport_btn.setCheckable(True)
        self.tab_passport_btn.clicked.connect(lambda: self.switch_view(3))
        view_bar.addWidget(self.tab_passport_btn)

        self.tab_watchlist_btn = QPushButton("⭐ Watchlist")
        self.tab_watchlist_btn.setProperty("class", "viewTab")
        self.tab_watchlist_btn.setCheckable(True)
        self.tab_watchlist_btn.clicked.connect(lambda: self.switch_view(4))
        view_bar.addWidget(self.tab_watchlist_btn)

        view_bar.addStretch()

        # Origin Dropdown in toolbar
        orig_lbl = QLabel("Departing:")
        orig_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#cbd5e1' if is_dark else '#334155'};")
        view_bar.addWidget(orig_lbl)
        
        self.origin_combo = QComboBox()
        self.origin_combo.setFixedWidth(82)
        for code in ["BRS", "LON", "BHM", "MAN", "CWL", "EDI", "NCL", "LBA", "GLA", "BFS", "LPL", "EMA"]:
            self.origin_combo.addItem(code, code)
        orig_idx = self.origin_combo.findData(origin)
        if orig_idx >= 0:
            self.origin_combo.setCurrentIndex(orig_idx)
        self.origin_combo.currentIndexChanged.connect(self.on_origin_quick_change)
        view_bar.addWidget(self.origin_combo)

        root_layout.addLayout(view_bar)

        # 3. Filter Controls Box
        filter_card = QFrame()
        filter_card.setProperty("class", "fluentCard")
        fc_l = QVBoxLayout(filter_card)
        fc_l.setContentsMargins(10, 8, 10, 8)
        fc_l.setSpacing(5)

        # Row 1: Search + Date Pickers + Reset
        r1 = QHBoxLayout()
        r1.setSpacing(6)

        self.search_box = QLineEdit()
        self.search_box.setObjectName("fluentSearch")
        self.search_box.setPlaceholderText("🔍 Search team, city, arena, beer, transit (e.g. Berlin, Prague, Bern, SAP Garden)...")
        self.search_box.textChanged.connect(self.on_search_changed)
        r1.addWidget(self.search_box, 3)

        r1.addWidget(QLabel("📅 From:"))
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(QDate(2026, 11, 1))
        self.date_from.dateChanged.connect(self.on_date_changed)
        r1.addWidget(self.date_from)

        r1.addWidget(QLabel("To:"))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(QDate(2027, 3, 31))
        self.date_to.dateChanged.connect(self.on_date_changed)
        r1.addWidget(self.date_to)

        reset_btn = QPushButton("Reset")
        reset_btn.setProperty("class", "fluentSecondaryBtn")
        reset_btn.clicked.connect(self.reset_all_filters)
        r1.addWidget(reset_btn)

        fc_l.addLayout(r1)

        # Row 2: Months + Sort
        r2 = QHBoxLayout()
        r2.setSpacing(4)

        self.quick_month_btns = {}
        months = [
            ("ALL", "All Season", (2026, 11, 1), (2027, 3, 31)),
            ("NOV", "Nov", (2026, 11, 1), (2026, 11, 30)),
            ("DEC", "Dec", (2026, 12, 1), (2026, 12, 31)),
            ("JAN", "Jan", (2027, 1, 1), (2027, 1, 31)),
            ("FEB", "Feb", (2027, 2, 1), (2027, 2, 28)),
            ("MAR", "Mar Playoffs", (2027, 3, 1), (2027, 3, 31))
        ]
        for code, label, start_t, end_t in months:
            btn = QPushButton(label)
            btn.setProperty("class", "monthBtn")
            btn.setCheckable(True)
            if code == "ALL":
                btn.setChecked(True)
            btn.clicked.connect(lambda _, s=start_t, e=end_t, c=code: self.set_quick_month(s, e, c))
            r2.addWidget(btn)
            self.quick_month_btns[code] = btn

        r2.addStretch()

        sort_lbl = QLabel("Sort by:")
        sort_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#cbd5e1' if is_dark else '#334155'};")
        r2.addWidget(sort_lbl)

        self.sort_combo = QComboBox()
        self.sort_combo.addItem("⚡ Soonest Date", "date")
        self.sort_combo.addItem("💰 Lowest Total Cost", "total_price")
        self.sort_combo.addItem("✈️ Lowest Flight Price", "flight_price")
        self.sort_combo.addItem("🏟️ Atmosphere Rating", "atmosphere")
        self.sort_combo.currentIndexChanged.connect(self.on_sort_changed)
        r2.addWidget(self.sort_combo)

        fc_l.addLayout(r2)

        # Row 3: Strategy Dropdown + Double-Header Toggle + Budget Filter
        r3 = QHBoxLayout()
        r3.setSpacing(6)

        r3.addWidget(QLabel("Route Strategy:"))
        self.strategy_combo = QComboBox()
        self.strategy_combo.addItem("All Flight Strategies", "ALL")
        self.strategy_combo.addItem("⚡ Pure Fri–Sun Direct", "Fri–Sun Direct")
        self.strategy_combo.addItem("🔀 Open-Jaw / Split Airline", "Open-Jaw / Split")
        self.strategy_combo.addItem("🚆 Cross-Border Train Hacks", "Cross-Border Train")
        self.strategy_combo.addItem("🌙 Fri–Mon (3-Night)", "Fri–Mon (3-Night)")
        self.strategy_combo.currentIndexChanged.connect(self.on_strategy_changed)
        r3.addWidget(self.strategy_combo)

        # Double-Header toggle pill
        self.dh_pill = QPushButton("🔥 Double-Headers Only")
        self.dh_pill.setProperty("class", "pillBtn")
        self.dh_pill.setCheckable(True)
        self.dh_pill.clicked.connect(self.toggle_double_header_filter)
        r3.addWidget(self.dh_pill)

        r3.addStretch()

        r3.addWidget(QLabel("Max Budget:"))
        self.budget_box = QSpinBox()
        self.budget_box.setRange(80, 1000)
        self.budget_box.setSingleStep(25)
        self.budget_box.setValue(self.max_budget)
        self.budget_box.setPrefix("£")
        self.budget_box.valueChanged.connect(self.on_budget_changed)
        r3.addWidget(self.budget_box)

        fc_l.addLayout(r3)
        root_layout.addWidget(filter_card)

        # 4. Country Filter Bar (Spacious two-row layout — never cut off, never clipped!)
        country_card = QFrame()
        country_card.setProperty("class", "fluentCard")
        cc_l = QVBoxLayout(country_card)
        cc_l.setContentsMargins(10, 8, 10, 8)
        cc_l.setSpacing(6)

        crow1 = QHBoxLayout()
        crow1.setSpacing(5)
        countries_r1 = [
            ("ALL", "All Countries (28)"),
            ("Germany", "🇩🇪 Germany (7)"),
            ("Czechia", "🇨🇿 Czechia (3)"),
            ("Switzerland", "🇨🇭 Switzerland (3)"),
            ("Austria", "🇦🇹 Austria / SK (3)"),
            ("France", "🇫🇷 France (3)")
        ]
        self.country_btns = {}
        for code, label in countries_r1:
            btn = QPushButton(label)
            btn.setProperty("class", "fluentTab")
            btn.setCheckable(True)
            if code == "ALL":
                btn.setChecked(True)
            btn.clicked.connect(lambda _, c=code: self.apply_country_filter(c))
            crow1.addWidget(btn)
            self.country_btns[code] = btn
        crow1.addStretch()
        cc_l.addLayout(crow1)

        crow2 = QHBoxLayout()
        crow2.setSpacing(5)
        countries_r2 = [
            ("Sweden", "🇸🇪 Sweden / DK"),
            ("Poland", "🇵🇱 Poland"),
            ("Italy", "🇮🇹 Italy"),
            ("Hungary", "🇭🇺 Hungary"),
            ("Finland", "🇫🇮 Lapland"),
            ("UK (EIHL)", "🇬🇧 UK EIHL"),
            ("Emerging", "🇪🇸 Cult Trips")
        ]
        for code, label in countries_r2:
            btn = QPushButton(label)
            btn.setProperty("class", "fluentTab")
            btn.setCheckable(True)
            btn.clicked.connect(lambda _, c=code: self.apply_country_filter(c))
            crow2.addWidget(btn)
            self.country_btns[code] = btn
        crow2.addStretch()
        cc_l.addLayout(crow2)

        root_layout.addWidget(country_card)

        # 5. Stacked Container (Cards, Map, Rail Planner, Passport, Detail)
        self.stack = QStackedWidget()

        # View 0: Scrollable List with Quick-Stats Ribbon
        self.view0_widget = QWidget()
        self.view0_layout = QVBoxLayout(self.view0_widget)
        self.view0_layout.setContentsMargins(0, 0, 0, 0)
        self.view0_layout.setSpacing(6)

        # Quick-Stats Hero Ribbon
        self.hero_ribbon = QFrame()
        self.hero_ribbon.setProperty("class", "heroRibbon")
        hr_l = QHBoxLayout(self.hero_ribbon)
        hr_l.setContentsMargins(8, 6, 8, 6)
        hr_l.setSpacing(6)

        # Tile 1: Total matches
        self.tile1_card = QFrame()
        self.tile1_card.setProperty("class", "heroTile")
        t1_l = QVBoxLayout(self.tile1_card)
        t1_l.setContentsMargins(6, 4, 6, 4)
        t1_l.setSpacing(1)
        t1_title = QLabel("🏒 ACTIVE FIXTURES")
        t1_title.setStyleSheet("font-size: 9px; font-weight: 700; color: #a0a0a0;")
        self.t1_val = QLabel("28 Trips")
        self.t1_val.setStyleSheet("font-size: 13px; font-weight: 700; color: #60cdff;")
        t1_l.addWidget(t1_title)
        t1_l.addWidget(self.t1_val)
        hr_l.addWidget(self.tile1_card)

        # Tile 2: Lowest flight
        self.tile2_card = QFrame()
        self.tile2_card.setProperty("class", "heroTile")
        t2_l = QVBoxLayout(self.tile2_card)
        t2_l.setContentsMargins(6, 4, 6, 4)
        t2_l.setSpacing(1)
        t2_title = QLabel("✈️ LOWEST FLIGHT")
        t2_title.setStyleSheet("font-size: 9px; font-weight: 700; color: #a0a0a0;")
        self.t2_val = QLabel("From £56 rtn")
        self.t2_val.setStyleSheet("font-size: 13px; font-weight: 700; color: #6ccb88;")
        t2_l.addWidget(t2_title)
        t2_l.addWidget(self.t2_val)
        hr_l.addWidget(self.tile2_card)

        # Tile 3: Lowest package
        self.tile3_card = QFrame()
        self.tile3_card.setProperty("class", "heroTile")
        t3_l = QVBoxLayout(self.tile3_card)
        t3_l.setContentsMargins(6, 4, 6, 4)
        t3_l.setSpacing(1)
        t3_title = QLabel("💰 LOWEST TRIP TOTAL")
        t3_title.setStyleSheet("font-size: 9px; font-weight: 700; color: #a0a0a0;")
        self.t3_val = QLabel("From £119")
        self.t3_val.setStyleSheet("font-size: 13px; font-weight: 700; color: #fbbf24;")
        t3_l.addWidget(t3_title)
        t3_l.addWidget(self.t3_val)
        hr_l.addWidget(self.tile3_card)

        # Tile 4: Pint Index
        self.tile4_card = QFrame()
        self.tile4_card.setProperty("class", "heroTile")
        t4_l = QVBoxLayout(self.tile4_card)
        t4_l.setContentsMargins(6, 4, 6, 4)
        t4_l.setSpacing(1)
        t4_title = QLabel("🍺 PINT INDEX LEADER")
        t4_title.setStyleSheet("font-size: 9px; font-weight: 700; color: #a0a0a0;")
        self.t4_val = QLabel("€2.10 (Prague)")
        self.t4_val.setStyleSheet("font-size: 13px; font-weight: 700; color: #a78bfa;")
        t4_l.addWidget(t4_title)
        t4_l.addWidget(self.t4_val)
        hr_l.addWidget(self.tile4_card)

        self.view0_layout.addWidget(self.hero_ribbon)

        # Scroll Area
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.list_container = QWidget()
        self.list_layout = QVBoxLayout(self.list_container)
        self.list_layout.setContentsMargins(0, 2, 4, 2)
        self.list_layout.setSpacing(7)
        self.scroll.setWidget(self.list_container)
        self.view0_layout.addWidget(self.scroll)

        self.stack.addWidget(self.view0_widget)

        # View 1: Interactive Map
        self.map_widget = EuropeanHockeyMapWidget(self.pricing_engine, DATA_WEEKENDS)
        self.map_widget.trip_selected.connect(self.show_detail)
        self.stack.addWidget(self.map_widget)

        # View 2: City-to-City Inter-City Rail Planner
        self.train_container = QWidget()
        self.train_layout = QVBoxLayout(self.train_container)
        self.train_layout.setContentsMargins(0, 2, 0, 2)
        self.train_layout.setSpacing(8)
        self.stack.addWidget(self.train_container)

        # View 3: Groundhopper Passport Logbook
        self.passport_container = QWidget()
        self.passport_layout = QVBoxLayout(self.passport_container)
        self.stack.addWidget(self.passport_container)

        # View 4: Detailed Itinerary Dossier
        self.detail_widget = QWidget()
        self.detail_layout = QVBoxLayout(self.detail_widget)
        self.detail_layout.setContentsMargins(0, 2, 0, 2)
        self.detail_layout.setSpacing(8)
        self.stack.addWidget(self.detail_widget)

        root_layout.addWidget(self.stack)

        # 6. Bottom Status Bar
        bottom_bar = QHBoxLayout()
        bottom_bar.setSpacing(10)

        self.status_lbl = QLabel(f"Live Flights Ready • 28 Fixtures Enriched • Flying from {origin}")
        self.status_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if is_dark else '#64748b'};")
        bottom_bar.addWidget(self.status_lbl)

        bottom_bar.addStretch()

        self.scan_btn = QPushButton(f"🔄 Live-Scan ({origin})")
        self.scan_btn.setProperty("class", "fluentPrimaryBtn")
        self.scan_btn.clicked.connect(self.trigger_scan)
        bottom_bar.addWidget(self.scan_btn)

        root_layout.addLayout(bottom_bar)

        self.render_cards()

        # Auto scanner timer based on config
        interval_mins = self.pricing_engine.config.get("refresh_interval_minutes", 30)
        if interval_mins > 0:
            self.auto_timer = QTimer(self)
            self.auto_timer.timeout.connect(self.trigger_scan)
            self.auto_timer.start(interval_mins * 60 * 1000)

    def switch_view(self, view_idx):
        self.active_tab_index = view_idx
        self.tab_list_btn.setChecked(view_idx == 0)
        self.tab_map_btn.setChecked(view_idx == 1)
        self.tab_train_btn.setChecked(view_idx == 2)
        self.tab_passport_btn.setChecked(view_idx == 3)
        self.tab_watchlist_btn.setChecked(view_idx == 4)

        if view_idx == 0:
            self.stack.setCurrentIndex(0)
            self.render_cards()
        elif view_idx == 1:
            self.stack.setCurrentIndex(1)
            matching = [item for item in DATA_WEEKENDS if self.matches_filter(item)]
            self.map_widget.update_trips(matching)
        elif view_idx == 2:
            self.stack.setCurrentIndex(2)
            self.render_train_planner_view()
        elif view_idx == 3:
            self.stack.setCurrentIndex(3)
            self.render_passport_view()
        elif view_idx == 4:
            self.stack.setCurrentIndex(0)
            self.render_cards(watchlist_only=True)

    def apply_theme(self, theme_name):
        self.current_theme = theme_name
        is_dark = (theme_name == "dark")
        self.setStyleSheet(FLUENT_DARK_STYLESHEET if is_dark else FLUENT_LIGHT_STYLESHEET)
        self.theme_btn.setText("☀️ Light" if is_dark else "🌙 Dark")
        self.map_widget.set_theme(is_dark)

        try:
            hwnd = int(self.winId())
            val_dark = ctypes.c_int(1 if is_dark else 0)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 20, ctypes.byref(val_dark), ctypes.sizeof(val_dark)
            )
            val_round = ctypes.c_int(2)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 33, ctypes.byref(val_round), ctypes.sizeof(val_round)
            )
        except Exception:
            pass

        self.pricing_engine.config["theme"] = theme_name
        self.pricing_engine.save_config()
        self.render_cards()

    def toggle_theme(self):
        new_theme = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme(new_theme)

    def on_currency_changed(self):
        new_curr = self.curr_selector.currentData()
        self.pricing_engine.config["currency"] = new_curr
        self.pricing_engine.save_config()
        self.render_cards()

    def on_origin_quick_change(self):
        new_origin = self.origin_combo.currentData()
        self.pricing_engine.config["origin"] = new_origin
        self.pricing_engine.save_config()
        self.scan_btn.setText(f"🔄 Live-Scan ({new_origin})")
        self.setWindowTitle(f"EU Hockey Weekend Radar • Flying from {new_origin}")
        self.h_sub.setText(f"Flying from: {new_origin} • 45+ European Arenas • Double-Headers & Pint Index")
        self.render_cards()
        self.map_widget.update()

    def open_settings(self):
        dlg = SettingsDialog(self.pricing_engine, self)
        dlg.settings_saved.connect(self.on_settings_saved)
        dlg.exec()

    def on_settings_saved(self):
        origin = self.pricing_engine.config.get("origin", "BRS")
        self.setWindowTitle(f"EU Hockey Weekend Radar • Flying from {origin}")
        self.h_sub.setText(f"Flying from: {origin} • 45+ European Arenas • Double-Headers & Pint Index")
        self.scan_btn.setText(f"🔄 Live-Scan ({origin})")
        
        idx = self.origin_combo.findData(origin)
        if idx >= 0:
            self.origin_combo.blockSignals(True)
            self.origin_combo.setCurrentIndex(idx)
            self.origin_combo.blockSignals(False)

        curr = self.pricing_engine.config.get("currency", "GBP")
        c_idx = self.curr_selector.findData(curr)
        if c_idx >= 0:
            self.curr_selector.blockSignals(True)
            self.curr_selector.setCurrentIndex(c_idx)
            self.curr_selector.blockSignals(False)

        self.max_budget = self.pricing_engine.config.get("max_budget_gbp", 500)
        self.budget_box.setValue(self.max_budget)

        self.render_cards()
        self.map_widget.update()

    def on_search_changed(self, text):
        self.search_term = text.strip().lower()
        self.render_cards()
        if self.active_tab_index == 1:
            matching = [item for item in DATA_WEEKENDS if self.matches_filter(item)]
            self.map_widget.update_trips(matching)

    def on_date_changed(self):
        for btn in self.quick_month_btns.values():
            btn.setChecked(False)
        self.render_cards()

    def set_quick_month(self, start_tuple, end_tuple, code):
        for c, btn in self.quick_month_btns.items():
            btn.setChecked(c == code)
        self.date_from.blockSignals(True)
        self.date_to.blockSignals(True)
        self.date_from.setDate(QDate(*start_tuple))
        self.date_to.setDate(QDate(*end_tuple))
        self.date_from.blockSignals(False)
        self.date_to.blockSignals(False)
        self.render_cards()

    def on_strategy_changed(self):
        self.current_pattern = self.strategy_combo.currentData()
        self.render_cards()

    def toggle_double_header_filter(self):
        self.double_header_only = self.dh_pill.isChecked()
        self.render_cards()

    def on_budget_changed(self, val):
        self.max_budget = val
        self.render_cards()

    def apply_country_filter(self, country):
        self.current_country = country
        for code, btn in self.country_btns.items():
            btn.setChecked(code == country)
        self.render_cards()

    def on_sort_changed(self):
        self.current_sort = self.sort_combo.currentData()
        self.render_cards()

    def reset_all_filters(self):
        self.search_box.clear()
        self.strategy_combo.setCurrentIndex(0)
        self.dh_pill.setChecked(False)
        self.double_header_only = False
        self.apply_country_filter("ALL")
        self.set_quick_month((2026, 11, 1), (2027, 3, 31), "ALL")
        self.sort_combo.setCurrentIndex(0)
        self.budget_box.setValue(500)

    def matches_filter(self, item, watchlist_only=False):
        if watchlist_only and not self.pricing_engine.is_watched(item.get("id")):
            return False

        if self.double_header_only and not item.get("is_double_header"):
            return False

        start_iso = item.get("start_date", "2026-11-01")
        item_qdate = QDate.fromString(start_iso, "yyyy-MM-dd")
        if item_qdate.isValid():
            if item_qdate < self.date_from.date() or item_qdate > self.date_to.date():
                return False

        if self.current_pattern != "ALL":
            if item.get("pattern") != self.current_pattern:
                return False

        if self.current_country != "ALL":
            if item.get("country") != self.current_country and self.current_country not in item.get("country", ""):
                return False

        # Budget Check
        pricing = self.pricing_engine.get_trip_pricing(item)
        if (pricing.get("total_standing_gbp") or 0) > self.max_budget:
            return False

        if self.search_term:
            searchable = (
                item.get("title", "") + " " +
                item.get("matchup", "") + " " +
                item.get("city", "") + " " +
                item.get("arena", "") + " " +
                item.get("league_name", "") + " " +
                item.get("country", "") + " " +
                item.get("pattern", "") + " " +
                item.get("badge", "") + " " +
                item.get("beer_price", "") + " " +
                item.get("transit", "")
            ).lower()
            if self.search_term not in searchable:
                return False

        return True

    def render_cards(self, watchlist_only=False):
        while self.list_layout.count():
            child = self.list_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        is_dark = (self.current_theme == "dark")
        origin = self.pricing_engine.config.get("origin", "BRS")

        filtered = [item for item in DATA_WEEKENDS if self.matches_filter(item, watchlist_only)]

        # Sorting logic
        if self.current_sort == "total_price":
            filtered.sort(key=lambda x: self.pricing_engine.get_trip_pricing(x)["total_standing_gbp"])
        elif self.current_sort == "flight_price":
            filtered.sort(key=lambda x: self.pricing_engine.get_trip_pricing(x)["flight_gbp"])
        elif self.current_sort == "atmosphere":
            filtered.sort(key=lambda x: x.get("atmosphere_stars", 0), reverse=True)
        else: # Date
            filtered.sort(key=lambda x: x.get("start_date", "2026-11-01"))

        matches_count = len(filtered)

        # Update Hero Quick-Stats Ribbon
        if hasattr(self, "t1_val") and filtered:
            valid_items = [x for x in filtered if x.get("status") != "break"]
            if valid_items:
                cheapest_flight = min(self.pricing_engine.get_trip_pricing(x)["flight_gbp"] for x in valid_items)
                cheapest_trip = min(self.pricing_engine.get_trip_pricing(x)["total_standing_gbp"] for x in valid_items)
                cheapest_beer_item = min(valid_items, key=lambda x: x.get("pint_index_gbp", 5.0))
                
                self.t1_val.setText(f"{len(filtered)} Fixtures")
                self.t2_val.setText(f"From {self.pricing_engine.format_money(cheapest_flight)} rtn")
                self.t3_val.setText(f"From {self.pricing_engine.format_money(cheapest_trip)}")
                self.t4_val.setText(f"{cheapest_beer_item.get('beer_price', '€2.10')} ({cheapest_beer_item.get('city')})")

        for item in filtered:
            card_frame = QFrame()
            is_break = item.get("status") == "break"
            card_frame.setProperty("class", "infoBarBreak" if is_break else "fluentCard")

            c_layout = QVBoxLayout(card_frame)
            c_layout.setContentsMargins(12, 10, 12, 10)
            c_layout.setSpacing(5)

            pricing = self.pricing_engine.get_trip_pricing(item) if not is_break else {}

            # LINE 1: Left: [Star] [Flag + League Badge] [Double-Header] [Price Drop] [Stars] | Right: [Price Box]
            line1 = QHBoxLayout()
            line1.setSpacing(6)

            star_btn = QPushButton("⭐" if self.pricing_engine.is_watched(item.get("id")) else "☆")
            star_btn.setFixedSize(22, 22)
            star_btn.setStyleSheet("border: none; font-size: 13px; background: transparent; padding: 0;")
            star_btn.setToolTip("Toggle Watchlist")
            star_btn.clicked.connect(lambda _, tid=item.get("id"): self.toggle_watchlist(tid))
            line1.addWidget(star_btn)

            badge_color = "#f59e0b" if is_break else ("#60cdff" if is_dark else "#0067c0")
            badge_lbl = QLabel(f"{item['flag']} {item['league_name']}")
            badge_lbl.setStyleSheet(f"background-color: {badge_color}22; color: {badge_color}; padding: 3px 8px; border-radius: 5px; font-size: 11px; font-weight: 700;")
            line1.addWidget(badge_lbl)

            if item.get("is_double_header"):
                dh_lbl = QLabel("🔥 Double-Header")
                dh_lbl.setStyleSheet("background-color: rgba(239, 68, 68, 0.2); color: #ef4444; padding: 3px 8px; border-radius: 5px; font-size: 10px; font-weight: 700;")
                line1.addWidget(dh_lbl)

            if pricing.get("is_price_drop"):
                pd_lbl = QLabel(f"📉 £{pricing.get('price_drop_diff')} Drop!")
                pd_lbl.setStyleSheet("background-color: rgba(34, 197, 94, 0.2); color: #22c55e; padding: 3px 7px; border-radius: 5px; font-size: 10px; font-weight: 700;")
                line1.addWidget(pd_lbl)

            stars_num = item.get("atmosphere_stars", 4)
            stars_lbl = QLabel("★" * stars_num)
            stars_lbl.setStyleSheet("color: #fbbf24; font-size: 11px; letter-spacing: 1px;")
            line1.addWidget(stars_lbl)

            line1.addStretch()

            if not is_break:
                tot_money = self.pricing_engine.format_money(pricing['total_standing_gbp'])
                f_money = self.pricing_engine.format_money(pricing['flight_gbp'])
                price_box = QVBoxLayout()
                price_box.setSpacing(0)
                price_box.setAlignment(Qt.AlignmentFlag.AlignRight)
                price_lbl = QLabel(f"From {tot_money} total")
                price_lbl.setStyleSheet(f"color: {'#6ccb88' if is_dark else '#0f5923'}; font-weight: 700; font-size: 14px;")
                price_sub = QLabel(f"Flight from {f_money} rtn")
                price_sub.setStyleSheet(f"font-size: 10px; color: {'#a0a0a0' if is_dark else '#777777'}; text-align: right;")
                price_box.addWidget(price_lbl)
                price_box.addWidget(price_sub)
                line1.addLayout(price_box)

            c_layout.addLayout(line1)

            # Matchup Headline
            match_lbl = QLabel(item["title"])
            match_lbl.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {'#ffffff' if is_dark else '#0f172a'}; margin-top: 2px;")
            match_lbl.setWordWrap(True)
            c_layout.addWidget(match_lbl)

            if is_break:
                note_lbl = QLabel(item["notes"])
                note_lbl.setStyleSheet(f"color: {'#f59e0b' if is_dark else '#835300'}; font-size: 11px;")
                note_lbl.setWordWrap(True)
                c_layout.addWidget(note_lbl)
            else:
                # Venue & Dates bar
                venue_line = f"🏟️ <b>{item['arena']}</b> ({item['city']}) • 📅 {item['dates']} • ⚡ {item.get('pattern', 'Direct')}"
                venue_lbl = QLabel(venue_line)
                venue_lbl.setStyleSheet(f"color: {'#a0a0a0' if is_dark else '#666666'}; font-size: 11px;")
                venue_lbl.setWordWrap(True)
                c_layout.addWidget(venue_lbl)

                # Groundhopper telemetry badges
                telemetry_row = QHBoxLayout()
                telemetry_row.setSpacing(8)

                flight_line = f"✈️ Direct {origin}: {item['flights']} ({pricing['flight_time']})"
                flight_lbl = QLabel(flight_line)
                flight_lbl.setStyleSheet(f"color: {'#d0d0d0' if is_dark else '#333333'}; font-size: 11px;")
                flight_lbl.setWordWrap(True)
                telemetry_row.addWidget(flight_lbl, 2)

                beer_lbl = QLabel(f"🍺 {item.get('beer_price', '€5.00')}")
                beer_lbl.setStyleSheet("font-size: 10px; color: #fbbf24; font-weight: 600;")
                telemetry_row.addWidget(beer_lbl)

                terrace_lbl = QLabel(f"• Terrace: {item.get('terrace_stand_name', 'Fan Curve')}")
                terrace_lbl.setStyleSheet("font-size: 10px; color: #888888;")
                telemetry_row.addWidget(terrace_lbl)

                telemetry_row.addStretch()
                c_layout.addLayout(telemetry_row)

                # Action buttons row
                act_row = QHBoxLayout()
                act_row.setSpacing(6)

                # Interactive Budget Customizer button
                budget_btn = QPushButton("📊 Custom Budget")
                budget_btn.setProperty("class", "fluentSecondaryBtn")
                budget_btn.setToolTip("Customize nights, hotel tier, ticket standing vs seated, and daily beer index")
                budget_btn.clicked.connect(lambda _, it=item, pr=pricing: self.open_budget_customizer(it, pr))
                act_row.addWidget(budget_btn)

                # Multi-Airport Matrix button
                matrix_btn = QPushButton("✈️ Airports")
                matrix_btn.setProperty("class", "fluentSecondaryBtn")
                matrix_btn.setToolTip("Compare flight fares departing from Bristol, London, Birmingham, Manchester, Cardiff, Edinburgh")
                matrix_btn.clicked.connect(lambda _, it=item: self.open_flight_matrix(it))
                act_row.addWidget(matrix_btn)

                # Skyscanner Quick Link
                sky_btn = QPushButton("🔍 Skyscanner")
                sky_btn.setProperty("class", "fluentSecondaryBtn")
                sky_btn.setToolTip(f"Open live flight search on Skyscanner ({origin} ➔ {pricing['out_airport']})")
                sky_btn.clicked.connect(lambda _, p=pricing: webbrowser.open(p.get("portal_urls", {}).get("skyscanner", "")))
                act_row.addWidget(sky_btn)

                act_row.addStretch()

                # View Details primary button
                view_btn = QPushButton("Trip Guide ➔")
                view_btn.setProperty("class", "fluentPrimaryBtn")
                view_btn.clicked.connect(lambda _, w=item: self.show_detail(w))
                act_row.addWidget(view_btn)

                c_layout.addLayout(act_row)

            self.list_layout.addWidget(card_frame)

        if matches_count == 0:
            msg = "No trips in your Watchlist yet! Click the star ⭐ on any card to add it." if watchlist_only else "No trips found matching these filters. Try clicking 'Reset' above."
            empty_lbl = QLabel(msg)
            empty_lbl.setStyleSheet("color: #888888; font-size: 12px; padding: 40px;")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.list_layout.addWidget(empty_lbl)

        self.status_lbl.setText(f"{matches_count} fixture(s) shown • Flying from: {origin} • {self.date_from.date().toString('d MMM')} to {self.date_to.date().toString('d MMM')}")
        self.list_layout.addStretch()

    def toggle_watchlist(self, trip_id):
        self.pricing_engine.toggle_watchlist(trip_id)
        if self.active_tab_index == 4:
            self.render_cards(watchlist_only=True)
        else:
            self.render_cards()

    def show_detail(self, item):
        while self.detail_layout.count():
            child = self.detail_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                while child.layout().count():
                    sub = child.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

        is_dark = (self.current_theme == "dark")
        origin = self.pricing_engine.config.get("origin", "BRS")
        pricing = self.pricing_engine.get_trip_pricing(item)

        # 1. Top Nav Toolbar
        top_bar = QHBoxLayout()
        back_btn = QPushButton("← Back to Fixtures")
        back_btn.setProperty("class", "fluentSecondaryBtn")
        back_btn.clicked.connect(lambda: self.switch_view(self.active_tab_index))
        top_bar.addWidget(back_btn)

        is_watched = self.pricing_engine.is_watched(item.get("id"))
        star_btn = QPushButton("⭐ Watched" if is_watched else "☆ Add to Watchlist")
        star_btn.setProperty("class", "fluentSecondaryBtn")
        star_btn.clicked.connect(lambda: self.toggle_watchlist_detail(item.get("id"), star_btn))
        top_bar.addWidget(star_btn)

        b_btn = QPushButton("📊 Budget Estimator")
        b_btn.setProperty("class", "fluentSecondaryBtn")
        b_btn.clicked.connect(lambda: self.open_budget_customizer(item, pricing))
        top_bar.addWidget(b_btn)

        m_btn = QPushButton("✈️ Flight Matrix")
        m_btn.setProperty("class", "fluentSecondaryBtn")
        m_btn.clicked.connect(lambda: self.open_flight_matrix(item))
        top_bar.addWidget(m_btn)

        top_bar.addStretch()

        price_tag = QLabel(f"From {self.pricing_engine.format_money(pricing['total_standing_gbp'])} total")
        price_tag.setStyleSheet(f"color: {'#6ccb88' if is_dark else '#0f5923'}; font-weight: 700; font-size: 14px;")
        top_bar.addWidget(price_tag)
        self.detail_layout.addLayout(top_bar)

        # 2. Hero Header Card
        hero_card = QFrame()
        hero_card.setProperty("class", "fluentCard")
        hc_l = QVBoxLayout(hero_card)
        hc_l.setContentsMargins(14, 12, 14, 12)
        hc_l.setSpacing(4)

        hh_row = QHBoxLayout()
        badge_color = "#f59e0b" if item.get("status") == "break" else ("#60cdff" if is_dark else "#0067c0")
        lg_lbl = QLabel(f"{item.get('flag')} {item.get('league_name')}")
        lg_lbl.setStyleSheet(f"background-color: {badge_color}22; color: {badge_color}; padding: 3px 8px; border-radius: 5px; font-size: 11px; font-weight: 700;")
        hh_row.addWidget(lg_lbl)

        if item.get("is_double_header"):
            dh_badge = QLabel("🔥 Double-Header Itinerary")
            dh_badge.setStyleSheet("background-color: rgba(239, 68, 68, 0.2); color: #ef4444; padding: 3px 8px; border-radius: 5px; font-size: 10px; font-weight: 700;")
            hh_row.addWidget(dh_badge)

        stars_lbl = QLabel("★" * item.get("atmosphere_stars", 4))
        stars_lbl.setStyleSheet("color: #fbbf24; font-size: 12px; letter-spacing: 1px;")
        hh_row.addWidget(stars_lbl)

        hh_row.addStretch()
        hc_l.addLayout(hh_row)

        h_title = QLabel(item["title"])
        h_title.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {'#ffffff' if is_dark else '#0f172a'}; margin-top: 2px;")
        h_title.setWordWrap(True)
        hc_l.addWidget(h_title)

        h_sub = QLabel(f"🏟️ <b>{item.get('arena')}</b> • {item.get('city')}, {item.get('country')}  |  📅 {item.get('dates')} • ⚡ {item.get('pattern', 'Direct')}")
        h_sub.setStyleSheet(f"font-size: 12px; color: {'#a0a0a0' if is_dark else '#666666'};")
        h_sub.setWordWrap(True)
        hc_l.addWidget(h_sub)
        self.detail_layout.addWidget(hero_card)

        # Double Header Alert Box if applicable
        if item.get("is_double_header"):
            dh_box = QFrame()
            dh_box.setStyleSheet("background-color: rgba(239, 68, 68, 0.15); border: 1px solid #ef4444; border-radius: 8px; padding: 8px;")
            dh_l = QVBoxLayout(dh_box)
            dh_l.setSpacing(2)
            dh_t = QLabel("🔥 DOUBLE-HEADER / MULTI-MATCH DETAILS:")
            dh_t.setStyleSheet("font-weight: 700; color: #ef4444; font-size: 12px;")
            dh_l.addWidget(dh_t)
            dh_desc = QLabel(item.get("double_header_info", ""))
            dh_desc.setWordWrap(True)
            dh_desc.setStyleSheet(f"font-size: 11px; color: {'#ffffff' if is_dark else '#1b1b1b'};")
            dh_l.addWidget(dh_desc)
            self.detail_layout.addWidget(dh_box)

        # 3. Segmented Sub-Tab Navigator
        subtab_bar = QHBoxLayout()
        subtab_bar.setSpacing(6)

        self.dossier_tab_travel = QPushButton("✈️ Travel & Flights")
        self.dossier_tab_travel.setProperty("class", "subTab")
        self.dossier_tab_travel.setCheckable(True)
        self.dossier_tab_travel.setChecked(True)

        self.dossier_tab_intel = QPushButton("🏟️ Matchday Fan Intel")
        self.dossier_tab_intel.setProperty("class", "subTab")
        self.dossier_tab_intel.setCheckable(True)

        self.dossier_tab_budget = QPushButton("💰 Budget & Comparisons")
        self.dossier_tab_budget.setProperty("class", "subTab")
        self.dossier_tab_budget.setCheckable(True)

        subtab_bar.addWidget(self.dossier_tab_travel)
        subtab_bar.addWidget(self.dossier_tab_intel)
        subtab_bar.addWidget(self.dossier_tab_budget)
        subtab_bar.addStretch()
        self.detail_layout.addLayout(subtab_bar)

        # 4. Scrollable Content Area with Dossier Stack
        detail_scroll = QScrollArea()
        detail_scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        sc_layout = QVBoxLayout(scroll_content)
        sc_layout.setContentsMargins(0, 0, 4, 0)
        sc_layout.setSpacing(8)

        dossier_stack = QStackedWidget()

        # ==========================================
        # PAGE 0: Travel & Flights
        # ==========================================
        page_travel = QWidget()
        pt_layout = QVBoxLayout(page_travel)
        pt_layout.setContentsMargins(0, 0, 0, 0)
        pt_layout.setSpacing(8)

        # Flight Details Card
        fc_card = QFrame()
        fc_card.setProperty("class", "fluentCard")
        fcl = QVBoxLayout(fc_card)
        fcl.setSpacing(6)

        fc_title = QLabel(f"<b>Direct Weekend Flights ({origin} ➔ {pricing['out_airport']}):</b>")
        fc_title.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        fcl.addWidget(fc_title)

        f_detail = QLabel(f"• <b>Airline & Timetable:</b> {item.get('flights', 'Direct flights')} ({pricing['flight_time']})\n• <b>Fare Estimate:</b> From {self.pricing_engine.format_money(pricing['flight_gbp'])} return")
        f_detail.setWordWrap(True)
        f_detail.setStyleSheet(f"font-size: 12px; color: {'#ffffff' if is_dark else '#1b1b1b'};")
        fcl.addWidget(f_detail)

        # 1-way action buttons
        leg_row = QHBoxLayout()
        out_btn_txt = f"Outbound: {origin}➔{pricing['out_airport']}"
        if pricing.get("out_price"):
            out_btn_txt += f" ({self.pricing_engine.format_money(pricing['out_price'])})"
        out_btn = QPushButton(out_btn_txt)
        out_btn.setProperty("class", "fluentSecondaryBtn")
        out_btn.clicked.connect(lambda: webbrowser.open(pricing["out_url"]))
        leg_row.addWidget(out_btn)

        ret_btn_txt = f"Return: {pricing['ret_airport']}➔{origin}"
        if pricing.get("ret_price"):
            ret_btn_txt += f" ({self.pricing_engine.format_money(pricing['ret_price'])})"
        ret_btn = QPushButton(ret_btn_txt)
        ret_btn.setProperty("class", "fluentSecondaryBtn")
        ret_btn.clicked.connect(lambda: webbrowser.open(pricing["ret_url"]))
        leg_row.addWidget(ret_btn)
        leg_row.addStretch()
        fcl.addLayout(leg_row)
        pt_layout.addWidget(fc_card)

        # Flight Comparison Portals Card
        portal_card = QFrame()
        portal_card.setProperty("class", "fluentCard")
        pcl = QVBoxLayout(portal_card)
        pcl.setSpacing(6)

        portals_header = QLabel(f"🌐 <b>Compare Fares on Major Flight Sites ({origin} ➔ {pricing['out_airport']}):</b>")
        portals_header.setStyleSheet(f"font-size: 12px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        pcl.addWidget(portals_header)

        p_row = QHBoxLayout()
        p_row.setSpacing(6)
        portal_urls = pricing.get("portal_urls", {})

        sky_btn = QPushButton("🔍 Skyscanner")
        sky_btn.setProperty("class", "fluentPrimaryBtn")
        sky_btn.clicked.connect(lambda _, u=portal_urls.get("skyscanner"): webbrowser.open(u))
        p_row.addWidget(sky_btn)

        gf_btn = QPushButton("🌐 Google Flights")
        gf_btn.setProperty("class", "fluentSecondaryBtn")
        gf_btn.clicked.connect(lambda _, u=portal_urls.get("google"): webbrowser.open(u))
        p_row.addWidget(gf_btn)

        kyk_btn = QPushButton("🧭 Kayak")
        kyk_btn.setProperty("class", "fluentSecondaryBtn")
        kyk_btn.clicked.connect(lambda _, u=portal_urls.get("kayak"): webbrowser.open(u))
        p_row.addWidget(kyk_btn)

        flight_text = (item.get("flights", "") + " " + pricing.get("flight_time", "")).lower()
        if "ryanair" in flight_text:
            ry_btn = QPushButton("🟡 Ryanair Direct")
            ry_btn.setProperty("class", "fluentSecondaryBtn")
            ry_btn.clicked.connect(lambda _, u=portal_urls.get("ryanair"): webbrowser.open(u))
            p_row.addWidget(ry_btn)
        elif "easyjet" in flight_text:
            ej_btn = QPushButton("🟠 easyJet Direct")
            ej_btn.setProperty("class", "fluentSecondaryBtn")
            ej_btn.clicked.connect(lambda _, u=portal_urls.get("easyjet"): webbrowser.open(u))
            p_row.addWidget(ej_btn)

        p_row.addStretch()
        pcl.addLayout(p_row)
        pt_layout.addWidget(portal_card)

        # Airport to Arena Transit
        transit_card = QFrame()
        transit_card.setProperty("class", "fluentCard")
        tcl = QVBoxLayout(transit_card)
        tcl.setSpacing(4)
        tcl_title = QLabel("🚆 <b>Getting from Airport to Arena:</b>")
        tcl_title.setStyleSheet(f"font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        tcl.addWidget(tcl_title)
        transit_desc = QLabel(f"• <b>Airport Transit:</b> {item.get('transit', '')}\n• <b>Where to Stay:</b> {item.get('hotel_tips', '')}")
        transit_desc.setWordWrap(True)
        transit_desc.setStyleSheet(f"color: {'#e0e0e0' if is_dark else '#333333'}; font-size: 12px;")
        tcl.addWidget(transit_desc)
        pt_layout.addWidget(transit_card)

        # Inter-City Rail Connection (if applicable)
        matched_trains = self.train_engine.find_routes_for_trip(item)
        if matched_trains:
            for tr in matched_trains:
                t_box = QFrame()
                t_box.setProperty("class", "infoBarBreak")
                tb_l = QVBoxLayout(t_box)
                tb_l.setSpacing(5)
                tb_title = QLabel(f"🚆 INTER-CITY RAIL CONNECTION: {tr['city_a']} ↔ {tr['city_b']}")
                tb_title.setStyleSheet("font-weight: 700; color: #f59e0b; font-size: 13px;")
                tb_l.addWidget(tb_title)

                tb_desc = QLabel(
                    f"• <b>Direct Route:</b> {tr['from_station']} ➔ {tr['to_station']}\n"
                    f"• <b>Journey Time & Frequency:</b> {tr['duration']} ({tr['frequency']}) via {tr['operator']}\n"
                    f"• <b>Standard Fare:</b> From {self.pricing_engine.format_money(tr['price_gbp'])} (~€{tr['price_eur']:.2f})\n"
                    f"• <b>Groundhopper Pass Hack:</b> {tr['pass_hack']}"
                )
                tb_desc.setWordWrap(True)
                tb_desc.setStyleSheet(f"color: {'#ffffff' if is_dark else '#1b1b1b'}; font-size: 12px;")
                tb_l.addWidget(tb_desc)

                t_action_row = QHBoxLayout()
                t_action_row.setSpacing(6)
                t_book_btn = QPushButton(f"🎟️ Book Official Train ({tr['operator'].split('/')[0].strip()})")
                t_book_btn.setProperty("class", "fluentPrimaryBtn")
                t_book_btn.clicked.connect(lambda _, u=tr['booking_url']: webbrowser.open(u))
                t_action_row.addWidget(t_book_btn)

                t_plan_btn = QPushButton("🚆 Open in Rail Planner")
                t_plan_btn.setProperty("class", "fluentSecondaryBtn")
                t_plan_btn.clicked.connect(lambda _, ca=tr['city_a'], cb=tr['city_b']: self.open_in_train_planner(ca, cb))
                t_action_row.addWidget(t_plan_btn)
                t_action_row.addStretch()
                tb_l.addLayout(t_action_row)
                pt_layout.addWidget(t_box)

        pt_layout.addStretch()
        dossier_stack.addWidget(page_travel)

        # ==========================================
        # PAGE 1: Matchday Fan Intel
        # ==========================================
        page_intel = QWidget()
        pi_layout = QVBoxLayout(page_intel)
        pi_layout.setContentsMargins(0, 0, 0, 0)
        pi_layout.setSpacing(8)

        sec_gh = QFrame()
        sec_gh.setProperty("class", "fluentCard")
        sgh_l = QVBoxLayout(sec_gh)
        sgh_l.setSpacing(6)
        sgh_title = QLabel("🏟️ <b>Groundhopper Fan Culture & Matchday Intelligence:</b>")
        sgh_title.setStyleSheet(f"font-weight: 700; color: {'#ffc83b' if is_dark else '#835300'}; font-size: 13px;")
        sgh_l.addWidget(sgh_title)

        t_stand = QLabel(f"• <b>Terrace / Standing Wall:</b> {item.get('terrace_stand_name', 'Fan Curve')}")
        sgh_l.addWidget(t_stand)

        pubs_str = ", ".join(item.get("fan_pubs", ["Arena Biergarten"]))
        pubs_lbl = QLabel(f"• <b>Pre-Game Fan Pubs & Breweries:</b> {pubs_str}")
        pubs_lbl.setWordWrap(True)
        sgh_l.addWidget(pubs_lbl)

        snack_lbl = QLabel(f"• <b>Pint & Concession Index:</b> {item.get('beer_price', '€5.00')} • {item.get('food_item', 'Arena Snack')}")
        sgh_l.addWidget(snack_lbl)

        etiq_lbl = QLabel(f"• <b>Payment & Cup Etiquette:</b> {item.get('cash_card_etiquette', 'Card accepted.')}")
        etiq_lbl.setWordWrap(True)
        sgh_l.addWidget(etiq_lbl)

        t_rel = QLabel(f"• <b>Ticket Sales Window:</b> {item.get('ticket_release_rule', 'Opens 2-3 weeks before face-off')}")
        t_rel.setWordWrap(True)
        sgh_l.addWidget(t_rel)

        pi_layout.addWidget(sec_gh)
        pi_layout.addStretch()
        dossier_stack.addWidget(page_intel)

        # ==========================================
        # PAGE 2: Budget & Comparisons
        # ==========================================
        page_budget = QWidget()
        pb_layout = QVBoxLayout(page_budget)
        pb_layout.setContentsMargins(0, 0, 0, 0)
        pb_layout.setSpacing(8)

        p_box = QFrame()
        p_box.setProperty("class", "infoBarSuccess")
        pbl = QVBoxLayout(p_box)
        pbl.setSpacing(6)
        pb_title = QLabel(f"💰 Total Weekend Cost Breakdown ({origin}):")
        pb_title.setStyleSheet(f"font-weight: 700; color: {'#6ccb88' if is_dark else '#0f5923'}; font-size: 13px;")
        pbl.addWidget(pb_title)

        f_line = QLabel(f"• <b>Flights ({origin} ➔ {pricing['out_airport']}):</b> {self.pricing_engine.format_money(pricing['flight_gbp'])} ({pricing['flight_time']})")
        f_line.setWordWrap(True)
        pbl.addWidget(f_line)

        if pricing.get("cabin_bag_gbp", 0) > 0:
            cb_line = QLabel(f"• <b>Overhead Trolley Bag:</b> +{self.pricing_engine.format_money(pricing['cabin_bag_gbp'])}")
            pbl.addWidget(cb_line)

        t_line = QLabel(f"• <b>Match Ticket:</b> Standing ~{self.pricing_engine.format_money(pricing['standing_gbp'])} ({pricing['standing_local']}) | Seated ~{self.pricing_engine.format_money(pricing['seated_gbp'])} ({pricing['seated_local']})")
        pbl.addWidget(t_line)

        h_line = QLabel(f"• <b>Estimated 2-Night Hotel:</b> ~{self.pricing_engine.format_money(item.get('hotel_est_gbp', 120))}")
        pbl.addWidget(h_line)

        b_line = QLabel(f"• <b>Local Transit & Pint Index:</b> Transit ~{self.pricing_engine.format_money(item.get('transit_est_gbp', 18))} | Pint: {item.get('beer_price', '€5.00')}")
        pbl.addWidget(b_line)

        tot_all_in = QLabel(f"• <b>Total All-In Weekend Estimate:</b> <b>{self.pricing_engine.format_money(pricing['all_in_standing_gbp'])}</b> (Standing) to <b>{self.pricing_engine.format_money(pricing['all_in_seated_gbp'])}</b> (Seated)")
        tot_all_in.setStyleSheet(f"font-size: 13px; color: {'#6ccb88' if is_dark else '#0f5923'}; font-weight: 700; padding-top: 4px;")
        pbl.addWidget(tot_all_in)

        # Other airports comparison
        comparisons = self.pricing_engine.get_origin_comparisons(item)
        comp_str = " | ".join(f"{h}: {self.pricing_engine.format_money(c['flight_gbp'])}" for h, c in comparisons.items())
        comp_lbl = QLabel(f"✈️ <b>Compare Other UK Departure Airports:</b> {comp_str}")
        comp_lbl.setStyleSheet("font-size: 11px; color: #888888; font-style: italic;")
        pbl.addWidget(comp_lbl)
        pb_layout.addWidget(p_box)

        # Action Buttons in Budget Page
        b_act_row = QHBoxLayout()
        launch_customizer_btn = QPushButton("📊 Open Interactive Budget Estimator")
        launch_customizer_btn.setProperty("class", "fluentPrimaryBtn")
        launch_customizer_btn.clicked.connect(lambda: self.open_budget_customizer(item, pricing))
        b_act_row.addWidget(launch_customizer_btn)

        launch_matrix_btn = QPushButton("✈️ Open Multi-Airport Flight Matrix")
        launch_matrix_btn.setProperty("class", "fluentSecondaryBtn")
        launch_matrix_btn.clicked.connect(lambda: self.open_flight_matrix(item))
        b_act_row.addWidget(launch_matrix_btn)
        b_act_row.addStretch()
        pb_layout.addLayout(b_act_row)

        pb_layout.addStretch()
        dossier_stack.addWidget(page_budget)

        # Wire up subtab clicks
        self.dossier_tab_travel.clicked.connect(lambda: self.switch_dossier_tab(0, dossier_stack))
        self.dossier_tab_intel.clicked.connect(lambda: self.switch_dossier_tab(1, dossier_stack))
        self.dossier_tab_budget.clicked.connect(lambda: self.switch_dossier_tab(2, dossier_stack))

        sc_layout.addWidget(dossier_stack)
        detail_scroll.setWidget(scroll_content)
        self.detail_layout.addWidget(detail_scroll)

        # 5. Persistent Bottom Action Dock
        dock_card = QFrame()
        dock_card.setProperty("class", "fluentCard")
        dock_l = QHBoxLayout(dock_card)
        dock_l.setContentsMargins(10, 8, 10, 8)
        dock_l.setSpacing(8)

        if "ticket_url" in item or "ticket_agent_url" in item:
            t_url = item.get("ticket_url") or item.get("ticket_agent_url")
            t_btn = QPushButton("🎟️ Official Tickets")
            t_btn.setProperty("class", "fluentPrimaryBtn")
            t_btn.clicked.connect(lambda _, u=t_url: webbrowser.open(u))
            dock_l.addWidget(t_btn)

        sky_btn = QPushButton("🔍 Skyscanner")
        sky_btn.setProperty("class", "fluentSecondaryBtn")
        sky_btn.clicked.connect(lambda _, u=pricing.get("portal_urls", {}).get("skyscanner"): webbrowser.open(u))
        dock_l.addWidget(sky_btn)

        cal_btn = QPushButton("📅 Add to Calendar (.ics)")
        cal_btn.setProperty("class", "fluentSecondaryBtn")
        cal_btn.clicked.connect(lambda _, it=item, pr=pricing: self.export_calendar(it, pr))
        dock_l.addWidget(cal_btn)

        share_btn = QPushButton("💬 Share Brief")
        share_btn.setProperty("class", "fluentSecondaryBtn")
        share_btn.clicked.connect(lambda _, it=item, pr=pricing: self.share_trip(it, pr))
        dock_l.addWidget(share_btn)

        pass_btn = QPushButton("🛂 Check-In to Passport")
        pass_btn.setProperty("class", "fluentSecondaryBtn")
        pass_btn.clicked.connect(lambda _, it=item: self.open_checkin_dialog(it))
        dock_l.addWidget(pass_btn)

        dock_l.addStretch()
        self.detail_layout.addWidget(dock_card)
        self.stack.setCurrentIndex(4)

    def switch_dossier_tab(self, idx, stack_widget):
        self.dossier_tab_travel.setChecked(idx == 0)
        self.dossier_tab_intel.setChecked(idx == 1)
        self.dossier_tab_budget.setChecked(idx == 2)
        stack_widget.setCurrentIndex(idx)

    def open_budget_customizer(self, item, pricing):
        dlg = BudgetCustomizerDialog(item, pricing, self.pricing_engine, self)
        dlg.exec()

    def open_flight_matrix(self, item):
        dlg = FlightMatrixDialog(item, self.pricing_engine, self)
        dlg.origin_changed.connect(self.on_matrix_origin_selected)
        dlg.exec()

    def on_matrix_origin_selected(self, new_origin):
        idx = self.origin_combo.findData(new_origin)
        if idx >= 0:
            self.origin_combo.setCurrentIndex(idx)

    def toggle_watchlist_detail(self, trip_id, btn):
        status = self.pricing_engine.toggle_watchlist(trip_id)
        btn.setText("⭐ Watched" if status else "☆ Add to Watchlist")

    def export_calendar(self, item, pricing):
        origin = self.pricing_engine.config.get("origin", "BRS")
        ics_text = generate_ics_content(item, pricing, origin)
        default_filename = f"{item.get('id', 'hockey_trip')}.ics"
        file_path, _ = QFileDialog.getSaveFileName(self, "Save iCalendar (.ics) File", default_filename, "iCalendar Files (*.ics)")
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(ics_text)
                QMessageBox.information(self, "Exported!", f"Calendar file saved to:\n{file_path}\nDouble-click it to add to Google/Apple/Outlook Calendar.")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to save calendar file: {e}")

    def share_trip(self, item, pricing):
        origin = self.pricing_engine.config.get("origin", "BRS")
        curr = self.pricing_engine.config.get("currency", "GBP")
        sym = CURRENCIES.get(curr, CURRENCIES["GBP"])["symbol"]
        text = format_share_text(item, pricing, origin, curr, sym)
        QApplication.clipboard().setText(text)
        QMessageBox.information(self, "Copied to Clipboard!", "Trip brief copied to clipboard! Paste it into your WhatsApp, Discord, or Messenger group chat.")

    def open_checkin_dialog(self, item):
        dlg = QDialog(self)
        dlg.setWindowTitle(f"Check-In • {item.get('arena', 'Arena')}")
        dlg.resize(400, 320)
        l = QVBoxLayout(dlg)

        l.addWidget(QLabel(f"<b>Matchup:</b> {item.get('matchup', item.get('title'))}"))
        l.addWidget(QLabel(f"<b>Arena:</b> {item.get('arena')} ({item.get('city')})"))

        r_box = QHBoxLayout()
        r_box.addWidget(QLabel("Atmosphere Rating:"))
        rating_combo = QComboBox()
        for i in range(5, 0, -1):
            rating_combo.addItem(f"{'★' * i} ({i}/5)", i)
        r_box.addWidget(rating_combo)
        l.addLayout(r_box)

        s_box = QHBoxLayout()
        s_box.addWidget(QLabel("Final Score:"))
        score_edit = QLineEdit("4 - 2")
        s_box.addWidget(score_edit)
        l.addLayout(s_box)

        l.addWidget(QLabel("Groundhopper Notes / Chants:"))
        notes_edit = QTextEdit()
        notes_edit.setPlaceholderText("Standing in the Nordkurve was electric, great local beer...")
        l.addWidget(notes_edit)

        b_row = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(dlg.reject)
        b_row.addWidget(cancel_btn)

        save_btn = QPushButton("Save to Passport")
        save_btn.setProperty("class", "fluentPrimaryBtn")
        save_btn.clicked.connect(lambda: self.save_checkin(
            item, rating_combo.currentData(), score_edit.text(), notes_edit.toPlainText(), dlg
        ))
        b_row.addWidget(save_btn)
        l.addLayout(b_row)

        dlg.exec()

    def save_checkin(self, item, rating, score, notes, dlg):
        self.passport.log_visit(
            item.get("id"),
            item.get("matchup", item.get("title")),
            item.get("arena", "Arena"),
            item.get("city", "Europe"),
            item.get("country", "Europe"),
            item.get("start_date", "2026-11-20"),
            rating,
            score,
            notes
        )
        dlg.accept()
        QMessageBox.information(self, "Checked In!", "Match logged to your Groundhopper Passport!")

    def open_in_train_planner(self, city_a, city_b):
        self.train_city_a = city_a
        self.train_city_b = city_b
        self.switch_view(2)

    def on_train_city_changed(self):
        if hasattr(self, "train_a_combo") and hasattr(self, "train_b_combo"):
            self.train_city_a = self.train_a_combo.currentText()
            self.train_city_b = self.train_b_combo.currentText()
            self.render_train_planner_view()

    def on_train_swap_clicked(self):
        self.train_city_a, self.train_city_b = self.train_city_b, self.train_city_a
        self.render_train_planner_view()

    def set_train_corridor(self, city_a, city_b):
        self.train_city_a = city_a
        self.train_city_b = city_b
        self.render_train_planner_view()

    def jump_to_map_with_trains(self):
        self.switch_view(1)
        if hasattr(self.map_widget, "show_trains") and not self.map_widget.show_trains:
            self.map_widget.show_trains = True
            if hasattr(self.map_widget, "train_toggle_btn"):
                self.map_widget.train_toggle_btn.setChecked(True)
                self.map_widget.train_toggle_btn.setText("🚆 Rail Lines: ON")
            self.map_widget.update()

    def copy_train_brief(self, route):
        fare_str = self.pricing_engine.format_money(route["price_gbp"])
        brief = (
            f"🚆 EUROPEAN HOCKEY INTER-CITY RAIL CONNECTION\n"
            f"Corridor: {route['city_a']} ➔ {route['city_b']} ({route['country']})\n"
            f"Stations: {route['from_station']} ➔ {route['to_station']}\n"
            f"Duration: {route['duration']} | Frequency: {route['frequency']}\n"
            f"Operator: {route['operator']} | One-Way Fare: ~{fare_str} (€{route['price_eur']:.2f})\n"
            f"Regional Pass Hack: {route['pass_hack']}\n"
            f"Official Booking: {route['booking_url']}\n"
        )
        QApplication.clipboard().setText(brief)
        QMessageBox.information(self, "Copied to Clipboard!", "Train connection brief copied to clipboard!")

    def render_train_planner_view(self):
        while self.train_layout.count():
            child = self.train_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                while child.layout().count():
                    sub = child.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

        is_dark = (self.current_theme == "dark")

        # 1. Header Banner
        header_frame = QFrame()
        header_frame.setProperty("class", "infoBarSuccess")
        hf_l = QVBoxLayout(header_frame)
        hf_l.setContentsMargins(12, 10, 12, 10)
        hf_l.setSpacing(3)
        hf_title = QLabel("🚆 European Inter-City Hockey Rail Planner")
        hf_title.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {'#6ccb88' if is_dark else '#0f5923'};")
        hf_l.addWidget(hf_title)
        hf_sub = QLabel("Direct high-speed & regional rail corridors between European hockey strongholds • Skip airport security, board city-centre to city-centre, and unlock regional day-pass fare hacks.")
        hf_sub.setStyleSheet(f"font-size: 11px; color: {'#cccccc' if is_dark else '#444444'};")
        hf_sub.setWordWrap(True)
        hf_l.addWidget(hf_sub)
        self.train_layout.addWidget(header_frame)

        # 2. Corridor Selector Card
        sel_card = QFrame()
        sel_card.setProperty("class", "fluentCard")
        sc_l = QVBoxLayout(sel_card)
        sc_l.setContentsMargins(12, 10, 12, 10)
        sc_l.setSpacing(8)

        # Dropdowns + Swap Button Row
        drop_row = QHBoxLayout()
        drop_row.setSpacing(8)

        drop_row.addWidget(QLabel("<b>From:</b>"))
        self.train_a_combo = QComboBox()
        self.train_a_combo.setMinimumWidth(150)
        all_cities = self.train_engine.get_all_cities()
        self.train_a_combo.blockSignals(True)
        for c in all_cities:
            self.train_a_combo.addItem(c, c)
        idx_a = self.train_a_combo.findData(self.train_city_a)
        if idx_a >= 0:
            self.train_a_combo.setCurrentIndex(idx_a)
        self.train_a_combo.blockSignals(False)
        drop_row.addWidget(self.train_a_combo)

        swap_btn = QPushButton("⇄ Swap")
        swap_btn.setProperty("class", "fluentSecondaryBtn")
        swap_btn.setToolTip("Swap origin and destination")
        swap_btn.clicked.connect(self.on_train_swap_clicked)
        drop_row.addWidget(swap_btn)

        drop_row.addWidget(QLabel("<b>To:</b>"))
        self.train_b_combo = QComboBox()
        self.train_b_combo.setMinimumWidth(150)
        self.train_b_combo.blockSignals(True)
        for c in all_cities:
            self.train_b_combo.addItem(c, c)
        idx_b = self.train_b_combo.findData(self.train_city_b)
        if idx_b >= 0:
            self.train_b_combo.setCurrentIndex(idx_b)
        self.train_b_combo.blockSignals(False)
        drop_row.addWidget(self.train_b_combo)

        self.train_a_combo.currentIndexChanged.connect(self.on_train_city_changed)
        self.train_b_combo.currentIndexChanged.connect(self.on_train_city_changed)

        drop_row.addStretch()
        sc_l.addLayout(drop_row)

        # Popular Corridors Quick-Pill Row
        popular = [
            ("Vienna", "Bratislava", "🇦🇹/🇸🇰 Vienna ↔ Bratislava"),
            ("Cologne", "Düsseldorf", "🇩🇪 Cologne ↔ Düsseldorf"),
            ("Munich", "Augsburg", "🇩🇪 Munich ↔ Augsburg"),
            ("Bern", "Lausanne", "🇨🇭 Bern ↔ Lausanne"),
            ("Prague", "Pardubice", "🇨🇿 Prague ↔ Pardubice"),
            ("Copenhagen", "Malmö", "🇸🇪/🇩🇰 Copenhagen ↔ Malmö"),
            ("Krakow", "Katowice", "🇵🇱 Kraków ↔ Katowice"),
            ("Glasgow", "Edinburgh", "🇬🇧 Glasgow ↔ Edinburgh")
        ]

        pill_scroll = QScrollArea()
        pill_scroll.setFixedHeight(40)
        pill_scroll.setWidgetResizable(True)
        pill_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        pill_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        pill_widget = QWidget()
        pw_l = QHBoxLayout(pill_widget)
        pw_l.setContentsMargins(0, 0, 0, 0)
        pw_l.setSpacing(5)

        for ca, cb, lbl in popular:
            btn = QPushButton(lbl)
            btn.setProperty("class", "monthBtn")
            is_active = (
                (self.train_city_a.lower() == ca.lower() and self.train_city_b.lower() == cb.lower()) or
                (self.train_city_a.lower() == cb.lower() and self.train_city_b.lower() == ca.lower())
            )
            btn.setCheckable(True)
            btn.setChecked(is_active)
            btn.clicked.connect(lambda _, a=ca, b=cb: self.set_train_corridor(a, b))
            pw_l.addWidget(btn)
        pw_l.addStretch()
        pill_scroll.setWidget(pill_widget)
        sc_l.addWidget(pill_scroll)

        self.train_layout.addWidget(sel_card)

        # 3. Active Route Card Display
        route = self.train_engine.find_route(self.train_city_a, self.train_city_b)
        if route:
            rc_frame = QFrame()
            rc_frame.setProperty("class", "fluentCard")
            rc_l = QVBoxLayout(rc_frame)
            rc_l.setContentsMargins(14, 12, 14, 12)
            rc_l.setSpacing(8)

            # Route Header
            rh_row = QHBoxLayout()
            from_st = route["from_station"] if route["city_a"].lower() == self.train_city_a.lower() else route["to_station"]
            to_st = route["to_station"] if route["city_a"].lower() == self.train_city_a.lower() else route["from_station"]
            route_title = QLabel(f"🚆 {self.train_city_a} ➔ {self.train_city_b}")
            route_title.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
            rh_row.addWidget(route_title)
            rh_row.addStretch()

            fare_str = self.pricing_engine.format_money(route["price_gbp"])
            fare_badge = QLabel(f"From {fare_str} (~€{route['price_eur']:.2f})")
            fare_badge.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#6ccb88' if is_dark else '#0f5923'};")
            rh_row.addWidget(fare_badge)
            rc_l.addLayout(rh_row)

            # Station to Station
            st_lbl = QLabel(f"🚉 <b>Departure:</b> {from_st}   ➔   <b>Arrival:</b> {to_st}")
            st_lbl.setStyleSheet(f"font-size: 12px; color: {'#e0e0e0' if is_dark else '#333333'};")
            st_lbl.setWordWrap(True)
            rc_l.addWidget(st_lbl)

            # Specs Row
            specs_row = QHBoxLayout()
            specs_row.setSpacing(15)

            dur_lbl = QLabel(f"⏱️ <b>Duration:</b> {route['duration']}")
            dur_lbl.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
            specs_row.addWidget(dur_lbl)

            freq_lbl = QLabel(f"🔁 <b>Frequency:</b> {route['frequency']}")
            freq_lbl.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
            specs_row.addWidget(freq_lbl)

            op_lbl = QLabel(f"🚅 <b>Operator:</b> {route['operator']}")
            op_lbl.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
            specs_row.addWidget(op_lbl)

            specs_row.addStretch()
            rc_l.addLayout(specs_row)

            # Pass Hack Info Box
            hack_box = QFrame()
            hack_box.setProperty("class", "infoBarBreak")
            hb_l = QVBoxLayout(hack_box)
            hb_l.setContentsMargins(10, 8, 10, 8)
            hb_title = QLabel("💡 Regional Rail Pass Hack & Groundhopper Tip:")
            hb_title.setStyleSheet(f"font-weight: 700; color: {'#f59e0b' if is_dark else '#835300'}; font-size: 11px;")
            hb_l.addWidget(hb_title)
            hack_txt = QLabel(route["pass_hack"])
            hack_txt.setWordWrap(True)
            hack_txt.setStyleSheet(f"font-size: 11px; color: {'#ffffff' if is_dark else '#1b1b1b'};")
            hb_l.addWidget(hack_txt)
            rc_l.addWidget(hack_box)

            # Action Buttons Row
            act_row = QHBoxLayout()
            act_row.setSpacing(8)

            book_btn = QPushButton(f"🎟️ Book Official Tickets ({route['operator'].split('/')[0].strip()})")
            book_btn.setProperty("class", "fluentPrimaryBtn")
            book_btn.clicked.connect(lambda _, u=route["booking_url"]: webbrowser.open(u))
            act_row.addWidget(book_btn)

            copy_btn = QPushButton("📋 Copy Route Brief")
            copy_btn.setProperty("class", "fluentSecondaryBtn")
            copy_btn.clicked.connect(lambda _, r=route: self.copy_train_brief(r))
            act_row.addWidget(copy_btn)

            map_view_btn = QPushButton("🗺️ Show on Europe Map")
            map_view_btn.setProperty("class", "fluentSecondaryBtn")
            map_view_btn.clicked.connect(self.jump_to_map_with_trains)
            act_row.addWidget(map_view_btn)

            act_row.addStretch()
            rc_l.addLayout(act_row)

            self.train_layout.addWidget(rc_frame)
        else:
            no_route = QFrame()
            no_route.setProperty("class", "fluentCard")
            nr_l = QVBoxLayout(no_route)
            nr_l.setContentsMargins(14, 14, 14, 14)
            nr_t = QLabel(f"ℹ️ No Direct Curated Hockey Rail Route: {self.train_city_a} ↔ {self.train_city_b}")
            nr_t.setStyleSheet("font-weight: 700; font-size: 13px; color: #f59e0b;")
            nr_l.addWidget(nr_t)

            connected = self.train_engine.get_destinations_for_city(self.train_city_a)
            if connected:
                conn_str = ", ".join(connected)
                nr_sub = QLabel(f"Direct hockey rail lines available from <b>{self.train_city_a}</b>:<br>{conn_str}")
            else:
                nr_sub = QLabel("Try picking one of the featured corridors above or choosing from the directory below.")
            nr_sub.setWordWrap(True)
            nr_sub.setStyleSheet(f"font-size: 12px; color: {'#cccccc' if is_dark else '#555555'};")
            nr_l.addWidget(nr_sub)
            self.train_layout.addWidget(no_route)

        # 4. Master Rail Corridor Directory (Scrollable Area)
        dir_label = QLabel(f"📖 All European Hockey Rail Corridors ({len(TRAIN_ROUTES)} Routes):")
        dir_label.setStyleSheet(f"font-size: 12px; font-weight: 700; margin-top: 4px; color: {'#a0a0a0' if is_dark else '#666666'};")
        self.train_layout.addWidget(dir_label)

        dir_scroll = QScrollArea()
        dir_scroll.setWidgetResizable(True)
        dir_widget = QWidget()
        dw_l = QVBoxLayout(dir_widget)
        dw_l.setContentsMargins(0, 0, 4, 0)
        dw_l.setSpacing(6)

        for r in TRAIN_ROUTES:
            row_card = QFrame()
            row_card.setProperty("class", "fluentCard")
            rcl = QHBoxLayout(row_card)
            rcl.setContentsMargins(10, 6, 10, 6)
            rcl.setSpacing(8)

            t_info = QVBoxLayout()
            t_info.setSpacing(2)
            c_label = QLabel(f"🚆 <b>{r['city_a']} ↔ {r['city_b']}</b> ({r['country']})")
            c_label.setStyleSheet(f"font-size: 12px; color: {'#ffffff' if is_dark else '#1b1b1b'};")
            t_info.addWidget(c_label)

            s_label = QLabel(f"⏱️ {r['duration']} • {r['frequency']} • {r['operator']}")
            s_label.setStyleSheet("font-size: 10px; color: #888888;")
            t_info.addWidget(s_label)
            rcl.addLayout(t_info, 3)

            p_lbl = QLabel(f"~{self.pricing_engine.format_money(r['price_gbp'])}")
            p_lbl.setStyleSheet(f"font-size: 12px; font-weight: 700; color: {'#6ccb88' if is_dark else '#0f5923'};")
            rcl.addWidget(p_lbl)

            sel_btn = QPushButton("Select")
            sel_btn.setProperty("class", "fluentSecondaryBtn")
            sel_btn.setFixedWidth(65)
            sel_btn.clicked.connect(lambda _, ca=r["city_a"], cb=r["city_b"]: self.set_train_corridor(ca, cb))
            rcl.addWidget(sel_btn)

            dw_l.addWidget(row_card)

        dw_l.addStretch()
        dir_scroll.setWidget(dir_widget)
        self.train_layout.addWidget(dir_scroll)

    def render_passport_view(self):
        while self.passport_layout.count():
            child = self.passport_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        stats = self.passport.get_stats()

        stat_frame = QFrame()
        stat_frame.setProperty("class", "infoBarSuccess")
        sf_l = QHBoxLayout(stat_frame)

        col1 = QVBoxLayout()
        col1.addWidget(QLabel("🏒 Matches Logged"))
        lbl1 = QLabel(str(stats["total_games"]))
        lbl1.setStyleSheet("font-size: 22px; font-weight: 700; color: #6ccb88;")
        col1.addWidget(lbl1)
        sf_l.addLayout(col1)

        col2 = QVBoxLayout()
        col2.addWidget(QLabel("🏟️ Unique Arenas"))
        lbl2 = QLabel(str(stats["unique_arenas"]))
        lbl2.setStyleSheet("font-size: 22px; font-weight: 700; color: #60cdff;")
        col2.addWidget(lbl2)
        sf_l.addLayout(col2)

        col3 = QVBoxLayout()
        col3.addWidget(QLabel("🌍 Countries Visited"))
        lbl3 = QLabel(str(stats["unique_countries"]))
        lbl3.setStyleSheet("font-size: 22px; font-weight: 700; color: #fbbf24;")
        col3.addWidget(lbl3)
        sf_l.addLayout(col3)

        col4 = QVBoxLayout()
        col4.addWidget(QLabel("⭐ Average Rating"))
        lbl4 = QLabel(f"{stats['avg_rating']} / 5")
        lbl4.setStyleSheet("font-size: 22px; font-weight: 700; color: #a78bfa;")
        col4.addWidget(lbl4)
        sf_l.addLayout(col4)

        self.passport_layout.addWidget(stat_frame)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        l = QVBoxLayout(container)

        if not stats["visits"]:
            empty = QLabel("No games logged yet! Open any trip guide and click 'Check-In to Passport' to log your groundhopping journey.")
            empty.setStyleSheet("color: #888888; font-size: 12px; padding: 40px;")
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            l.addWidget(empty)
        else:
            for v in stats["visits"]:
                card = QFrame()
                card.setProperty("class", "fluentCard")
                cl = QVBoxLayout(card)
                
                t_row = QHBoxLayout()
                t_row.addWidget(QLabel(f"<b>{v.get('matchup')}</b>"))
                t_row.addStretch()
                stars = QLabel("★" * v.get("rating", 5))
                stars.setStyleSheet("color: #fbbf24; font-size: 13px;")
                t_row.addWidget(stars)
                cl.addLayout(t_row)

                sub = QLabel(f"🏟️ {v.get('arena')} ({v.get('city')}, {v.get('country')}) • 📅 {v.get('date')} • Score: {v.get('score')}")
                sub.setStyleSheet("font-size: 11px; color: #888888;")
                cl.addWidget(sub)

                if v.get("notes"):
                    notes_lbl = QLabel(f"\"{v.get('notes')}\"")
                    notes_lbl.setStyleSheet("font-size: 11px; font-style: italic; color: #aaaaaa;")
                    notes_lbl.setWordWrap(True)
                    cl.addWidget(notes_lbl)

                del_btn = QPushButton("Remove Entry")
                del_btn.setFixedWidth(100)
                del_btn.setProperty("class", "fluentSecondaryBtn")
                del_btn.clicked.connect(lambda _, tid=v.get("trip_id"): self.remove_passport_entry(tid))
                cl.addWidget(del_btn)

                l.addWidget(card)

        l.addStretch()
        scroll.setWidget(container)
        self.passport_layout.addWidget(scroll)

    def remove_passport_entry(self, trip_id):
        self.passport.remove_visit(trip_id)
        self.render_passport_view()

    def trigger_scan(self):
        if self.scan_worker and self.scan_worker.isRunning():
            return
        origin = self.pricing_engine.config.get("origin", "BRS")
        self.scan_btn.setText(f"⏳ Scanning Live ({origin})...")
        self.scan_btn.setEnabled(False)
        self.status_lbl.setText(f"Querying live Google Flights from {origin} across all destinations...")
        self.pricing_engine.load_config()
        self.scan_worker = LiveScanWorker(self.pricing_engine, DATA_WEEKENDS)
        self.scan_worker.finished_scan.connect(self.finish_scan)
        self.scan_worker.start()

    def finish_scan(self, updated_count):
        origin = self.pricing_engine.config.get("origin", "BRS")
        self.scan_btn.setText(f"🔄 Live-Scan ({origin})")
        self.scan_btn.setEnabled(True)
        now_str = datetime.now().strftime("%H:%M")
        self.status_lbl.setText(f"⚡ Live Google Flights Refreshed ({updated_count} routes @ {now_str})")
        self.render_cards()
        self.tray.showMessage(
            f"Live Flights Refreshed ({origin})",
            f"Updated {updated_count} direct routes via live Google Flights.",
            QSystemTrayIcon.MessageIcon.Information,
            3000
        )

    def setup_tray(self):
        self.tray = QSystemTrayIcon(self)
        pix = QPixmap(16, 16)
        pix.fill(QColor(0, 0, 0, 0))
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#0078d4"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(1, 1, 14, 14)
        painter.end()
        self.tray.setIcon(QIcon(pix))
        origin = self.pricing_engine.config.get("origin", "BRS")
        self.tray.setToolTip(f"EU Hockey Weekend Radar ({origin})")

        menu = QMenu()
        show_action = QAction("Open Radar", self)
        show_action.triggered.connect(self.show_and_activate)
        menu.addAction(show_action)

        map_action = QAction("Open Europe Map", self)
        map_action.triggered.connect(lambda: (self.switch_view(1), self.show_and_activate()))
        menu.addAction(map_action)

        theme_action = QAction("Toggle Light / Dark Mode", self)
        theme_action.triggered.connect(self.toggle_theme)
        menu.addAction(theme_action)

        scan_action = QAction("Scan Live Flights Now", self)
        scan_action.triggered.connect(self.trigger_scan)
        menu.addAction(scan_action)

        settings_action = QAction("Settings...", self)
        settings_action.triggered.connect(self.open_settings)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("Exit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self.on_tray_activated)
        self.tray.show()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self.show_and_activate()

    def show_and_activate(self):
        self.show()
        self.activateWindow()

    def closeEvent(self, event):
        if self.tray.isVisible():
            self.hide()
            self.tray.showMessage(
                "EU Hockey Radar is Still Running",
                "Minimized to system tray. Click the tray icon anytime to reopen.",
                QSystemTrayIcon.MessageIcon.Information,
                2000
            )
            event.ignore()
        else:
            event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = EUHockeyRadarApp()
    window.show()
    sys.exit(app.exec())
