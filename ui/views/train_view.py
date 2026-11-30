# -*- coding: utf-8 -*-
"""City-to-City Inter-City Rail Planner View Component.
High-speed & regional rail corridors, station-to-station journeys, fares, and pass hacks.
"""

import webbrowser
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QComboBox, QScrollArea, QApplication, QMessageBox
)
from core.train_engine import TrainEngine, TRAIN_ROUTES
from core.multimodal_router import MultiModalRouter
from core.world_destinations import COUNTRY_FLAGS
from ui.dialogs.country_flights_dialog import CountryFlightsDialog

COUNTRY_OPTIONS = [
    "Slovakia", "Sweden", "Austria", "Switzerland", "Czechia", "Germany",
    "Poland", "France", "Italy", "Hungary", "Belgium", "United States of America",
    "Canada", "Morocco", "Japan", "Norway", "Denmark", "Spain", "Netherlands"
]

class TrainView(QWidget):
    show_on_map_requested = pyqtSignal()

    def __init__(self, pricing_engine, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.train_engine = TrainEngine()
        self.city_a = "Vienna"
        self.city_b = "Bratislava"
        self.selected_country = "Slovakia"
        self.init_ui()

    def init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(8)
        self.render_view()

    def set_theme(self, is_dark=None):
        self.render_view()

    def render_view(self):
        while self.main_layout.count():
            child = self.main_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                while child.layout().count():
                    sub = child.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

        is_dark = self.pricing_engine.config.get("theme", "dark") == "dark"

        # 1. Header Banner
        header_frame = QFrame()
        header_frame.setProperty("class", "infoBarSuccess")
        hf_l = QVBoxLayout(header_frame)
        hf_l.setContentsMargins(12, 10, 12, 10)
        hf_l.setSpacing(3)
        hf_title = QLabel("European Inter-City Hockey Rail Planner")
        hf_title.setStyleSheet(f"font-size: 15px; font-weight: 700; color: {'#6ccb88' if is_dark else '#0f5923'};")
        hf_l.addWidget(hf_title)
        hf_sub = QLabel("Direct high-speed & regional rail corridors between European hockey strongholds • Skip airport security, board city-centre to city-centre, and unlock regional day-pass fare hacks.")
        hf_sub.setStyleSheet(f"font-size: 11px; color: {'#cccccc' if is_dark else '#444444'};")
        hf_sub.setWordWrap(True)
        hf_l.addWidget(hf_sub)
        self.main_layout.addWidget(header_frame)

        # 2. Smart Country Route & Rail-Hack Finder Card
        hack_card = self.create_country_hack_card(is_dark)
        self.main_layout.addWidget(hack_card)

        # 3. Corridor Selector Card
        sel_card = QFrame()
        sel_card.setProperty("class", "fluentCard")
        sc_l = QVBoxLayout(sel_card)
        sc_l.setContentsMargins(12, 10, 12, 10)
        sc_l.setSpacing(8)

        # Dropdowns + Swap Button Row
        drop_row = QHBoxLayout()
        drop_row.setSpacing(8)

        drop_row.addWidget(QLabel("<b>From:</b>"))
        self.combo_a = QComboBox()
        self.combo_a.setMinimumWidth(150)
        all_cities = self.train_engine.get_all_cities()
        self.combo_a.blockSignals(True)
        for c in all_cities:
            self.combo_a.addItem(c, c)
        idx_a = self.combo_a.findData(self.city_a)
        if idx_a >= 0:
            self.combo_a.setCurrentIndex(idx_a)
        self.combo_a.blockSignals(False)
        drop_row.addWidget(self.combo_a)

        swap_btn = QPushButton("⇄ Swap")
        swap_btn.setProperty("class", "secondaryBtn")
        swap_btn.setToolTip("Swap origin and destination")
        swap_btn.clicked.connect(self.on_swap_clicked)
        drop_row.addWidget(swap_btn)

        drop_row.addWidget(QLabel("<b>To:</b>"))
        self.combo_b = QComboBox()
        self.combo_b.setMinimumWidth(150)
        self.combo_b.blockSignals(True)
        for c in all_cities:
            self.combo_b.addItem(c, c)
        idx_b = self.combo_b.findData(self.city_b)
        if idx_b >= 0:
            self.combo_b.setCurrentIndex(idx_b)
        self.combo_b.blockSignals(False)
        drop_row.addWidget(self.combo_b)

        self.combo_a.currentIndexChanged.connect(self.on_city_changed)
        self.combo_b.currentIndexChanged.connect(self.on_city_changed)

        drop_row.addStretch()
        sc_l.addLayout(drop_row)

        # Popular Corridors Quick-Pills Row
        popular = [
            ("Vienna", "Bratislava", "Vienna ↔ Bratislava (Austria / Slovakia)"),
            ("Cologne", "Düsseldorf", "Cologne ↔ Düsseldorf (Germany)"),
            ("Munich", "Augsburg", "Munich ↔ Augsburg (Germany)"),
            ("Bern", "Lausanne", "Bern ↔ Lausanne (Switzerland)"),
            ("Prague", "Pardubice", "Prague ↔ Pardubice (Czechia)"),
            ("Copenhagen", "Malmö", "🇸🇪/🇩🇰 Copenhagen ↔ Malmö"),
            ("Krakow", "Katowice", "Kraków ↔ Katowice (Poland)"),
            ("Glasgow", "Edinburgh", "Glasgow ↔ Edinburgh (Scotland)")
        ]

        pill_scroll = QScrollArea()
        pill_scroll.setFixedHeight(40)
        pill_scroll.setWidgetResizable(True)
        pill_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        pill_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        from ui.smooth_scroll import setup_fast_scrolling
        setup_fast_scrolling(pill_scroll, base_step=60)
        pill_widget = QWidget()
        pw_l = QHBoxLayout(pill_widget)
        pw_l.setContentsMargins(0, 0, 0, 0)
        pw_l.setSpacing(5)

        for ca, cb, lbl in popular:
            btn = QPushButton(lbl)
            btn.setProperty("class", "chipBtn")
            is_active = (
                (self.city_a.lower() == ca.lower() and self.city_b.lower() == cb.lower()) or
                (self.city_a.lower() == cb.lower() and self.city_b.lower() == ca.lower())
            )
            btn.setCheckable(True)
            btn.setChecked(is_active)
            btn.clicked.connect(lambda _, a=ca, b=cb: self.set_corridor(a, b))
            pw_l.addWidget(btn)
        pw_l.addStretch()
        pill_scroll.setWidget(pill_widget)
        sc_l.addWidget(pill_scroll)
        self.main_layout.addWidget(sel_card)

        # 3. Active Route Card Display
        route = self.train_engine.find_route(self.city_a, self.city_b)
        if route:
            rc_frame = QFrame()
            rc_frame.setProperty("class", "fluentCard")
            rc_l = QVBoxLayout(rc_frame)
            rc_l.setContentsMargins(14, 12, 14, 12)
            rc_l.setSpacing(8)

            rh_row = QHBoxLayout()
            from_st = route["from_station"] if route["city_a"].lower() == self.city_a.lower() else route["to_station"]
            to_st = route["to_station"] if route["city_a"].lower() == self.city_a.lower() else route["from_station"]
            route_title = QLabel(f"🚆 {self.city_a} ➔ {self.city_b}")
            route_title.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
            rh_row.addWidget(route_title)
            rh_row.addStretch()

            fare_str = self.pricing_engine.format_money(route["price_gbp"])
            fare_badge = QLabel(f"From {fare_str} (~€{route['price_eur']:.2f})")
            fare_badge.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#6ccb88' if is_dark else '#0f5923'};")
            rh_row.addWidget(fare_badge)
            rc_l.addLayout(rh_row)

            st_lbl = QLabel(f"🚉 <b>Departure:</b> {from_st}   ➔   <b>Arrival:</b> {to_st}")
            st_lbl.setStyleSheet(f"font-size: 12px; color: {'#e0e0e0' if is_dark else '#333333'};")
            st_lbl.setWordWrap(True)
            rc_l.addWidget(st_lbl)

            specs_row = QHBoxLayout()
            specs_row.setSpacing(15)
            specs_row.addWidget(QLabel(f"⏱️ <b>Duration:</b> {route['duration']}"))
            specs_row.addWidget(QLabel(f"🔁 <b>Frequency:</b> {route['frequency']}"))
            specs_row.addWidget(QLabel(f"🚅 <b>Operator:</b> {route['operator']}"))
            specs_row.addStretch()
            rc_l.addLayout(specs_row)

            hack_box = QFrame()
            hack_box.setProperty("class", "infoBarBreak")
            hb_l = QVBoxLayout(hack_box)
            hb_l.setContentsMargins(10, 8, 10, 8)
            hb_title = QLabel("Regional Rail Pass Hack & Groundhopper Tip:")
            hb_title.setStyleSheet("font-weight: 700; color: #f59e0b; font-size: 11px;")
            hb_l.addWidget(hb_title)
            hack_txt = QLabel(route["pass_hack"])
            hack_txt.setWordWrap(True)
            hack_txt.setStyleSheet(f"font-size: 11px; color: {'#ffffff' if is_dark else '#1b1b1b'};")
            hb_l.addWidget(hack_txt)
            rc_l.addWidget(hack_box)

            act_row = QHBoxLayout()
            act_row.setSpacing(8)

            book_btn = QPushButton(f"Book Official Tickets ({route['operator'].split('/')[0].strip()})")
            book_btn.setProperty("class", "primaryBtn")
            book_btn.clicked.connect(lambda _, u=route["booking_url"]: webbrowser.open(u))
            act_row.addWidget(book_btn)

            copy_btn = QPushButton("Copy Route Brief")
            copy_btn.setProperty("class", "secondaryBtn")
            copy_btn.clicked.connect(lambda _, r=route: self.copy_brief(r))
            act_row.addWidget(copy_btn)

            map_view_btn = QPushButton("Show on Europe Map")
            map_view_btn.setProperty("class", "secondaryBtn")
            map_view_btn.clicked.connect(self.show_on_map_requested.emit)
            act_row.addWidget(map_view_btn)

            act_row.addStretch()
            rc_l.addLayout(act_row)
            self.main_layout.addWidget(rc_frame)
        else:
            no_route = QFrame()
            no_route.setProperty("class", "fluentCard")
            nr_l = QVBoxLayout(no_route)
            nr_l.setContentsMargins(14, 14, 14, 14)
            nr_t = QLabel(f"ℹ️ No Direct Curated Hockey Rail Route: {self.city_a} ↔ {self.city_b}")
            nr_t.setStyleSheet("font-weight: 700; font-size: 13px; color: #f59e0b;")
            nr_l.addWidget(nr_t)

            connected = self.train_engine.get_destinations_for_city(self.city_a)
            if connected:
                conn_str = ", ".join(connected)
                nr_sub = QLabel(f"Direct hockey rail lines available from <b>{self.city_a}</b>:<br>{conn_str}")
            else:
                nr_sub = QLabel("Try picking one of the featured corridors above or choosing from the directory below.")
            nr_sub.setWordWrap(True)
            nr_sub.setStyleSheet(f"font-size: 12px; color: {'#cccccc' if is_dark else '#555555'};")
            nr_l.addWidget(nr_sub)
            self.main_layout.addWidget(no_route)

        # 4. Master Rail Corridor Directory (Scroll Area)
        dir_label = QLabel(f"📖 All European Hockey Rail Corridors ({len(TRAIN_ROUTES)} Routes):")
        dir_label.setStyleSheet(f"font-size: 12px; font-weight: 700; margin-top: 4px; color: {'#a0a0a0' if is_dark else '#666666'};")
        self.main_layout.addWidget(dir_label)

        dir_scroll = QScrollArea()
        dir_scroll.setWidgetResizable(True)
        setup_fast_scrolling(dir_scroll, base_step=75)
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
            c_label = QLabel(f"<b>{r['city_a']} ↔ {r['city_b']}</b> ({r['country']})")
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
            sel_btn.setProperty("class", "secondaryBtn")
            sel_btn.setFixedWidth(65)
            sel_btn.clicked.connect(lambda _, ca=r["city_a"], cb=r["city_b"]: self.set_corridor(ca, cb))
            rcl.addWidget(sel_btn)

            dw_l.addWidget(row_card)

        dw_l.addStretch()
        dir_scroll.setWidget(dir_widget)
        self.main_layout.addWidget(dir_scroll)

    def on_city_changed(self):
        if hasattr(self, "combo_a") and hasattr(self, "combo_b"):
            self.city_a = self.combo_a.currentText()
            self.city_b = self.combo_b.currentText()
            self.render_view()

    def on_swap_clicked(self):
        self.city_a, self.city_b = self.city_b, self.city_a
        self.render_view()

    def set_corridor(self, ca, cb):
        self.city_a = ca
        self.city_b = cb
        self.render_view()

    def copy_brief(self, route):
        fare_str = self.pricing_engine.format_money(route["price_gbp"])
        brief = (
            f"EUROPEAN HOCKEY INTER-CITY RAIL CONNECTION\n"
            f"Corridor: {route['city_a']} ➔ {route['city_b']} ({route['country']})\n"
            f"Stations: {route['from_station']} ➔ {route['to_station']}\n"
            f"Duration: {route['duration']} | Frequency: {route['frequency']}\n"
            f"Operator: {route['operator']} | One-Way Fare: ~{fare_str} (€{route['price_eur']:.2f})\n"
            f"Regional Pass Hack: {route['pass_hack']}\n"
            f"Official Booking: {route['booking_url']}\n"
        )
        QApplication.clipboard().setText(brief)
        QMessageBox.information(self, "Copied!", "Train route brief copied to clipboard!")

    def create_country_hack_card(self, is_dark):
        card = QFrame()
        card.setProperty("class", "fluentCard")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(14, 12, 14, 12)
        cl.setSpacing(8)

        # Header
        h_row = QHBoxLayout()
        h_row.setSpacing(8)
        title = QLabel("💡 Smart Country Route & Rail-Hack Finder")
        title.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        h_row.addWidget(title)
        h_row.addStretch()

        origin = self.pricing_engine.config.get("origin", "BRS")
        origin_badge = QLabel(f"From Origin: {origin}")
        origin_badge.setObjectName("dhBadge")
        h_row.addWidget(origin_badge)
        cl.addLayout(h_row)

        sub = QLabel(
            "Select any destination country to calculate the cheapest multi-modal route combining flights, "
            "border-crossing train hacks, and London megahub bypasses:"
        )
        sub.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if is_dark else '#64748b'};")
        sub.setWordWrap(True)
        cl.addWidget(sub)

        # Selector Row
        sel_row = QHBoxLayout()
        sel_row.setSpacing(8)
        sel_row.addWidget(QLabel("<b>Destination Country:</b>"))

        self.country_hack_combo = QComboBox()
        self.country_hack_combo.setMinimumWidth(180)
        self.country_hack_combo.blockSignals(True)
        for c in COUNTRY_OPTIONS:
            flag = COUNTRY_FLAGS.get(c, "🌍")
            self.country_hack_combo.addItem(f"{flag} {c}", c)
        c_idx = self.country_hack_combo.findData(self.selected_country)
        if c_idx >= 0:
            self.country_hack_combo.setCurrentIndex(c_idx)
        self.country_hack_combo.blockSignals(False)
        self.country_hack_combo.currentIndexChanged.connect(self.on_hack_country_changed)
        sel_row.addWidget(self.country_hack_combo)

        guide_btn = QPushButton(f"Open Full {self.selected_country} Guide ➔")
        guide_btn.setProperty("class", "secondaryBtn")
        guide_btn.clicked.connect(self.open_selected_country_guide)
        sel_row.addWidget(guide_btn)

        sel_row.addStretch()
        cl.addLayout(sel_row)

        # Route Cards Container
        router = MultiModalRouter(self.pricing_engine)
        routes = router.get_cheapest_route_options(origin, self.selected_country)

        if routes:
            for r in routes:
                rc = QFrame()
                is_best = r.get("is_cheapest", False)
                border_color = "#10b981" if is_best else ("#38bdf8" if r.get("is_fastest") else ("#3b82f6" if is_dark else "#cbd5e1"))
                bg_color = ("#13241b" if is_best else "#1e2230") if is_dark else ("#ecfdf5" if is_best else "#f8fafc")

                rc.setStyleSheet(
                    f"background: {bg_color}; border-radius: 8px; padding: 8px 10px; "
                    f"border: 1.5px solid {border_color};"
                )
                rcl = QVBoxLayout(rc)
                rcl.setContentsMargins(10, 6, 10, 8)
                rcl.setSpacing(5)

                # Header line
                r1 = QHBoxLayout()
                r1.setSpacing(8)

                r_title = QLabel(f"<b>{r['title']}</b>")
                r_title.setStyleSheet(f"font-size: 12px; color: {'#ffffff' if is_dark else '#0f172a'};")
                r1.addWidget(r_title)

                if is_best:
                    b_best = QLabel("🥇 CHEAPEST")
                    b_best.setStyleSheet("background: #059669; color: #ffffff; padding: 2px 6px; border-radius: 4px; font-weight: 700; font-size: 10px;")
                    r1.addWidget(b_best)
                    if r.get("savings_gbp", 0) > 0:
                        b_sav = QLabel(f"SAVE £{r['savings_gbp']}")
                        b_sav.setStyleSheet("background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid #10b981; padding: 2px 5px; border-radius: 4px; font-weight: 700; font-size: 10px;")
                        r1.addWidget(b_sav)

                if r.get("category") == "rail_hack":
                    b_hack = QLabel("🚆 Fly + Train Hack")
                    b_hack.setObjectName("dhBadge")
                    r1.addWidget(b_hack)
                elif r.get("category") == "ground_bypass":
                    b_byp = QLabel("🇬🇧 London Ground Bypass")
                    b_byp.setObjectName("dhBadge")
                    r1.addWidget(b_byp)

                r1.addStretch()

                p_lbl = QLabel(f"Total: £{r['total_price_gbp']}")
                p_lbl.setStyleSheet(f"font-size: 14px; font-weight: 800; color: {'#34d399' if is_best else ('#60cdff' if is_dark else '#0284c7')};")
                r1.addWidget(p_lbl)

                dur_lbl = QLabel(f"⏱️ {r['duration_str']}")
                dur_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#cbd5e1' if is_dark else '#64748b'};")
                r1.addWidget(dur_lbl)

                rcl.addLayout(r1)

                # Legs
                for i, leg in enumerate(r.get("legs", [])):
                    leg_row = QHBoxLayout()
                    leg_row.setSpacing(6)
                    icon = "✈️" if leg.get("mode") == "flight" else ("🚆" if leg.get("mode") == "train" else "🚌")
                    l_txt = QLabel(f"{icon} Leg {i+1}: <b>{leg['from_name']} ➔ {leg['to_name']}</b> ({leg.get('carrier', '')} • £{leg.get('price_gbp', 0)})")
                    l_txt.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
                    leg_row.addWidget(l_txt)
                    leg_row.addStretch()

                    if leg.get("booking_url"):
                        b_btn = QPushButton(leg.get("booking_label") or "Book")
                        b_btn.setFixedHeight(22)
                        b_btn.setProperty("class", "primaryBtn" if is_best else "secondaryBtn")
                        if is_best:
                            b_btn.setStyleSheet("QPushButton { background: #0284c7; color: #ffffff; border: 1px solid #38bdf8; border-radius: 4px; font-size: 10px; font-weight: bold; padding: 1px 7px; } QPushButton:hover { background: #0369a1; }")
                        else:
                            b_btn.setStyleSheet(
                                "QPushButton { background: #24283b; color: #f8fafc; border: 1px solid rgba(255, 255, 255, 0.2); border-radius: 4px; font-size: 10px; font-weight: 600; padding: 1px 7px; } QPushButton:hover { background: #323852; color: #ffffff; border-color: #38bdf8; }"
                                if is_dark else
                                "QPushButton { background: #f1f5f9; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 4px; font-size: 10px; font-weight: 600; padding: 1px 7px; } QPushButton:hover { background: #e2e8f0; color: #0f172a; }"
                            )
                        b_btn.clicked.connect(lambda checked=False, url=leg["booking_url"]: webbrowser.open(url))
                        leg_row.addWidget(b_btn)

                    rcl.addLayout(leg_row)

                if r.get("hack_tip"):
                    tip_lbl = QLabel(f"💡 <b>Intel:</b> {r['hack_tip']}")
                    tip_lbl.setStyleSheet(f"font-size: 10px; color: {'#fbbf24' if is_dark else '#b45309'};")
                    tip_lbl.setWordWrap(True)
                    rcl.addWidget(tip_lbl)

                cl.addWidget(rc)

        return card

    def on_hack_country_changed(self):
        if hasattr(self, "country_hack_combo"):
            self.selected_country = self.country_hack_combo.currentData() or "Slovakia"
            self.render_view()

    def open_selected_country_guide(self):
        is_dark = self.pricing_engine.config.get("theme", "dark") == "dark"
        items = getattr(self.window(), "items", [])
        dlg = CountryFlightsDialog(self.selected_country, self.pricing_engine, items, is_dark=is_dark, parent=self)
        dlg.exec()

