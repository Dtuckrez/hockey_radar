# -*- coding: utf-8 -*-
"""Modern Top Navigation Header Component.
Provides full-width top navigation tabs, app branding, and quick utility controls
for departure airport, currency, roulette, settings, and theme.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton, QComboBox
)

AIRPORTS = ["BRS", "LON", "BHM", "MAN", "CWL", "EDI", "NCL", "LBA", "GLA", "BFS", "LPL", "EMA"]

class TopNav(QFrame):
    nav_changed = pyqtSignal(int)
    origin_changed = pyqtSignal(str)
    currency_changed = pyqtSignal(str)
    theme_toggled = pyqtSignal()
    open_settings_requested = pyqtSignal()
    roulette_requested = pyqtSignal()
    sync_flights_requested = pyqtSignal()

    def __init__(self, pricing_engine, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.setObjectName("topNavFrame")
        self.setMinimumHeight(50)
        self.active_tab = 0
        self.nav_btns = []
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 5, 12, 5)
        layout.setSpacing(8)

        # 1. Branding (Left)
        brand_layout = QHBoxLayout()
        brand_layout.setSpacing(6)

        logo_dot = QLabel("🟢")
        logo_dot.setStyleSheet("font-size: 14px; background: transparent;")
        brand_layout.addWidget(logo_dot)

        title_lbl = QLabel("Hockey Flights")
        title_lbl.setObjectName("brandTitle")
        brand_layout.addWidget(title_lbl)

        sub_lbl = QLabel("")
        sub_lbl.setObjectName("brandSubtitle")
        brand_layout.addWidget(sub_lbl)
        layout.addLayout(brand_layout)

        layout.addSpacing(6)

        # 2. Main Navigation Segmented Tabs (Center)
        self.tabs_frame = QFrame()
        self.tabs_frame.setObjectName("navTabsFrame")
        tabs_layout = QHBoxLayout(self.tabs_frame)
        tabs_layout.setContentsMargins(3, 2, 3, 2)
        tabs_layout.setSpacing(3)

        self._btn_by_idx = {}
        nav_items = [
            ("🏒 Fixtures", 0),
            ("🗺️ Arena Map", 1),
            ("🚆 Rail Planner", 2),
            ("🛂 Passport", 3),
            ("⭐ Watchlist", 4),
            ("🧳 Country Hopper", 6),
            ("🔔 Alert Planner", 7),
        ]

        for label, idx in nav_items:
            btn = QPushButton(label)
            btn.setObjectName("topNavBtn")
            btn.setCheckable(True)
            btn.setChecked(idx == 0)
            btn.clicked.connect(lambda _, i=idx: self.select_tab(i))
            tabs_layout.addWidget(btn)
            self.nav_btns.append(btn)
            self._btn_by_idx[idx] = btn
            # Hide Passport (3) and Wishlist (4) tabs from UI while preserving full code functionality
            if idx in (3, 4):
                btn.hide()

        layout.addWidget(self.tabs_frame)
        layout.addStretch()

        # 3. Quick Utilities Cluster (Right)
        util_layout = QHBoxLayout()
        util_layout.setSpacing(6)

        # Origin Dropdown
        origin_lbl = QLabel("✈️")
        util_layout.addWidget(origin_lbl)

        self.origin_combo = QComboBox()
        self.origin_combo.setObjectName("pillCombo")
        self.origin_combo.setFixedWidth(76)
        for code in AIRPORTS:
            self.origin_combo.addItem(code, code)
        curr_origin = self.pricing_engine.config.get("origin", "BRS")
        orig_idx = self.origin_combo.findData(curr_origin)
        if orig_idx >= 0:
            self.origin_combo.setCurrentIndex(orig_idx)
        self.origin_combo.currentIndexChanged.connect(self.on_origin_changed)
        util_layout.addWidget(self.origin_combo)

        # Currency Dropdown
        self.curr_combo = QComboBox()
        self.curr_combo.setObjectName("pillCombo")
        self.curr_combo.setFixedWidth(72)
        for c in ["GBP", "EUR", "CHF", "CZK", "SEK"]:
            self.curr_combo.addItem(c, c)
        curr_c = self.pricing_engine.config.get("currency", "GBP")
        curr_idx = self.curr_combo.findData(curr_c)
        if curr_idx >= 0:
            self.curr_combo.setCurrentIndex(curr_idx)
        self.curr_combo.currentIndexChanged.connect(self.on_currency_changed)
        util_layout.addWidget(self.curr_combo)

        # Sync Flights Button
        self.sync_btn = QPushButton("🔄 Sync Flights")
        self.sync_btn.setObjectName("secondaryBtn")
        self.sync_btn.setFixedHeight(28)
        self.sync_btn.setToolTip("Scan actual live flight fares and airline schedules into local cache")
        self.sync_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sync_btn.clicked.connect(self.sync_flights_requested.emit)
        util_layout.addWidget(self.sync_btn)

        # Roulette Button (Kept in code, hidden from UI)
        self.roulette_btn = QPushButton("🎲 Roulette")
        self.roulette_btn.setObjectName("rouletteBtn")
        self.roulette_btn.setToolTip("Spin Puck Drop Roulette for a spontaneous mystery away day")
        self.roulette_btn.clicked.connect(self.roulette_requested.emit)
        util_layout.addWidget(self.roulette_btn)
        self.roulette_btn.hide()

        # Settings Button
        settings_btn = QPushButton("⚙️")
        settings_btn.setObjectName("iconBtn")
        settings_btn.setFixedSize(30, 30)
        settings_btn.setToolTip("Settings & Groundhopper Module Toggles")
        settings_btn.clicked.connect(self.open_settings_requested.emit)
        util_layout.addWidget(settings_btn)

        # Theme Toggle Button
        theme_lbl = "☀️" if self.pricing_engine.config.get("theme", "dark") == "dark" else "🌙"
        self.theme_btn = QPushButton(theme_lbl)
        self.theme_btn.setObjectName("iconBtn")
        self.theme_btn.setFixedSize(30, 30)
        self.theme_btn.setToolTip("Toggle Dark / Light Theme")
        self.theme_btn.clicked.connect(self.theme_toggled.emit)
        util_layout.addWidget(self.theme_btn)

        layout.addLayout(util_layout)

    def select_tab(self, idx):
        self.active_tab = idx
        for tab_idx, btn in getattr(self, "_btn_by_idx", {}).items():
            btn.setChecked(tab_idx == idx)
        self.nav_changed.emit(idx)

    def on_origin_changed(self):
        new_origin = self.origin_combo.currentData()
        self.origin_changed.emit(new_origin)

    def on_currency_changed(self):
        new_curr = self.curr_combo.currentData()
        self.currency_changed.emit(new_curr)

    def update_badge_counts(self, fixtures_cnt, watchlist_cnt, deals_cnt=None):
        self._fixtures_cnt = fixtures_cnt
        self._watchlist_cnt = watchlist_cnt
        try:
            cnt = deals_cnt if deals_cnt is not None else self.pricing_engine.get_triggered_alerts_count()
        except Exception:
            cnt = 0
        self._deals_cnt = cnt

        w = self.width()
        is_narrow = (w < 980)
        is_very_narrow = (w < 840)

        if 0 in self._btn_by_idx:
            self._btn_by_idx[0].setText("🏒" if is_very_narrow else ("🏒 Fixtures" if is_narrow else f"🏒 Fixtures ({fixtures_cnt})"))
        if 4 in self._btn_by_idx:
            self._btn_by_idx[4].setText(f"⭐ Watchlist ({watchlist_cnt})")
        if 7 in self._btn_by_idx:
            if cnt > 0:
                self._btn_by_idx[7].setText(f"🔔 ({cnt} 🚨)" if is_very_narrow else (f"🔔 Alerts ({cnt} 🚨)" if is_narrow else f"🔔 Alerts ({cnt} 🚨)"))
            else:
                self._btn_by_idx[7].setText("🔔" if is_very_narrow else ("🔔 Alerts" if is_narrow else "🔔 Alert Planner"))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w = self.width()
        is_narrow = (w < 980)
        is_very_narrow = (w < 840)

        fixtures_cnt = getattr(self, "_fixtures_cnt", 28)
        cnt = getattr(self, "_deals_cnt", 0)

        if hasattr(self, "_btn_by_idx"):
            if 0 in self._btn_by_idx:
                self._btn_by_idx[0].setText("🏒" if is_very_narrow else ("🏒 Fixtures" if is_narrow else f"🏒 Fixtures ({fixtures_cnt})"))
            if 1 in self._btn_by_idx:
                self._btn_by_idx[1].setText("🗺️" if is_very_narrow else ("🗺️ Map" if is_narrow else "🗺️ Arena Map"))
            if 2 in self._btn_by_idx:
                self._btn_by_idx[2].setText("🚆" if is_very_narrow else ("🚆 Trains" if is_narrow else "🚆 Rail Planner"))
            if 6 in self._btn_by_idx:
                self._btn_by_idx[6].setText("🧳" if is_very_narrow else ("🧳 Hopper" if is_narrow else "🧳 Country Hopper"))
            if 7 in self._btn_by_idx:
                if cnt > 0:
                    self._btn_by_idx[7].setText(f"🔔 ({cnt} 🚨)" if is_very_narrow else (f"🔔 Alerts ({cnt} 🚨)" if is_narrow else f"🔔 Alerts ({cnt} 🚨)"))
                else:
                    self._btn_by_idx[7].setText("🔔" if is_very_narrow else ("🔔 Alerts" if is_narrow else "🔔 Alert Planner"))

        if hasattr(self, "sync_btn"):
            self.sync_btn.setText("🔄" if is_very_narrow else ("🔄 Sync" if is_narrow else "🔄 Sync Flights"))

