# -*- coding: utf-8 -*-
"""Segmented 5-Tab Matchday Itinerary Dossier Component.
Provides Travel & Flights, Where to Stay, Fan Culture & Safety, Events & Cross-Sport, and Budget.
"""

import webbrowser
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QStackedWidget, QScrollArea, QApplication, QMessageBox,
    QFileDialog
)
from core.calendar_engine import generate_ics_content, format_share_text
from core.pricing_engine import CURRENCIES
from core.city_intel import get_city_intel
from ui.workers import SingleTripLiveScanWorker

class DossierView(QWidget):
    back_requested = pyqtSignal()
    open_budget_requested = pyqtSignal(dict, dict)
    open_matrix_requested = pyqtSignal(dict)
    open_rail_planner_requested = pyqtSignal(str, str)
    open_checkin_requested = pyqtSignal(dict)
    toggle_watchlist_requested = pyqtSignal(str, object)

    def __init__(self, pricing_engine, train_engine, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.train_engine = train_engine
        self.item = None
        self.pricing = None
        self.init_ui()

    def init_ui(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(8)

    def load_item(self, item, is_dark=True):
        self.is_dark = is_dark
        if hasattr(self, "single_worker") and self.single_worker and self.single_worker.isRunning():
            try:
                self.single_worker.scan_completed.disconnect()
                self.single_worker.scan_failed.disconnect()
            except Exception:
                pass

        self.item = item
        self.pricing = self.pricing_engine.get_trip_pricing(item)
        origin = self.pricing.get("origin", "BRS")

        while self.layout.count():
            child = self.layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
            elif child.layout():
                while child.layout().count():
                    sub = child.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

        # 1. Top Nav Toolbar
        top_bar = QHBoxLayout()
        back_btn = QPushButton("← Back to Fixtures")
        back_btn.setProperty("class", "secondaryBtn")
        back_btn.clicked.connect(self.back_requested.emit)
        top_bar.addWidget(back_btn)

        is_watched = self.pricing_engine.is_watched(item.get("id"))
        star_btn = QPushButton("★ Watched" if is_watched else "☆ Add to Watchlist")
        star_btn.setProperty("class", "secondaryBtn")
        star_btn.clicked.connect(lambda: self.toggle_watchlist_requested.emit(item.get("id"), star_btn))
        top_bar.addWidget(star_btn)
        star_btn.hide()

        b_btn = QPushButton("Budget Estimator")
        b_btn.setProperty("class", "secondaryBtn")
        b_btn.clicked.connect(lambda: self.open_budget_requested.emit(self.item, self.pricing))
        top_bar.addWidget(b_btn)

        m_btn = QPushButton("Flight Matrix")
        m_btn.setProperty("class", "secondaryBtn")
        m_btn.clicked.connect(lambda: self.open_matrix_requested.emit(self.item))
        top_bar.addWidget(m_btn)

        top_bar.addStretch()

        flight_gbp = self.pricing.get("flight_gbp")
        all_in_gbp = self.pricing.get("all_in_standing_gbp") or self.pricing.get("total_standing_gbp")
        if flight_gbp is not None:
            tag_text = f"Flights from {self.pricing_engine.format_money(flight_gbp)} rtn • All-in ~{self.pricing_engine.format_money(all_in_gbp)}"
        else:
            ground_gbp = self.pricing.get("ground_standing_gbp") or (
                (self.pricing.get('standing_gbp') or 18) +
                (self.pricing.get('hotel_est_gbp') or 60) +
                (self.pricing.get('transit_est_gbp') or 18) +
                (self.pricing.get('food_beer_est_gbp') or 25)
            )
            tag_text = f"✈️ Flights Unquoted • Tkt+Hotel ~{self.pricing_engine.format_money(ground_gbp)}"
        self.price_tag = QLabel(tag_text)
        self.price_tag.setObjectName("priceTag")
        self.price_tag.setStyleSheet(f"color: {'#6ccb88' if is_dark else '#0f5923'}; font-weight: 700; font-size: 14px;")
        self.price_tag.setCursor(Qt.CursorShape.PointingHandCursor)
        self.price_tag.setToolTip("Click to compare flight booking sites (Google Flights, Skyscanner, Kayak, Momondo & Airlines)")
        self.price_tag.mousePressEvent = lambda e: self.open_price_sources_dialog()
        top_bar.addWidget(self.price_tag)
        self.layout.addLayout(top_bar)

        # 2. Hero Header Card
        hero_card = QFrame()
        hero_card.setProperty("class", "fluentCard")
        hc_l = QVBoxLayout(hero_card)
        hc_l.setContentsMargins(14, 12, 14, 12)
        hc_l.setSpacing(4)

        hh_row = QHBoxLayout()
        badge_color = "#f59e0b" if item.get("status") == "break" else ("#60cdff" if is_dark else "#0067c0")
        lg_lbl = QLabel(f"{item.get('league_name')}")
        lg_lbl.setStyleSheet(f"background-color: {badge_color}22; color: {badge_color}; padding: 3px 8px; border-radius: 5px; font-size: 11px; font-weight: 700;")
        hh_row.addWidget(lg_lbl)

        if item.get("is_double_header"):
            dh_badge = QLabel("Double-Header Itinerary")
            dh_badge.setStyleSheet("background-color: rgba(239, 68, 68, 0.2); color: #ef4444; padding: 3px 8px; border-radius: 5px; font-size: 10px; font-weight: 700;")
            hh_row.addWidget(dh_badge)

        stars_lbl = QLabel("★" * item.get("atmosphere_stars", 4))
        stars_lbl.setStyleSheet("color: #fbbf24; font-size: 12px; letter-spacing: 1px;")
        hh_row.addWidget(stars_lbl)

        hh_row.addStretch()
        hc_l.addLayout(hh_row)

        h_title = QLabel(item.get("title", ""))
        h_title.setStyleSheet(f"font-size: 16px; font-weight: 700; color: {'#ffffff' if is_dark else '#0f172a'}; margin-top: 2px;")
        h_title.setWordWrap(True)
        hc_l.addWidget(h_title)

        h_sub = QLabel(f"<b>{item.get('arena')}</b> • {item.get('city')}, {item.get('country')}  |  {item.get('dates')} • {item.get('pattern', 'Direct')}")
        h_sub.setStyleSheet(f"font-size: 12px; color: {'#a0a0a0' if is_dark else '#666666'};")
        h_sub.setWordWrap(True)
        hc_l.addWidget(h_sub)
        self.layout.addWidget(hero_card)

        # 3. Segmented Sub-Tab Navigator (5 dedicated, focused tabs)
        subtab_bar = QHBoxLayout()
        subtab_bar.setSpacing(6)

        tab_travel = QPushButton("Travel & Flights")
        tab_travel.setProperty("class", "subTab")
        tab_travel.setCheckable(True)
        tab_travel.setChecked(True)

        tab_stay = QPushButton("Where to Stay")
        tab_stay.setProperty("class", "subTab")
        tab_stay.setCheckable(True)

        tab_intel = QPushButton("Fan Culture & Safety")
        tab_intel.setProperty("class", "subTab")
        tab_intel.setCheckable(True)

        tab_events = QPushButton("Events & Cross-Sport")
        tab_events.setProperty("class", "subTab")
        tab_events.setCheckable(True)

        tab_budget = QPushButton("Budget Breakdown")
        tab_budget.setProperty("class", "subTab")
        tab_budget.setCheckable(True)

        tab_city = QPushButton("48H City & Nightlife")
        tab_city.setProperty("class", "subTab")
        tab_city.setCheckable(True)

        tab_companion = QPushButton("Companion & Spas")
        tab_companion.setProperty("class", "subTab")
        tab_companion.setCheckable(True)

        subtab_bar.addWidget(tab_travel)

        # Respect accommodation toggle
        if self.pricing_engine.is_accommodation_enabled():
            subtab_bar.addWidget(tab_stay)
        else:
            tab_stay.hide()

        subtab_bar.addWidget(tab_intel)

        # Respect cross-sport, basketball, and gigs toggles
        if (self.pricing_engine.is_football_stacker_enabled() or 
            self.pricing_engine.is_basketball_stacker_enabled() or 
            self.pricing_engine.is_gigs_enabled()):
            subtab_bar.addWidget(tab_events)
        else:
            tab_events.hide()

        subtab_bar.addWidget(tab_budget)
        subtab_bar.addWidget(tab_city)
        subtab_bar.addWidget(tab_companion)
        subtab_bar.addStretch()
        self.layout.addLayout(subtab_bar)

        # 4. Scrollable Content Area with Dossier Stack
        detail_scroll = QScrollArea()
        detail_scroll.setWidgetResizable(True)
        from ui.smooth_scroll import setup_fast_scrolling
        setup_fast_scrolling(detail_scroll, base_step=75)
        scroll_content = QWidget()
        sc_layout = QVBoxLayout(scroll_content)
        sc_layout.setContentsMargins(0, 0, 4, 0)
        sc_layout.setSpacing(8)

        dossier_stack = QStackedWidget()

        # ================= PAGE 0: Travel & Flights =================
        page_travel = QWidget()
        pt_layout = QVBoxLayout(page_travel)
        pt_layout.setContentsMargins(0, 0, 0, 0)
        pt_layout.setSpacing(8)

        # Flight Schedule & Duration Customizer Card
        sched_card = QFrame()
        sched_card.setProperty("class", "fluentCard")
        scl = QVBoxLayout(sched_card)
        scl.setSpacing(6)

        scl_title = QLabel("<b>Flight Schedule & Duration Flexibility:</b>")
        scl_title.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        scl.addWidget(scl_title)

        self.flight_opts = self.pricing_engine.get_flight_extension_options(item)
        self.active_extension_opt = self.flight_opts[0]

        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)
        self.sched_btns = []
        for opt in self.flight_opts:
            s_btn = QPushButton(opt["short_label"])
            s_btn.setProperty("class", "subTab")
            s_btn.setCheckable(True)
            if opt["key"] == "standard":
                s_btn.setChecked(True)
            s_btn.clicked.connect(lambda _, o=opt: self.set_flight_schedule(o, is_dark))
            btn_row.addWidget(s_btn)
            self.sched_btns.append((s_btn, opt))
        btn_row.addStretch()
        scl.addLayout(btn_row)

        self.sched_desc_lbl = QLabel(f"Active Window: <b>{self.active_extension_opt['dates_display']}</b> ({self.active_extension_opt['nights']} Nights) — <i>{self.active_extension_opt['description']}</i>")
        self.sched_desc_lbl.setStyleSheet(f"font-size: 11px; color: {'#cccccc' if is_dark else '#333333'};")
        self.sched_desc_lbl.setWordWrap(True)
        scl.addWidget(self.sched_desc_lbl)

        # Midweek / Weekday bonus highlight
        self.weekday_alert_box = QFrame()
        self.weekday_alert_box.setProperty("class", "infoBarBreak")
        wal = QHBoxLayout(self.weekday_alert_box)
        wal.setContentsMargins(8, 6, 8, 6)
        wal.setSpacing(6)
        self.wal_icon = QLabel("")
        self.wal_icon.setStyleSheet("font-size: 14px; background: transparent;")
        wal.addWidget(self.wal_icon)
        self.wal_text = QLabel("")
        self.wal_text.setStyleSheet("font-size: 11px; font-weight: 600; color: #f59e0b;")
        self.wal_text.setWordWrap(True)
        wal.addWidget(self.wal_text, 1)
        scl.addWidget(self.weekday_alert_box)

        bonus_game = item.get("weekday_bonus_game")
        if bonus_game:
            self.wal_text.setText(f"<b>Weekday Match Opportunity:</b> {bonus_game}")
            self.weekday_alert_box.show()
        else:
            self.weekday_alert_box.hide()

        pt_layout.addWidget(sched_card)

        # Flight Details
        fc_card = QFrame()
        fc_card.setProperty("class", "fluentCard")
        fcl = QVBoxLayout(fc_card)
        fcl.setSpacing(6)

        fc_title = QLabel(f"<b>Direct Flights ({origin} ➔ {self.pricing['out_airport']}):</b>")
        fc_title.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        fcl.addWidget(fc_title)

        if self.pricing.get('flight_gbp') is not None:
            raw_src = self.pricing.get('source') or ('Amadeus GDS' if self.pricing.get('is_api') else 'Live Google Flights')
            fare_line = (
                f"• <b>Fare Estimate:</b> From {self.pricing_engine.format_money(self.pricing['flight_gbp'])} return "
                f"<span style='color: {'#38bdf8' if is_dark else '#0284c7'}; font-weight: bold;'>[Source: {raw_src}]</span>"
            )
            if self.pricing.get('updated_at'):
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(self.pricing['updated_at'])
                    fare_line += f" <span style='font-size: 10.5px; color: #94a3b8;'>• Verified {dt.strftime('%d %b %H:%M')}</span>"
                except Exception:
                    pass
        else:
            fare_line = "• <b>Fare:</b> <span style='color: #94a3b8;'>Unquoted (No live API or webscrape quote cached)</span> • <i>Click Compare Flight Portals below</i>"
        f_detail = QLabel(f"• <b>Airline & Schedule:</b> {item.get('flights', '')} ({self.pricing.get('flight_time', '')})\n{fare_line}")
        f_detail.setWordWrap(True)
        f_detail.setStyleSheet(f"font-size: 12px; color: {'#ffffff' if is_dark else '#1b1b1b'};")
        fcl.addWidget(f_detail)

        leg_row = QHBoxLayout()
        out_btn_txt = f"Outbound: {origin}➔{self.pricing['out_airport']}"
        if self.pricing.get("out_price"):
            out_btn_txt += f" ({self.pricing_engine.format_money(self.pricing['out_price'])})"
        self.out_btn = QPushButton(out_btn_txt)
        self.out_btn.setProperty("class", "secondaryBtn")
        self.out_btn.clicked.connect(lambda: webbrowser.open(self.pricing["out_url"]))
        leg_row.addWidget(self.out_btn)

        ret_btn_txt = f"Return: {self.pricing['ret_airport']}➔{origin}"
        if self.pricing.get("ret_price"):
            ret_btn_txt += f" ({self.pricing_engine.format_money(self.pricing['ret_price'])})"
        self.ret_btn = QPushButton(ret_btn_txt)
        self.ret_btn.setProperty("class", "secondaryBtn")
        self.ret_btn.clicked.connect(lambda: webbrowser.open(self.pricing["ret_url"]))
        leg_row.addWidget(self.ret_btn)

        self.live_sync_btn = QPushButton("Check Live Fares")
        self.live_sync_btn.setProperty("class", "secondaryBtn")
        self.live_sync_btn.setToolTip("Query Google Flights in real time for live weekend seats and pricing")
        self.live_sync_btn.clicked.connect(self.on_check_live_fares_clicked)
        leg_row.addWidget(self.live_sync_btn)

        self.f_detail = f_detail
        self.h_sub = h_sub
        leg_row.addStretch()
        fcl.addLayout(leg_row)
        pt_layout.addWidget(fc_card)

        # Portals Card
        portal_card = QFrame()
        portal_card.setProperty("class", "fluentCard")
        pcl = QVBoxLayout(portal_card)
        pcl.setSpacing(6)

        portals_header = QLabel(f"<b>Compare Fares on Major Flight Sites ({origin} ➔ {self.pricing['out_airport']}):</b>")
        portals_header.setStyleSheet(f"font-size: 12px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        pcl.addWidget(portals_header)

        p_row = QHBoxLayout()
        p_row.setSpacing(6)
        portal_urls = self.pricing.get("portal_urls", {})

        sky_btn = QPushButton("Skyscanner")
        sky_btn.setProperty("class", "primaryBtn")
        sky_btn.clicked.connect(lambda _, u=portal_urls.get("skyscanner"): webbrowser.open(u))
        p_row.addWidget(sky_btn)

        gf_btn = QPushButton("Google Flights")
        gf_btn.setProperty("class", "secondaryBtn")
        gf_btn.clicked.connect(lambda _, u=portal_urls.get("google"): webbrowser.open(u))
        p_row.addWidget(gf_btn)

        kyk_btn = QPushButton("Kayak")
        kyk_btn.setProperty("class", "secondaryBtn")
        kyk_btn.clicked.connect(lambda _, u=portal_urls.get("kayak"): webbrowser.open(u))
        p_row.addWidget(kyk_btn)

        if portal_urls.get("momondo"):
            mom_btn = QPushButton("Momondo")
            mom_btn.setProperty("class", "secondaryBtn")
            mom_btn.clicked.connect(lambda _, u=portal_urls.get("momondo"): webbrowser.open(u))
            p_row.addWidget(mom_btn)

        flight_text = (item.get("flights", "") + " " + self.pricing.get("flight_time", "")).lower()
        if "ryanair" in flight_text:
            ry_btn = QPushButton("Ryanair Direct")
            ry_btn.setProperty("class", "secondaryBtn")
            ry_btn.clicked.connect(lambda _, u=portal_urls.get("ryanair"): webbrowser.open(u))
            p_row.addWidget(ry_btn)
        elif "easyjet" in flight_text:
            ej_btn = QPushButton("easyJet Direct")
            ej_btn.setProperty("class", "secondaryBtn")
            ej_btn.clicked.connect(lambda _, u=portal_urls.get("easyjet"): webbrowser.open(u))
            p_row.addWidget(ej_btn)

        all_sites_btn = QPushButton("Compare All Sites ➔")
        all_sites_btn.setProperty("class", "secondaryBtn")
        all_sites_btn.setToolTip("Open full price source comparison across Google Flights, Skyscanner, Kayak, Momondo & Airlines")
        all_sites_btn.clicked.connect(lambda: self.open_price_sources_dialog())
        p_row.addWidget(all_sites_btn)

        p_row.addStretch()
        pcl.addLayout(p_row)
        pt_layout.addWidget(portal_card)

        # Transit to Arena
        transit_card = QFrame()
        transit_card.setProperty("class", "fluentCard")
        tcl = QVBoxLayout(transit_card)
        tcl.setSpacing(4)
        tcl_title = QLabel("<b>Getting from Airport to Arena:</b>")
        tcl_title.setStyleSheet(f"font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        tcl.addWidget(tcl_title)
        transit_desc = QLabel(f"• <b>Airport Transit Route:</b> {item.get('transit', 'Direct rapid transit / express trains connecting airport to city center and arena.')}")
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
                tb_title = QLabel(f"INTER-CITY RAIL CONNECTION: {tr['city_a']} ↔ {tr['city_b']}")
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
                t_book_btn = QPushButton(f"Book Official Train ({tr['operator'].split('/')[0].strip()})")
                t_book_btn.setProperty("class", "primaryBtn")
                t_book_btn.clicked.connect(lambda _, u=tr['booking_url']: webbrowser.open(u))
                t_action_row.addWidget(t_book_btn)

                t_plan_btn = QPushButton("Open in Rail Planner")
                t_plan_btn.setProperty("class", "secondaryBtn")
                t_plan_btn.clicked.connect(lambda _, ca=tr['city_a'], cb=tr['city_b']: self.open_rail_planner_requested.emit(ca, cb))
                t_action_row.addWidget(t_plan_btn)
                t_action_row.addStretch()
                tb_l.addLayout(t_action_row)
                pt_layout.addWidget(t_box)

        pt_layout.addStretch()
        dossier_stack.addWidget(page_travel)

        # ================= PAGE 1: Where to Stay =================
        page_stay = QWidget()
        ps_layout = QVBoxLayout(page_stay)
        ps_layout.setContentsMargins(0, 0, 0, 0)
        ps_layout.setSpacing(8)

        accom_card = QFrame()
        accom_card.setProperty("class", "fluentCard")
        acl = QVBoxLayout(accom_card)
        acl.setSpacing(6)

        accom_data = self.pricing.get("accommodation") or self.pricing_engine.get_accommodation_data(item)
        nights_count = self.pricing.get("nights", 2)
        is_live_hotel = accom_data.get("is_live", False)

        title_row = QHBoxLayout()
        self.accom_title = QLabel(f"<b>Groundhopper Accommodation & Stays ({nights_count} Nights):</b>")
        self.accom_title.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        title_row.addWidget(self.accom_title)

        if is_live_hotel:
            hotel_badge = QLabel("🟢 Live Booking.com Rates")
            hotel_badge.setStyleSheet("background: rgba(34, 197, 94, 0.18); color: #22c55e; font-weight: bold; padding: 2px 6px; border-radius: 4px; font-size: 10px; border: 1px solid rgba(34,197,94,0.4);")
            hotel_badge.setToolTip("Real-time room rates and availability fetched via Booking.com RapidAPI")
        else:
            hotel_badge = QLabel("🟡 Curated Baseline Stays")
            hotel_badge.setStyleSheet("background: rgba(245, 158, 11, 0.15); color: #f59e0b; font-weight: 600; padding: 2px 6px; border-radius: 4px; font-size: 10px; border: 1px solid rgba(245,158,11,0.3);")
            hotel_badge.setToolTip("Calibrated matchday accommodation estimates. Add RapidAPI key in Settings for live room rates.")
        title_row.addWidget(hotel_badge)
        title_row.addStretch()
        acl.addLayout(title_row)

        dist_lbl = QLabel(f"• <b>Recommended Base:</b> {accom_data.get('district', 'City Center')} — <i>{accom_data.get('vibe', '')}</i>")
        dist_lbl.setWordWrap(True)
        dist_lbl.setStyleSheet(f"font-size: 12px; color: {'#e0e0e0' if is_dark else '#222222'};")
        acl.addWidget(dist_lbl)

        # 3 Curated stay options
        for opt_hotel in accom_data.get("options", []):
            h_row = QHBoxLayout()
            h_row.setSpacing(6)
            tier_badge = QLabel(f"{opt_hotel.get('tier', 'Hotel')}")
            tier_badge.setStyleSheet(f"background-color: {'#33333f' if is_dark else '#e2e8f0'}; color: {'#60cdff' if is_dark else '#0067c0'}; font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 4px;")
            h_row.addWidget(tier_badge)

            h_info = QLabel(f"<b>{opt_hotel.get('name')}</b> (~{self.pricing_engine.format_money(opt_hotel.get('est_gbp', 60))}/n) — <span style='color: {'#a0a0a0' if is_dark else '#666666'};'>{opt_hotel.get('highlight', '')}</span>")
            h_info.setWordWrap(True)
            h_info.setStyleSheet(f"font-size: 11px; color: {'#ffffff' if is_dark else '#111111'};")
            h_row.addWidget(h_info, 1)

            opt_b_url = opt_hotel.get("booking_url")
            if opt_b_url and is_live_hotel:
                b_hotel_btn = QPushButton("Book Room ➔")
                b_hotel_btn.setFixedHeight(22)
                b_hotel_btn.setStyleSheet("font-size: 10px; padding: 1px 6px; background: #003580; color: #ffffff; border-radius: 3px;")
                b_hotel_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                b_hotel_btn.clicked.connect(lambda _, u=opt_b_url: webbrowser.open(u))
                h_row.addWidget(b_hotel_btn)

            acl.addLayout(h_row)

        # 1-Click Search Buttons with exact dates
        h_btn_row = QHBoxLayout()
        h_btn_row.setSpacing(6)
        hotel_urls = self.pricing.get("hotel_urls", {})

        self.book_btn = QPushButton(f"Search Booking.com ({hotel_urls.get('city', 'City')} • {nights_count}N)")
        self.book_btn.setStyleSheet("background-color: #003580; color: #ffffff; font-weight: 600; font-size: 11px; padding: 5px 10px; border-radius: 4px;")
        self.book_btn.clicked.connect(lambda: webbrowser.open(self.pricing.get("hotel_urls", {}).get("booking", "")))
        h_btn_row.addWidget(self.book_btn)

        self.ghotel_btn = QPushButton("Google Hotels")
        self.ghotel_btn.setProperty("class", "secondaryBtn")
        self.ghotel_btn.clicked.connect(lambda: webbrowser.open(self.pricing.get("hotel_urls", {}).get("google_hotels", "")))
        h_btn_row.addWidget(self.ghotel_btn)

        self.kayak_hotel_btn = QPushButton("Kayak Hotels")
        self.kayak_hotel_btn.setProperty("class", "secondaryBtn")
        self.kayak_hotel_btn.clicked.connect(lambda: webbrowser.open(self.pricing.get("hotel_urls", {}).get("kayak_hotels", "")))
        h_btn_row.addWidget(self.kayak_hotel_btn)

        h_btn_row.addStretch()
        acl.addLayout(h_btn_row)
        ps_layout.addWidget(accom_card)

        # Neighborhood Lodging Tips Card
        if item.get("hotel_tips"):
            tip_card = QFrame()
            tip_card.setProperty("class", "fluentCard")
            t_l = QVBoxLayout(tip_card)
            t_l.setSpacing(4)
            t_title = QLabel("<b>Lodging & Neighborhood Tips:</b>")
            t_title.setStyleSheet(f"font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'}; font-size: 12px;")
            t_l.addWidget(t_title)
            t_desc = QLabel(f"• {item.get('hotel_tips')}")
            t_desc.setWordWrap(True)
            t_desc.setStyleSheet(f"font-size: 12px; color: {'#e0e0e0' if is_dark else '#333333'};")
            t_l.addWidget(t_desc)
            ps_layout.addWidget(tip_card)

        ps_layout.addStretch()
        dossier_stack.addWidget(page_stay)

        # ================= PAGE 2: Fan Culture & Safety =================
        page_intel = QWidget()
        pi_layout = QVBoxLayout(page_intel)
        pi_layout.setContentsMargins(0, 0, 0, 0)
        pi_layout.setSpacing(8)

        sec_gh = QFrame()
        sec_gh.setProperty("class", "fluentCard")
        sgh_l = QVBoxLayout(sec_gh)
        sgh_l.setSpacing(6)
        sgh_title = QLabel("<b>Groundhopper Fan Culture & Matchday Intelligence:</b>")
        sgh_title.setStyleSheet(f"font-weight: 700; color: {'#ffc83b' if is_dark else '#835300'}; font-size: 13px;")
        sgh_l.addWidget(sgh_title)

        sgh_l.addWidget(QLabel(f"• <b>Terrace / Standing Wall:</b> {item.get('terrace_stand_name', 'Fan Curve')}"))
        pubs_str = ", ".join(item.get("fan_pubs", ["Arena Biergarten"]))
        pubs_lbl = QLabel(f"• <b>Pre-Game Fan Pubs & Breweries:</b> {pubs_str}")
        pubs_lbl.setWordWrap(True)
        sgh_l.addWidget(pubs_lbl)

        sgh_l.addWidget(QLabel(f"• <b>Pint & Concession Index:</b> {item.get('beer_price', '€5.00')} • {item.get('food_item', 'Arena Snack')}"))
        etiq_lbl = QLabel(f"• <b>Payment & Cup Etiquette:</b> {item.get('cash_card_etiquette', 'Card accepted.')}")
        etiq_lbl.setWordWrap(True)
        sgh_l.addWidget(etiq_lbl)

        t_rel = QLabel(f"• <b>Ticket Sales Window:</b> {item.get('ticket_release_rule', 'Opens 2-3 weeks before face-off')}")
        t_rel.setWordWrap(True)
        sgh_l.addWidget(t_rel)

        pi_layout.addWidget(sec_gh)

        # Section Safety & Jersey Etiquette Card (if enabled)
        if self.pricing_engine.is_jersey_safety_enabled():
            safety_data = self.pricing.get("jersey_safety") or self.pricing_engine.get_jersey_safety_info(item)
            safety_card = QFrame()
            safety_card.setProperty("class", "fluentCard")
            scl = QVBoxLayout(safety_card)
            scl.setSpacing(6)

            scl_title = QLabel("<b>Section Safety & 'Can I Wear My Jersey?' Guide:</b>")
            scl_title.setStyleSheet(f"font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'}; font-size: 13px;")
            scl.addWidget(scl_title)

            badge_row = QHBoxLayout()
            badge_row.setSpacing(6)
            s_badge = QLabel(safety_data.get("badge", "Neutral Friendly").replace("🟢 ", "").replace("🟡 ", "").replace("🔴 ", ""))
            s_badge.setStyleSheet(f"background-color: {safety_data.get('bg', 'rgba(34, 197, 94, 0.15)')}; color: {safety_data.get('color', '#22c55e')}; font-weight: 800; font-size: 12px; padding: 4px 10px; border-radius: 5px;")
            badge_row.addWidget(s_badge)
            badge_row.addStretch()
            scl.addLayout(badge_row)

            s_guide = QLabel(
                f"• <b>Terrace Etiquette & Wear Guidance:</b> {safety_data.get('guidance')}\n"
                f"• <b>Away Fans:</b> Dedicated segregated entrance & guest enclosure provided for visiting club supporters.\n"
                f"• <b>Ultras Camera Rule:</b> Never point smartphone cameras directly into the faces of terrace capos, drum leaders, or pyro users."
            )
            s_guide.setWordWrap(True)
            s_guide.setStyleSheet(f"font-size: 12px; color: {'#e0e0e0' if is_dark else '#222222'};")
            scl.addWidget(s_guide)

            pi_layout.addWidget(safety_card)

        pi_layout.addStretch()
        dossier_stack.addWidget(page_intel)

        # ================= PAGE 3: Events & Cross-Sport =================
        page_events = QWidget()
        pe_layout = QVBoxLayout(page_events)
        pe_layout.setContentsMargins(0, 0, 0, 0)
        pe_layout.setSpacing(8)

        events_added = 0

        # Cross-Sport Football + Hockey Stacker Card (if available & enabled)
        if self.pricing_engine.is_football_stacker_enabled():
            fb = item.get("football_double_header")
            if fb:
                fb_card = QFrame()
                fb_card.setProperty("class", "fluentCard")
                fbl = QVBoxLayout(fb_card)
                fbl.setSpacing(6)

                fb_title = QLabel("<b>Saturday Cross-Sport Stacker (Football + Ice Hockey):</b>")
                fb_title.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
                fbl.addWidget(fb_title)

                feas = fb.get("feasibility", "Feasible").replace("🟢 ", "").replace("🟡 ", "").replace("🔴 ", "")
                f_desc = QLabel(
                    f"• <b>Football Fixture:</b> {fb.get('match')}\n"
                    f"• <b>Stadium:</b> {fb.get('stadium')}\n"
                    f"• <b>Kickoff Timetable:</b> {fb.get('kickoff')} (ends ~{fb.get('match_end')}) ➔ Hockey Faceoff: {fb.get('hockey_faceoff')}\n"
                    f"• <b>Public Transit Transfer:</b> {fb.get('transfer_route')}\n"
                    f"• <b>Schedule Buffer:</b> {feas}\n"
                    f"• <b>Ticket Accessibility:</b> {fb.get('ticket_tip')}"
                )
                f_desc.setWordWrap(True)
                f_desc.setStyleSheet(f"font-size: 12px; color: {'#ffffff' if is_dark else '#222222'};")
                fbl.addWidget(f_desc)
                pe_layout.addWidget(fb_card)
                events_added += 1

        # Cross-Sport Basketball + Hockey Stacker Card (if available & enabled)
        if self.pricing_engine.is_basketball_stacker_enabled():
            bb = item.get("basketball_double_header")
            if bb:
                bb_card = QFrame()
                bb_card.setProperty("class", "fluentCard")
                bbl = QVBoxLayout(bb_card)
                bbl.setSpacing(6)

                bb_title = QLabel("<b>EuroLeague Basketball Double-Header (Co-Tenant Stacker):</b>")
                bb_title.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#fb923c' if is_dark else '#c2410c'};")
                bbl.addWidget(bb_title)

                feas = bb.get("feasibility", "Feasible").replace("🟢 ", "").replace("🟡 ", "").replace("🔴 ", "")
                b_desc = QLabel(
                    f"• <b>Basketball Match:</b> {bb.get('match')}\n"
                    f"• <b>Arena:</b> {bb.get('stadium')}\n"
                    f"• <b>Tip-Off Timetable:</b> {bb.get('kickoff')} ➔ Hockey Faceoff: {bb.get('hockey_faceoff')}\n"
                    f"• <b>Transit Transfer:</b> {bb.get('transfer_route')}\n"
                    f"• <b>Schedule Buffer:</b> {feas}\n"
                    f"• <b>Ticket Accessibility:</b> {bb.get('ticket_tip')}"
                )
                b_desc.setWordWrap(True)
                b_desc.setStyleSheet(f"font-size: 12px; color: {'#ffffff' if is_dark else '#222222'};")
                bbl.addWidget(b_desc)
                pe_layout.addWidget(bb_card)
                events_added += 1

        # Gigs, Live Music & City Events Card (if enabled)
        if self.pricing_engine.is_gigs_enabled():
            gig_data = self.pricing.get("gig_and_event") or self.pricing_engine.get_gig_and_event_info(item)
            if gig_data:
                gig_card = QFrame()
                gig_card.setProperty("class", "fluentCard")
                gcl = QVBoxLayout(gig_card)
                gcl.setSpacing(6)

                dest_name = self.pricing.get("out_airport", "City")
                g_title = QLabel(f"<b>Live Music, Iconic Gigs & City Events ({dest_name}):</b>")
                g_title.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#c084fc' if is_dark else '#7e22ce'};")
                gcl.addWidget(g_title)

                if gig_data.get("city_event"):
                    ev_lbl = QLabel(f"<b>Featured City Event:</b> {gig_data.get('city_event')}")
                    ev_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#fbbf24' if is_dark else '#b45309'};")
                    ev_lbl.setWordWrap(True)
                    gcl.addWidget(ev_lbl)

                for v in gig_data.get("venues", []):
                    v_lbl = QLabel(f"• <b>{v.get('name')}:</b> <span style='color: {'#a0a0a0' if is_dark else '#666666'};'>{v.get('vibe')}</span>")
                    v_lbl.setWordWrap(True)
                    v_lbl.setStyleSheet(f"font-size: 11px; color: {'#ffffff' if is_dark else '#111111'};")
                    gcl.addWidget(v_lbl)

                # 1-Click Search Buttons
                g_act_row = QHBoxLayout()
                g_act_row.setSpacing(6)
                p_urls = gig_data.get("portal_urls", {})

                bit_btn = QPushButton("Bandsintown Live Gigs")
                bit_btn.setStyleSheet("background-color: #00b4b3; color: #ffffff; font-weight: 600; font-size: 11px; padding: 4px 10px; border-radius: 4px;")
                bit_btn.clicked.connect(lambda _, u=p_urls.get("bandsintown"): webbrowser.open(u))
                g_act_row.addWidget(bit_btn)

                sk_btn = QPushButton("Songkick Gigs")
                sk_btn.setProperty("class", "secondaryBtn")
                sk_btn.clicked.connect(lambda _, u=p_urls.get("songkick"): webbrowser.open(u))
                g_act_row.addWidget(sk_btn)

                ev_btn = QPushButton("Eventim Concerts")
                ev_btn.setProperty("class", "secondaryBtn")
                ev_btn.clicked.connect(lambda _, u=p_urls.get("eventim"): webbrowser.open(u))
                g_act_row.addWidget(ev_btn)

                g_act_row.addStretch()
                gcl.addLayout(g_act_row)
                pe_layout.addWidget(gig_card)
                events_added += 1

        if events_added == 0:
            pure_card = QFrame()
            pure_card.setProperty("class", "fluentCard")
            pcl = QVBoxLayout(pure_card)
            pcl.setSpacing(6)
            pcl_title = QLabel("<b>100% Pure Hockey Weekend:</b>")
            pcl_title.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
            pcl.addWidget(pcl_title)
            pcl_desc = QLabel("No conflicting football fixtures or touring gig schedules have been stacked for this trip. A pure, uninterrupted European hockey away day!")
            pcl_desc.setWordWrap(True)
            pcl_desc.setStyleSheet(f"font-size: 12px; color: {'#cccccc' if is_dark else '#333333'};")
            pcl.addWidget(pcl_desc)
            pe_layout.addWidget(pure_card)

        pe_layout.addStretch()
        dossier_stack.addWidget(page_events)

        # ================= PAGE 4: Budget Breakdown =================
        page_budget = QWidget()
        pb_layout = QVBoxLayout(page_budget)
        pb_layout.setContentsMargins(0, 0, 0, 0)
        pb_layout.setSpacing(8)

        p_box = QFrame()
        p_box.setProperty("class", "infoBarSuccess")
        pbl = QVBoxLayout(p_box)
        pbl.setSpacing(6)
        pb_title = QLabel(f"Total Weekend Cost Breakdown ({origin}):")
        pb_title.setStyleSheet(f"font-weight: 700; color: {'#6ccb88' if is_dark else '#0f5923'}; font-size: 13px;")
        pbl.addWidget(pb_title)

        f_line = QLabel(f"• <b>Flights ({origin} ➔ {self.pricing['out_airport']}):</b> {self.pricing_engine.format_money(self.pricing['flight_gbp'])} ({self.pricing['flight_time']})")
        f_line.setWordWrap(True)
        pbl.addWidget(f_line)

        if self.pricing.get("cabin_bag_gbp", 0) > 0:
            cb_line = QLabel(f"• <b>Overhead Trolley Bag:</b> +{self.pricing_engine.format_money(self.pricing['cabin_bag_gbp'])}")
            pbl.addWidget(cb_line)

        t_line = QLabel(f"• <b>Match Ticket:</b> Standing ~{self.pricing_engine.format_money(self.pricing['standing_gbp'])} ({self.pricing['standing_local']}) | Seated ~{self.pricing_engine.format_money(self.pricing['seated_gbp'])} ({self.pricing['seated_local']})")
        pbl.addWidget(t_line)

        self.h_budget_line = QLabel(f"• <b>Estimated {self.pricing.get('nights', 2)}-Night Hotel:</b> ~{self.pricing_engine.format_money(self.pricing.get('hotel_est_gbp', 120))}")
        h_line = self.h_budget_line
        pbl.addWidget(h_line)

        b_line = QLabel(f"• <b>Local Transit & Pint Index:</b> Transit ~{self.pricing_engine.format_money(item.get('transit_est_gbp', 18))} | Pint: {item.get('beer_price', '€5.00')}")
        pbl.addWidget(b_line)

        if self.pricing.get('all_in_standing_gbp') is not None:
            tot_all_in = QLabel(f"• <b>Total All-In Weekend Estimate:</b> <b>{self.pricing_engine.format_money(self.pricing['all_in_standing_gbp'])}</b> (Standing) to <b>{self.pricing_engine.format_money(self.pricing['all_in_seated_gbp'])}</b> (Seated)")
        else:
            ground_gbp = self.pricing.get("ground_standing_gbp") or (
                (self.pricing.get('standing_gbp') or 18) +
                (self.pricing.get('hotel_est_gbp') or 60) +
                (self.pricing.get('transit_est_gbp') or 18) +
                (self.pricing.get('food_beer_est_gbp') or 25)
            )
            tot_all_in = QLabel(f"• <b>Ground Package:</b> <b>{self.pricing_engine.format_money(ground_gbp)}</b> (Standing) + <i>Flights Unquoted (Check Live)</i>")
        tot_all_in.setStyleSheet(f"font-size: 13px; color: {'#6ccb88' if is_dark else '#0f5923'}; font-weight: 700; padding-top: 4px;")
        pbl.addWidget(tot_all_in)

        comparisons = self.pricing_engine.get_origin_comparisons(item)
        comp_str = " | ".join(f"{h}: {self.pricing_engine.format_money(c['flight_gbp'])}" for h, c in comparisons.items())
        comp_lbl = QLabel(f"<b>Compare Other UK Departure Airports:</b> {comp_str}")
        comp_lbl.setStyleSheet("font-size: 11px; color: #888888; font-style: italic;")
        pbl.addWidget(comp_lbl)
        pb_layout.addWidget(p_box)

        b_act_row = QHBoxLayout()
        launch_customizer_btn = QPushButton("Open Interactive Budget Estimator")
        launch_customizer_btn.setProperty("class", "primaryBtn")
        launch_customizer_btn.clicked.connect(lambda: self.open_budget_requested.emit(self.item, self.pricing))
        b_act_row.addWidget(launch_customizer_btn)

        launch_matrix_btn = QPushButton("Open Multi-Airport Flight Matrix")
        launch_matrix_btn.setProperty("class", "secondaryBtn")
        launch_matrix_btn.clicked.connect(lambda: self.open_matrix_requested.emit(self.item))
        b_act_row.addWidget(launch_matrix_btn)
        b_act_row.addStretch()
        pb_layout.addLayout(b_act_row)

        pb_layout.addStretch()
        dossier_stack.addWidget(page_budget)

        # ================= PAGE 5: 48H City & Nightlife =================
        page_city = QWidget()
        pc_layout = QVBoxLayout(page_city)
        pc_layout.setContentsMargins(0, 0, 0, 0)
        pc_layout.setSpacing(8)

        intel = get_city_intel(item)
        city_name = intel.get("city", item.get("city", "Europe"))

        # Card 1: 48-Hour City Break Guide
        cbreak_card = QFrame()
        cbreak_card.setProperty("class", "fluentCard")
        cbl = QVBoxLayout(cbreak_card)
        cbl.setSpacing(8)

        cb_head = QLabel(f"<b>48-Hour City Break Guide: {city_name}</b>")
        cb_head.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        cbl.addWidget(cb_head)

        cb_tag = QLabel(f"<i>{intel.get('tagline', '')}</i>")
        cb_tag.setStyleSheet(f"font-size: 12px; color: {'#94a3b8' if is_dark else '#475569'}; margin-bottom: 4px;")
        cb_tag.setWordWrap(True)
        cbl.addWidget(cb_tag)

        # Walkable Neighborhoods
        nh_title = QLabel("<b>Walkable Neighborhood Vibes:</b>")
        nh_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#f59e0b' if is_dark else '#d97706'}; text-transform: uppercase; letter-spacing: 0.5px;")
        cbl.addWidget(nh_title)

        for nh in intel.get("neighborhoods", []):
            nh_box = QLabel(f"• <b>{nh.get('name')}:</b> {nh.get('vibe')}<br>&nbsp;&nbsp;<i>Local Tip:</i> {nh.get('tip')}")
            nh_box.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'}; line-height: 1.4;")
            nh_box.setWordWrap(True)
            cbl.addWidget(nh_box)

        # Specialty Coffee & Bakeries
        cf_title = QLabel("<b>Specialty Coffee & Artisan Bakeries:</b>")
        cf_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#f59e0b' if is_dark else '#d97706'}; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 4px;")
        cbl.addWidget(cf_title)

        for cf in intel.get("coffee_bakeries", []):
            cf_box = QLabel(f"• <b>{cf.get('name')}</b> ({cf.get('type')}): {cf.get('highlight')}")
            cf_box.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
            cf_box.setWordWrap(True)
            cbl.addWidget(cf_box)

        # Must-See vs Skip Tourist Traps
        sights = intel.get("sights_vs_traps", {})
        if sights:
            trap_box = QFrame()
            trap_box.setProperty("class", "infoBarBreak")
            tbl = QVBoxLayout(trap_box)
            tbl.setContentsMargins(10, 8, 10, 8)
            tbl.setSpacing(4)

            must_lbl = QLabel(f"<b>Must-See Local Gem:</b> {sights.get('must_do', '')}")
            must_lbl.setStyleSheet(f"font-size: 11px; color: {'#6ccb88' if is_dark else '#0f5923'};")
            must_lbl.setWordWrap(True)
            tbl.addWidget(must_lbl)

            skip_lbl = QLabel(f"<b>Tourist Trap to Skip:</b> {sights.get('skip_trap', '')}")
            skip_lbl.setStyleSheet(f"font-size: 11px; color: {'#f87171' if is_dark else '#dc2626'};")
            skip_lbl.setWordWrap(True)
            tbl.addWidget(skip_lbl)

            cbl.addWidget(trap_box)

        pc_layout.addWidget(cbreak_card)

        # Card 2: Nightlife, Speakeasies & Late-Night Food
        night_card = QFrame()
        night_card.setProperty("class", "fluentCard")
        ncl = QVBoxLayout(night_card)
        ncl.setSpacing(8)

        nl_head = QLabel(f"<b>Nightlife, Speakeasies & Craft Bars: {city_name}</b>")
        nl_head.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        ncl.addWidget(nl_head)

        for bar in intel.get("nightlife", []):
            bar_box = QLabel(f"• <b>{bar.get('name')}</b> ({bar.get('type')}): {bar.get('vibe')}")
            bar_box.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
            bar_box.setWordWrap(True)
            ncl.addWidget(bar_box)

        # Late-Night Eats
        late_eats = intel.get("late_night_food", [])
        if late_eats:
            le_title = QLabel("<b>Late-Night Eats (Past Midnight):</b>")
            le_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#f59e0b' if is_dark else '#d97706'}; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 4px;")
            ncl.addWidget(le_title)

            for food in late_eats:
                f_box = QLabel(f"• <b>{food.get('name')}</b> ({food.get('hours')}): {food.get('item')}")
                f_box.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
                f_box.setWordWrap(True)
                ncl.addWidget(f_box)

        pc_layout.addWidget(night_card)
        pc_layout.addStretch()
        dossier_stack.addWidget(page_city)

        # ================= PAGE 6: Non-Sport Travel Companion =================
        page_companion = QWidget()
        pcomp_layout = QVBoxLayout(page_companion)
        pcomp_layout.setContentsMargins(0, 0, 0, 0)
        pcomp_layout.setSpacing(8)

        comp_intel = intel.get("companion_guide", {})

        comp_card = QFrame()
        comp_card.setProperty("class", "fluentCard")
        ccl = QVBoxLayout(comp_card)
        ccl.setSpacing(8)

        comp_head = QLabel("<b>Non-Sport Travel Companion Mode:</b>")
        comp_head.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if is_dark else '#0067c0'};")
        ccl.addWidget(comp_head)

        comp_desc = QLabel("Curated wellness, thermal baths, independent shopping, and arts for partners and friends exploring the city while you're at the arena.")
        comp_desc.setStyleSheet(f"font-size: 12px; color: {'#94a3b8' if is_dark else '#475569'}; margin-bottom: 4px;")
        comp_desc.setWordWrap(True)
        ccl.addWidget(comp_desc)

        # Thermal Spas & Baths
        spa_title = QLabel("<b>Thermal Spas, Baths & Wellness:</b>")
        spa_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#f59e0b' if is_dark else '#d97706'}; text-transform: uppercase; letter-spacing: 0.5px;")
        ccl.addWidget(spa_title)

        for spa in comp_intel.get("spas_baths", []):
            spa_box = QLabel(f"• <b>{spa.get('name')}</b> ({spa.get('type')}): {spa.get('detail')}")
            spa_box.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
            spa_box.setWordWrap(True)
            ccl.addWidget(spa_box)

        # Boutique Shopping
        if comp_intel.get("boutique_shopping"):
            shop_title = QLabel("<b>Boutique Shopping & Historic Arcades:</b>")
            shop_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#f59e0b' if is_dark else '#d97706'}; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 4px;")
            ccl.addWidget(shop_title)

            shop_box = QLabel(f"• {comp_intel.get('boutique_shopping')}")
            shop_box.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
            shop_box.setWordWrap(True)
            ccl.addWidget(shop_box)

        # Arts & Culture
        if comp_intel.get("arts_culture"):
            art_title = QLabel("<b>Arts, Museums & Peaceful Escapes:</b>")
            art_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#f59e0b' if is_dark else '#d97706'}; text-transform: uppercase; letter-spacing: 0.5px; margin-top: 4px;")
            ccl.addWidget(art_title)

            art_box = QLabel(f"• {comp_intel.get('arts_culture')}")
            art_box.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
            art_box.setWordWrap(True)
            ccl.addWidget(art_box)

        # Action search buttons
        act_row = QHBoxLayout()
        maps_spa_btn = QPushButton("Search Local Spas on Google Maps")
        maps_spa_btn.setProperty("class", "secondaryBtn")
        maps_spa_btn.clicked.connect(lambda _, c=city_name: webbrowser.open(f"https://www.google.com/maps/search/thermal+spa+baths+in+{c}"))
        act_row.addWidget(maps_spa_btn)

        maps_art_btn = QPushButton("Search Museums & Art Galleries")
        maps_art_btn.setProperty("class", "secondaryBtn")
        maps_art_btn.clicked.connect(lambda _, c=city_name: webbrowser.open(f"https://www.google.com/maps/search/art+museums+galleries+in+{c}"))
        act_row.addWidget(maps_art_btn)
        act_row.addStretch()
        ccl.addLayout(act_row)

        pcomp_layout.addWidget(comp_card)
        pcomp_layout.addStretch()
        dossier_stack.addWidget(page_companion)

        # Wire up subtabs
        self.tab_travel = tab_travel
        self.tab_stay = tab_stay
        self.tab_intel = tab_intel
        self.tab_events = tab_events
        self.tab_budget = tab_budget
        self.tab_city = tab_city
        self.tab_companion = tab_companion
        self.dossier_stack = dossier_stack

        tab_travel.clicked.connect(lambda: self.switch_subtab(0))
        tab_stay.clicked.connect(lambda: self.switch_subtab(1))
        tab_intel.clicked.connect(lambda: self.switch_subtab(2))
        tab_events.clicked.connect(lambda: self.switch_subtab(3))
        tab_budget.clicked.connect(lambda: self.switch_subtab(4))
        tab_city.clicked.connect(lambda: self.switch_subtab(5))
        tab_companion.clicked.connect(lambda: self.switch_subtab(6))

        sc_layout.addWidget(dossier_stack)
        detail_scroll.setWidget(scroll_content)
        self.layout.addWidget(detail_scroll)

        # 5. Persistent Bottom Action Dock
        dock_card = QFrame()
        dock_card.setProperty("class", "fluentCard")
        dock_l = QHBoxLayout(dock_card)
        dock_l.setContentsMargins(10, 8, 10, 8)
        dock_l.setSpacing(8)

        if "ticket_url" in item or "ticket_agent_url" in item:
            t_url = item.get("ticket_url") or item.get("ticket_agent_url")
            t_btn = QPushButton("Official Tickets")
            t_btn.setProperty("class", "primaryBtn")
            t_btn.clicked.connect(lambda _, u=t_url: webbrowser.open(u))
            dock_l.addWidget(t_btn)

        sky_btn = QPushButton("Skyscanner")
        sky_btn.setProperty("class", "secondaryBtn")
        sky_btn.clicked.connect(lambda _, u=self.pricing.get("portal_urls", {}).get("skyscanner"): webbrowser.open(u))
        dock_l.addWidget(sky_btn)

        cal_btn = QPushButton("Calendar (.ics)")
        cal_btn.setProperty("class", "secondaryBtn")
        cal_btn.clicked.connect(self.export_calendar)
        dock_l.addWidget(cal_btn)

        share_btn = QPushButton("Share Brief")
        share_btn.setProperty("class", "secondaryBtn")
        share_btn.clicked.connect(self.share_trip)
        dock_l.addWidget(share_btn)

        pass_btn = QPushButton("Passport Check-In")
        pass_btn.setProperty("class", "secondaryBtn")
        pass_btn.clicked.connect(lambda: self.open_checkin_requested.emit(self.item))
        dock_l.addWidget(pass_btn)
        self.passport_btn = pass_btn
        pass_btn.hide()

        dock_l.addStretch()
        self.layout.addWidget(dock_card)

    def set_flight_schedule(self, opt, is_dark=None):
        if is_dark is None:
            is_dark = getattr(self, "is_dark", True)
        self.active_extension_opt = opt
        origin = self.pricing.get("origin", "BRS")
        for btn, o in getattr(self, "sched_btns", []):
            btn.setChecked(o["key"] == opt["key"])

        self.sched_desc_lbl.setText(
            f"Active Window: <b>{opt['dates_display']}</b> ({opt['nights']} Nights) — <i>{opt['description']}</i>"
        )

        unlocked = opt.get("unlocked_game") or self.item.get("weekday_bonus_game")
        if unlocked:
            self.wal_text.setText(f"<b>Weekday Match Opportunity:</b> {unlocked}")
            self.weekday_alert_box.show()
        else:
            self.weekday_alert_box.hide()

        # Recalculate trip pricing with extended dates
        self.pricing = self.pricing_engine.get_trip_pricing(
            self.item,
            start_date_override=opt["start_date"],
            end_date_override=opt["end_date"]
        )

        # Update top price tag
        if hasattr(self, "price_tag"):
            f_p = self.pricing.get("flight_gbp")
            a_p = self.pricing.get("all_in_standing_gbp") or self.pricing.get("total_standing_gbp")
            if f_p is not None:
                self.price_tag.setText(f"Flights from {self.pricing_engine.format_money(f_p)} rtn • All-in ~{self.pricing_engine.format_money(a_p)}")
            else:
                ground_gbp = self.pricing.get("ground_standing_gbp") or (
                    (self.pricing.get('standing_gbp') or 18) +
                    (self.pricing.get('hotel_est_gbp') or 60) +
                    (self.pricing.get('transit_est_gbp') or 18) +
                    (self.pricing.get('food_beer_est_gbp') or 25)
                )
                self.price_tag.setText(f"✈️ Flights Unquoted • Tkt+Hotel ~{self.pricing_engine.format_money(ground_gbp)}")

        # Update hero subtext dates
        if hasattr(self, "h_sub"):
            self.h_sub.setText(f"<b>{self.item.get('arena')}</b> • {self.item.get('city')}, {self.item.get('country')}  |  {opt['dates_display']} • {opt['short_label']}")

        # Update flight detail label
        if hasattr(self, "f_detail"):
            if self.pricing.get('flight_gbp') is not None:
                fare_txt = f"• <b>Fare Estimate:</b> From {self.pricing_engine.format_money(self.pricing['flight_gbp'])} return"
            else:
                fare_txt = "• <b>Fare:</b> <span style='color: #94a3b8;'>Unquoted (No live API or webscrape quote cached)</span>"
            self.f_detail.setText(
                f"• <b>Airline & Schedule:</b> {self.item.get('flights', '')} ({self.pricing.get('flight_time', '')})\n{fare_txt}"
            )

        # Update outbound & return button texts
        if hasattr(self, "out_btn"):
            out_txt = f"Outbound: {origin}➔{self.pricing['out_airport']}"
            if self.pricing.get("out_price"):
                out_txt += f" ({self.pricing_engine.format_money(self.pricing['out_price'])})"
            self.out_btn.setText(out_txt)
        if hasattr(self, "ret_btn"):
            ret_txt = f"Return: {self.pricing['ret_airport']}➔{origin}"
            if self.pricing.get("ret_price"):
                ret_txt += f" ({self.pricing_engine.format_money(self.pricing['ret_price'])})"
            self.ret_btn.setText(ret_txt)

        # Update accommodation title and booking button
        nights_count = self.pricing.get("nights", opt["nights"])
        if hasattr(self, "accom_title"):
            self.accom_title.setText(f"<b>Groundhopper Accommodation & Stays ({nights_count} Nights):</b>")
        if hasattr(self, "book_btn"):
            city_name = self.pricing.get("hotel_urls", {}).get("city", "City")
            self.book_btn.setText(f"Search Booking.com ({city_name} • {nights_count}N)")

        # Update budget tab line
        if hasattr(self, "h_budget_line"):
            self.h_budget_line.setText(
                f"• <b>Estimated {nights_count}-Night Hotel:</b> ~{self.pricing_engine.format_money(self.pricing.get('hotel_est_gbp', 120))}"
            )

    def switch_subtab(self, idx):
        if hasattr(self, "dossier_stack"):
            if hasattr(self, "tab_travel"): self.tab_travel.setChecked(idx == 0)
            if hasattr(self, "tab_stay"): self.tab_stay.setChecked(idx == 1)
            if hasattr(self, "tab_intel"): self.tab_intel.setChecked(idx == 2)
            if hasattr(self, "tab_events"): self.tab_events.setChecked(idx == 3)
            if hasattr(self, "tab_budget"): self.tab_budget.setChecked(idx == 4)
            if hasattr(self, "tab_city"): self.tab_city.setChecked(idx == 5)
            if hasattr(self, "tab_companion"): self.tab_companion.setChecked(idx == 6)
            self.dossier_stack.setCurrentIndex(idx)

    def export_calendar(self):
        origin = self.pricing_engine.config.get("origin", "BRS")
        ics_text = generate_ics_content(self.item, self.pricing, origin)
        default_filename = f"{self.item.get('id', 'hockey_trip')}.ics"
        file_path, _ = QFileDialog.getSaveFileName(self, "Save iCalendar (.ics) File", default_filename, "iCalendar Files (*.ics)")
        if file_path:
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(ics_text)
                QMessageBox.information(self, "Exported!", f"Calendar file saved to:\n{file_path}\nDouble-click it to add to your calendar.")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to save calendar file: {e}")

    def share_trip(self):
        origin = self.pricing_engine.config.get("origin", "BRS")
        curr = self.pricing_engine.config.get("currency", "GBP")
        sym = CURRENCIES.get(curr, CURRENCIES["GBP"])["symbol"]
        text = format_share_text(self.item, self.pricing, origin, curr, sym)
        QApplication.clipboard().setText(text)
        QMessageBox.information(self, "Copied!", "Trip brief copied to clipboard! Paste it into WhatsApp or Discord.")

    def on_check_live_fares_clicked(self):
        if not self.item:
            return
        self.live_sync_btn.setEnabled(False)
        self.live_sync_btn.setText("Checking Live Fares...")
        start_override = self.active_extension_opt["start_date"] if hasattr(self, "active_extension_opt") and self.active_extension_opt else None
        self.single_worker = SingleTripLiveScanWorker(
            self.pricing_engine,
            self.item,
            start_date=start_override,
            parent=self
        )
        self.single_worker.scan_completed.connect(self.on_live_scan_completed)
        self.single_worker.scan_failed.connect(self.on_live_scan_failed)
        self.single_worker.start()

    def on_live_scan_completed(self, new_pricing):
        try:
            self.pricing = new_pricing
            if hasattr(self, "active_extension_opt") and self.active_extension_opt:
                self.set_flight_schedule(self.active_extension_opt)
            if hasattr(self, "live_sync_btn") and self.live_sync_btn:
                self.live_sync_btn.setEnabled(True)
                self.live_sync_btn.setText("Live Fares Verified")
            p = self.parent()
            while p:
                if hasattr(p, "on_live_trip_updated"):
                    p.on_live_trip_updated(self.item.get("id"), new_pricing)
                    break
                p = p.parent()
        except Exception as e:
            print("Safe handle on_live_scan_completed:", e)

    def on_live_scan_failed(self, err_msg):
        try:
            if hasattr(self, "live_sync_btn") and self.live_sync_btn:
                self.live_sync_btn.setEnabled(True)
                self.live_sync_btn.setText("Check Live Fares")
        except Exception as e:
            print("Safe handle on_live_scan_failed:", e)

    def open_price_sources_dialog(self):
        try:
            from ui.dialogs.price_sources_dialog import FlightPriceSourcesDialog
            if not self.pricing:
                return
            origin = self.pricing.get("origin") or self.pricing_engine.config.get("origin", "BRS")
            gw = self.pricing.get("out_airport") or (self.item.get("out_airport") if self.item else "BER")
            ret_gw = self.pricing.get("ret_airport") or (self.item.get("ret_airport") if self.item else gw)
            city = self.item.get("city", "European City") if self.item else "City"
            country = self.item.get("country", "") if self.item else ""
            s_date = (self.item.get("start_date") if self.item else None) or self.pricing.get("start_date", "2026-11-20")
            e_date = (self.item.get("end_date") if self.item else None) or self.pricing.get("end_date", "2026-11-22")
            price_gbp = self.pricing.get("flight_gbp", 0)
            is_live = bool(self.pricing.get("is_live"))
            carriers = self.item.get("flights") if self.item else ""
            flight_time = self.pricing.get("flight_time") or ""

            dlg = FlightPriceSourcesDialog(
                origin=origin,
                gateway=gw,
                ret_gateway=ret_gw,
                start_date=s_date,
                end_date=e_date,
                country_name=country,
                city_name=city,
                price_gbp=price_gbp,
                pricing_engine=self.pricing_engine,
                is_live=is_live,
                airlines=carriers,
                flight_time=flight_time,
                is_dark=getattr(self, "is_dark", True),
                on_price_updated=self.on_flight_price_reloaded,
                parent=self.window()
            )
            dlg.exec()
        except Exception as e:
            import logging
            logging.error(f"Failed to open price sources dialog from dossier: {e}", exc_info=True)

    def on_flight_price_reloaded(self, new_price_gbp):
        if not new_price_gbp:
            return
        self.pricing["flight_gbp"] = new_price_gbp
        self.pricing["is_live"] = True
        hotel = self.pricing.get("hotel_est_gbp", 60)
        standing = self.pricing.get("standing_gbp", 18)
        transit = self.pricing.get("transit_est_gbp", 18)
        food_beer = self.pricing.get("food_beer_est_gbp", 25)
        all_in_gbp = new_price_gbp + hotel + standing + transit + food_beer
        self.pricing["all_in_standing_gbp"] = all_in_gbp
        if hasattr(self, "price_tag") and self.price_tag:
            self.price_tag.setText(
                f"Flights from {self.pricing_engine.format_money(new_price_gbp)} rtn • All-in ~{self.pricing_engine.format_money(all_in_gbp)}"
            )
