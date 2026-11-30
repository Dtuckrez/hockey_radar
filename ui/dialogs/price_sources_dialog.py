# -*- coding: utf-8 -*-
"""Flight Price Sources & Portal Comparison Dialog.
Opens when clicking any 'Flights from £X rtn' badge or price tag.
Displays all flight booking portals and airline sites offering that route and price,
including Google Flights, Skyscanner, Kayak, Momondo, and direct carrier booking links,
along with real-time fare breakdowns and transparent price explanation.
"""

import webbrowser
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QWidget, QGraphicsDropShadowEffect, QSpinBox
)
from PyQt6.QtGui import QColor, QCursor

class FlightPriceSourcesDialog(QDialog):
    def __init__(self, origin, gateway, ret_gateway=None, start_date=None, end_date=None,
                 country_name="", city_name="", price_gbp=None, pricing_engine=None,
                 is_live=False, airlines="", flight_time="", is_dark=True, on_price_updated=None, parent=None):
        super().__init__(parent)
        self.origin = origin or "BRS"
        self.gateway = gateway or "BER"
        self.ret_gateway = ret_gateway or self.gateway
        self.start_date = start_date or "2026-11-20"
        self.end_date = end_date or "2026-11-22"
        self.country_name = country_name or "Destination"
        self.city_name = city_name or self.country_name
        self.price_gbp = price_gbp
        self.pricing_engine = pricing_engine
        self.is_live = is_live
        self.airlines = airlines or "Commercial Carriers"
        self.flight_time = flight_time or ""
        self.is_dark = is_dark
        self.on_price_updated = on_price_updated

        self.setWindowTitle(f"Flight Booking Sites & Price Sources • {self.origin} ➔ {self.city_name} ({self.gateway})")
        self.resize(760, 650)
        self.setMinimumSize(640, 520)
        self.init_ui()

    def _calc_duration_str(self):
        try:
            d1 = datetime.strptime(self.start_date, "%Y-%m-%d")
            d2 = datetime.strptime(self.end_date, "%Y-%m-%d")
            nights = max(1, (d2 - d1).days)
            days = nights + 1
            if nights <= 3:
                return f"{d1.day}–{d2.day} {d1.strftime('%b %Y')} ({nights}-Night Weekend Break)"
            else:
                return f"{d1.day}–{d2.day} {d1.strftime('%b %Y')} ({days}-Day Trip / {nights} Nights)"
        except Exception:
            return f"{self.start_date} to {self.end_date}"

    def init_ui(self):
        bg_col = "#141724" if self.is_dark else "#f8fafc"
        text_col = "#ffffff" if self.is_dark else "#0f172a"
        border_col = "rgba(255, 255, 255, 0.12)" if self.is_dark else "#e2e8f0"
        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg_col};
                color: {text_col};
                font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
            }}
            QLabel {{
                color: {text_col};
            }}
            QPushButton {{
                color: {text_col};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        # 1. Header Banner
        h_frame = QFrame()
        h_frame.setObjectName("priceSourcesHeaderFrame")
        h_frame.setStyleSheet(
            f"background: {'#1e2230' if self.is_dark else '#ffffff'}; "
            f"border-radius: 10px; padding: 14px; border: 1px solid {'#333a4d' if self.is_dark else '#e2e8f0'};"
        )
        hl = QVBoxLayout(h_frame)
        hl.setSpacing(6)

        # Route Title & Badge Row
        r_row = QHBoxLayout()
        title_lbl = QLabel(f"<b style='font-size: 17px;'>{self.origin} ➔ {self.city_name} ({self.gateway})</b>")
        title_lbl.setStyleSheet(f"color: {'#ffffff' if self.is_dark else '#0f172a'};")
        r_row.addWidget(title_lbl)
        r_row.addStretch()

        if self.price_gbp and self.pricing_engine:
            formatted_p = self.pricing_engine.format_money(self.price_gbp)
            self.header_price = QLabel(f"Quoted: {formatted_p} rtn")
            self.header_price.setObjectName("priceTag")
            r_row.addWidget(self.header_price)
        else:
            self.header_price = QLabel("⚪ Unquoted (Check Live)")
            self.header_price.setStyleSheet("font-size: 11px; font-weight: 600; color: #94a3b8; background: rgba(148, 163, 184, 0.15); border: 1px solid rgba(148, 163, 184, 0.35); padding: 3px 8px; border-radius: 4px;")
            r_row.addWidget(self.header_price)

        hl.addLayout(r_row)

        dates_text = self._calc_duration_str()
        mode_text = "Verified Live Scraped Fare" if self.is_live else "Calibrated Baseline Fare"
        sub_text = f"<b>Dates:</b> {dates_text}  •  <b>Operating Carriers:</b> {self.airlines}  •  <b>Status:</b> {mode_text}"
        sub_lbl = QLabel(sub_text)
        sub_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        sub_lbl.setWordWrap(True)
        hl.addWidget(sub_lbl)

        if self.flight_time:
            time_lbl = QLabel(f"<b>Schedule Telemetry:</b> {self.flight_time}")
            time_lbl.setStyleSheet(f"font-size: 11px; color: {'#38bdf8' if self.is_dark else '#0284c7'};")
            time_lbl.setWordWrap(True)
            hl.addWidget(time_lbl)

        layout.addWidget(h_frame)

        # 2. Scrollable Sources List
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll_content = QWidget()
        scl = QVBoxLayout(scroll_content)
        scl.setContentsMargins(0, 0, 6, 0)
        scl.setSpacing(10)

        intro_lbl = QLabel("<b>Search & Book Across Major Portals:</b>")
        intro_lbl.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if self.is_dark else '#0067c0'};")
        scl.addWidget(intro_lbl)

        # Build portal URLs
        urls = {}
        if self.pricing_engine:
            urls = self.pricing_engine.build_flight_portal_urls(
                self.origin, self.gateway, self.ret_gateway, self.start_date, self.end_date
            )

        providers = [
            {
                "name": "Google Flights",
                "tag": "Official Inventory & Real-Time Price Graph",
                "desc": "Direct airline data source. Displays live seat inventory, schedule options, baggage fees, and multi-airline comparisons.",
                "url": urls.get("google") or f"https://www.google.com/travel/flights?q=flights+from+{self.origin}+to+{self.gateway}",
                "badge": "Primary Data Source",
                "badge_color": "#10b981",
                "btn_text": "Open Google Flights"
            },
            {
                "name": "Skyscanner",
                "tag": "Global Meta-Search & OTA Fares",
                "desc": "Compares major online travel agents (Trip.com, Kiwi, GoToGate, eDreams) alongside direct carrier fares for lowest available options.",
                "url": urls.get("skyscanner") or f"https://www.skyscanner.net/transport/flights/{self.origin.lower()}/{self.gateway.lower()}/",
                "badge": "Multi-OTA Comparison",
                "badge_color": "#0284c7",
                "btn_text": "Search Skyscanner"
            },
            {
                "name": "Kayak",
                "tag": "Hacker Fares & Airline Combos",
                "desc": "Splits outbound and return bookings across different carriers to uncover discount one-way combinations.",
                "url": urls.get("kayak") or f"https://www.kayak.co.uk/flights/{self.origin}-{self.gateway}/{self.start_date}/{self.end_date}",
                "badge": "Split Airline Combos",
                "badge_color": "#f59e0b",
                "btn_text": "Search Kayak"
            },
            {
                "name": "Momondo",
                "tag": "Low-Cost & Charter Fare Radar",
                "desc": "Comprehensive aggregator that scans budget carriers, European charter routes, and discount ticket consolidators.",
                "url": urls.get("momondo") or f"https://www.momondo.co.uk/flight-search/{self.origin}-{self.gateway}/{self.start_date}/{self.end_date}",
                "badge": "Budget Consolidator",
                "badge_color": "#8b5cf6",
                "btn_text": "Search Momondo"
            }
        ]

        for prov in providers:
            p_card = self._create_provider_card(prov)
            scl.addWidget(p_card)

        # Direct Airlines Section
        scl.addWidget(self._create_direct_airlines_card(urls))

        # Price Transparency Note Box
        info_box = QFrame()
        info_box.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
            f"border-radius: 8px; padding: 12px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
        )
        ibl = QVBoxLayout(info_box)
        ibl.setSpacing(4)
        info_title = QLabel("<b>Why Do Flight Prices Differ Across Sites?</b>")
        info_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#f59e0b' if self.is_dark else '#d97706'};")
        ibl.addWidget(info_title)

        info_text = (
            "• <b>Direct Nonstop vs Connecting Flights:</b> Regional departure airports (such as Bristol BRS) may not have direct year-round routes to every destination. "
            "When no direct low-cost route operates, Google Flights prices multi-leg connecting journeys (e.g. BRS ➔ Amsterdam ➔ Marrakech on KLM) which can cost £500+ compared to nonstop direct flights departing London (£40–£200).\n"
            "• <b>Live Seat Buckets & Dynamic Yield:</b> Airlines adjust ticket prices in real-time as seats sell out or booking algorithms detect travel demand.\n"
            "• <b>Cabin Baggage vs Seat-Only:</b> Google Flights lists basic seat-only fares; OTAs on Skyscanner or Kayak may bundle carry-on luggage or seat selection.\n"
            "• <b>Direct Carrier vs OTA Fees:</b> Booking directly with the airline (easyJet, Ryanair, KLM, British Airways) avoids third-party agent booking and cancellation fees."
        )
        info_lbl = QLabel(info_text)
        info_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'}; line-height: 1.4;")
        info_lbl.setWordWrap(True)
        ibl.addWidget(info_lbl)
        scl.addWidget(info_box)

        scl.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        # 3. Real-time Fare Calibration Bar
        calib_frame = QFrame()
        calib_frame.setObjectName("priceCalibFrame")
        calib_frame.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#f8fafc'}; "
            f"border-radius: 8px; padding: 8px 12px; border: 1px solid {'#2e3446' if self.is_dark else '#cbd5e1'};"
        )
        cfl = QHBoxLayout(calib_frame)
        cfl.setContentsMargins(0, 0, 0, 0)
        cfl.setSpacing(8)

        calib_lbl = QLabel("Seen a different live fare on Google Flights?")
        calib_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#94a3b8' if self.is_dark else '#475569'};")
        cfl.addWidget(calib_lbl)

        self.spin_live_fare = QSpinBox()
        self.spin_live_fare.setRange(15, 2500)
        self.spin_live_fare.setPrefix("£")
        self.spin_live_fare.setValue(int(self.price_gbp) if self.price_gbp else 100)
        self.spin_live_fare.setFixedHeight(28)
        self.spin_live_fare.setFixedWidth(85)
        self.spin_live_fare.setStyleSheet(
            f"background: {'#232838' if self.is_dark else '#ffffff'}; "
            f"color: {'#ffffff' if self.is_dark else '#0f172a'}; "
            f"border: 1px solid {'#3f4865' if self.is_dark else '#cbd5e1'}; "
            f"border-radius: 5px; font-weight: 700; padding: 0 4px;"
        )
        cfl.addWidget(self.spin_live_fare)

        self.btn_apply_fare = QPushButton("Sync App Price")
        self.btn_apply_fare.setProperty("class", "primaryBtn")
        self.btn_apply_fare.setFixedHeight(28)
        self.btn_apply_fare.setToolTip("Save this live fare to your local cache so your trip card reflects the exact booking site price")
        self.btn_apply_fare.clicked.connect(self.on_apply_custom_fare)
        cfl.addWidget(self.btn_apply_fare)

        cfl.addStretch()
        layout.addWidget(calib_frame)

        # 4. Bottom Action Row
        bot_row = QHBoxLayout()
        self.btn_live_scan = QPushButton("Re-Scan Google Flights Live")
        self.btn_live_scan.setProperty("class", "secondaryBtn")
        self.btn_live_scan.setMinimumHeight(30)
        self.btn_live_scan.setToolTip("Scan current Google Flights pricing live for this exact route")
        self.btn_live_scan.clicked.connect(self.on_recheck_live_fare)
        bot_row.addWidget(self.btn_live_scan)

        if self.origin != "LON" and self.pricing_engine:
            lon_urls = self.pricing_engine.build_flight_portal_urls("LON", self.gateway, self.ret_gateway, self.start_date, self.end_date)
            lon_gf_url = lon_urls.get("google")
            lon_btn = QPushButton(f"Direct from London (LON ➔ {self.gateway})")
            lon_btn.setProperty("class", "secondaryBtn")
            lon_btn.setMinimumHeight(30)
            lon_btn.setToolTip(f"Open Google Flights comparing direct nonstop fares departing London to {self.gateway}")
            lon_btn.clicked.connect(lambda _, u=lon_gf_url: webbrowser.open(u))
            bot_row.addWidget(lon_btn)

        bot_row.addStretch()
        close_btn = QPushButton("Close")
        close_btn.setProperty("class", "secondaryBtn")
        close_btn.setMinimumHeight(30)
        close_btn.setFixedWidth(90)
        close_btn.clicked.connect(self.accept)
        bot_row.addWidget(close_btn)
        layout.addLayout(bot_row)

    def _create_provider_card(self, prov):
        card = QFrame()
        card.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
            f"border-radius: 8px; padding: 12px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
        )
        cl = QVBoxLayout(card)
        cl.setSpacing(6)

        # Top row: Name + Badge + Button
        top = QHBoxLayout()
        top.setSpacing(8)

        p_name = QLabel(f"<b style='font-size: 14px;'>{prov['name']}</b>")
        p_name.setStyleSheet(f"color: {'#ffffff' if self.is_dark else '#0f172a'};")
        top.addWidget(p_name)

        badge = QLabel(prov["badge"])
        badge.setStyleSheet(
            f"background: {prov['badge_color']}20; color: {prov['badge_color']}; "
            f"border: 1px solid {prov['badge_color']}50; padding: 1px 6px; border-radius: 4px; font-weight: 700; font-size: 10px;"
        )
        top.addWidget(badge)
        top.addStretch()

        btn = QPushButton(f"{prov['btn_text']} ➔")
        btn.setProperty("class", "primaryBtn" if prov["name"] == "Google Flights" else "secondaryBtn")
        btn.setMinimumHeight(30)
        btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn.clicked.connect(lambda _, u=prov["url"]: webbrowser.open(u))
        top.addWidget(btn)
        cl.addLayout(top)

        # Description
        desc_lbl = QLabel(prov["desc"])
        desc_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        desc_lbl.setWordWrap(True)
        cl.addWidget(desc_lbl)

        return card

    def _create_direct_airlines_card(self, urls):
        card = QFrame()
        card.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
            f"border-radius: 8px; padding: 12px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
        )
        cl = QVBoxLayout(card)
        cl.setSpacing(6)

        title = QLabel("<b style='font-size: 13px;'>Direct Airline Booking Portals</b>")
        title.setStyleSheet(f"color: {'#ffffff' if self.is_dark else '#0f172a'};")
        cl.addWidget(title)

        sub = QLabel("Book direct with operating carriers to manage seat selection, carry-on bags, and skip agency fees:")
        sub.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        cl.addWidget(sub)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)

        airlines_list = [
            ("easyJet", urls.get("easyjet") or "https://www.easyjet.com/en/cheap-flights"),
            ("Ryanair", urls.get("ryanair") or "https://www.ryanair.com/gb/en"),
            ("British Airways", urls.get("ba") or "https://www.britishairways.com"),
            ("KLM", urls.get("klm") or "https://www.klm.co.uk"),
            ("Lufthansa", urls.get("lufthansa") or "https://www.lufthansa.com"),
        ]

        for name, url in airlines_list:
            b = QPushButton(name)
            b.setProperty("class", "secondaryBtn")
            b.setMinimumHeight(28)
            b.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            b.clicked.connect(lambda _, u=url: webbrowser.open(u))
            btn_row.addWidget(b)

        btn_row.addStretch()
        cl.addLayout(btn_row)
        return card

    def on_recheck_live_fare(self):
        if not self.pricing_engine:
            return
        self.btn_live_scan.setEnabled(False)
        self.btn_live_scan.setText("Scanning Google Flights...")

        def fetch():
            res = self.pricing_engine.fetch_live_route_price(
                self.origin, self.gateway, self.start_date, self.end_date, ret_gateway=self.ret_gateway, force=True
            )
            def update():
                self.btn_live_scan.setEnabled(True)
                if res and res.get("price_gbp"):
                    p = res["price_gbp"]
                    formatted_p = self.pricing_engine.format_money(p)
                    self.header_price.setText(f"Live: {formatted_p} rtn")
                    self.btn_live_scan.setText(f"Updated: {formatted_p}")
                    if callable(self.on_price_updated):
                        self.on_price_updated(p)
                else:
                    self.btn_live_scan.setText("Scan Finished")
                    QTimer.singleShot(2000, lambda: self.btn_live_scan.setText("Re-Scan Live Fare (Google Flights)"))
            QTimer.singleShot(0, update)

        import threading
        threading.Thread(target=fetch, daemon=True).start()

    def on_apply_custom_fare(self):
        new_val = self.spin_live_fare.value()
        if not new_val:
            return
        self.price_gbp = new_val
        if self.pricing_engine:
            formatted_p = self.pricing_engine.format_money(new_val)
            cache_key = f"{self.origin}_{self.gateway}_{self.ret_gateway}_{self.start_date}_{self.end_date}"
            entry = self.pricing_engine.cache.get(cache_key, {})
            entry["price_gbp"] = new_val
            entry["out_price"] = int(round(new_val * 0.48))
            entry["ret_price"] = new_val - entry["out_price"]
            entry["is_live"] = True
            entry["source"] = f"User-Verified Google Flights ({self.origin} @ £{new_val})"
            entry["updated_at"] = datetime.now().isoformat()
            self.pricing_engine.cache[cache_key] = entry
            self.pricing_engine.save_cache()

            if hasattr(self, 'header_price'):
                self.header_price.setText(f"Live Quoted: {formatted_p} rtn")

        if callable(self.on_price_updated):
            self.on_price_updated(new_val)

        orig_text = self.btn_apply_fare.text()
        self.btn_apply_fare.setText(f"Synced £{new_val} ✓")
        self.btn_apply_fare.setStyleSheet("background: #10b981; color: #ffffff; border-radius: 4px; font-weight: 700;")
        QTimer.singleShot(2500, lambda: [
            self.btn_apply_fare.setText(orig_text),
            self.btn_apply_fare.setStyleSheet("")
        ])

