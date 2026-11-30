# -*- coding: utf-8 -*-
"""World Flight Deals Leaderboard & Interactive Destination Browser.
Displays a live, sortable, and filterable leaderboard of all world destinations
priced by the background flight engine.
Supports sorting by price, hockey fixtures, country name, and direct vs connecting routes,
with progressive streaming, instant text search, price badges, and one-click flight booking/guide modals.
"""

import webbrowser
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QScrollArea, QFrame, QProgressBar
)
from PyQt6.QtGui import QCursor
from core.world_destinations import COUNTRY_FLAGS

class WorldDealCard(QFrame):
    """Modern tactile destination deal card."""
    view_guide_requested = pyqtSignal(str, dict)
    locate_requested = pyqtSignal(str)

    def __init__(self, country_name, flight_data, pricing_engine, is_dark=True, parent=None):
        super().__init__(parent)
        self.country_name = country_name
        self.flight_data = flight_data
        self.pricing_engine = pricing_engine
        self.is_dark = is_dark

        self.price_lbl = None
        self.dates_lbl = None
        self.carrier_lbl = None
        self.status_lbl = None
        self.route_tag = None
        self.sav_lbl = None

        self.init_ui()

    def _apply_card_style(self):
        if self.is_dark:
            self.setStyleSheet(
                "QFrame#fixtureCard { "
                "  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #222638, stop:0.35 #1a1d2a, stop:1 #13141f); "
                "  border: 1px solid rgba(255, 255, 255, 0.09); "
                "  border-radius: 10px; "
                "} "
                "QFrame#fixtureCard:hover { "
                "  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #292f46, stop:0.35 #202436, stop:1 #171926); "
                "  border: 1px solid rgba(56, 189, 248, 0.55); "
                "}"
            )
        else:
            self.setStyleSheet(
                "QFrame#fixtureCard { "
                "  background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #ffffff, stop:0.6 #fafafa, stop:1 #f4f6f9); "
                "  border: 1px solid #e2e8f0; "
                "  border-radius: 10px; "
                "} "
                "QFrame#fixtureCard:hover { "
                "  background: #ffffff; "
                "  border: 1px solid #0078d4; "
                "}"
            )

    def init_ui(self):
        self.setObjectName("fixtureCard")
        self.setProperty("class", "modernTile")
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._apply_card_style()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 12)
        layout.setSpacing(6)

        flag = COUNTRY_FLAGS.get(self.country_name, "🌍")
        city = self.flight_data.get("city", self.country_name)
        gw = self.flight_data.get("gateway", "")
        price_gbp = self.flight_data.get("price_gbp")
        is_hockey = self.flight_data.get("is_hockey", False)
        is_direct = self.flight_data.get("is_direct", True)
        is_live = self.flight_data.get("is_live", False)
        dates_str = self.flight_data.get("dates_formatted") or "Weekend Return"
        airlines = self.flight_data.get("airlines") or "Commercial Airlines"
        direct_hub_price = self.flight_data.get("direct_hub_price")

        # Line 1: Header (Flag + Country + Gateway | Direct Tag | Price Badge)
        l1 = QHBoxLayout()
        l1.setSpacing(8)

        self.title_lbl = QLabel(f"<span style='font-size: 16px;'>{flag}</span> <b style='font-size: 14px;'>{self.country_name}</b>")
        self.title_lbl.setStyleSheet(f"color: {'#ffffff' if self.is_dark else '#0f172a'};")
        l1.addWidget(self.title_lbl)

        self.gw_lbl = None
        if gw:
            self.gw_lbl = QLabel(f"<b>{gw}</b> • {city}")
            self.gw_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
            l1.addWidget(self.gw_lbl)

        # Route tag
        self.route_tag = QLabel("Direct Nonstop" if is_direct else "Connecting Route")
        self.route_tag.setObjectName("intelChipGreen" if is_direct else "dhBadge")
        l1.addWidget(self.route_tag)

        if is_hockey:
            h_cnt = self.flight_data.get("hockey_count", 1)
            h_tag = QLabel(f"🏒 {h_cnt} Hockey Packages")
            h_tag.setObjectName("leagueTag")
            l1.addWidget(h_tag)

        l1.addStretch()

        formatted_p = self.pricing_engine.format_money(price_gbp or 0)
        self.price_lbl = QLabel(f"Flights from {formatted_p} rtn" if price_gbp else "Priced")
        self.price_lbl.setObjectName("priceTag")
        self.price_lbl.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.price_lbl.setToolTip(f"Click to open flight booking & country guide for {self.country_name}!")
        self.price_lbl.mousePressEvent = lambda e: self.view_guide_requested.emit(self.country_name, self.flight_data)
        l1.addWidget(self.price_lbl)

        layout.addLayout(l1)

        # Line 2: Details & Route Telemetry
        l2 = QHBoxLayout()
        l2.setSpacing(8)

        self.dates_lbl = QLabel(f"<b>Dates:</b> {dates_str}")
        self.dates_lbl.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if self.is_dark else '#334155'};")
        l2.addWidget(self.dates_lbl)

        self.carrier_lbl = QLabel(f"• <b>Carriers:</b> {airlines}")
        self.carrier_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        self.carrier_lbl.setWordWrap(True)
        l2.addWidget(self.carrier_lbl)

        l2.addStretch()

        self.status_lbl = QLabel("Verified Live Fare" if is_live else "Weekend Est. (Fri–Sun)")
        self.status_lbl.setObjectName("intelChipGreen" if is_live else "intelChipBlue")
        l2.addWidget(self.status_lbl)

        layout.addLayout(l2)

        # Line 3: Regional Direct London Savings (if connecting)
        self.sav_lbl = QLabel()
        self.sav_lbl.setStyleSheet(f"font-size: 11px; color: {'#38bdf8' if self.is_dark else '#0284c7'};")
        self.sav_lbl.setVisible(False)
        if not is_direct and direct_hub_price and price_gbp:
            savings = max(0, price_gbp - direct_hub_price)
            if savings > 30:
                self.sav_lbl.setText(f"💡 <b>London Direct Option:</b> Flights from London (LON ➔ {gw}) from <b>£{direct_hub_price}</b> (Save ~£{savings} departing London)")
                self.sav_lbl.setVisible(True)

        l3 = QHBoxLayout()
        l3.addWidget(self.sav_lbl)
        l3.addStretch()
        layout.addLayout(l3)

        # Line 4: Action Buttons Dock
        act_row = QHBoxLayout()
        act_row.setSpacing(8)

        guide_btn = QPushButton("View Flights & Travel Guide ➔")
        guide_btn.setProperty("class", "primaryBtn")
        guide_btn.setMinimumHeight(28)
        guide_btn.clicked.connect(lambda: self.view_guide_requested.emit(self.country_name, self.flight_data))
        act_row.addWidget(guide_btn)

        map_btn = QPushButton("Locate on Map")
        map_btn.setProperty("class", "secondaryBtn")
        map_btn.setMinimumHeight(28)
        map_btn.setToolTip(f"Highlight and zoom to {self.country_name} on the vector map")
        map_btn.clicked.connect(lambda: self.locate_requested.emit(self.country_name))
        act_row.addWidget(map_btn)

        origin = self.flight_data.get("origin") or self.pricing_engine.config.get("origin", "BRS")
        s_date = self.flight_data.get("start_date") or "2026-11-20"
        e_date = self.flight_data.get("end_date") or "2026-11-22"
        ret_gw = self.flight_data.get("ret_gateway") or gw

        if gw:
            p_urls = self.pricing_engine.build_flight_portal_urls(origin, gw, ret_gw, s_date, e_date)
            gf_url = p_urls.get("google")
            gf_btn = QPushButton("Google Flights")
            gf_btn.setProperty("class", "secondaryBtn")
            gf_btn.setMinimumHeight(28)
            gf_btn.setToolTip(f"Open live flight search on Google Flights for {origin} ➔ {gw}")
            gf_btn.clicked.connect(lambda: webbrowser.open(gf_url))
            act_row.addWidget(gf_btn)

        act_row.addStretch()
        layout.addLayout(act_row)

    def update_data(self, new_flight_data):
        """Updates card text in-place without widget recreation."""
        self.flight_data = new_flight_data
        price_gbp = new_flight_data.get("price_gbp")
        is_direct = new_flight_data.get("is_direct", True)
        is_live = new_flight_data.get("is_live", False)
        dates_str = new_flight_data.get("dates_formatted") or "Weekend Return"
        airlines = new_flight_data.get("airlines") or "Commercial Airlines"
        direct_hub_price = new_flight_data.get("direct_hub_price")
        gw = new_flight_data.get("gateway", "")

        if self.route_tag:
            self.route_tag.setText("Direct Nonstop" if is_direct else "Connecting Route")
            self.route_tag.setObjectName("intelChipGreen" if is_direct else "dhBadge")
            self.route_tag.style().unpolish(self.route_tag)
            self.route_tag.style().polish(self.route_tag)

        if self.price_lbl and price_gbp:
            formatted_p = self.pricing_engine.format_money(price_gbp)
            self.price_lbl.setText(f"Flights from {formatted_p} rtn")

        if self.dates_lbl:
            self.dates_lbl.setText(f"<b>Dates:</b> {dates_str}")

        if self.carrier_lbl:
            self.carrier_lbl.setText(f"• <b>Carriers:</b> {airlines}")

        if self.status_lbl:
            self.status_lbl.setText("Verified Live Fare" if is_live else "Weekend Est. (Fri–Sun)")
            self.status_lbl.setObjectName("intelChipGreen" if is_live else "intelChipBlue")
            self.status_lbl.style().unpolish(self.status_lbl)
            self.status_lbl.style().polish(self.status_lbl)

        if self.sav_lbl:
            if not is_direct and direct_hub_price and price_gbp:
                savings = max(0, price_gbp - direct_hub_price)
                if savings > 30:
                    self.sav_lbl.setText(f"💡 <b>London Direct Option:</b> Flights from London (LON ➔ {gw}) from <b>£{direct_hub_price}</b> (Save ~£{savings} departing London)")
                    self.sav_lbl.setVisible(True)
                else:
                    self.sav_lbl.setVisible(False)
            else:
                self.sav_lbl.setVisible(False)

    def set_theme(self, is_dark):
        self.is_dark = is_dark
        self._apply_card_style()
        if hasattr(self, "title_lbl") and self.title_lbl:
            self.title_lbl.setStyleSheet(f"color: {'#ffffff' if is_dark else '#0f172a'};")
        if hasattr(self, "gw_lbl") and self.gw_lbl:
            self.gw_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if is_dark else '#64748b'};")
        if hasattr(self, "dates_lbl") and self.dates_lbl:
            self.dates_lbl.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if is_dark else '#334155'};")
        if hasattr(self, "carrier_lbl") and self.carrier_lbl:
            self.carrier_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if is_dark else '#64748b'};")
        if hasattr(self, "sav_lbl") and self.sav_lbl:
            self.sav_lbl.setStyleSheet(f"font-size: 11px; color: {'#38bdf8' if is_dark else '#0284c7'};")

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self.view_guide_requested.emit(self.country_name, self.flight_data)


class WorldDealsListView(QWidget):
    """Scrollable, sortable, and filterable leaderboard of all priced world destinations."""
    country_selected = pyqtSignal(str, dict)
    locate_on_map_requested = pyqtSignal(str)
    switch_to_map_requested = pyqtSignal()

    def __init__(self, pricing_engine, all_trips, is_dark=True, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.all_trips = all_trips
        self.is_dark = is_dark

        self.deals_data = {}       # country_name -> flight_data
        self.cards_by_country = {} # country_name -> WorldDealCard

        self.current_sort = "price_asc"
        self.current_filter = "all"
        self.search_query = ""
        self._dirty = False

        self._debounce_timer = QTimer(self)
        self._debounce_timer.setSingleShot(True)
        self._debounce_timer.setInterval(300)
        self._debounce_timer.timeout.connect(self.apply_filter_and_sort)

        # Progressive Streaming Loader
        self._progressive_timer = QTimer(self)
        self._progressive_timer.setInterval(25)
        self._progressive_timer.timeout.connect(self._progressive_tick)
        self._pending_queue = []
        self._progressive_total = 0
        self._progressive_target_list = []

        self.init_ui()

    def set_theme(self, is_dark):
        self.is_dark = is_dark
        if hasattr(self, "top_bar") and self.top_bar:
            self.top_bar.setStyleSheet(
                f"background: {'#181a24' if is_dark else '#ffffff'}; "
                f"border-radius: 10px; padding: 10px; border: 1px solid {'#2e3446' if is_dark else '#cbd5e1'};"
            )
        if hasattr(self, "title_lbl") and self.title_lbl:
            self.title_lbl.setStyleSheet(f"color: {'#ffffff' if is_dark else '#0f172a'};")
        if hasattr(self, "stats_lbl") and self.stats_lbl:
            self.stats_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if is_dark else '#64748b'};")
        if hasattr(self, "lbl_sort") and self.lbl_sort:
            self.lbl_sort.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {'#cbd5e1' if is_dark else '#475569'};")
        for card in self.cards_by_country.values():
            card.set_theme(is_dark)

    def showEvent(self, event):
        super().showEvent(event)
        if self._dirty:
            self.start_progressive_load()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(10)

        # 1. Top Controls Banner
        self.top_bar = QFrame()
        self.top_bar.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
            f"border-radius: 10px; padding: 10px; border: 1px solid {'#2e3446' if self.is_dark else '#cbd5e1'};"
        )
        tbl = QVBoxLayout(self.top_bar)
        tbl.setSpacing(8)

        # Row A: Title & View Switcher
        r_title = QHBoxLayout()
        r_title.setSpacing(8)

        self.title_lbl = QLabel("<b style='font-size: 15px;'>🌍 World Flight Deals Leaderboard</b>")
        self.title_lbl.setStyleSheet(f"color: {'#ffffff' if self.is_dark else '#0f172a'};")
        r_title.addWidget(self.title_lbl)

        self.stats_lbl = QLabel("Scanning destinations...")
        self.stats_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        r_title.addWidget(self.stats_lbl)

        r_title.addStretch()

        self.back_to_map_btn = QPushButton("🗺️ Switch to Map")
        self.back_to_map_btn.setProperty("class", "secondaryBtn")
        self.back_to_map_btn.setMinimumHeight(28)
        self.back_to_map_btn.setToolTip("Switch back to full interactive vector map view")
        self.back_to_map_btn.clicked.connect(self.switch_to_map_requested.emit)
        r_title.addWidget(self.back_to_map_btn)

        tbl.addLayout(r_title)

        # Row B: Search Box + Sort Dropdown
        r_ctrl = QHBoxLayout()
        r_ctrl.setSpacing(8)

        self.search_box = QLineEdit()
        self.search_box.setObjectName("searchBox")
        self.search_box.setPlaceholderText("Search destination, gateway, or city (e.g. Berlin, JFK, Spain, NHL)...")
        self.search_box.setClearButtonEnabled(True)
        self.search_box.setMinimumHeight(30)
        self.search_box.textChanged.connect(self.on_search_changed)
        r_ctrl.addWidget(self.search_box, 3)

        self.lbl_sort = QLabel("Sort by:")
        self.lbl_sort.setStyleSheet(f"font-size: 11px; font-weight: bold; color: {'#cbd5e1' if self.is_dark else '#475569'};")
        r_ctrl.addWidget(self.lbl_sort)

        self.sort_combo = QComboBox()
        self.sort_combo.setObjectName("pillCombo")
        self.sort_combo.setMinimumHeight(30)
        self.sort_combo.addItem("Price: Lowest First (£48 ➔ £800+)", "price_asc")
        self.sort_combo.addItem("Price: Highest First", "price_desc")
        self.sort_combo.addItem("🏒 Hockey Nations First", "hockey_first")
        self.sort_combo.addItem("✈️ Direct Nonstop First", "direct_first")
        self.sort_combo.addItem("Country Name (A ➔ Z)", "name_asc")
        self.sort_combo.currentIndexChanged.connect(self.on_sort_changed)
        r_ctrl.addWidget(self.sort_combo, 2)

        tbl.addLayout(r_ctrl)

        # Row C: Quick Filter Pills
        r_filters = QHBoxLayout()
        r_filters.setSpacing(6)

        self.filter_buttons = {}
        filters_def = [
            ("all", "All Destinations"),
            ("direct", "Direct Flights Only"),
            ("hockey", "Hockey Nations Only"),
            ("under_100", "Under £100 Return"),
            ("under_200", "Under £200 Return")
        ]

        for f_key, f_label in filters_def:
            b = QPushButton(f_label)
            b.setCheckable(True)
            b.setAutoExclusive(True)
            b.setProperty("class", "secondaryBtn")
            b.setMinimumHeight(26)
            if f_key == "all":
                b.setChecked(True)
            b.clicked.connect(lambda _, k=f_key: self.on_filter_btn_clicked(k))
            self.filter_buttons[f_key] = b
            r_filters.addWidget(b)

        r_filters.addStretch()
        tbl.addLayout(r_filters)

        # Row D: Progressive Streaming Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(3)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                background: transparent;
                border: none;
                border-radius: 1px;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284c7, stop:1 #38bdf8);
                border-radius: 1px;
            }
        """)
        self.progress_bar.setVisible(False)
        tbl.addWidget(self.progress_bar)

        main_layout.addWidget(self.top_bar)

        # 2. Scrollable Cards Container
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        self.scroll_content = QWidget()
        self.cards_layout = QVBoxLayout(self.scroll_content)
        self.cards_layout.setContentsMargins(0, 0, 6, 0)
        self.cards_layout.setSpacing(8)
        self.cards_layout.addStretch()

        self.scroll.setWidget(self.scroll_content)
        main_layout.addWidget(self.scroll)

    def _get_filtered_and_sorted_countries(self):
        """Returns the list of country names matching current filter and sort criteria."""
        visible_countries = []
        for country, data in self.deals_data.items():
            if not isinstance(data, dict):
                continue
            if data.get("status") == "no_flights":
                continue

            raw_p = data.get("price_gbp")
            if raw_p is None or not isinstance(raw_p, (int, float)):
                continue
            p = float(raw_p)

            # Search query matching
            if self.search_query:
                city = str(data.get("city") or "").lower()
                gw = str(data.get("gateway") or "").lower()
                c_norm = str(country).lower()
                air = str(data.get("airlines") or "").lower()
                if (self.search_query not in c_norm and
                    self.search_query not in city and
                    self.search_query not in gw and
                    self.search_query not in air):
                    continue

            # Pill filters
            is_direct = bool(data.get("is_direct", True))
            is_hockey = bool(data.get("is_hockey", False))

            if self.current_filter == "direct" and not is_direct:
                continue
            elif self.current_filter == "hockey" and not is_hockey:
                continue
            elif self.current_filter == "under_100" and p > 100:
                continue
            elif self.current_filter == "under_200" and p > 200:
                continue

            visible_countries.append(country)

        def sort_key(c):
            d = self.deals_data.get(c)
            raw_p = d.get("price_gbp") if isinstance(d, dict) else None
            p = float(raw_p) if isinstance(raw_p, (int, float)) else 9999.0
            is_h = bool(d.get("is_hockey", False)) if isinstance(d, dict) else False
            is_d = bool(d.get("is_direct", True)) if isinstance(d, dict) else True
            if self.current_sort == "price_asc":
                return (p, str(c))
            elif self.current_sort == "price_desc":
                return (-p, str(c))
            elif self.current_sort == "hockey_first":
                return (0 if is_h else 1, p, str(c))
            elif self.current_sort == "direct_first":
                return (0 if is_d else 1, p, str(c))
            elif self.current_sort == "name_asc":
                return (str(c).lower(), p)
            return (p, str(c))

        visible_countries.sort(key=sort_key)
        return visible_countries

    def _sync_layout_order(self, target_countries):
        """Ensures cards_layout contains exactly the visible cards in the sorted order."""
        target_set = set(target_countries)
        for c, card in self.cards_by_country.items():
            if c not in target_set:
                self.cards_layout.removeWidget(card)
                card.hide()

        for idx, c in enumerate(target_countries):
            card = self.cards_by_country.get(c)
            if card:
                card.show()
                self.cards_layout.insertWidget(idx, card)

    def _update_stats_summary(self, visible_countries=None):
        """Updates top bar summary stats."""
        if visible_countries is None:
            visible_countries = self._get_filtered_and_sorted_countries()

        valid_priced = [
            (c, d) for c, d in self.deals_data.items()
            if isinstance(d, dict) and isinstance(d.get("price_gbp"), (int, float))
        ]
        total_priced = len(valid_priced)
        vis_count = len(visible_countries)
        if total_priced > 0:
            cheapest = min(valid_priced, key=lambda x: x[1]["price_gbp"])
            ch_name = cheapest[0]
            ch_price = cheapest[1]["price_gbp"]
            direct_cnt = sum(1 for _, d in valid_priced if d.get("is_direct", True))
            hockey_cnt = sum(1 for _, d in valid_priced if d.get("is_hockey", False))
            self.stats_lbl.setText(
                f"Showing {vis_count} of {total_priced} destinations • "
                f"Lowest: <b>{ch_name} (£{ch_price} rtn)</b> • "
                f"{direct_cnt} Direct • {hockey_cnt} Hockey Nations"
            )
        else:
            self.stats_lbl.setText("Scanning destinations...")

    def start_progressive_load(self, deals_dict=None):
        """Immediately shows the view and progressively streams destination deal cards."""
        self._dirty = False
        self._debounce_timer.stop()
        self._progressive_timer.stop()

        if deals_dict and isinstance(deals_dict, dict):
            for c, d in deals_dict.items():
                if isinstance(d, dict) and isinstance(d.get("price_gbp"), (int, float)):
                    self.deals_data[c] = d

        if not self.deals_data:
            self.stats_lbl.setText("Scanning destinations...")
            self.progress_bar.setVisible(False)
            return

        target_countries = self._get_filtered_and_sorted_countries()
        target_set = set(target_countries)

        # 1. Update existing cards and hide filtered-out cards
        for c, card in self.cards_by_country.items():
            if c not in target_set:
                card.setVisible(False)
            else:
                card.setVisible(True)
                if c in self.deals_data:
                    card.update_data(self.deals_data[c])

        # 2. Identify missing cards that need to be created
        to_create = [c for c in target_countries if c not in self.cards_by_country]

        if not to_create:
            self._sync_layout_order(target_countries)
            self._update_stats_summary(target_countries)
            self.progress_bar.setVisible(False)
            return

        # 3. Stream missing cards progressively
        self._pending_queue = to_create
        self._progressive_target_list = target_countries
        self._progressive_total = len(to_create)
        self.progress_bar.setRange(0, self._progressive_total)
        self.progress_bar.setValue(0)
        self.progress_bar.setVisible(True)

        existing_count = len(target_countries) - len(to_create)
        self.stats_lbl.setText(f"Loading destination deals... ({existing_count} of {len(target_countries)} loaded)")
        self._progressive_timer.start(25)

    def _progressive_tick(self):
        """Streams a small batch of cards on each timer tick for buttery smooth population."""
        if not self._pending_queue:
            self._progressive_timer.stop()
            self.progress_bar.setVisible(False)
            if hasattr(self, "_progressive_target_list"):
                self._sync_layout_order(self._progressive_target_list)
                self._update_stats_summary(self._progressive_target_list)
            return

        batch = []
        for _ in range(min(4, len(self._pending_queue))):
            batch.append(self._pending_queue.pop(0))

        for country_name in batch:
            if country_name in self.cards_by_country:
                continue
            flight_data = self.deals_data.get(country_name)
            if not flight_data:
                continue
            card = WorldDealCard(
                country_name, flight_data, self.pricing_engine,
                is_dark=self.is_dark, parent=self.scroll_content
            )
            card.view_guide_requested.connect(self.country_selected.emit)
            card.locate_requested.connect(self.locate_on_map_requested.emit)
            self.cards_by_country[country_name] = card
            self.cards_layout.insertWidget(self.cards_layout.count() - 1, card)

        loaded = self._progressive_total - len(self._pending_queue)
        self.progress_bar.setValue(loaded)
        total_target = len(self._progressive_target_list) if hasattr(self, "_progressive_target_list") else self._progressive_total
        cur_vis = total_target - len(self._pending_queue)
        self.stats_lbl.setText(f"Loading destination deals... ({cur_vis} of {total_target} loaded)")

        if not self._pending_queue:
            self._progressive_timer.stop()
            self.progress_bar.setVisible(False)
            if hasattr(self, "_progressive_target_list"):
                self._sync_layout_order(self._progressive_target_list)
                self._update_stats_summary(self._progressive_target_list)

    def add_or_update_country(self, country_name, status, flight_data):
        """Adds or updates a country's flight data in the leaderboard with zero widget recreation."""
        if not flight_data or status != "found" or not isinstance(flight_data, dict):
            return
        raw_p = flight_data.get("price_gbp")
        if raw_p is None or not isinstance(raw_p, (int, float)):
            return
        self.deals_data[country_name] = flight_data

        # If Deals leaderboard is not currently visible, skip ALL widget allocations in the background
        if not self.isVisible():
            self._dirty = True
            return

        if country_name in self.cards_by_country:
            self.cards_by_country[country_name].update_data(flight_data)
            self._debounce_timer.start(500)
        else:
            if self._progressive_timer.isActive():
                if country_name not in self._pending_queue:
                    self._pending_queue.append(country_name)
                    self._progressive_total += 1
                    self.progress_bar.setRange(0, self._progressive_total)
            else:
                card = WorldDealCard(
                    country_name, flight_data, self.pricing_engine,
                    is_dark=self.is_dark, parent=self.scroll_content
                )
                card.view_guide_requested.connect(self.country_selected.emit)
                card.locate_requested.connect(self.locate_on_map_requested.emit)
                self.cards_by_country[country_name] = card
                self.cards_layout.insertWidget(self.cards_layout.count() - 1, card)
                self._debounce_timer.start(500)

    def update_all_deals(self, deals_dict, progressive=False):
        """Bulk updates all country deals. If progressive=True, streams them smoothly."""
        if not isinstance(deals_dict, dict):
            return
        if progressive:
            self.start_progressive_load(deals_dict)
            return

        # Synchronous update (for unit tests and deterministic calls)
        self._dirty = False
        self._progressive_timer.stop()
        for country_name, flight_data in deals_dict.items():
            if not flight_data or not isinstance(flight_data, dict):
                continue
            if flight_data.get("status") == "no_flights":
                continue
            raw_p = flight_data.get("price_gbp")
            if raw_p is None or not isinstance(raw_p, (int, float)):
                continue
            self.deals_data[country_name] = flight_data
            if country_name in self.cards_by_country:
                self.cards_by_country[country_name].update_data(flight_data)
            else:
                card = WorldDealCard(
                    country_name, flight_data, self.pricing_engine,
                    is_dark=self.is_dark, parent=self.scroll_content
                )
                card.view_guide_requested.connect(self.country_selected.emit)
                card.locate_requested.connect(self.locate_on_map_requested.emit)
                self.cards_by_country[country_name] = card
                self.cards_layout.insertWidget(self.cards_layout.count() - 1, card)

        self.apply_filter_and_sort()

    def clear_deals(self):
        """Cleans all deal cards and clears memory safely."""
        self._progressive_timer.stop()
        self._debounce_timer.stop()
        self.progress_bar.setVisible(False)
        for c, card in list(self.cards_by_country.items()):
            self.cards_layout.removeWidget(card)
            card.hide()
            card.setParent(None)
            card.deleteLater()
        self.cards_by_country.clear()
        self.deals_data.clear()
        self.stats_lbl.setText("Scanning destinations...")

    def on_search_changed(self, text):
        self.search_query = (text or "").strip().lower()
        self.apply_filter_and_sort()

    def on_sort_changed(self):
        self.current_sort = self.sort_combo.currentData() or "price_asc"
        self.apply_filter_and_sort()

    def on_filter_btn_clicked(self, filter_key):
        self.current_filter = filter_key
        self.apply_filter_and_sort()

    def rebuild_deals_display(self):
        """Safely cleans and rebuilds deal display (e.g. for theme changes)."""
        self.clear_deals()
        self.update_all_deals(self.deals_data)

    def apply_filter_and_sort(self, force_order=False):
        """Filters, sorts, and updates cards cleanly without layout thrashing."""
        self._dirty = False
        if not self.deals_data:
            self.stats_lbl.setText("No flight data loaded yet.")
            return

        visible_countries = self._get_filtered_and_sorted_countries()
        visible_set = set(visible_countries)

        for c, card in self.cards_by_country.items():
            card.setVisible(c in visible_set)

        self._sync_layout_order(visible_countries)
        self._update_stats_summary(visible_countries)
