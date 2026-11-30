# -*- coding: utf-8 -*-
"""Modern Fluent Settings Dialog for EU Hockey Weekend Radar."""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QCheckBox, QSpinBox, QLineEdit, QPushButton, QFrame,
    QScrollArea, QWidget, QMessageBox
)

class SettingsDialog(QDialog):
    settings_saved = pyqtSignal()

    def __init__(self, pricing_engine, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.config = self.pricing_engine.config
        self.is_dark = (self.config.get("theme", "dark") == "dark")
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Settings • EU Hockey Weekend Radar")
        self.resize(520, 680)

        bg_col = "#141724" if self.is_dark else "#f8fafc"
        text_col = "#ffffff" if self.is_dark else "#0f172a"
        border_col = "rgba(255, 255, 255, 0.12)" if self.is_dark else "#cbd5e1"
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg_col};
                color: {text_col};
                font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
            }}
            QLabel {{
                color: {text_col};
            }}
            QCheckBox {{
                color: {text_col};
                font-size: 12px;
                spacing: 6px;
            }}
            QComboBox {{
                background-color: {'#24283b' if self.is_dark else '#ffffff'};
                color: {text_col};
                border: 1px solid {border_col};
                border-radius: 6px;
                padding: 3px 8px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {'#181c2b' if self.is_dark else '#ffffff'};
                color: {text_col};
                selection-background-color: #0284c7;
                selection-color: #ffffff;
            }}
            QLineEdit, QSpinBox {{
                background-color: {'#181c2b' if self.is_dark else '#ffffff'};
                color: {text_col};
                border: 1px solid {border_col};
                border-radius: 6px;
                padding: 4px 8px;
            }}
            QPushButton {{
                background-color: {'#24283b' if self.is_dark else '#f1f5f9'};
                color: {text_col};
                border: 1px solid {border_col};
                border-radius: 6px;
                padding: 5px 12px;
            }}
            QPushButton:hover {{
                background-color: {'#323852' if self.is_dark else '#e2e8f0'};
            }}
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 16, 18, 16)
        main_layout.setSpacing(12)

        # Header
        h_box = QHBoxLayout()
        icon_lbl = QLabel("⚙️")
        icon_lbl.setStyleSheet("font-size: 20px; background: transparent;")
        h_box.addWidget(icon_lbl)
        
        t_box = QVBoxLayout()
        t_box.setSpacing(2)
        title = QLabel("Groundhopper Radar Settings")
        title.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {'#ffffff' if self.is_dark else '#0f172a'};")
        sub = QLabel("Configure departure airports, baggage fees, currency, and scan intervals.")
        sub.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        t_box.addWidget(title)
        t_box.addWidget(sub)
        h_box.addLayout(t_box)
        h_box.addStretch()
        main_layout.addLayout(h_box)

        # Scroll Area for Form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        from ui.smooth_scroll import setup_fast_scrolling
        setup_fast_scrolling(scroll, base_step=70)
        
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setSpacing(14)

        # 1. Primary Origin Airport
        card1 = self.create_card("✈️ Departure Airport")
        c1_l = QVBoxLayout(card1)
        
        c1_l.addWidget(QLabel("<b>Home Departure Airport:</b>"))
        self.origin_combo = QComboBox()
        airports = [
            ("BRS", "Bristol Airport (BRS)"),
            ("LON", "London Area (LHR / LGW / STN / LTN)"),
            ("LHR", "London Heathrow (LHR)"),
            ("LGW", "London Gatwick (LGW)"),
            ("BHM", "Birmingham International (BHM / BHX)"),
            ("CWL", "Cardiff Airport (CWL)"),
            ("MAN", "Manchester Airport (MAN)"),
            ("EDI", "Edinburgh Airport (EDI)"),
            ("NCL", "Newcastle International (NCL)"),
            ("LBA", "Leeds Bradford Airport (LBA)"),
            ("GLA", "Glasgow Airport (GLA)"),
            ("BFS", "Belfast International (BFS)"),
            ("LPL", "Liverpool John Lennon (LPL)"),
            ("EMA", "East Midlands Airport (EMA)")
        ]
        curr_origin = self.config.get("origin", "BRS")
        curr_idx = 0
        for i, (code, label) in enumerate(airports):
            self.origin_combo.addItem(label, code)
            if code == curr_origin:
                curr_idx = i
        self.origin_combo.setCurrentIndex(curr_idx)
        c1_l.addWidget(self.origin_combo)

        # Multi-Origin Comparison Checkboxes
        c1_l.addWidget(QLabel("<b>Compare with Other UK Airports:</b>"))
        self.alt_boxes = {}
        alt_row = QHBoxLayout()
        configured_alts = self.config.get("alt_origins", ["CWL", "BHM", "LON"])
        for code in ["LON", "BHM", "CWL", "MAN"]:
            cb = QCheckBox(code)
            cb.setChecked(code in configured_alts)
            self.alt_boxes[code] = cb
            alt_row.addWidget(cb)
        alt_row.addStretch()
        c1_l.addLayout(alt_row)
        form_layout.addWidget(card1)

        # 2. Currency & Budget
        card2 = self.create_card("💰 Currency & Budget")
        c2_l = QVBoxLayout(card2)
        
        curr_row = QHBoxLayout()
        curr_row.addWidget(QLabel("<b>Display Currency:</b>"))
        self.curr_combo = QComboBox()
        curr_items = [
            ("GBP", "GBP (£) - British Pound"),
            ("EUR", "EUR (€) - Euro"),
            ("CHF", "CHF (Fr.) - Swiss Franc"),
            ("CZK", "CZK (Kč) - Czech Koruna"),
            ("SEK", "SEK (kr) - Swedish Krona")
        ]
        curr_code = self.config.get("currency", "GBP")
        c_idx = 0
        for i, (code, label) in enumerate(curr_items):
            self.curr_combo.addItem(label, code)
            if code == curr_code:
                c_idx = i
        self.curr_combo.setCurrentIndex(c_idx)
        curr_row.addWidget(self.curr_combo)
        c2_l.addLayout(curr_row)

        # Max budget
        b_row = QHBoxLayout()
        b_row.addWidget(QLabel("<b>Max Weekend Budget (£):</b>"))
        self.budget_spin = QSpinBox()
        self.budget_spin.setRange(100, 1500)
        self.budget_spin.setSingleStep(25)
        self.budget_spin.setValue(self.config.get("max_budget_gbp", 450))
        b_row.addWidget(self.budget_spin)
        c2_l.addLayout(b_row)

        form_layout.addWidget(card2)

        # 3. Baggage & Add-Ons
        card3 = self.create_card("🧳 Baggage & Travel Options")
        c3_l = QVBoxLayout(card3)

        self.cabin_cb = QCheckBox("Include Overhead Trolley / Cabin Bag in Estimates")
        self.cabin_cb.setChecked(self.config.get("include_cabin_bag", False))
        c3_l.addWidget(self.cabin_cb)

        fee_row = QHBoxLayout()
        fee_row.addWidget(QLabel("Estimated Return Cabin Bag Fee (£):"))
        self.fee_spin = QSpinBox()
        self.fee_spin.setRange(10, 150)
        self.fee_spin.setValue(self.config.get("cabin_bag_fee_gbp", 45))
        fee_row.addWidget(self.fee_spin)
        c3_l.addLayout(fee_row)

        form_layout.addWidget(card3)

        # 4. Groundhopper Modules & Display Preferences
        card_modules = self.create_card("🎯 Groundhopper Modules & Display Preferences")
        cm_l = QVBoxLayout(card_modules)
        cm_l.setSpacing(6)
        hint_col = '#94a3b8' if self.is_dark else '#64748b'
        cm_l.addWidget(QLabel(f"<span style='font-size:10px; color:{hint_col};'>Enable or disable optional multi-sport & lifestyle layers for a clean hockey experience:</span>"))

        self.football_cb = QCheckBox("⚽ Football Double-Headers (Bundesliga, 2. Liga, Sparta etc.)")
        self.football_cb.setChecked(self.config.get("show_football_stacker", True))
        cm_l.addWidget(self.football_cb)

        self.basketball_cb = QCheckBox("🏀 EuroLeague Basketball Double-Headers (ALBA Berlin, FC Bayern @ SAP Garden)")
        self.basketball_cb.setChecked(self.config.get("show_basketball_stacker", True))
        cm_l.addWidget(self.basketball_cb)

        self.gigs_cb = QCheckBox("🎸 Live Music Gigs & Weekend City Events (Venues & Direct Portal Links)")
        self.gigs_cb.setChecked(self.config.get("show_gigs_and_events", True))
        cm_l.addWidget(self.gigs_cb)

        self.safety_cb = QCheckBox("🛡️ Section Safety & 'Can I Wear My Jersey?' Guidance (🟢/🟡/🔴 Badges)")
        self.safety_cb.setChecked(self.config.get("show_jersey_safety", True))
        cm_l.addWidget(self.safety_cb)

        self.accom_cb = QCheckBox("🏨 Curated Accommodation & Hotel Stays (Hostels to Arena Hotels)")
        self.accom_cb.setChecked(self.config.get("show_accommodation", True))
        cm_l.addWidget(self.accom_cb)

        form_layout.addWidget(card_modules)

        # 5. Scanner Automation
        card4 = self.create_card("🔄 Background Auto-Scan Frequency")
        c4_l = QVBoxLayout(card4)

        self.interval_combo = QComboBox()
        intervals = [
            (15, "Every 15 Minutes"),
            (30, "Every 30 Minutes (Recommended)"),
            (60, "Every 1 Hour"),
            (240, "Every 4 Hours"),
            (0, "Manual Scans Only")
        ]
        curr_int = self.config.get("refresh_interval_minutes", 30)
        i_idx = 1
        for i, (mins, label) in enumerate(intervals):
            self.interval_combo.addItem(label, mins)
            if mins == curr_int:
                i_idx = i
        self.interval_combo.setCurrentIndex(i_idx)
        c4_l.addWidget(self.interval_combo)

        form_layout.addWidget(card4)

        # 5. Optional API Keys
        card5 = self.create_card("🔑 Live Flight API & GDS Credentials (Optional)")
        c5_l = QVBoxLayout(card5)
        
        hint_html = (
            f"<div style='background: rgba(56, 189, 248, 0.1); border: 1px solid rgba(56, 189, 248, 0.25); "
            f"border-radius: 6px; padding: 7px 10px; font-size: 10.5px; color: {'#93c5fd' if self.is_dark else '#0369a1'}; line-height: 1.4;'>"
            f"<b>✈️ Official Live Flight Data:</b> Connect Amadeus Self-Service for <b>2,000 free monthly live GDS queries</b> "
            f"across global airlines (Cathay, BA, Lufthansa, easyJet, Ryanair).<br>"
            f"👉 <a href='https://developers.amadeus.com/register' style='color: #38bdf8; font-weight: bold;'>Sign up free at developers.amadeus.com</a> "
            f"• Leave blank to use verified calibrated market baselines.<br>"
            f"🔒 <b>Quota Protection:</b> External flight APIs are reserved exclusively for the <b>Route Alerts</b> page to protect your monthly allowances.</div>"
        )
        hint_lbl = QLabel(hint_html)
        hint_lbl.setWordWrap(True)
        hint_lbl.setOpenExternalLinks(True)
        c5_l.addWidget(hint_lbl)

        # Amadeus Environment
        c5_l.addWidget(QLabel("Amadeus Environment:"))
        self.amadeus_env_combo = QComboBox()
        self.amadeus_env_combo.addItem("🧪 Test Sandbox (Free - 2,000 Monthly Queries)", "test")
        self.amadeus_env_combo.addItem("🚀 Production GDS (Live Commercial Inventory)", "production")
        curr_env = self.config.get("amadeus_env", "test").lower()
        self.amadeus_env_combo.setCurrentIndex(1 if curr_env == "production" else 0)
        c5_l.addWidget(self.amadeus_env_combo)

        c5_l.addWidget(QLabel("Amadeus Client ID / API Key:"))
        self.amadeus_id = QLineEdit(self.config.get("amadeus_client_id", ""))
        self.amadeus_id.setPlaceholderText("Enter Amadeus Client ID...")
        c5_l.addWidget(self.amadeus_id)

        c5_l.addWidget(QLabel("Amadeus Client Secret:"))
        self.amadeus_secret = QLineEdit(self.config.get("amadeus_client_secret", ""))
        self.amadeus_secret.setEchoMode(QLineEdit.EchoMode.Password)
        self.amadeus_secret.setPlaceholderText("Enter Amadeus Client Secret...")
        c5_l.addWidget(self.amadeus_secret)

        c5_l.addWidget(QLabel("SearchApi.io Google Flights Engine (Optional):"))
        self.searchapi_edit = QLineEdit(self.config.get("searchapi_key", ""))
        self.searchapi_edit.setPlaceholderText("Enter SearchApi.io key for Google Flights JSON...")
        c5_l.addWidget(self.searchapi_edit)

        c5_l.addWidget(QLabel("SerpApi Google Flights Engine (Optional):"))
        self.serpapi_edit = QLineEdit(self.config.get("serpapi_key", ""))
        self.serpapi_edit.setPlaceholderText("Optional SerpApi key for Google Flights JSON engine...")
        c5_l.addWidget(self.serpapi_edit)

        c5_l.addWidget(QLabel("Kiwi / Tequila API Key (Optional):"))
        self.kiwi_edit = QLineEdit(self.config.get("kiwi_api_key", ""))
        self.kiwi_edit.setPlaceholderText("Enter Kiwi partner API key...")
        c5_l.addWidget(self.kiwi_edit)

        # Test Connection Button & Status Chip
        test_row = QHBoxLayout()
        test_row.setSpacing(10)

        self.btn_test_api = QPushButton("🔌 Test Flight API")
        self.btn_test_api.setProperty("class", "secondaryBtn")
        self.btn_test_api.setFixedHeight(28)
        self.btn_test_api.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_test_api.clicked.connect(self.on_test_api_clicked)
        test_row.addWidget(self.btn_test_api)

        self.lbl_api_status = QLabel()
        if hasattr(self.pricing_engine, "flight_api_client") and self.pricing_engine.flight_api_client and self.pricing_engine.flight_api_client.is_configured():
            p_name = self.pricing_engine.get_flight_api_provider_name()
            self.lbl_api_status.setText(f"🟢 Active: {p_name}")
            self.lbl_api_status.setStyleSheet("color: #22c55e; font-weight: bold; font-size: 11px;")
        else:
            self.lbl_api_status.setText("⚪ Calibrated Baselines Active (No API connected)")
            self.lbl_api_status.setStyleSheet(f"color: {hint_col}; font-size: 11px;")
        self.lbl_api_status.setWordWrap(True)
        test_row.addWidget(self.lbl_api_status, 1)

        c5_l.addLayout(test_row)
        form_layout.addWidget(card5)

        # 6. Live Hotel & Accommodation API (Booking.com via RapidAPI)
        card6 = self.create_card("🏨 Live Hotel & Accommodation API (Booking.com)")
        c6_l = QVBoxLayout(card6)

        hotel_hint_html = (
            f"<div style='background: rgba(168, 85, 247, 0.1); border: 1px solid rgba(168, 85, 247, 0.25); "
            f"border-radius: 6px; padding: 7px 10px; font-size: 10.5px; color: {'#d8b4fe' if self.is_dark else '#7e22ce'}; line-height: 1.4;'>"
            f"<b>🏨 Live Booking.com Integration:</b> Connect <b>RapidAPI booking-com15</b> to pull real-time room rates, "
            f"guest reviews, photos, and arena distances for matchday stays.<br>"
            f"👉 <a href='https://rapidapi.com/DataCrawler/api/booking-com15' style='color: #c084fc; font-weight: bold;'>Get free RapidAPI key at rapidapi.com</a> "
            f"• Leave blank to use curated city accommodation baselines.</div>"
        )
        hotel_hint_lbl = QLabel(hotel_hint_html)
        hotel_hint_lbl.setWordWrap(True)
        hotel_hint_lbl.setOpenExternalLinks(True)
        c6_l.addWidget(hotel_hint_lbl)

        c6_l.addWidget(QLabel("RapidAPI Key (Booking.com API):"))
        self.rapidapi_edit = QLineEdit(self.config.get("rapidapi_key", ""))
        self.rapidapi_edit.setPlaceholderText("Enter RapidAPI Key (X-RapidAPI-Key)...")
        c6_l.addWidget(self.rapidapi_edit)

        # Test Hotel API Row
        hotel_test_row = QHBoxLayout()
        hotel_test_row.setSpacing(10)

        self.btn_test_hotel = QPushButton("🏨 Test Hotel API")
        self.btn_test_hotel.setProperty("class", "secondaryBtn")
        self.btn_test_hotel.setFixedHeight(28)
        self.btn_test_hotel.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_test_hotel.clicked.connect(self.on_test_hotel_clicked)
        hotel_test_row.addWidget(self.btn_test_hotel)

        self.lbl_hotel_status = QLabel()
        if hasattr(self.pricing_engine, "hotel_api_client") and self.pricing_engine.hotel_api_client and self.pricing_engine.hotel_api_client.is_configured():
            h_name = self.pricing_engine.get_hotel_api_provider_name()
            self.lbl_hotel_status.setText(f"🟢 Active: {h_name}")
            self.lbl_hotel_status.setStyleSheet("color: #22c55e; font-weight: bold; font-size: 11px;")
        else:
            self.lbl_hotel_status.setText("⚪ Curated City Baselines Active (No key entered)")
            self.lbl_hotel_status.setStyleSheet(f"color: {hint_col}; font-size: 11px;")
        self.lbl_hotel_status.setWordWrap(True)
        hotel_test_row.addWidget(self.lbl_hotel_status, 1)

        c6_l.addLayout(hotel_test_row)
        form_layout.addWidget(card6)

        scroll.setWidget(form_widget)
        main_layout.addWidget(scroll)

        # Action Buttons
        btn_box = QHBoxLayout()
        btn_box.setSpacing(10)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setProperty("class", "secondaryBtn")
        cancel_btn.clicked.connect(self.reject)
        btn_box.addWidget(cancel_btn)

        btn_box.addStretch()

        save_btn = QPushButton("💾 Save & Apply")
        save_btn.setProperty("class", "primaryBtn")
        save_btn.clicked.connect(self.save_settings)
        btn_box.addWidget(save_btn)

        main_layout.addLayout(btn_box)

    def on_test_api_clicked(self):
        a_id = self.amadeus_id.text().strip()
        a_secret = self.amadeus_secret.text().strip()
        a_env = self.amadeus_env_combo.currentData()
        search_key = self.searchapi_edit.text().strip()
        s_key = self.serpapi_edit.text().strip()
        kiwi_key = self.kiwi_edit.text().strip()

        if not (a_id and a_secret) and not search_key and not s_key and not kiwi_key:
            self.lbl_api_status.setText("⚠️ Enter Amadeus, SearchApi, or SerpApi (or Kiwi) key first")
            self.lbl_api_status.setStyleSheet("color: #f59e0b; font-weight: bold; font-size: 11px;")
            return

        self.lbl_api_status.setText("⏳ Testing authentication...")
        self.lbl_api_status.setStyleSheet("color: #38bdf8; font-size: 11px;")
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()

        from core.flight_api_client import FlightApiClient
        test_client = FlightApiClient({
            "amadeus_client_id": a_id,
            "amadeus_client_secret": a_secret,
            "amadeus_env": a_env,
            "searchapi_key": search_key,
            "serpapi_key": s_key,
            "kiwi_api_key": kiwi_key
        })
        success, message = test_client.test_connection()
        if success:
            self.lbl_api_status.setText(f"🟢 {message}")
            self.lbl_api_status.setStyleSheet("color: #22c55e; font-weight: bold; font-size: 11px;")
        else:
            self.lbl_api_status.setText(f"❌ {message}")
            self.lbl_api_status.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 10.5px;")

    def on_test_hotel_clicked(self):
        r_key = self.rapidapi_edit.text().strip()
        if not r_key:
            self.lbl_hotel_status.setText("⚠️ Enter RapidAPI Key first")
            self.lbl_hotel_status.setStyleSheet("color: #f59e0b; font-weight: bold; font-size: 11px;")
            return

        self.lbl_hotel_status.setText("⏳ Testing Booking.com connection...")
        self.lbl_hotel_status.setStyleSheet("color: #c084fc; font-size: 11px;")
        from PyQt6.QtWidgets import QApplication
        QApplication.processEvents()

        from core.hotel_api_client import HotelApiClient
        test_hotel = HotelApiClient({"rapidapi_key": r_key})
        success, message = test_hotel.test_connection()
        if success:
            self.lbl_hotel_status.setText(f"🟢 {message}")
            self.lbl_hotel_status.setStyleSheet("color: #22c55e; font-weight: bold; font-size: 11px;")
        else:
            self.lbl_hotel_status.setText(f"❌ {message}")
            self.lbl_hotel_status.setStyleSheet("color: #ef4444; font-weight: bold; font-size: 10.5px;")

    def create_card(self, title_text):
        card = QFrame()
        card.setProperty("class", "fluentCard")
        t_lbl = QLabel(title_text)
        t_lbl.setStyleSheet(f"font-weight: 700; font-size: 12px; margin-bottom: 4px; color: {'#60cdff' if self.is_dark else '#0078d4'};")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)
        layout.addWidget(t_lbl)
        return card

    def save_settings(self):
        # Update config dictionary
        self.config["origin"] = self.origin_combo.currentData()
        self.config["alt_origins"] = [code for code, cb in self.alt_boxes.items() if cb.isChecked()]
        self.config["currency"] = self.curr_combo.currentData()
        self.config["max_budget_gbp"] = self.budget_spin.value()
        self.config["include_cabin_bag"] = self.cabin_cb.isChecked()
        self.config["cabin_bag_fee_gbp"] = self.fee_spin.value()
        self.config["show_football_stacker"] = self.football_cb.isChecked()
        self.config["show_basketball_stacker"] = self.basketball_cb.isChecked()
        self.config["show_gigs_and_events"] = self.gigs_cb.isChecked()
        self.config["show_jersey_safety"] = self.safety_cb.isChecked()
        self.config["show_accommodation"] = self.accom_cb.isChecked()
        self.config["refresh_interval_minutes"] = self.interval_combo.currentData()
        self.config["kiwi_api_key"] = self.kiwi_edit.text().strip()
        self.config["amadeus_client_id"] = self.amadeus_id.text().strip()
        self.config["amadeus_client_secret"] = self.amadeus_secret.text().strip()
        self.config["amadeus_env"] = self.amadeus_env_combo.currentData()
        self.config["searchapi_key"] = self.searchapi_edit.text().strip()
        self.config["serpapi_key"] = self.serpapi_edit.text().strip()
        self.config["rapidapi_key"] = self.rapidapi_edit.text().strip()

        if hasattr(self.pricing_engine, "flight_api_client") and self.pricing_engine.flight_api_client:
            self.pricing_engine.flight_api_client.update_config(self.config)
        if hasattr(self.pricing_engine, "hotel_api_client") and self.pricing_engine.hotel_api_client:
            self.pricing_engine.hotel_api_client.update_config(self.config)

        self.pricing_engine.save_config()
        self.settings_saved.emit()
        self.accept()

        self.pricing_engine.save_config()
        self.settings_saved.emit()
        self.accept()

