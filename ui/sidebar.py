# -*- coding: utf-8 -*-
"""Modern Left-Hand Navigation Sidebar Component.
Provides app branding, top-level navigation tabs with badge counters,
and quick utility controls for departure origin, currency, theme, and settings.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QComboBox
)

AIRPORTS = ["BRS", "LON", "BHM", "MAN", "CWL", "EDI", "NCL", "LBA", "GLA", "BFS", "LPL", "EMA"]

class Sidebar(QFrame):
    nav_changed = pyqtSignal(int)
    origin_changed = pyqtSignal(str)
    currency_changed = pyqtSignal(str)
    theme_toggled = pyqtSignal()
    open_settings_requested = pyqtSignal()

    def __init__(self, pricing_engine, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.setObjectName("sidebarFrame")
        self.setFixedWidth(215)
        self.active_tab = 0
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 14, 12, 12)
        layout.setSpacing(6)

        # 1. App Branding
        brand_row = QHBoxLayout()
        brand_row.setSpacing(6)
        radar_dot = QLabel("🟢")
        radar_dot.setStyleSheet("font-size: 11px; background: transparent;")
        brand_row.addWidget(radar_dot)

        b_title = QLabel("EU Hockey Radar")
        b_title.setObjectName("brandTitle")
        brand_row.addWidget(b_title)
        brand_row.addStretch()
        layout.addLayout(brand_row)

        b_sub = QLabel("Groundhopper Desktop Suite")
        b_sub.setObjectName("brandSubtitle")
        b_sub.setContentsMargins(16, 0, 0, 10)
        layout.addWidget(b_sub)

        # 2. Navigation Items
        self.nav_btns = []
        self._btn_by_idx = {}

        nav_items = [
            (0, "📋 Fixtures Radar", "fixtures_badge"),
            (1, "🗺️ Europe Arena Map", None),
            (2, "🚆 Rail Planner", "rail_badge"),
            (3, "🛂 My Passport", None),
            (4, "⭐ Price Watchlist", None),
            (6, "🧳 Country Hopper", None)
        ]

        for idx, text, badge_id in nav_items:
            btn = QPushButton(text)
            btn.setProperty("class", "navBtn")
            btn.setCheckable(True)
            if idx == 0:
                btn.setChecked(True)
            btn.clicked.connect(lambda _, i=idx: self.select_tab(i))
            layout.addWidget(btn)
            self.nav_btns.append(btn)
            self._btn_by_idx[idx] = btn

        layout.addStretch()

        # 3. Bottom Utility Box
        util_box = QFrame()
        util_box.setStyleSheet("background-color: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 7px; padding: 6px;")
        ub_l = QVBoxLayout(util_box)
        ub_l.setContentsMargins(6, 6, 6, 6)
        ub_l.setSpacing(6)

        # Origin Selector
        orig_row = QHBoxLayout()
        orig_lbl = QLabel("Flying from:")
        orig_lbl.setStyleSheet("font-size: 10px; font-weight: 600; color: #a0a0a0;")
        orig_row.addWidget(orig_lbl)

        self.origin_combo = QComboBox()
        self.origin_combo.setFixedWidth(75)
        for code in AIRPORTS:
            self.origin_combo.addItem(code, code)
        cur_orig = self.pricing_engine.config.get("origin", "BRS")
        idx_o = self.origin_combo.findData(cur_orig)
        if idx_o >= 0:
            self.origin_combo.setCurrentIndex(idx_o)
        self.origin_combo.currentIndexChanged.connect(self.on_origin_selected)
        orig_row.addWidget(self.origin_combo)
        ub_l.addLayout(orig_row)

        # Currency Selector
        curr_row = QHBoxLayout()
        curr_lbl = QLabel("Currency:")
        curr_lbl.setStyleSheet("font-size: 10px; font-weight: 600; color: #a0a0a0;")
        curr_row.addWidget(curr_lbl)

        self.curr_combo = QComboBox()
        self.curr_combo.setFixedWidth(75)
        for c_code in ["GBP", "EUR", "CHF", "CZK", "SEK"]:
            self.curr_combo.addItem(c_code, c_code)
        cur_c = self.pricing_engine.config.get("currency", "GBP")
        idx_c = self.curr_combo.findData(cur_c)
        if idx_c >= 0:
            self.curr_combo.setCurrentIndex(idx_c)
        self.curr_combo.currentIndexChanged.connect(self.on_currency_selected)
        curr_row.addWidget(self.curr_combo)
        ub_l.addLayout(curr_row)

        layout.addWidget(util_box)

        # Theme & Settings Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)

        is_dark = self.pricing_engine.config.get("theme", "dark") == "dark"
        self.theme_btn = QPushButton("☀️ Light" if is_dark else "🌙 Dark")
        self.theme_btn.setProperty("class", "secondaryBtn")
        self.theme_btn.clicked.connect(self.theme_toggled.emit)
        btn_row.addWidget(self.theme_btn)

        settings_btn = QPushButton("⚙️ Settings")
        settings_btn.setProperty("class", "secondaryBtn")
        settings_btn.clicked.connect(self.open_settings_requested.emit)
        btn_row.addWidget(settings_btn)

        layout.addLayout(btn_row)

    def select_tab(self, idx):
        self.active_tab = idx
        for tab_idx, btn in getattr(self, "_btn_by_idx", {}).items():
            btn.setChecked(tab_idx == idx)
        self.nav_changed.emit(idx)

    def on_origin_selected(self):
        new_origin = self.origin_combo.currentData()
        self.origin_changed.emit(new_origin)

    def on_currency_selected(self):
        new_curr = self.curr_combo.currentData()
        self.currency_changed.emit(new_curr)

    def update_theme_text(self, is_dark):
        self.theme_btn.setText("☀️ Light" if is_dark else "🌙 Dark")

