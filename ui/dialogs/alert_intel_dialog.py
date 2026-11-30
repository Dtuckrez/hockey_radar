# -*- coding: utf-8 -*-
"""Alert Route & Travel Intel Dialog.
Opens when clicking or pressing an alert card in the Alert Planner.
Displays comprehensive route telemetry, schedule details, carrier quality audit,
30-day fare history, and multi-portal booking options across Google Flights,
Skyscanner, Kayak, Momondo, Trainline, and direct carriers.
"""

import webbrowser
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer, QDate
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QWidget, QSpinBox, QDateEdit, QCheckBox, QComboBox, QGridLayout
)
from PyQt6.QtGui import QCursor

class AlertRouteIntelDialog(QDialog):
    def __init__(self, alert, pricing_engine, is_dark=True, on_alert_updated=None, parent=None):
        super().__init__(parent)
        self.alert = alert or {}
        self.pricing_engine = pricing_engine
        self.is_dark = is_dark
        self.on_alert_updated = on_alert_updated

        orig = self.alert.get("origin_name", self.alert.get("origin", "Origin"))
        dest = self.alert.get("destination_name", self.alert.get("destination", "Destination"))
        mode = "Flight" if self.alert.get("mode") == "flight" else "Train"

        self.setWindowTitle(f"{mode} Alert Intel • {orig} ➔ {dest}")
        self.resize(800, 680)
        self.setMinimumSize(720, 520)
        self.init_ui()

    def init_ui(self):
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
            QPushButton {{
                color: {text_col};
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        is_fl = self.alert.get("mode") == "flight"
        orig_code = self.alert.get("origin", "")
        dest_code = self.alert.get("destination", "")
        orig_name = self.alert.get("origin_name", orig_code)
        dest_name = self.alert.get("destination_name", dest_code)
        s_date = self.alert.get("date", "2026-11-20")
        r_date = self.alert.get("return_date", "")
        curr_p = self.alert.get("current_price", 0)
        tgt_p = self.alert.get("target_price", 0)
        is_trig = self.alert.get("is_triggered", False)
        operator = self.alert.get("operator", "Commercial Carrier")

        # 1. Header Banner
        h_frame = QFrame()
        h_frame.setStyleSheet(
            f"background: {'#1e2230' if self.is_dark else '#ffffff'}; "
            f"border-radius: 10px; padding: 14px; border: 1px solid {'#333a4d' if self.is_dark else '#e2e8f0'};"
        )
        hl = QVBoxLayout(h_frame)
        hl.setSpacing(6)

        top_row = QHBoxLayout()
        mode_icon = "✈️" if is_fl else "🚆"
        title_lbl = QLabel(f"<b style='font-size: 16px;'>{mode_icon} {orig_name} ({orig_code}) ➔ {dest_name} ({dest_code})</b>")
        title_lbl.setStyleSheet(f"color: {'#ffffff' if self.is_dark else '#0f172a'};")
        top_row.addWidget(title_lbl)
        top_row.addStretch()

        if is_trig:
            diff = max(0, tgt_p - curr_p)
            status_chip = QLabel(f"🚨 TARGET HIT: -£{diff} BELOW ALERT!")
            status_chip.setStyleSheet("background: #22c55e; color: #ffffff; font-weight: bold; padding: 3px 8px; border-radius: 4px; font-size: 11px;")
        else:
            gap = max(0, curr_p - tgt_p)
            status_chip = QLabel(f"⏳ MONITORING: +£{gap} TO TARGET")
            status_chip.setStyleSheet("background: rgba(148, 163, 184, 0.2); color: #94a3b8; font-weight: 600; padding: 3px 8px; border-radius: 4px; font-size: 11px;")
        top_row.addWidget(status_chip)
        hl.addLayout(top_row)

        dates_str = f"<b>Outbound:</b> {s_date}" + (f"  •  <b>Return:</b> {r_date}" if r_date else "  •  <b>One-way</b>")
        self.sub_lbl = QLabel(f"{dates_str}  •  <b>Preferred Operator:</b> {operator}")
        self.sub_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        hl.addWidget(self.sub_lbl)

        layout.addWidget(h_frame)

        # 2. Scrollable Body
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll_content = QWidget()
        scl = QVBoxLayout(scroll_content)
        scl.setContentsMargins(0, 0, 4, 0)
        scl.setSpacing(10)

        # Card A: Fare Intelligence & Target Comparison
        fare_card = QFrame()
        fare_card.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
            f"border-radius: 8px; padding: 12px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
        )
        fcl = QVBoxLayout(fare_card)
        fcl.setSpacing(6)

        fc_title = QLabel("<b>📊 Fare Intelligence & Price Threshold:</b>")
        fc_title.setStyleSheet(f"font-size: 12.5px; font-weight: 700; color: {'#60cdff' if self.is_dark else '#0067c0'};")
        fcl.addWidget(fc_title)

        history = self.alert.get("price_history", [])
        if history:
            prices = [p.get("price", 0) for p in history]
            min_p = min(prices)
            max_p = max(prices)
            hist_str = f"• <b>30-Day Historical Range:</b> Lowest: £{min_p} | Peak: £{max_p}\n"
        else:
            min_p = curr_p
            hist_str = ""

        fcl_txt = (
            f"• <b>Current Observed Fare:</b> £{curr_p}\n"
            f"• <b>Alert Trigger Target:</b> £{tgt_p}\n"
            f"{hist_str}"
            f"• <b>AI Volatility Assessment:</b> Mid-week repricing algorithms detect fare dips on Tuesday/Wednesday nights. "
            f"Carrier seats on {operator} are ranked by schedule convenience, direct routing, and cabin baggage value."
        )
        fcl_lbl = QLabel(fcl_txt)
        fcl_lbl.setStyleSheet(f"font-size: 11px; color: {'#cccccc' if self.is_dark else '#334155'}; line-height: 1.4;")
        fcl_lbl.setWordWrap(True)
        fcl.addWidget(fcl_lbl)
        scl.addWidget(fare_card)

        # Card B: Carrier Quality & Route Audit
        qual_card = QFrame()
        qual_card.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
            f"border-radius: 8px; padding: 12px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
        )
        qcl = QVBoxLayout(qual_card)
        qcl.setSpacing(6)

        qc_title = QLabel("<b>🛡️ Quality Audit & Airline Ranking:</b>")
        qc_title.setStyleSheet(f"font-size: 12.5px; font-weight: 700; color: {'#38bdf8' if self.is_dark else '#0284c7'};")
        qcl.addWidget(qc_title)

        if is_fl:
            audit_text = (
                f"• <b>Prioritized Flagship Carriers:</b> British Airways, Lufthansa, KLM, Swiss, easyJet, Ryanair.\n"
                f"• <b>Detour Filter Active:</b> Long-layover multi-leg flights (such as Air China or Saudi connections) are suppressed in favor of direct and rapid European routes.\n"
                f"• <b>Cabin Baggage Telemetry:</b> Low-cost airlines quote seat-only basic fares; direct booking allows adding cabin luggage."
            )
        else:
            audit_text = (
                f"• <b>High-Speed Rail Corridors:</b> Deutsche Bahn ICE, Eurostar, SNCF TGV, ÖBB Railjet.\n"
                f"• <b>Direct Nonstop Trains:</b> Connections under 3 hours prioritized over regional local-train stops.\n"
                f"• <b>Seat Reservation Advice:</b> Advance seat selection recommended for peak Friday/Sunday rotations."
            )
        qc_lbl = QLabel(audit_text)
        qc_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'}; line-height: 1.4;")
        qc_lbl.setWordWrap(True)
        qcl.addWidget(qc_lbl)
        scl.addWidget(qual_card)

        # Card: Travel Dates (Outbound & Return) Customizer
        dates_card = QFrame()
        dates_card.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
            f"border-radius: 8px; padding: 12px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
        )
        dcl = QVBoxLayout(dates_card)
        dcl.setSpacing(8)

        dc_hdr = QHBoxLayout()
        dc_title = QLabel("<b>📅 Travel Window & Return Date:</b>")
        dc_title.setStyleSheet(f"font-size: 12px; font-weight: 700; color: {'#38bdf8' if self.is_dark else '#0284c7'};")
        dc_hdr.addWidget(dc_title)
        dc_hdr.addStretch()
        dcl.addLayout(dc_hdr)

        # Row 1: Trip Type & Update Action
        dates_row1 = QHBoxLayout()
        dates_row1.setSpacing(8)

        lbl_type = QLabel("Trip Type:")
        lbl_type.setStyleSheet("font-size: 11px; font-weight: 600;")
        dates_row1.addWidget(lbl_type)

        self.c_trip_type = QComboBox()
        self.c_trip_type.setFixedHeight(28)
        self.c_trip_type.setMinimumWidth(160)
        self.c_trip_type.addItem("🔁 Return Trip (Round-Trip)", "round_trip")
        self.c_trip_type.addItem("➡️ One-Way Trip", "one_way")
        self.c_trip_type.setCurrentIndex(0 if bool(r_date) else 1)
        dates_row1.addWidget(self.c_trip_type)

        self.chk_round_trip = QCheckBox("Return Flight")
        self.chk_round_trip.setChecked(bool(r_date))
        self.chk_round_trip.setVisible(False)
        dates_row1.addWidget(self.chk_round_trip)

        dates_row1.addStretch()

        self.btn_save_dates = QPushButton("Update Travel Dates ✓")
        self.btn_save_dates.setProperty("class", "secondaryBtn")
        self.btn_save_dates.setFixedHeight(28)
        self.btn_save_dates.setMinimumWidth(140)
        self.btn_save_dates.clicked.connect(self.on_update_dates)
        dates_row1.addWidget(self.btn_save_dates)

        dcl.addLayout(dates_row1)

        # Row 2: Travel Dates (Outbound & Return)
        dates_row2 = QHBoxLayout()
        dates_row2.setSpacing(8)

        lbl_dep = QLabel("Outbound:")
        lbl_dep.setStyleSheet("font-size: 11px; font-weight: 600;")
        dates_row2.addWidget(lbl_dep)

        self.edit_date_dep = QDateEdit()
        self.edit_date_dep.setCalendarPopup(True)
        self.edit_date_dep.setDisplayFormat("yyyy-MM-dd")
        d_out_val = QDate.fromString(s_date, "yyyy-MM-dd") if s_date else QDate.currentDate()
        self.edit_date_dep.setDate(d_out_val if d_out_val.isValid() else QDate.currentDate())
        self.edit_date_dep.setFixedHeight(28)
        self.edit_date_dep.setFixedWidth(115)
        dates_row2.addWidget(self.edit_date_dep)

        self.lbl_ret = QLabel("Return:")
        self.lbl_ret.setStyleSheet("font-size: 11px; font-weight: 600;")
        dates_row2.addWidget(self.lbl_ret)

        self.edit_date_ret = QDateEdit()
        self.edit_date_ret.setCalendarPopup(True)
        self.edit_date_ret.setDisplayFormat("yyyy-MM-dd")
        d_ret_val = QDate.fromString(r_date, "yyyy-MM-dd") if r_date else self.edit_date_dep.date().addDays(3)
        self.edit_date_ret.setDate(d_ret_val if d_ret_val.isValid() else self.edit_date_dep.date().addDays(3))
        self.edit_date_ret.setFixedHeight(28)
        self.edit_date_ret.setFixedWidth(115)
        self.lbl_ret.setVisible(bool(r_date))
        self.edit_date_ret.setVisible(bool(r_date))
        dates_row2.addWidget(self.edit_date_ret)
        dates_row2.addStretch()

        dcl.addLayout(dates_row2)

        # Row 3: Return Airport Destination
        dates_row3 = QHBoxLayout()
        dates_row3.setSpacing(8)

        self.lbl_ret_airport = QLabel("Return To:")
        self.lbl_ret_airport.setStyleSheet("font-size: 11px; font-weight: 600;")
        dates_row3.addWidget(self.lbl_ret_airport)

        self.c_ret_origin = QComboBox()
        self.c_ret_origin.setFixedHeight(28)
        self.c_ret_origin.setMinimumWidth(200)
        self._populate_ret_origin_choices()
        self.lbl_ret_airport.setVisible(bool(r_date))
        self.c_ret_origin.setVisible(bool(r_date))
        dates_row3.addWidget(self.c_ret_origin, 1)

        self.c_trip_type.currentIndexChanged.connect(self._on_trip_type_changed)
        self.chk_round_trip.toggled.connect(self._on_rt_toggled)
        self.edit_date_dep.dateChanged.connect(self._on_dep_changed)

        dcl.addLayout(dates_row3)
        scl.addWidget(dates_card)

        # Card C: Search & Book Across Providers
        book_card = QFrame()
        book_card.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
            f"border-radius: 8px; padding: 12px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
        )
        bcl = QVBoxLayout(book_card)
        bcl.setSpacing(8)

        bc_title = QLabel("<b>🎫 Search & Book Across Major Portals:</b>")
        bc_title.setStyleSheet(f"font-size: 12.5px; font-weight: 700; color: {'#10b981' if self.is_dark else '#059669'};")
        bcl.addWidget(bc_title)

        # Build URLs
        self.portal_urls = {}
        if is_fl and self.pricing_engine:
            ret_orig_init = self.alert.get("return_origin") or orig_code
            self.portal_urls = self.pricing_engine.build_flight_portal_urls(orig_code, dest_code, dest_code, s_date, r_date or s_date, return_dest=ret_orig_init)
        b_url = self.alert.get("booking_url") or self.portal_urls.get("google")

        btn_grid = QHBoxLayout()
        btn_grid.setSpacing(6)

        if is_fl:
            btn_gf = QPushButton("Google Flights ➔")
            btn_gf.setProperty("class", "primaryBtn")
            btn_gf.setMinimumHeight(28)
            btn_gf.clicked.connect(lambda: self.open_portal_link("google"))
            btn_grid.addWidget(btn_gf)

            btn_sky = QPushButton("Skyscanner ➔")
            btn_sky.setProperty("class", "secondaryBtn")
            btn_sky.setMinimumHeight(28)
            btn_sky.clicked.connect(lambda: self.open_portal_link("skyscanner"))
            btn_grid.addWidget(btn_sky)

            btn_kyk = QPushButton("Kayak ➔")
            btn_kyk.setProperty("class", "secondaryBtn")
            btn_kyk.setMinimumHeight(28)
            btn_kyk.clicked.connect(lambda: self.open_portal_link("kayak"))
            btn_grid.addWidget(btn_kyk)
        else:
            tl_url = b_url or f"https://www.thetrainline.com/book/results?origin={orig_code}&destination={dest_code}"
            btn_tl = QPushButton("Trainline Official ➔")
            btn_tl.setProperty("class", "primaryBtn")
            btn_tl.setMinimumHeight(28)
            btn_tl.clicked.connect(lambda _, u=tl_url: webbrowser.open(u))
            btn_grid.addWidget(btn_tl)

            db_url = "https://www.bahn.de/en"
            btn_db = QPushButton("Deutsche Bahn ➔")
            btn_db.setProperty("class", "secondaryBtn")
            btn_db.setMinimumHeight(28)
            btn_db.clicked.connect(lambda _, u=db_url: webbrowser.open(u))
            btn_grid.addWidget(btn_db)

        btn_grid.addStretch()
        bcl.addLayout(btn_grid)
        scl.addWidget(book_card)

        # Card D: Direct Carrier Links
        if is_fl:
            air_card = QFrame()
            air_card.setStyleSheet(
                f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
                f"border-radius: 8px; padding: 10px 12px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
            )
            acl = QVBoxLayout(air_card)
            acl.setSpacing(6)
            acl_lbl = QLabel("<b>Airlines Direct:</b>")
            acl_lbl.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#94a3b8' if self.is_dark else '#64748b'};")
            acl.addWidget(acl_lbl)

            c_grid = QGridLayout()
            c_grid.setSpacing(6)

            dest_code = (self.alert.get("destination") or "").upper()
            is_canada = any(c in dest_code for c in ["YYZ", "YUL", "YVR", "YYC", "YEG", "YOW", "YWG", "YHZ"])
            is_transatlantic = is_canada or any(c in dest_code for c in ["JFK", "BOS", "ORD", "SEA", "LAX"])
            is_asia = any(c in dest_code for c in ["HKG", "HND", "NRT", "SIN"])

            carriers = [("British Airways", self.portal_urls.get("ba") or "https://www.britishairways.com")]
            if is_canada:
                carriers.append(("Air Canada", self.portal_urls.get("aircanada") or "https://www.aircanada.com"))
                carriers.append(("WestJet", self.portal_urls.get("westjet") or "https://www.westjet.com"))
                carriers.append(("Virgin Atlantic", self.portal_urls.get("virgin") or "https://www.virginatlantic.com"))
            elif is_transatlantic:
                carriers.append(("Virgin Atlantic", self.portal_urls.get("virgin") or "https://www.virginatlantic.com"))
                carriers.append(("Air Canada", self.portal_urls.get("aircanada") or "https://www.aircanada.com"))
                carriers.append(("KLM", self.portal_urls.get("klm") or "https://www.klm.co.uk"))
            elif is_asia:
                carriers.append(("Cathay Pacific", self.portal_urls.get("cathay") or "https://www.cathaypacific.com"))
                carriers.append(("Virgin Atlantic", self.portal_urls.get("virgin") or "https://www.virginatlantic.com"))
                carriers.append(("KLM", self.portal_urls.get("klm") or "https://www.klm.co.uk"))
            else:
                carriers.append(("easyJet", self.portal_urls.get("easyjet") or "https://www.easyjet.com"))
                carriers.append(("Ryanair", self.portal_urls.get("ryanair") or "https://www.ryanair.com"))
                carriers.append(("KLM", self.portal_urls.get("klm") or "https://www.klm.co.uk"))
                carriers.append(("Lufthansa", self.portal_urls.get("lufthansa") or "https://www.lufthansa.com"))
            for idx, (name, url) in enumerate(carriers):
                cb = QPushButton(name)
                cb.setProperty("class", "secondaryBtn")
                cb.setFixedHeight(26)
                cb.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                cb.clicked.connect(lambda _, u=url: webbrowser.open(u))
                c_grid.addWidget(cb, idx // 3, idx % 3)
            acl.addLayout(c_grid)
            scl.addWidget(air_card)

        scl.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        # 3. Interactive Target Adjustment & Price Calibration Bar
        calib_frame = QFrame()
        calib_frame.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#f8fafc'}; "
            f"border-radius: 8px; padding: 8px 12px; border: 1px solid {'#2e3446' if self.is_dark else '#cbd5e1'};"
        )
        cfl = QHBoxLayout(calib_frame)
        cfl.setContentsMargins(0, 0, 0, 0)
        cfl.setSpacing(8)

        t_lbl = QLabel("Adjust Alert Target:")
        t_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#94a3b8' if self.is_dark else '#475569'};")
        cfl.addWidget(t_lbl)

        self.spin_target = QSpinBox()
        self.spin_target.setRange(15, 2500)
        self.spin_target.setPrefix("£")
        self.spin_target.setValue(int(tgt_p))
        self.spin_target.setFixedHeight(28)
        self.spin_target.setFixedWidth(80)
        cfl.addWidget(self.spin_target)

        self.btn_save_target = QPushButton("Update Target")
        self.btn_save_target.setProperty("class", "secondaryBtn")
        self.btn_save_target.setFixedHeight(28)
        self.btn_save_target.clicked.connect(self.on_update_target)
        cfl.addWidget(self.btn_save_target)

        cfl.addSpacing(16)

        c_lbl = QLabel("Seen Different Live Price?")
        c_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#94a3b8' if self.is_dark else '#475569'};")
        cfl.addWidget(c_lbl)

        self.spin_curr_price = QSpinBox()
        self.spin_curr_price.setRange(15, 2500)
        self.spin_curr_price.setPrefix("£")
        self.spin_curr_price.setValue(int(curr_p))
        self.spin_curr_price.setFixedHeight(28)
        self.spin_curr_price.setFixedWidth(80)
        cfl.addWidget(self.spin_curr_price)

        self.btn_sync_price = QPushButton("Sync Live Price")
        self.btn_sync_price.setProperty("class", "primaryBtn")
        self.btn_sync_price.setFixedHeight(28)
        self.btn_sync_price.clicked.connect(self.on_sync_current_price)
        cfl.addWidget(self.btn_sync_price)

        cfl.addStretch()
        layout.addWidget(calib_frame)

        # 4. Bottom Row
        bot_row = QHBoxLayout()
        close_btn = QPushButton("Close")
        close_btn.setProperty("class", "secondaryBtn")
        close_btn.setFixedSize(90, 30)
        close_btn.clicked.connect(self.accept)
        bot_row.addStretch()
        bot_row.addWidget(close_btn)
        layout.addLayout(bot_row)

    def on_update_target(self):
        new_tgt = self.spin_target.value()
        aid = self.alert.get("id")
        if not aid or not self.pricing_engine:
            return
        self.pricing_engine.update_alert(aid, {"target_price": new_tgt})
        self.alert["target_price"] = new_tgt
        if callable(self.on_alert_updated):
            self.on_alert_updated(aid)
        orig = self.btn_save_target.text()
        self.btn_save_target.setText("Saved ✓")
        QTimer.singleShot(1500, lambda: self.btn_save_target.setText(orig))

    def on_sync_current_price(self):
        try:
            new_p = self.spin_curr_price.value()
            aid = self.alert.get("id")
            if not aid or not self.pricing_engine:
                return
            self.pricing_engine.record_price_point(aid, new_p)
            self.alert["current_price"] = new_p
            tgt = self.alert.get("target_price", 0)
            self.alert["is_triggered"] = (new_p <= tgt)
            if callable(self.on_alert_updated):
                self.on_alert_updated(aid)
            orig = self.btn_sync_price.text()
            self.btn_sync_price.setText("Synced ✓")
            self.btn_sync_price.setStyleSheet("background: #10b981; color: #ffffff; font-weight: bold;")
            QTimer.singleShot(1500, lambda: [
                self.btn_sync_price.setText(orig),
                self.btn_sync_price.setStyleSheet("")
            ])
        except Exception as e:
            print(f"Error syncing current price in dialog: {e}")
            self.btn_sync_price.setText("Error")
            QTimer.singleShot(1500, lambda: self.btn_sync_price.setText("Sync Current Price"))

    def open_portal_link(self, portal_key):
        url = getattr(self, "portal_urls", {}).get(portal_key)
        if not url:
            orig = self.alert.get("origin", "")
            dest = self.alert.get("destination", "")
            s_date = self.alert.get("date", "")
            r_date = self.alert.get("return_date", "")
            if portal_key == "google":
                if r_date:
                    url = f"https://www.google.com/travel/flights?q=flights+from+{orig}+to+{dest}+on+{s_date}+through+{r_date}&curr=GBP&hl=en-GB"
                else:
                    url = f"https://www.google.com/travel/flights?q=flights+from+{orig}+to+{dest}+on+{s_date}&curr=GBP&hl=en-GB"
            elif portal_key == "skyscanner":
                url = f"https://www.skyscanner.net/transport/flights/{orig.lower()}/{dest.lower()}/"
            elif portal_key == "kayak":
                url = f"https://www.kayak.co.uk/flights/{orig}-{dest}/{s_date}" + (f"/{r_date}" if r_date else "")
            else:
                url = self.alert.get("booking_url", "https://www.google.com/travel/flights")
        if url:
            webbrowser.open(url)

    def _populate_ret_origin_choices(self):
        from ui.views.alert_planner_view import FLIGHT_ORIGINS, RAIL_ORIGINS
        mode = self.alert.get("mode", "flight")
        orig = self.alert.get("origin", "LHR")
        saved_ret = self.alert.get("return_origin", "") or orig

        self.c_ret_origin.blockSignals(True)
        self.c_ret_origin.clear()

        origins = FLIGHT_ORIGINS if mode == "flight" else RAIL_ORIGINS
        matching_label = orig
        for code, label in origins:
            if code == orig:
                matching_label = label
                break

        # Put matching departure airport at index 0
        self.c_ret_origin.addItem(f"🏠 {matching_label}", orig)
        for code, label in origins:
            if code != orig:
                self.c_ret_origin.addItem(f"🏠 {label}", code)

        idx = self.c_ret_origin.findData(saved_ret)
        if idx >= 0:
            self.c_ret_origin.setCurrentIndex(idx)
        else:
            self.c_ret_origin.setCurrentIndex(0)
        self.c_ret_origin.blockSignals(False)

    def _on_trip_type_changed(self, idx):
        is_rt = (self.c_trip_type.currentData() == "round_trip")
        self.chk_round_trip.setChecked(is_rt)
        self._on_rt_toggled(is_rt)

    def _on_rt_toggled(self, checked):
        if hasattr(self, "lbl_ret"):
            self.lbl_ret.setVisible(checked)
        if hasattr(self, "edit_date_ret"):
            self.edit_date_ret.setVisible(checked)
            if checked and hasattr(self, "edit_date_dep"):
                if self.edit_date_ret.date() <= self.edit_date_dep.date():
                    self.edit_date_ret.setDate(self.edit_date_dep.date().addDays(3))
        if hasattr(self, "lbl_ret_airport"):
            self.lbl_ret_airport.setVisible(checked)
        if hasattr(self, "c_ret_origin"):
            self.c_ret_origin.setVisible(checked)

    def _on_dep_changed(self, new_dep):
        if hasattr(self, "chk_round_trip") and self.chk_round_trip.isChecked():
            if hasattr(self, "edit_date_ret") and self.edit_date_ret.date() <= new_dep:
                self.edit_date_ret.setDate(new_dep.addDays(3))

    def on_update_dates(self):
        aid = self.alert.get("id")
        if not aid or not self.pricing_engine:
            return
        new_dep = self.edit_date_dep.date().toString("yyyy-MM-dd")
        is_rt = self.chk_round_trip.isChecked()
        new_ret = self.edit_date_ret.date().toString("yyyy-MM-dd") if is_rt else ""

        orig_code = self.alert.get("origin", "")
        dest_code = self.alert.get("destination", "")
        ret_orig_code = (self.c_ret_origin.currentData() if (is_rt and hasattr(self, "c_ret_origin")) else orig_code) or orig_code
        is_fl = (self.alert.get("mode") == "flight")

        if is_fl and new_ret:
            self.portal_urls = self.pricing_engine.build_flight_portal_urls(orig_code, dest_code, dest_code, new_dep, new_ret, return_dest=ret_orig_code)
            booking_url = self.portal_urls.get("google") or f"https://www.google.com/travel/flights?q=flights+from+{orig_code}+to+{dest_code}+on+{new_dep}+through+{new_ret}&curr=GBP&hl=en-GB"
        elif is_fl:
            self.portal_urls = self.pricing_engine.build_flight_portal_urls(orig_code, dest_code, dest_code, new_dep, new_dep)
            booking_url = f"https://www.google.com/travel/flights?q=flights+from+{orig_code}+to+{dest_code}+on+{new_dep}&curr=GBP&hl=en-GB"
        else:
            booking_url = f"https://www.thetrainline.com/book/results?origin={orig_code}&destination={dest_code}"

        updates = {
            "date": new_dep,
            "return_date": new_ret,
            "return_origin": ret_orig_code if new_ret else "",
            "booking_url": booking_url
        }
        self.pricing_engine.update_alert(aid, updates)
        self.alert.update(updates)

        # Update header banner dates
        ret_label = f" (Return to {ret_orig_code})" if (new_ret and ret_orig_code != orig_code) else ""
        dates_str = f"<b>Outbound:</b> {new_dep}" + (f"  •  <b>Return:</b> {new_ret}{ret_label}" if new_ret else "  •  <b>One-way</b>")
        operator = self.alert.get("operator", "Commercial Carrier")
        self.sub_lbl.setText(f"{dates_str}  •  <b>Preferred Operator:</b> {operator}")

        orig_text = self.btn_save_dates.text()
        self.btn_save_dates.setText("Dates Updated ✓")
        self.btn_save_dates.setStyleSheet("background: #10b981; color: #ffffff; font-weight: bold;")
        QTimer.singleShot(2000, lambda: [
            self.btn_save_dates.setText(orig_text),
            self.btn_save_dates.setStyleSheet("")
        ])

        if callable(self.on_alert_updated):
            self.on_alert_updated(aid)
