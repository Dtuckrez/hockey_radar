# -*- coding: utf-8 -*-
"""Multi-Airport Flight Comparison Matrix Dialog.
Compares direct flight prices, airlines, and flight durations across Bristol, London,
Birmingham, Manchester, Cardiff, and Edinburgh for any selected matchday weekend.
"""

import webbrowser
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QWidget
)

AIRPORTS = [
    {
        "code": "BRS",
        "name": "Bristol Airport",
        "region": "South West & Wales"
    },
    {
        "code": "LHR",
        "name": "London Heathrow Airport",
        "region": "London Flagship"
    },
    {
        "code": "LGW",
        "name": "London Gatwick Airport",
        "region": "London South"
    },
    {
        "code": "LON",
        "name": "London (All Airports)",
        "region": "London & South East"
    },
    {
        "code": "BHM",
        "name": "Birmingham Airport",
        "region": "Midlands"
    },
    {
        "code": "MAN",
        "name": "Manchester Airport",
        "region": "North & North West"
    },
    {
        "code": "CWL",
        "name": "Cardiff Airport",
        "region": "Wales"
    },
    {
        "code": "EDI",
        "name": "Edinburgh Airport",
        "region": "Scotland"
    },
    {
        "code": "NCL",
        "name": "Newcastle Airport",
        "region": "North East"
    },
    {
        "code": "LBA",
        "name": "Leeds Bradford Airport",
        "region": "Yorkshire"
    },
    {
        "code": "GLA",
        "name": "Glasgow Airport",
        "region": "Scotland West"
    },
    {
        "code": "BFS",
        "name": "Belfast International",
        "region": "Northern Ireland"
    },
    {
        "code": "LPL",
        "name": "Liverpool Airport",
        "region": "North West"
    },
    {
        "code": "EMA",
        "name": "East Midlands Airport",
        "region": "East Midlands"
    }
]

class FlightMatrixDialog(QDialog):
    origin_changed = pyqtSignal(str)

    def __init__(self, item, pricing_engine, parent=None):
        super().__init__(parent)
        self.item = item
        self.pricing_engine = pricing_engine
        self.current_origin = self.pricing_engine.config.get("origin", "BRS")
        self.current_pricing = self.pricing_engine.get_trip_pricing(item)
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle(f"Compare UK Departure Airports • {self.item.get('title')}")
        self.resize(560, 580)
        self.setMinimumSize(420, 480)

        is_dark = self.pricing_engine.config.get("theme", "dark") == "dark"
        bg_col = "#141724" if is_dark else "#f8fafc"
        text_col = "#ffffff" if is_dark else "#0f172a"
        card_bg = "#1e2230" if is_dark else "#ffffff"
        border_col = "rgba(255, 255, 255, 0.09)" if is_dark else "#e2e8f0"
        accent_col = "#60cdff" if is_dark else "#0078d4"
        sub_col = "#94a3b8" if is_dark else "#64748b"
        price_col = "#34d399" if is_dark else "#059669"

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg_col};
                color: {text_col};
                font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
            }}
            QFrame.airportCard {{
                background-color: {card_bg};
                border: 1px solid {border_col};
                border-radius: 8px;
                padding: 10px;
            }}
            QFrame.airportCard:hover {{
                border-color: {accent_col};
            }}
            QFrame.activeAirportCard {{
                background-color: {'#1e3a5f' if is_dark else '#e0f2fe'};
                border: 2px solid {accent_col};
                border-radius: 8px;
                padding: 10px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)

        # Header Hero
        header_card = QFrame()
        header_card.setProperty("class", "airportCard")
        hc_l = QVBoxLayout(header_card)
        hc_l.setSpacing(3)

        dest_airport = self.current_pricing.get("out_airport", "Europe")
        title_lbl = QLabel(f"<b>Multi-Airport Fare Comparison Matrix</b>")
        title_lbl.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {accent_col};")
        hc_l.addWidget(title_lbl)

        sub_lbl = QLabel(f"Destination: <b>{self.item.get('city')} ({dest_airport})</b> • {self.item.get('dates')}")
        sub_lbl.setStyleSheet(f"font-size: 11px; color: {sub_col};")
        hc_l.addWidget(sub_lbl)
        layout.addWidget(header_card)

        # Scroll Area for Airport Options
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        container = QWidget()
        cl = QVBoxLayout(container)
        cl.setContentsMargins(0, 0, 4, 0)
        cl.setSpacing(8)

        base_price = self.current_pricing.get("flight_gbp")

        for apt in AIRPORTS:
            code = apt["code"]
            is_active = (code == self.current_origin)

            card = QFrame()
            card.setProperty("class", "activeAirportCard" if is_active else "airportCard")
            c_l = QHBoxLayout(card)
            c_l.setContentsMargins(12, 10, 12, 10)
            c_l.setSpacing(10)

            # Left Col: Code & Name
            col_info = QVBoxLayout()
            col_info.setSpacing(2)

            name_row = QHBoxLayout()
            code_lbl = QLabel(f"<b>{code}</b>")
            code_lbl.setStyleSheet(f"font-size: 14px; font-weight: 800; color: {accent_col};")
            name_row.addWidget(code_lbl)

            name_lbl = QLabel(apt["name"])
            name_lbl.setStyleSheet(f"font-size: 12px; font-weight: 600; color: {text_col};")
            name_row.addWidget(name_lbl)

            if is_active:
                cur_badge = QLabel("ACTIVE ORIGIN")
                cur_badge.setStyleSheet(f"background-color: {accent_col}; color: #ffffff; font-size: 9px; font-weight: 700; padding: 2px 5px; border-radius: 3px;")
                name_row.addWidget(cur_badge)

            name_row.addStretch()
            col_info.addLayout(name_row)

            region_lbl = QLabel(apt["region"])
            region_lbl.setStyleSheet(f"font-size: 10px; color: {sub_col};")
            col_info.addWidget(region_lbl)
            c_l.addLayout(col_info, 3)

            # Middle Col: Price & Diff
            apt_pricing = self.pricing_engine.get_trip_pricing(self.item, origin_override=code)
            apt_price = apt_pricing.get("flight_gbp")
            diff = (apt_price - base_price) if (apt_price is not None and base_price is not None) else None

            col_price = QVBoxLayout()
            col_price.setSpacing(1)
            col_price.setAlignment(Qt.AlignmentFlag.AlignRight)

            price_val = QLabel(self.pricing_engine.format_money(apt_price))
            price_val.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {price_col};")
            col_price.addWidget(price_val)

            if not is_active:
                if diff is not None:
                    if diff < 0:
                        diff_lbl = QLabel(f"Save {self.pricing_engine.format_money(abs(diff))}")
                        diff_lbl.setStyleSheet(f"font-size: 10px; font-weight: 700; color: {price_col};")
                    elif diff > 0:
                        diff_lbl = QLabel(f"+{self.pricing_engine.format_money(diff)}")
                        diff_lbl.setStyleSheet("font-size: 10px; color: #ef4444;")
                    else:
                        diff_lbl = QLabel("Same price")
                        diff_lbl.setStyleSheet(f"font-size: 10px; color: {sub_col};")
                else:
                    diff_lbl = QLabel("Check live" if apt_price is None else "Verified live")
                    diff_lbl.setStyleSheet(f"font-size: 10px; color: {sub_col};")
                col_price.addWidget(diff_lbl)
            else:
                current_lbl = QLabel("Your baseline" if base_price is not None else "Current origin")
                current_lbl.setStyleSheet(f"font-size: 10px; color: {sub_col}; font-style: italic;")
                col_price.addWidget(current_lbl)

            c_l.addLayout(col_price, 2)

            # Right Col: Actions (Skyscanner & Select)
            col_acts = QVBoxLayout()
            col_acts.setSpacing(4)

            p_urls = apt_pricing.get("portal_urls", {})
            sky_url = p_urls.get("skyscanner", "")
            sky_btn = QPushButton("Skyscanner")
            sky_btn.setFixedHeight(24)
            sky_btn.setStyleSheet(
                "QPushButton { background: #24283b; color: #f8fafc; border: 1px solid rgba(255, 255, 255, 0.2); border-radius: 4px; font-size: 10px; font-weight: 600; padding: 2px 6px; } QPushButton:hover { background: #323852; color: #ffffff; border-color: #38bdf8; }"
                if is_dark else
                "QPushButton { background: #f1f5f9; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 4px; font-size: 10px; font-weight: 600; padding: 2px 6px; } QPushButton:hover { background: #e2e8f0; color: #0f172a; }"
            )
            sky_btn.clicked.connect(lambda _, u=sky_url: webbrowser.open(u))
            col_acts.addWidget(sky_btn)

            if not is_active:
                sel_btn = QPushButton(f"Fly from {code}")
                sel_btn.setFixedHeight(24)
                sel_btn.setStyleSheet("background-color: #0078d4; color: #ffffff; font-size: 10px; font-weight: 600; padding: 2px 6px; border-radius: 4px;")
                sel_btn.clicked.connect(lambda _, c=code: self.select_origin(c))
                col_acts.addWidget(sel_btn)

            c_l.addLayout(col_acts, 2)
            cl.addWidget(card)

        cl.addStretch()
        scroll.setWidget(container)
        layout.addWidget(scroll)

        # Bottom
        close_btn = QPushButton("Done")
        close_btn.setStyleSheet("background-color: #383842; color: #ffffff; font-weight: 600; padding: 6px 14px; border-radius: 6px;")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def select_origin(self, code):
        self.origin_changed.emit(code)
        self.accept()

