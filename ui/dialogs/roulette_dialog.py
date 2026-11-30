# -*- coding: utf-8 -*-
"""Puck Drop Roulette • Mystery European Hockey Groundhop Finder.
Allows fans to set a budget, departure airport, and spin for an instant high-value European away trip.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QComboBox, QSpinBox, QApplication
)

AIRPORTS = [
    ("BRS", "Bristol Airport (BRS)"),
    ("LON", "London All Airports (LON)"),
    ("BHM", "Birmingham Airport (BHM)"),
    ("MAN", "Manchester Airport (MAN)"),
    ("CWL", "Cardiff Airport (CWL)"),
    ("EDI", "Edinburgh Airport (EDI)")
]

class PuckDropRouletteDialog(QDialog):
    trip_selected = pyqtSignal(dict)

    def __init__(self, pricing_engine, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.current_pick = None
        self.init_ui()
        self.spin()

    def init_ui(self):
        self.setWindowTitle("🎲 Puck Drop Roulette • Mystery Hockey Groundhop")
        self.resize(560, 680)
        self.setMinimumWidth(500)

        is_dark = self.pricing_engine.config.get("theme", "dark") == "dark"
        bg_col = "#1b1b22" if is_dark else "#f8fafc"
        text_col = "#ffffff" if is_dark else "#0f172a"
        card_bg = "#262630" if is_dark else "#ffffff"
        border_col = "#3a3a48" if is_dark else "#e2e8f0"

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg_col};
                color: {text_col};
                font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
            }}
            QFrame.rouletteCard {{
                background-color: {card_bg};
                border: 1px solid {border_col};
                border-radius: 10px;
                padding: 12px;
            }}
            QFrame.jackpotFrame {{
                background-color: {'#172a1e' if is_dark else '#e8f7ee'};
                border: 2px solid {'#22c55e' if is_dark else '#15803d'};
                border-radius: 10px;
                padding: 14px;
            }}
            QLabel {{
                color: {text_col};
            }}
            QPushButton.spinBtn {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f59e0b, stop:1 #ef4444);
                color: #ffffff;
                font-size: 15px;
                font-weight: 800;
                padding: 10px 18px;
                border-radius: 8px;
                border: none;
            }}
            QPushButton.spinBtn:hover {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #fbbf24, stop:1 #f87171);
            }}
            QPushButton.primaryBtn {{
                background-color: #0078d4;
                color: #ffffff;
                font-weight: 700;
                padding: 8px 16px;
                border-radius: 6px;
                border: none;
            }}
            QPushButton.primaryBtn:hover {{
                background-color: #106ebe;
            }}
            QPushButton.secondaryBtn {{
                background-color: {'#33333f' if is_dark else '#f1f5f9'};
                color: {text_col};
                border: 1px solid {border_col};
                font-weight: 600;
                padding: 7px 14px;
                border-radius: 6px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        # Header Hero
        header_card = QFrame()
        header_card.setProperty("class", "rouletteCard")
        hl = QVBoxLayout(header_card)
        hl.setSpacing(3)

        title_lbl = QLabel("🎰 <b>Puck Drop Roulette: Mystery Away Day</b>")
        title_lbl.setStyleSheet("font-size: 17px; font-weight: 800; color: #f59e0b;")
        hl.addWidget(title_lbl)

        sub_lbl = QLabel("Lock in your airport and budget. Let the roulette engine find an epic spontaneous European hockey adventure.")
        sub_lbl.setStyleSheet(f"font-size: 11px; color: {'#a0a0a0' if is_dark else '#666666'};")
        sub_lbl.setWordWrap(True)
        hl.addWidget(sub_lbl)
        layout.addWidget(header_card)

        # Controls Row (Origin, Budget, Month)
        ctrl_card = QFrame()
        ctrl_card.setProperty("class", "rouletteCard")
        cl = QHBoxLayout(ctrl_card)
        cl.setSpacing(8)

        # Origin combo
        cl.addWidget(QLabel("🛫 From:"))
        self.origin_combo = QComboBox()
        cur_orig = self.pricing_engine.config.get("origin", "BRS")
        for code, name in AIRPORTS:
            self.origin_combo.addItem(code, code)
        idx = self.origin_combo.findData(cur_orig)
        if idx >= 0:
            self.origin_combo.setCurrentIndex(idx)
        cl.addWidget(self.origin_combo)

        # Budget
        cl.addWidget(QLabel("💰 Max:"))
        self.budget_box = QSpinBox()
        self.budget_box.setRange(80, 500)
        self.budget_box.setSingleStep(25)
        self.budget_box.setValue(225)
        self.budget_box.setPrefix("£")
        cl.addWidget(self.budget_box)

        # Month
        cl.addWidget(QLabel("📅 When:"))
        self.month_combo = QComboBox()
        self.month_combo.addItem("Anytime This Season", "ALL")
        self.month_combo.addItem("Nov 2026", "NOV")
        self.month_combo.addItem("Dec 2026", "DEC")
        self.month_combo.addItem("Jan 2027", "JAN")
        self.month_combo.addItem("Feb 2027", "FEB")
        self.month_combo.addItem("Mar 2027 (Playoffs)", "MAR")
        cl.addWidget(self.month_combo)

        layout.addWidget(ctrl_card)

        # Big Spin Button
        self.spin_btn = QPushButton("🎰 SPIN THE ROULETTE WHEEL")
        self.spin_btn.setProperty("class", "spinBtn")
        self.spin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.spin_btn.clicked.connect(self.spin)
        layout.addWidget(self.spin_btn)

        # Result Card (Jackpot Frame)
        self.result_card = QFrame()
        self.result_card.setProperty("class", "jackpotFrame")
        self.rl = QVBoxLayout(self.result_card)
        self.rl.setSpacing(6)

        # Row 1: Secret Sauce Tag + Country Flag
        r1 = QHBoxLayout()
        self.gem_badge = QLabel("🔥 Secret Gem")
        self.gem_badge.setStyleSheet("background-color: #f59e0b; color: #ffffff; font-weight: 800; font-size: 11px; padding: 3px 8px; border-radius: 4px;")
        r1.addWidget(self.gem_badge)

        self.league_badge = QLabel("🏒 DEL")
        self.league_badge.setStyleSheet(f"background-color: {'#33333f' if is_dark else '#e2e8f0'}; color: {'#ffffff' if is_dark else '#1e293b'}; font-weight: 700; font-size: 11px; padding: 3px 8px; border-radius: 4px;")
        r1.addWidget(self.league_badge)

        r1.addStretch()
        self.stars_lbl = QLabel("★★★★★")
        self.stars_lbl.setStyleSheet("color: #fbbf24; font-size: 12px; letter-spacing: 2px;")
        r1.addWidget(self.stars_lbl)
        self.rl.addLayout(r1)

        # Match Title
        self.match_title = QLabel("Eisbären Berlin vs. Adler Mannheim")
        self.match_title.setStyleSheet("font-size: 16px; font-weight: 800; margin-top: 2px;")
        self.match_title.setWordWrap(True)
        self.rl.addWidget(self.match_title)

        self.venue_info = QLabel("🏟️ Uber Arena (Berlin, Germany) • 📅 Nov 20 – Nov 22, 2026")
        self.venue_info.setStyleSheet(f"font-size: 11px; color: {'#a0a0a0' if is_dark else '#555555'};")
        self.venue_info.setWordWrap(True)
        self.rl.addWidget(self.venue_info)

        # Breakdown List
        self.telemetry_box = QFrame()
        self.telemetry_box.setStyleSheet(f"background-color: {'#1f2128' if is_dark else '#f1f5f9'}; border-radius: 6px; padding: 8px;")
        tbl = QVBoxLayout(self.telemetry_box)
        tbl.setSpacing(4)

        self.f_cost_lbl = QLabel("Flights: Direct BRS ➔ BER: £85 rtn")
        tbl.addWidget(self.f_cost_lbl)

        self.h_cost_lbl = QLabel("2-Night Stay: ~£70 (Friedrichshain)")
        tbl.addWidget(self.h_cost_lbl)

        self.t_cost_lbl = QLabel("Standing Terrace Ticket: ~£16")
        tbl.addWidget(self.t_cost_lbl)

        self.beer_lbl = QLabel("Pint Index: €4.50 (0.5L Berliner Pilsner)")
        tbl.addWidget(self.beer_lbl)

        self.safety_lbl = QLabel("Jersey Safety: Wear Any Jersey")
        tbl.addWidget(self.safety_lbl)

        self.gig_lbl = QLabel("Weekend Gig: Astra Kulturhaus (5m walk from arena)")
        tbl.addWidget(self.gig_lbl)

        self.rl.addWidget(self.telemetry_box)

        # Grand Total & Savings Row
        tot_row = QHBoxLayout()
        tot_title = QLabel("<b>ALL-IN TRIP TOTAL:</b>")
        tot_title.setStyleSheet("font-size: 13px; font-weight: 800; color: #22c55e;")
        tot_row.addWidget(tot_title)
        tot_row.addStretch()

        self.total_lbl = QLabel("£171")
        self.total_lbl.setStyleSheet("font-size: 22px; font-weight: 800; color: #22c55e;")
        tot_row.addWidget(self.total_lbl)
        self.rl.addLayout(tot_row)

        self.savings_lbl = QLabel("Save £54 under your £225 budget!")
        self.savings_lbl.setStyleSheet("font-size: 11px; font-weight: 700; color: #10b981;")
        self.rl.addWidget(self.savings_lbl)

        layout.addWidget(self.result_card)

        # Bottom Actions
        act_row = QHBoxLayout()
        spin_again_btn = QPushButton("Spin Again")
        spin_again_btn.setProperty("class", "secondaryBtn")
        spin_again_btn.clicked.connect(self.spin)
        act_row.addWidget(spin_again_btn)

        act_row.addStretch()

        open_dossier_btn = QPushButton("⚡ View Trip Guide & Book ➔")
        open_dossier_btn.setProperty("class", "primaryBtn")
        open_dossier_btn.clicked.connect(self.on_open_dossier)
        act_row.addWidget(open_dossier_btn)

        layout.addLayout(act_row)

    def spin(self):
        orig = self.origin_combo.currentData() or "BRS"
        budget = self.budget_box.value()
        month = self.month_combo.currentData() or "ALL"

        pick = self.pricing_engine.get_roulette_pick(origin=orig, max_budget=budget, month=month)
        self.current_pick = pick
        item = pick["item"]
        pricing = pick["pricing"]

        self.gem_badge.setText(pick.get("gem_reason", "🔥 Mystery Deal"))
        self.league_badge.setText(f"{item.get('league_name', 'Europe')}")
        self.stars_lbl.setText("★" * item.get("atmosphere_stars", 4))
        self.match_title.setText(item.get("title", ""))
        self.venue_info.setText(f"<b>{item.get('arena')}</b> ({item.get('city')}) • {item.get('dates')} • {item.get('pattern', 'Direct')}")

        f_money = self.pricing_engine.format_money(pricing["flight_gbp"])
        self.f_cost_lbl.setText(f"<b>Flights:</b> Direct {orig} ➔ {pricing['out_airport']} ({f_money} rtn • {pricing.get('flight_time', '')})")

        h_money = self.pricing_engine.format_money(pricing["hotel_est_gbp"])
        district = pricing.get("accommodation", {}).get("district", "City Center").split("/")[0].strip()
        self.h_cost_lbl.setText(f"<b>2-Night Stay:</b> ~{h_money} ({district})")

        t_money = self.pricing_engine.format_money(pricing["standing_gbp"])
        self.t_cost_lbl.setText(f"<b>Standing Match Ticket:</b> ~{t_money} ({pricing['standing_local']})")

        self.beer_lbl.setText(f"<b>Pint Index:</b> {item.get('beer_price', '€4.50')}")

        safety = pricing.get("jersey_safety", {})
        self.safety_lbl.setText(f"<b>Jersey Etiquette:</b> <span style='color: {safety.get('color', '#22c55e')}; font-weight:700;'>{safety.get('short', 'Wear Any Jersey').replace('🟢 ', '').replace('🟡 ', '').replace('🔴 ', '')}</span>")

        # Gigs
        gigs = pricing.get("gig_and_event", {})
        venues = gigs.get("venues", [])
        v_name = venues[0]["name"] if venues else "Local Rock & Indie Pubs"
        self.gig_lbl.setText(f"<b>Gig & Culture:</b> {v_name} • {gigs.get('culture_tag', 'Music Scene')}")

        tot_str = self.pricing_engine.format_money(pick["total"])
        self.total_lbl.setText(tot_str)

        savings = pick["savings"]
        if savings >= 0:
            self.savings_lbl.setText(f"<b>Save {self.pricing_engine.format_money(savings)}</b> under your {self.pricing_engine.format_money(budget)} budget!")
            self.savings_lbl.setStyleSheet("font-size: 11px; font-weight: 700; color: #10b981;")
        else:
            self.savings_lbl.setText(f"Slightly above target by {self.pricing_engine.format_money(abs(savings))}")
            self.savings_lbl.setStyleSheet("font-size: 11px; font-weight: 700; color: #f59e0b;")

    def on_open_dossier(self):
        if self.current_pick and self.current_pick.get("item"):
            self.trip_selected.emit(self.current_pick["item"])
            self.accept()

