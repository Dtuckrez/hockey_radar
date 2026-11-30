# -*- coding: utf-8 -*-
"""European Country & City/Airport Hub Hopper Screen & Multi-Leg Tour Builder View.
Enables users to effortlessly plan and book multi-city and multi-country European trips:
Pick any UK or European starting airport/rail hub (e.g. Bristol BRS, London St Pancras, Barcelona BCN, Milan MXP),
set departure date, hop from city/airport to city/airport across countries (e.g. Barcelona BCN ➔ Milan MXP ➔ Zurich HB ➔ Munich Hbf),
and switch into the 'Review & Book Tour' Command Center with direct pre-filled booking links for Google Flights, Skyscanner,
Kayak, Ryanair/easyJet/Vueling, Eurostar/DB/Trenitalia/Trainline, and Booking.com/Google Hotels for every stop.
"""

import os
import webbrowser
from datetime import datetime, date, timedelta

from PyQt6.QtCore import Qt, pyqtSignal, QDate, QThread
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QDateEdit, QScrollArea, QFrame, QSplitter,
    QMessageBox, QApplication, QLineEdit, QSizePolicy
)

from core.country_hopper_engine import (
    CountryHopperEngine, CountryHopperTour, COUNTRY_FLAGS,
    HOPPER_ROUTES, EUROPEAN_HUBS
)

# Ordered list of Hub IDs for the Step 1 Origin Hub selector
ORDERED_ORIGIN_HUB_IDS = [
    # UK Hubs
    "LON", "BRS", "MAN", "EDI", "BHM", "NCL", "CWL",
    # Spain & Italy Hubs
    "BCN", "MAD", "MXP", "VCE", "FCO", "BZO",
    # Germany Hubs
    "BER", "MUC", "CGN", "FRA", "HAM",
    # France & Benelux Hubs
    "CDG", "LYS", "NCE", "AMS", "BRU",
    # Alpine & Central Europe Hubs
    "ZRH", "BSL", "GVA", "VIE", "SZG", "INN", "PRG", "BRQ",
    # Eastern & Nordic Hubs
    "KRK", "WAW", "BTS", "BUD", "CPH", "MMX", "ARN", "GOT", "HEL", "OSL",
]


class LiveHopScanWorker(QThread):
    """Background worker that scans live Google Flights one-way fares in parallel
    for both active tour timeline legs AND right-hand candidate onward flight cards.
    """
    leg_updated = pyqtSignal(int, dict)
    scan_finished = pyqtSignal(int)

    def __init__(self, engine, legs_snapshot, candidate_queries=None, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.legs_snapshot = legs_snapshot or []
        self.candidate_queries = candidate_queries or []  # list of (from_iata, to_iata, depart_date)

    def run(self):
        from concurrent.futures import ThreadPoolExecutor, as_completed
        updated_count = 0

        # 1. Scan active tour timeline legs first
        for idx, leg in enumerate(self.legs_snapshot):
            if leg.get("mode") != "flight":
                continue
            f_iata = leg.get("from_iata")
            t_iata = leg.get("to_iata")
            dep_date = leg.get("depart_date")
            if f_iata and t_iata and dep_date:
                res = self.engine.scan_live_hop_price(f_iata, t_iata, dep_date)
                if res:
                    updated_count += 1
                    self.leg_updated.emit(idx, res)

        # 2. Scan right-hand candidate onward flight hops in parallel
        if self.candidate_queries:
            with ThreadPoolExecutor(max_workers=4) as ex:
                futs = {
                    ex.submit(self.engine.scan_live_hop_price, f_c, t_c, d_s): (f_c, t_c, d_s)
                    for (f_c, t_c, d_s) in self.candidate_queries
                }
                for f in as_completed(futs):
                    try:
                        res = f.result()
                        if res:
                            updated_count += 1
                    except Exception:
                        pass

        self.scan_finished.emit(updated_count)


class CountryHopperView(QWidget):
    """Interactive multi-city & multi-country groundhopper itinerary planner & booking hub."""
    show_on_map_requested = pyqtSignal(list)   # list of country names in itinerary
    view_dossier_requested = pyqtSignal(dict)  # trip dict to view full guide

    def __init__(self, pricing_engine, all_trips, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.all_trips = all_trips or []
        self.engine = CountryHopperEngine(pricing_engine, self.all_trips)

        # Load user preference for matchday sync (default False = Pure Travel Mode)
        self.match_sync = bool(self.pricing_engine.config.get("matchday_sync", False))

        # Default start date: next upcoming Friday
        today = date.today()
        days_ahead = (4 - today.weekday()) % 7  # 4 is Friday
        if days_ahead == 0:
            days_ahead = 7
        next_friday = (today + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
        if next_friday < "2026-11-20":
            next_friday = "2026-11-20"

        self.is_dark = (self.pricing_engine.config.get("theme", "dark") == "dark")
        self.current_origin = self.pricing_engine.config.get("origin", "LON")

        self.tour = CountryHopperTour(
            "United Kingdom",
            start_date=next_friday,
            engine=self.engine,
            match_sync=self.match_sync,
            start_hub=self.current_origin if self.current_origin in EUROPEAN_HUBS else "LON"
        )
        self.tour.home_airport = self.current_origin

        # Internal refs for stable in-place updates without widget destruction
        self.leg_card_refs = []
        self.return_leg_widgets = {}
        self.origin_widgets = {}
        self.live_worker = None

        # Right pane mode: "explore" (Add Next Stop) or "book" (Review & Book Tour)
        self.right_pane_mode = "explore"
        self.hotel_tier = "standard"     # "budget", "standard", "premium"
        self.booked_items = set()        # Set of checklist keys marked as booked by user

        # Right pane filter states
        self.hop_search_query = ""
        self.hop_country_filter = "ALL"
        self.hop_mode_filter = "all"     # "all", "train", "flight"
        self.hop_sort_order = "price"    # "price", "duration", "alpha", "matches"

        self.init_ui()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w = self.width()
        if hasattr(self, "splitter") and self.splitter:
            if w < 760:
                if self.splitter.orientation() != Qt.Orientation.Vertical:
                    self.splitter.setOrientation(Qt.Orientation.Vertical)
            else:
                if self.splitter.orientation() != Qt.Orientation.Horizontal:
                    self.splitter.setOrientation(Qt.Orientation.Horizontal)

    def _fmt_price(self, gbp_val):
        """Formats a GBP amount in the user's active currency via PricingEngine."""
        if gbp_val is None:
            return "Unquoted"
        if self.pricing_engine and hasattr(self.pricing_engine, "format_money"):
            return self.pricing_engine.format_money(gbp_val)
        return f"£{gbp_val}"

    def set_theme(self, is_dark):
        self.is_dark = is_dark
        self.apply_theme_styles()
        self._update_match_sync_btn_style()
        self._update_right_mode_buttons()
        self.render_view()

    def apply_theme_styles(self):
        border_col = "rgba(255, 255, 255, 0.08)" if self.is_dark else "rgba(15, 23, 42, 0.09)"
        top_bg = "#181a24" if self.is_dark else "#ffffff"
        if hasattr(self, "top_bar") and self.top_bar:
            self.top_bar.setObjectName("hopperTopBar")
            self.top_bar.setStyleSheet(
                f"QFrame#hopperTopBar {{ background: {top_bg}; border-radius: 10px; border: 1px solid {border_col}; }}"
            )
        if hasattr(self, "timeline_container") and self.timeline_container:
            self.timeline_container.setStyleSheet("background: transparent;")
        if hasattr(self, "hops_container") and self.hops_container:
            self.hops_container.setStyleSheet("background: transparent;")
        if hasattr(self, "breadcrumb_bar") and self.breadcrumb_bar:
            self.breadcrumb_bar.setObjectName("breadcrumbBar")
            self.breadcrumb_bar.setStyleSheet(
                f"QFrame#breadcrumbBar {{ background: {'#121420' if self.is_dark else '#f8fafc'}; "
                f"border-radius: 6px; border: 1px solid {border_col}; }}"
            )

    def _update_match_sync_btn_style(self):
        if not hasattr(self, "btn_match_sync") or not self.btn_match_sync:
            return
        if self.match_sync:
            self.btn_match_sync.setText("🏒 Matchday Sync: ON")
            self.btn_match_sync.setToolTip("Matchday Sync is ON: Planning around live hockey games. Click to switch to Pure Travel Mode.")
            self.btn_match_sync.setStyleSheet(
                "QPushButton { background: #0284c7; color: #ffffff; border: 1px solid #38bdf8; "
                "border-radius: 6px; font-weight: bold; font-size: 11px; padding: 2px 10px; } "
                "QPushButton:hover { background: #0369a1; }"
            )
        else:
            self.btn_match_sync.setText("🌍 Pure Travel: Free Dates")
            self.btn_match_sync.setToolTip("Pure Travel Mode: Plan any city/airport & country hops on ANY dates without matchday constraints.")
            self.btn_match_sync.setStyleSheet(
                "QPushButton { background: rgba(51, 65, 85, 0.7); color: #cbd5e1; border: 1px solid rgba(255,255,255,0.18); "
                "border-radius: 6px; font-weight: bold; font-size: 11px; padding: 2px 10px; } "
                "QPushButton:hover { background: #3b82f6; color: #fff; }"
                if self.is_dark else
                "QPushButton { background: #f1f5f9; color: #334155; border: 1px solid #cbd5e1; "
                "border-radius: 6px; font-weight: bold; font-size: 11px; padding: 2px 10px; } "
                "QPushButton:hover { background: #0284c7; color: #fff; }"
            )

    def on_toggle_match_sync(self):
        """Toggles between Pure Travel Mode and Hockey Matchday Sync Mode."""
        self.match_sync = not self.match_sync
        self.tour.set_match_sync(self.match_sync)
        self.pricing_engine.config["matchday_sync"] = self.match_sync
        self.pricing_engine.save_config()
        self._update_match_sync_btn_style()
        self.render_view()

    def _btn_sec_style(self, font_size="11px", padding="2px 8px"):
        """Returns crisp, high-contrast secondary button styles preventing unstyled dark text in dark mode."""
        if self.is_dark:
            return (
                f"QPushButton {{ background: #24283b; color: #f8fafc; border: 1px solid rgba(255, 255, 255, 0.20); "
                f"border-radius: 6px; font-weight: 600; font-size: {font_size}; padding: {padding}; }} "
                f"QPushButton:hover {{ background: #2f354f; color: #ffffff; border-color: #38bdf8; }} "
                f"QPushButton:pressed {{ background: #191c2b; }}"
            )
        else:
            return (
                f"QPushButton {{ background: #f1f5f9; color: #0f172a; border: 1px solid #cbd5e1; "
                f"border-radius: 6px; font-weight: 600; font-size: {font_size}; padding: {padding}; }} "
                f"QPushButton:hover {{ background: #e2e8f0; color: #0f172a; border-color: #94a3b8; }} "
                f"QPushButton:pressed {{ background: #cbd5e1; }}"
            )

    def _btn_pri_style(self, font_size="11px", padding="2px 8px"):
        """Returns bright primary action button style."""
        return (
            f"QPushButton {{ background: #0284c7; color: #ffffff; border: 1px solid #38bdf8; "
            f"border-radius: 6px; font-weight: 700; font-size: {font_size}; padding: {padding}; }} "
            f"QPushButton:hover {{ background: #0369a1; }} "
            f"QPushButton:pressed {{ background: #075985; }}"
        )

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 12, 14, 12)
        main_layout.setSpacing(10)

        # 1. Top Ribbon: Grand Tour Metrics & Controls
        self.top_bar = QFrame()
        tbl = QVBoxLayout(self.top_bar)
        tbl.setContentsMargins(12, 10, 12, 10)
        tbl.setSpacing(8)

        # Row 1: Title, Sync Toggle, Presets & Action Buttons
        r1 = QHBoxLayout()
        r1.setSpacing(6)

        self.title_lbl = QLabel("<b style='font-size: 15px;'>🧳 Airport & Country Hopper</b>")
        r1.addWidget(self.title_lbl)

        # Matchday Sync Toggle Button
        self.btn_match_sync = QPushButton()
        self.btn_match_sync.setFixedHeight(28)
        self.btn_match_sync.setCheckable(True)
        self.btn_match_sync.setChecked(self.match_sync)
        self.btn_match_sync.clicked.connect(self.on_toggle_match_sync)
        self._update_match_sync_btn_style()
        r1.addWidget(self.btn_match_sync)

        r1.addStretch()

        lbl_presets = QLabel("<b>Presets:</b>")
        lbl_presets.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        r1.addWidget(lbl_presets)

        self.preset_combo = QComboBox()
        self.preset_combo.setObjectName("pillCombo")
        self.preset_combo.setFixedHeight(28)
        self.preset_combo.setMinimumWidth(195)
        self.preset_combo.setMaximumWidth(240)
        self.preset_combo.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.preset_combo.setMinimumContentsLength(10)
        self.preset_combo.addItem("Select Tour Blueprint...", "")
        for p in self.engine.get_preset_tours():
            self.preset_combo.addItem(f"{p['badge']} {p['title']}", p["id"])
        self.preset_combo.currentIndexChanged.connect(self.on_preset_selected)
        r1.addWidget(self.preset_combo)

        self.btn_live_scan = QPushButton("📡 Scan Live Fares")
        self.btn_live_scan.setProperty("class", "secondaryBtn")
        self.btn_live_scan.setFixedHeight(28)
        self.btn_live_scan.setToolTip("Query live Google Flights fares for all flight legs in your active itinerary")
        self.btn_live_scan.clicked.connect(self.on_scan_live_fares)
        r1.addWidget(self.btn_live_scan)

        self.btn_reset = QPushButton("Reset")
        self.btn_reset.setProperty("class", "secondaryBtn")
        self.btn_reset.setFixedHeight(28)
        self.btn_reset.setToolTip("Clear legs and start a fresh itinerary")
        self.btn_reset.clicked.connect(self.on_reset_clicked)
        r1.addWidget(self.btn_reset)

        self.btn_copy = QPushButton("Copy Plan")
        self.btn_copy.setProperty("class", "secondaryBtn")
        self.btn_copy.setFixedHeight(28)
        self.btn_copy.setToolTip("Copy clean markdown itinerary with exact airport/station codes & booking links")
        self.btn_copy.clicked.connect(self.on_copy_itinerary)
        r1.addWidget(self.btn_copy)

        self.btn_map = QPushButton("🗺️ Map")
        self.btn_map.setProperty("class", "secondaryBtn")
        self.btn_map.setFixedHeight(28)
        self.btn_map.setToolTip("Plot and view all tour countries and arenas on the Europe map")
        self.btn_map.clicked.connect(self.on_show_on_map)
        r1.addWidget(self.btn_map)

        tbl.addLayout(r1)

        # Row 2: Metrics Strip
        self.metrics_strip = QHBoxLayout()
        self.metrics_strip.setSpacing(6)

        self.badge_cost = QLabel("💰 Transit: £0")
        self.badge_cost.setObjectName("priceTag")
        self.metrics_strip.addWidget(self.badge_cost)

        self.badge_countries = QLabel("🌍 1 Country")
        self.badge_countries.setObjectName("intelChipBlue")
        self.metrics_strip.addWidget(self.badge_countries)

        self.badge_matches = QLabel("🏒 0 Matches")
        self.badge_matches.setObjectName("intelChipGreen")
        self.metrics_strip.addWidget(self.badge_matches)

        self.badge_nights = QLabel("🌙 0 Nights")
        self.badge_nights.setObjectName("dhBadge")
        self.metrics_strip.addWidget(self.badge_nights)

        self.metrics_strip.addStretch()

        self.btn_loop = QPushButton("🏠 Loop Back to Origin")
        self.btn_loop.setProperty("class", "secondaryBtn")
        self.btn_loop.setFixedHeight(28)
        self.btn_loop.setToolTip("Calculate and add final return flight or train back to your starting airport/station")
        self.btn_loop.clicked.connect(self.toggle_loop)
        self.metrics_strip.addWidget(self.btn_loop)

        self.btn_review_book = QPushButton("🎫 Review & Book Tour")
        self.btn_review_book.setProperty("class", "primaryBtn")
        self.btn_review_book.setFixedHeight(28)
        self.btn_review_book.setToolTip("Open the step-by-step Booking Command Center for all flights, trains, and hotels")
        self.btn_review_book.clicked.connect(self.on_toggle_review_book_mode)
        self.metrics_strip.addWidget(self.btn_review_book)

        tbl.addLayout(self.metrics_strip)

        # Row 3: Visual Route Breadcrumb Chain (Full City/Airport Itinerary At A Glance)
        self.breadcrumb_bar = QFrame()
        self.breadcrumb_layout = QHBoxLayout(self.breadcrumb_bar)
        self.breadcrumb_layout.setContentsMargins(8, 4, 8, 4)
        self.breadcrumb_layout.setSpacing(6)
        tbl.addWidget(self.breadcrumb_bar)

        main_layout.addWidget(self.top_bar)

        # 2. Main Work Area: Splitter (Left: Tour Timeline | Right: Onward Hop Finder OR Booking Command Center)
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)

        # Pane A: Tour Timeline (Left)
        timeline_widget = QWidget()
        tl_layout = QVBoxLayout(timeline_widget)
        tl_layout.setContentsMargins(0, 0, 4, 0)
        tl_layout.setSpacing(6)

        hdr_tl = QLabel("<b style='font-size: 13px;'>📍 Your Tour Timeline (Airports, Stations & Dates)</b>")
        hdr_tl.setStyleSheet("color: #38bdf8; font-weight: bold;")
        tl_layout.addWidget(hdr_tl)

        self.timeline_scroll = QScrollArea()
        self.timeline_scroll.setWidgetResizable(True)
        self.timeline_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        from ui.smooth_scroll import setup_fast_scrolling
        setup_fast_scrolling(self.timeline_scroll, base_step=75)

        self.timeline_container = QWidget()
        self.timeline_vbox = QVBoxLayout(self.timeline_container)
        self.timeline_vbox.setContentsMargins(0, 0, 6, 0)
        self.timeline_vbox.setSpacing(10)
        self.timeline_vbox.addStretch()

        self.timeline_scroll.setWidget(self.timeline_container)
        tl_layout.addWidget(self.timeline_scroll)
        timeline_widget.setMinimumWidth(320)
        self.splitter.addWidget(timeline_widget)

        # Pane B: Right Pane (Mode Switcher: [➕ Add Next Stop] | [🎫 Review & Book Tour])
        hops_widget = QWidget()
        hops_widget.setMinimumWidth(320)
        hw_layout = QVBoxLayout(hops_widget)
        hw_layout.setContentsMargins(4, 0, 0, 0)
        hw_layout.setSpacing(6)

        # Mode Switcher Bar at top of Right Pane
        mode_switch_row = QHBoxLayout()
        mode_switch_row.setSpacing(6)

        self.btn_mode_explore = QPushButton("➕ Add Next Stop (Hop Finder)")
        self.btn_mode_explore.setFixedHeight(30)
        self.btn_mode_explore.setCheckable(True)
        self.btn_mode_explore.setChecked(True)
        self.btn_mode_explore.clicked.connect(lambda: self.set_right_pane_mode("explore"))
        mode_switch_row.addWidget(self.btn_mode_explore, 1)

        self.btn_mode_book = QPushButton("🎫 Review & Book Tour (0 Legs)")
        self.btn_mode_book.setFixedHeight(30)
        self.btn_mode_book.setCheckable(True)
        self.btn_mode_book.clicked.connect(lambda: self.set_right_pane_mode("book"))
        mode_switch_row.addWidget(self.btn_mode_book, 1)

        hw_layout.addLayout(mode_switch_row)
        self._update_right_mode_buttons()

        self.hops_hdr_lbl = QLabel("<b style='font-size: 13px;'>✨ Choose Next Airport / Station Hop</b>")
        self.hops_hdr_lbl.setStyleSheet("color: #38bdf8; font-weight: bold;")
        hw_layout.addWidget(self.hops_hdr_lbl)

        self.hops_sub_lbl = QLabel("Direct city-to-city flights and high-speed rail corridors:")
        self.hops_sub_lbl.setStyleSheet("font-size: 11px; color: #94a3b8;")
        hw_layout.addWidget(self.hops_sub_lbl)

        # Search, Country Filter, Mode Filter and Sort Row for Onward Hops
        self.hops_filter_frame = QFrame()
        hff_l = QHBoxLayout(self.hops_filter_frame)
        hff_l.setContentsMargins(0, 2, 0, 4)
        hff_l.setSpacing(5)

        self.hops_search_input = QLineEdit()
        self.hops_search_input.setPlaceholderText("🔍 City, IATA (BCN, MXP) or country...")
        self.hops_search_input.setFixedHeight(28)
        self.hops_search_input.textChanged.connect(self.on_hops_search_changed)
        hff_l.addWidget(self.hops_search_input, 2)

        # Country Filter Dropdown
        self.hops_country_combo = QComboBox()
        self.hops_country_combo.setFixedHeight(26)
        self.hops_country_combo.setMinimumWidth(115)
        self.hops_country_combo.addItem("🌍 All Countries", "ALL")
        for cname in [
            "Italy", "Spain", "Germany", "Switzerland", "France", "Austria",
            "Czechia", "Netherlands", "Belgium", "Poland", "Sweden", "Denmark",
            "Finland", "Slovakia", "Hungary", "Norway", "United Kingdom"
        ]:
            fl = COUNTRY_FLAGS.get(cname, "🌍")
            self.hops_country_combo.addItem(f"{fl} {cname}", cname)
        self.hops_country_combo.currentIndexChanged.connect(self.on_hops_country_filter_changed)
        hff_l.addWidget(self.hops_country_combo)

        self.btn_filter_all = QPushButton("All")
        self.btn_filter_all.setFixedHeight(26)
        self.btn_filter_all.setCheckable(True)
        self.btn_filter_all.setChecked(True)
        self.btn_filter_all.clicked.connect(lambda: self.set_hop_mode_filter("all"))
        hff_l.addWidget(self.btn_filter_all)

        self.btn_filter_train = QPushButton("🚆 Rail")
        self.btn_filter_train.setFixedHeight(26)
        self.btn_filter_train.setCheckable(True)
        self.btn_filter_train.clicked.connect(lambda: self.set_hop_mode_filter("train"))
        hff_l.addWidget(self.btn_filter_train)

        self.btn_filter_flight = QPushButton("✈️ Air")
        self.btn_filter_flight.setFixedHeight(26)
        self.btn_filter_flight.setCheckable(True)
        self.btn_filter_flight.clicked.connect(lambda: self.set_hop_mode_filter("flight"))
        hff_l.addWidget(self.btn_filter_flight)

        self.hops_sort_combo = QComboBox()
        self.hops_sort_combo.setFixedHeight(26)
        self.hops_sort_combo.addItem("Lowest Price", "price")
        self.hops_sort_combo.addItem("Fastest", "duration")
        self.hops_sort_combo.addItem("A–Z", "alpha")
        self.hops_sort_combo.addItem("Most Matches", "matches")
        self.hops_sort_combo.currentIndexChanged.connect(self.on_hops_sort_changed)
        hff_l.addWidget(self.hops_sort_combo)

        hw_layout.addWidget(self.hops_filter_frame)
        self._update_hop_filter_buttons()

        self.hops_scroll = QScrollArea()
        self.hops_scroll.setWidgetResizable(True)
        self.hops_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        setup_fast_scrolling(self.hops_scroll, base_step=75)

        self.hops_container = QWidget()
        self.hops_vbox = QVBoxLayout(self.hops_container)
        self.hops_vbox.setContentsMargins(0, 0, 6, 0)
        self.hops_vbox.setSpacing(8)
        self.hops_vbox.addStretch()

        self.hops_scroll.setWidget(self.hops_container)
        hw_layout.addWidget(self.hops_scroll)
        self.splitter.addWidget(hops_widget)

        # Initial ratio: 52% timeline, 48% right pane
        self.splitter.setSizes([540, 500])
        main_layout.addWidget(self.splitter, 1)

        self.apply_theme_styles()
        self.render_view()

    def _update_right_mode_buttons(self):
        """Styles the two right-pane mode tabs ([➕ Add Next Stop] vs [🎫 Review & Book Tour])."""
        if not hasattr(self, "btn_mode_explore") or not hasattr(self, "btn_mode_book"):
            return

        active_explore = (
            "QPushButton { background: #0284c7; color: #ffffff; border: 1px solid #38bdf8; "
            "border-radius: 6px; font-weight: bold; font-size: 11.5px; padding: 4px 10px; }"
        )
        active_book = (
            "QPushButton { background: #16a34a; color: #ffffff; border: 1px solid #4ade80; "
            "border-radius: 6px; font-weight: bold; font-size: 11.5px; padding: 4px 10px; }"
        )
        inactive = (
            "QPushButton { background: rgba(255, 255, 255, 0.08); color: #f8fafc; border: 1px solid rgba(255, 255, 255, 0.20); "
            "border-radius: 6px; font-weight: bold; font-size: 11.5px; padding: 4px 10px; } "
            "QPushButton:hover { background: rgba(255, 255, 255, 0.16); color: #ffffff; border-color: #38bdf8; }"
            if self.is_dark else
            "QPushButton { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; "
            "border-radius: 6px; font-weight: bold; font-size: 11.5px; padding: 4px 10px; } "
            "QPushButton:hover { background: #e2e8f0; color: #0f172a; border-color: #94a3b8; }"
        )

        legs_cnt = len(self.tour.legs) + (1 if self.tour.return_leg else 0)
        self.btn_mode_book.setText(f"🎫 Review & Book Tour ({legs_cnt} {'Leg' if legs_cnt == 1 else 'Legs'})")
        self.btn_mode_explore.setChecked(self.right_pane_mode == "explore")
        self.btn_mode_book.setChecked(self.right_pane_mode == "book")

        self.btn_mode_explore.setStyleSheet(active_explore if self.right_pane_mode == "explore" else inactive)
        self.btn_mode_book.setStyleSheet(active_book if self.right_pane_mode == "book" else inactive)

    def set_right_pane_mode(self, mode):
        """Switches the right pane between 'explore' (Hop Finder) and 'book' (Booking Command Center)."""
        self.right_pane_mode = mode
        self._update_right_mode_buttons()
        if hasattr(self, "hops_filter_frame"):
            self.hops_filter_frame.setVisible(mode == "explore")
        self.render_onward_hops()
        self.update_summary_metrics()

    def on_toggle_review_book_mode(self):
        """Toggles between Review & Book mode and Add Stops mode."""
        new_mode = "explore" if self.right_pane_mode == "book" else "book"
        self.set_right_pane_mode(new_mode)

    def _update_hop_filter_buttons(self):
        """Updates styling on filter pills in the right pane."""
        active_style = (
            "QPushButton { background: #0284c7; color: #ffffff; border: 1px solid #38bdf8; "
            "border-radius: 4px; font-weight: bold; font-size: 10.5px; padding: 2px 8px; }"
        )
        inactive_style = (
            "QPushButton { background: rgba(255, 255, 255, 0.08); color: #f8fafc; border: 1px solid rgba(255, 255, 255, 0.20); "
            "border-radius: 4px; font-size: 10.5px; font-weight: 600; padding: 2px 8px; } QPushButton:hover { background: rgba(255,255,255,0.16); color: #ffffff; border-color: #38bdf8; }"
            if self.is_dark else
            "QPushButton { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; "
            "border-radius: 4px; font-size: 10.5px; padding: 2px 8px; } QPushButton:hover { background: #e2e8f0; border-color: #94a3b8; }"
        )

        self.btn_filter_all.setStyleSheet(active_style if self.hop_mode_filter == "all" else inactive_style)
        self.btn_filter_train.setStyleSheet(active_style if self.hop_mode_filter == "train" else inactive_style)
        self.btn_filter_flight.setStyleSheet(active_style if self.hop_mode_filter == "flight" else inactive_style)

    def set_hop_mode_filter(self, mode):
        self.hop_mode_filter = mode
        self.btn_filter_all.setChecked(mode == "all")
        self.btn_filter_train.setChecked(mode == "train")
        self.btn_filter_flight.setChecked(mode == "flight")
        self._update_hop_filter_buttons()
        self.render_onward_hops()

    def on_hops_search_changed(self, text):
        self.hop_search_query = (text or "").strip().lower()
        self.render_onward_hops()

    def on_hops_country_filter_changed(self, _):
        self.hop_country_filter = self.hops_country_combo.currentData() or "ALL"
        self.render_onward_hops()

    def on_hops_sort_changed(self, _):
        self.hop_sort_order = self.hops_sort_combo.currentData() or "price"
        self.render_onward_hops()

    def render_view(self):
        """Refreshes Tour Timeline, Onward Hops / Booking Hub, Route Breadcrumbs, and Summary Metrics."""
        if self.tour.start_country == "United Kingdom" and self.current_origin in EUROPEAN_HUBS:
            if self.tour.start_hub != self.current_origin and not self.tour.legs:
                self.tour.set_start_country(self.current_origin)
            elif self.tour.legs:
                self.tour.home_airport = self.current_origin
                self.tour._recalculate_leg_pricing(self.tour.legs[0])
                if self.tour.is_loop_closed:
                    self.tour.close_loop()

        self._update_right_mode_buttons()
        if hasattr(self, "hops_filter_frame"):
            self.hops_filter_frame.setVisible(self.right_pane_mode == "explore")
        self.rebuild_timeline()
        self.render_onward_hops()
        self.update_summary_metrics()
        self.update_breadcrumb_bar()

    def update_summary_metrics(self):
        """Updates top ribbon summary metrics."""
        total_p = self.tour.total_cost_gbp()
        formatted_p = self._fmt_price(total_p)
        if hasattr(self.tour, "has_unquoted_legs") and self.tour.has_unquoted_legs():
            self.badge_cost.setText(f"💰 Transit: ~{formatted_p}* (+Unquoted Air)")
            self.badge_cost.setToolTip("Some flight legs have no live quotes yet. Click 🔄 Live-Sync Fares to quote real-time fares.")
        else:
            self.badge_cost.setText(f"💰 Transit: {formatted_p}")
            self.badge_cost.setToolTip("Total verified transit cost across all legs.")

        cnt_countries = self.tour.total_countries_count()
        cnt_stops = len(self.tour.legs) + 1
        self.badge_countries.setText(
            f"🌍 {cnt_countries} {'Country' if cnt_countries == 1 else 'Countries'} • {cnt_stops} {'Hub' if cnt_stops == 1 else 'Hubs'}"
        )

        if self.match_sync:
            cnt_matches = self.tour.total_matches_count()
            self.badge_matches.setText(f"🏒 {cnt_matches} {'Match' if cnt_matches == 1 else 'Matches'}")
            self.badge_matches.setObjectName("intelChipGreen")
        else:
            trains_cnt = sum(1 for l in self.tour.legs if l.get("mode") == "train")
            flights_cnt = sum(1 for l in self.tour.legs if l.get("mode") == "flight")
            if self.tour.return_leg:
                if self.tour.return_leg.get("mode") == "train":
                    trains_cnt += 1
                else:
                    flights_cnt += 1
            self.badge_matches.setText(f"🚆 {trains_cnt} Rail • ✈️ {flights_cnt} Air")
            self.badge_matches.setObjectName("intelChipBlue")

        self.badge_matches.style().unpolish(self.badge_matches)
        self.badge_matches.style().polish(self.badge_matches)

        nights = self.tour.total_nights()
        self.badge_nights.setText(f"🌙 {nights} Nights")

        start_hub_info = EUROPEAN_HUBS.get(self.tour.start_hub, {})
        origin_short = start_hub_info.get("city", self.tour.start_country)
        if self.tour.is_loop_closed:
            self.btn_loop.setText("🔓 Remove Return")
            self.btn_loop.setProperty("class", "secondaryBtn")
        else:
            self.btn_loop.setText(f"🏠 Loop Back to {origin_short}")
            self.btn_loop.setProperty("class", "secondaryBtn")
        self.btn_loop.style().unpolish(self.btn_loop)
        self.btn_loop.style().polish(self.btn_loop)

        if hasattr(self, "btn_review_book"):
            legs_cnt = len(self.tour.legs) + (1 if self.tour.return_leg else 0)
            if self.right_pane_mode == "book":
                self.btn_review_book.setText("➕ Add More Stops")
            else:
                self.btn_review_book.setText(f"🎫 Book Tour ({legs_cnt})" if legs_cnt else "🎫 Review & Book Tour")

    def update_breadcrumb_bar(self):
        """Builds a visual horizontal breadcrumb chain: Origin Hub -> Leg 1 -> Hub 2 -> Leg 2 -> Hub 3 -> Return."""
        while self.breadcrumb_layout.count():
            item = self.breadcrumb_layout.takeAt(0)
            if item.widget():
                w = item.widget()
                w.hide()
                w.setParent(None)
                w.deleteLater()

        text_sub = "#cbd5e1" if self.is_dark else "#64748b"

        # Origin Node
        o_flag = COUNTRY_FLAGS.get(self.tour.start_country, "🇬🇧")
        o_hub = EUROPEAN_HUBS.get(self.tour.start_hub)
        o_label = f"{o_hub['city']} ({o_hub['iata']})" if o_hub else self.tour.start_country
        o_node = QLabel(f"<b>🏁 {o_flag} {o_label}</b>")
        o_node.setObjectName("intelChipBlue")
        o_node.setStyleSheet("padding: 3px 8px; font-size: 11px; font-weight: bold;")
        self.breadcrumb_layout.addWidget(o_node)

        for idx, leg in enumerate(self.tour.legs, 1):
            mode_icon = "🚆" if leg.get("mode") == "train" else ("⛴️" if leg.get("mode") == "ferry" else "✈️")
            is_verified = bool(leg.get("is_live")) or leg.get("mode") in ("train", "ferry")
            pill_txt = f"{mode_icon} {self._fmt_price(leg.get('price_gbp', 0))}" if is_verified else f"{mode_icon} Unquoted"
            t_pill = QLabel(pill_txt)
            t_pill.setStyleSheet(
                f"color: {'#38bdf8' if self.is_dark else '#0284c7'}; font-size: 10.5px; font-weight: bold; padding: 2px 4px;"
            )
            t_pill.setToolTip(f"{leg.get('operator')} ({leg.get('duration_str')}) • {leg.get('price_badge', '')}")
            arr_lbl = QLabel("➔")
            arr_lbl.setStyleSheet(f"color: {text_sub}; font-size: 11px;")

            self.breadcrumb_layout.addWidget(arr_lbl)
            self.breadcrumb_layout.addWidget(t_pill)

            # Destination Hub + Country Node
            d_flag = COUNTRY_FLAGS.get(leg["to_country"], "🌍")
            nights = self.tour.get_leg_duration_nights(idx - 1)
            city_short = str(leg.get("to_city") or leg["to_country"]).split("/")[0].strip()
            d_node = QLabel(f"<b>{d_flag} {city_short}</b> ({nights}N)")
            d_node.setObjectName("intelChipGreen" if self.match_sync and leg.get("hockey_fixtures") else "pillCombo")
            d_node.setStyleSheet("padding: 3px 8px; font-size: 11px; font-weight: bold;")
            self.breadcrumb_layout.addWidget(d_node)

        # Return Leg (if closed)
        if self.tour.return_leg:
            r = self.tour.return_leg
            r_icon = "🚆" if r.get("mode") == "train" else "✈️"
            arr_ret = QLabel("➔")
            arr_ret.setStyleSheet(f"color: {text_sub}; font-size: 11px;")
            self.breadcrumb_layout.addWidget(arr_ret)

            is_ret_verified = bool(r.get("is_live")) or r.get("mode") in ("train", "ferry")
            r_pill_txt = f"<b>🏠 Return</b> ({r_icon} {self._fmt_price(r.get('price_gbp', 0))})" if is_ret_verified else f"<b>🏠 Return</b> ({r_icon} Unquoted)"
            r_node = QLabel(r_pill_txt)
            r_node.setObjectName("priceTag")
            r_node.setStyleSheet("padding: 3px 8px; font-size: 11px; font-weight: bold;")
            self.breadcrumb_layout.addWidget(r_node)

        self.breadcrumb_layout.addStretch()

    def rebuild_timeline(self):
        """Draws the step-by-step tour timeline in the left pane and stores component references."""
        while self.timeline_vbox.count() > 1:
            child = self.timeline_vbox.takeAt(0)
            if child.widget():
                w = child.widget()
                w.hide()
                w.setParent(None)
                w.deleteLater()

        self.leg_card_refs.clear()
        self.return_leg_widgets.clear()
        self.origin_widgets.clear()

        card_bg = "#1a1e2b" if self.is_dark else "#ffffff"
        border_col = "rgba(255, 255, 255, 0.12)" if self.is_dark else "#e2e8f0"
        text_main = "#ffffff" if self.is_dark else "#0f172a"
        text_sub = "#cbd5e1" if self.is_dark else "#64748b"

        # 1. Starting Origin Card (Step 1)
        origin_card = QFrame()
        origin_card.setObjectName("originCard")
        origin_card.setStyleSheet(f"QFrame#originCard {{ background: {card_bg}; border: 1px solid {border_col}; border-radius: 8px; }}")
        ocl = QVBoxLayout(origin_card)
        ocl.setContentsMargins(14, 12, 14, 12)
        ocl.setSpacing(8)

        # Header Row: Step 1 Badge
        r_hdr = QHBoxLayout()
        r_hdr.setSpacing(8)
        lbl_step1 = QLabel("<b>STEP 1: ORIGIN AIRPORT / RAIL HUB</b>")
        lbl_step1.setObjectName("intelChipBlue")
        lbl_step1.setStyleSheet(
            "QLabel { font-size: 10px; font-weight: bold; padding: 2px 7px; border-radius: 5px; "
            "background: rgba(59, 130, 246, 0.22); color: #60a5fa; border: 1px solid rgba(96, 165, 250, 0.40); }"
            if self.is_dark else
            "QLabel { font-size: 10px; font-weight: bold; padding: 2px 7px; border-radius: 5px; "
            "background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd; }"
        )
        r_hdr.addWidget(lbl_step1)
        r_hdr.addStretch()
        ocl.addLayout(r_hdr)

        # Origin Selection Row: Full width dropdown for flag, country, and hub label
        country_combo = QComboBox()
        country_combo.setObjectName("pillCombo")
        country_combo.setFixedHeight(32)
        country_combo.setMinimumWidth(260)
        country_combo.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        country_combo.setStyleSheet(
            "QComboBox { background: #24283b; color: #ffffff; border: 1px solid rgba(255, 255, 255, 0.20); "
            "border-radius: 6px; padding: 2px 10px; font-size: 12px; font-weight: 600; } "
            "QComboBox:hover { border-color: #38bdf8; } "
            "QComboBox QAbstractItemView { background: #1e2230; color: #ffffff; selection-background-color: #0284c7; selection-color: #ffffff; padding: 4px; }"
            if self.is_dark else
            "QComboBox { background: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; "
            "border-radius: 6px; padding: 2px 10px; font-size: 12px; font-weight: 600; } "
            "QComboBox:hover { border-color: #0284c7; } "
            "QComboBox QAbstractItemView { background: #ffffff; color: #0f172a; selection-background-color: #0284c7; selection-color: #ffffff; padding: 4px; }"
        )
        for hid in ORDERED_ORIGIN_HUB_IDS:
            hub = EUROPEAN_HUBS.get(hid)
            if not hub:
                continue
            cflag = COUNTRY_FLAGS.get(hub["country"], "🌍")
            country_combo.addItem(f"{cflag} {hub['country']} — {hub['short_label']}", hid)

        idx_cur = country_combo.findData(self.tour.start_hub)
        if idx_cur < 0:
            for i in range(country_combo.count()):
                hid = country_combo.itemData(i)
                if hid in EUROPEAN_HUBS and EUROPEAN_HUBS[hid]["country"] == self.tour.start_country:
                    idx_cur = i
                    break
        if idx_cur >= 0:
            country_combo.setCurrentIndex(idx_cur)
        else:
            country_combo.addItem(f"🌍 {self.tour.start_country}", self.tour.start_country)
            country_combo.setCurrentIndex(country_combo.count() - 1)
        country_combo.currentIndexChanged.connect(self.on_start_country_changed)
        ocl.addWidget(country_combo)

        # Start Date Row with Stepper & Quick Shift Buttons
        r_date = QHBoxLayout()
        r_date.setSpacing(6)

        lbl_sd = QLabel("Departure Date:")
        lbl_sd.setStyleSheet(f"font-size: 11px; color: {'#e2e8f0' if self.is_dark else '#475569'}; font-weight: bold;")
        r_date.addWidget(lbl_sd)

        start_date_edit = QDateEdit()
        start_date_edit.setCalendarPopup(True)
        start_date_edit.setFixedHeight(30)
        start_date_edit.setFixedWidth(145)
        start_date_edit.setDisplayFormat("yyyy-MM-dd")
        start_date_edit.setStyleSheet(
            "QDateEdit { background: #181c2b; color: #ffffff; border: 1px solid rgba(255, 255, 255, 0.22); "
            "border-radius: 6px; padding: 1px 4px; font-size: 12px; font-weight: 600; } "
            "QDateEdit:focus { border: 1.5px solid #38bdf8; } "
            "QDateEdit QLineEdit { color: #ffffff; background: transparent; border: none; font-size: 12px; font-weight: 600; } "
            "QDateEdit::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 22px; border-left: 1px solid rgba(255,255,255,0.15); background: rgba(255,255,255,0.06); }"
            if self.is_dark else
            "QDateEdit { background: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; "
            "border-radius: 6px; padding: 1px 4px; font-size: 12px; font-weight: 600; } "
            "QDateEdit:focus { border: 1.5px solid #0284c7; } "
            "QDateEdit QLineEdit { color: #0f172a; background: transparent; border: none; font-size: 12px; font-weight: 600; } "
            "QDateEdit::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 22px; border-left: 1px solid #e2e8f0; background: #f8fafc; }"
        )
        try:
            start_date_edit.setDate(QDate.fromString(self.tour.start_date, "yyyy-MM-dd"))
        except Exception:
            start_date_edit.setDate(QDate.currentDate())
        start_date_edit.userDateChanged.connect(self.on_start_date_changed)
        r_date.addWidget(start_date_edit)

        btn_prev_day = QPushButton("-1D")
        btn_prev_day.setProperty("class", "secondaryBtn")
        btn_prev_day.setFixedHeight(28)
        btn_prev_day.setMinimumWidth(38)
        btn_prev_day.setStyleSheet(self._btn_sec_style("11px", "2px 6px"))
        btn_prev_day.setToolTip("Shift departure date 1 day earlier (updates day-of-week fares)")
        btn_prev_day.clicked.connect(lambda: self.on_shift_start_date(-1))
        r_date.addWidget(btn_prev_day)

        btn_next_day = QPushButton("+1D")
        btn_next_day.setProperty("class", "secondaryBtn")
        btn_next_day.setFixedHeight(28)
        btn_next_day.setMinimumWidth(38)
        btn_next_day.setStyleSheet(self._btn_sec_style("11px", "2px 6px"))
        btn_next_day.setToolTip("Shift departure date 1 day later (updates day-of-week fares)")
        btn_next_day.clicked.connect(lambda: self.on_shift_start_date(1))
        r_date.addWidget(btn_next_day)

        btn_next_fri = QPushButton("Next Fri")
        btn_next_fri.setProperty("class", "secondaryBtn")
        btn_next_fri.setFixedHeight(28)
        btn_next_fri.setMinimumWidth(68)
        btn_next_fri.setStyleSheet(self._btn_sec_style("11px", "2px 6px"))
        btn_next_fri.setToolTip("Jump to next upcoming Friday")
        btn_next_fri.clicked.connect(self.on_jump_next_friday)
        r_date.addWidget(btn_next_fri)

        r_date.addStretch()
        ocl.addLayout(r_date)

        self.origin_widgets["card"] = origin_card
        self.origin_widgets["date_edit"] = start_date_edit
        self.origin_widgets["country_combo"] = country_combo
        self.timeline_vbox.insertWidget(self.timeline_vbox.count() - 1, origin_card)

        # 2. Hopped City / Country Legs
        for idx, leg in enumerate(self.tour.legs, 1):
            conn_frame = QFrame()
            conn_frame.setStyleSheet("background: transparent;")
            cfl = QHBoxLayout(conn_frame)
            cfl.setContentsMargins(14, 2, 10, 2)
            cfl.setSpacing(6)

            mode_icon = "🚆" if leg.get("mode") == "train" else ("⛴️" if leg.get("mode") == "ferry" else "✈️")
            is_verified = bool(leg.get("is_live")) or leg.get("mode") in ("train", "ferry")
            if is_verified:
                p_str = self._fmt_price(leg.get("price_gbp", 0))
                badge_str = leg.get("price_badge", "Calibrated")
                conn_lbl = QLabel(
                    f"⬇️ <b>{mode_icon} Leg {idx}:</b> {leg['from_city']} ➔ {leg['to_city']} "
                    f"({leg['duration_str']}) • <b>{p_str}</b> <span style='font-size:10px; color:{text_sub};'>[{badge_str}]</span>"
                )
                b_btn_text = leg.get("booking_label", "Book")
            else:
                conn_lbl = QLabel(
                    f"⬇️ <b>{mode_icon} Leg {idx}:</b> {leg['from_city']} ➔ {leg['to_city']} "
                    f"({leg['duration_str']}) • <span style='color: #94a3b8; font-weight: bold;'>Unquoted</span> <span style='font-size:10px; color:{text_sub};'>[⚪ Scan Needed]</span>"
                )
                carrier = leg.get("operator", "Flight").split("/")[0].strip()
                b_btn_text = f"Check Live on {carrier} ➔"

            conn_lbl.setStyleSheet(f"font-size: 11px; color: {'#38bdf8' if self.is_dark else '#0284c7'};")
            cfl.addWidget(conn_lbl)

            b_btn = QPushButton(b_btn_text)
            b_btn.setProperty("class", "primaryBtn")
            b_btn.setFixedHeight(22)
            b_btn.setStyleSheet(self._btn_pri_style("10px", "2px 8px"))
            b_btn.clicked.connect(lambda _, i=idx - 1: self.on_open_leg_booking(i))
            cfl.addWidget(b_btn)

            cfl.addStretch()
            self.timeline_vbox.insertWidget(self.timeline_vbox.count() - 1, conn_frame)

            dest_card, refs = self.create_leg_card(idx, leg, conn_lbl, b_btn)
            self.leg_card_refs.append(refs)
            self.timeline_vbox.insertWidget(self.timeline_vbox.count() - 1, dest_card)

        # 3. Return Home Leg (if loop closed)
        if self.tour.return_leg:
            r = self.tour.return_leg
            ret_frame = QFrame()
            ret_frame.setObjectName("returnCard")
            ret_frame.setStyleSheet(
                f"QFrame#returnCard {{ background: {'#111827' if self.is_dark else '#f8fafc'}; "
                f"border: 1px dashed {'#38bdf8' if self.is_dark else '#0284c7'}; border-radius: 8px; }}"
            )
            rfl = QVBoxLayout(ret_frame)
            rfl.setContentsMargins(14, 10, 14, 10)
            rfl.setSpacing(6)

            r_top = QHBoxLayout()
            mode_icon = "🚆" if r.get("mode") == "train" else "✈️"
            flag = COUNTRY_FLAGS.get(r['to_country'], "🇬🇧")
            is_ret_verified = bool(r.get("is_live")) or r.get("mode") in ("train", "ferry")
            if is_ret_verified:
                p_str = self._fmt_price(r.get("price_gbp", 0))
                ret_lbl = QLabel(
                    f"🏠 <b>Return Home:</b> {mode_icon} {r['from_city']} ➔ {flag} {r['to_city']} • "
                    f"<b>{p_str}</b> ({r['duration_str']}) <span style='font-size:10px; color:{text_sub};'>[{r.get('price_badge', '')}]</span>"
                )
                rb_btn_text = r.get("booking_label", "Book Return")
            else:
                ret_lbl = QLabel(
                    f"🏠 <b>Return Home:</b> {mode_icon} {r['from_city']} ➔ {flag} {r['to_city']} • "
                    f"<span style='color: #94a3b8; font-weight: bold;'>Unquoted</span> ({r['duration_str']}) <span style='font-size:10px; color:{text_sub};'>[⚪ Scan Needed]</span>"
                )
                carrier = r.get("operator", "Flight").split("/")[0].strip()
                rb_btn_text = f"Check Live on {carrier} ➔"

            ret_lbl.setStyleSheet(f"color: {text_main}; font-size: 12px;")
            r_top.addWidget(ret_lbl)
            r_top.addStretch()

            if r.get("booking_url"):
                rb_btn = QPushButton(rb_btn_text)
                rb_btn.setProperty("class", "primaryBtn")
                rb_btn.setFixedHeight(24)
                rb_btn.setStyleSheet(self._btn_pri_style("10px", "2px 8px"))
                rb_btn.clicked.connect(self.on_open_return_booking)
                r_top.addWidget(rb_btn)
                self.return_leg_widgets["btn"] = rb_btn

            rfl.addLayout(r_top)
            if r.get("tip"):
                tip_lbl = QLabel(f"<i>💡 {r['tip']}</i>")
                tip_lbl.setStyleSheet(f"font-size: 10px; color: {text_sub};")
                rfl.addWidget(tip_lbl)

            self.return_leg_widgets["card"] = ret_frame
            self.return_leg_widgets["label"] = ret_lbl
            self.timeline_vbox.insertWidget(self.timeline_vbox.count() - 1, ret_frame)

        # 4. Next-Step Call-To-Action Banner at Bottom of Timeline (when user has added >= 1 leg)
        if self.tour.legs:
            cta_card = QFrame()
            cta_card.setObjectName("timelineCtaCard")
            cta_card.setStyleSheet(
                f"QFrame#timelineCtaCard {{ background: {'rgba(22, 163, 74, 0.12)' if self.is_dark else '#f0fdf4'}; "
                f"border: 1px solid {'rgba(74, 222, 128, 0.35)' if self.is_dark else '#86efac'}; border-radius: 8px; }}"
            )
            c_lay = QVBoxLayout(cta_card)
            c_lay.setContentsMargins(14, 10, 14, 10)
            c_lay.setSpacing(6)

            legs_cnt = len(self.tour.legs) + (1 if self.tour.return_leg else 0)
            all_in = self._fmt_price(self.tour.all_in_tour_cost_gbp(self.hotel_tier))
            cta_title = QLabel(
                f"<b>✅ {len(self.tour.legs)} {'Journey' if len(self.tour.legs) == 1 else 'Journeys'} Added!</b> "
                f"<span style='color:{text_sub}; font-size:11px;'>Est. All-In (Transit + Hotels): <b>{all_in}</b></span>"
            )
            cta_title.setStyleSheet(f"color: {text_main}; font-size: 12px;")
            c_lay.addWidget(cta_title)

            btn_row = QHBoxLayout()
            btn_row.setSpacing(8)

            if not self.tour.is_loop_closed:
                start_hub_info = EUROPEAN_HUBS.get(self.tour.start_hub, {})
                origin_short = start_hub_info.get("city", self.tour.start_country)
                loop_cta_btn = QPushButton(f"🏠 + Add Return to {origin_short}")
                loop_cta_btn.setProperty("class", "secondaryBtn")
                loop_cta_btn.setFixedHeight(28)
                loop_cta_btn.setStyleSheet(self._btn_sec_style("11px", "3px 10px"))
                loop_cta_btn.clicked.connect(self.toggle_loop)
                btn_row.addWidget(loop_cta_btn)

            book_cta_btn = QPushButton(f"🎫 Review & Book All {legs_cnt} Legs + Hotels ➔")
            book_cta_btn.setFixedHeight(28)
            book_cta_btn.setStyleSheet(
                "QPushButton { background: #16a34a; color: #ffffff; border: 1px solid #4ade80; "
                "border-radius: 6px; font-weight: bold; font-size: 11px; padding: 3px 12px; } "
                "QPushButton:hover { background: #15803d; }"
            )
            book_cta_btn.clicked.connect(lambda: self.set_right_pane_mode("book"))
            btn_row.addWidget(book_cta_btn, 1)

            c_lay.addLayout(btn_row)
            self.timeline_vbox.insertWidget(self.timeline_vbox.count() - 1, cta_card)

    def create_leg_card(self, idx, leg, conn_lbl, b_btn):
        """Creates an interactive card for a hopped city/country with hub switcher, duration steppers, hotel button, and live fixtures."""
        card_bg = "#1a1e2b" if self.is_dark else "#ffffff"
        border_col = "rgba(255, 255, 255, 0.12)" if self.is_dark else "#e2e8f0"
        text_main = "#ffffff" if self.is_dark else "#0f172a"
        text_sub = "#cbd5e1" if self.is_dark else "#64748b"

        card = QFrame()
        card.setObjectName(f"legStayCard_{idx}")
        card.setStyleSheet(f"QFrame#legStayCard_{idx} {{ background: {card_bg}; border: 1px solid {border_col}; border-radius: 8px; }}")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(14, 12, 14, 12)
        cl.setSpacing(8)

        # Header Row: Step Badge + Country/City Hub Title + Optional Hub Switcher + Remove Button
        r_hdr = QHBoxLayout()
        r_hdr.setSpacing(6)

        lbl_step = QLabel(f"<b>STEP {idx + 1}</b>")
        lbl_step.setObjectName("intelChipGreen" if self.match_sync and leg.get("hockey_fixtures") else "intelChipBlue")
        lbl_step.setStyleSheet(
            "QLabel { font-size: 10px; font-weight: bold; padding: 2px 7px; border-radius: 5px; "
            "background: rgba(59, 130, 246, 0.22); color: #60a5fa; border: 1px solid rgba(96, 165, 250, 0.40); }"
            if self.is_dark else
            "QLabel { font-size: 10px; font-weight: bold; padding: 2px 7px; border-radius: 5px; "
            "background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd; }"
        )
        r_hdr.addWidget(lbl_step)

        flag = COUNTRY_FLAGS.get(leg["to_country"], "🌍")
        title = QLabel(f"<span style='font-size: 15px;'>{flag}</span> <b style='font-size: 13.5px;'>{leg['to_country']} — {leg['to_city']}</b>")
        title.setStyleSheet(f"color: {text_main};")
        r_hdr.addWidget(title)

        country_hubs = self.engine.get_hubs_for_country(leg["to_country"])
        if len(country_hubs) > 1:
            hub_combo = QComboBox()
            hub_combo.setFixedHeight(26)
            hub_combo.setMinimumWidth(150)
            hub_combo.setToolTip(f"Switch airport / rail hub within {leg['to_country']}")
            hub_combo.setStyleSheet(
                "QComboBox { background: #24283b; color: #ffffff; border: 1px solid rgba(255, 255, 255, 0.20); border-radius: 5px; padding: 1px 8px; font-size: 11px; } "
                "QComboBox QAbstractItemView { background: #1e2230; color: #ffffff; selection-background-color: #0284c7; }"
                if self.is_dark else
                "QComboBox { background: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 5px; padding: 1px 8px; font-size: 11px; } "
                "QComboBox QAbstractItemView { background: #ffffff; color: #0f172a; selection-background-color: #0284c7; }"
            )
            for ch in country_hubs:
                hub_combo.addItem(f"📍 {ch['city']} ({ch['iata']})", ch["hub_id"])
            cur_hid = leg.get("to_hub")
            h_idx = hub_combo.findData(cur_hid)
            if h_idx >= 0:
                hub_combo.setCurrentIndex(h_idx)
            hub_combo.currentIndexChanged.connect(
                lambda _, i=idx - 1, cb=hub_combo: self.on_leg_hub_switched(i, cb.currentData())
            )
            r_hdr.addWidget(hub_combo)

        r_hdr.addStretch()

        del_btn = QPushButton("✕ Remove")
        del_btn.setProperty("class", "secondaryBtn")
        del_btn.setFixedHeight(22)
        del_btn.setStyleSheet(
            "QPushButton { background: rgba(239, 68, 68, 0.15); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.35); "
            "border-radius: 5px; font-size: 10px; font-weight: bold; padding: 2px 8px; } "
            "QPushButton:hover { background: rgba(239, 68, 68, 0.28); color: #ffffff; border-color: #ef4444; }"
            if self.is_dark else
            "QPushButton { background: #fef2f2; color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); "
            "border-radius: 5px; font-size: 10px; font-weight: bold; padding: 2px 8px; } "
            "QPushButton:hover { background: #fee2e2; color: #b91c1c; }"
        )
        del_btn.setToolTip("Remove this stop from tour")
        del_btn.clicked.connect(lambda _, i=idx - 1: self.on_remove_leg(i))
        r_hdr.addWidget(del_btn)

        cl.addLayout(r_hdr)

        # Stay Duration Stepper & Quick Pills Row
        r_duration = QHBoxLayout()
        r_duration.setSpacing(6)

        lbl_dur = QLabel("Stay Duration:")
        lbl_dur.setStyleSheet(f"font-size: 11px; color: {text_sub}; font-weight: bold;")
        r_duration.addWidget(lbl_dur)

        btn_minus = QPushButton("-")
        btn_minus.setProperty("class", "secondaryBtn")
        btn_minus.setFixedHeight(26)
        btn_minus.setFixedWidth(26)
        btn_minus.setStyleSheet(self._btn_sec_style("12px", "0px 0px"))
        btn_minus.setToolTip("Decrease stay by 1 night")
        btn_minus.clicked.connect(lambda _, i=idx - 1: self.on_step_duration(i, -1))
        r_duration.addWidget(btn_minus)

        cur_nights = self.tour.get_leg_duration_nights(idx - 1)
        lbl_nights_num = QLabel(f"<b>{cur_nights} Nights</b>")
        lbl_nights_num.setStyleSheet(f"font-size: 11px; color: {text_main}; min-width: 58px; text-align: center;")
        lbl_nights_num.setAlignment(Qt.AlignmentFlag.AlignCenter)
        r_duration.addWidget(lbl_nights_num)

        btn_plus = QPushButton("+")
        btn_plus.setProperty("class", "secondaryBtn")
        btn_plus.setFixedHeight(26)
        btn_plus.setFixedWidth(26)
        btn_plus.setStyleSheet(self._btn_sec_style("12px", "0px 0px"))
        btn_plus.setToolTip("Increase stay by 1 night")
        btn_plus.clicked.connect(lambda _, i=idx - 1: self.on_step_duration(i, 1))
        r_duration.addWidget(btn_plus)

        pill_buttons = {}
        for n in [1, 2, 3, 4]:
            p_btn = QPushButton(f"{n}N")
            p_btn.setFixedHeight(26)
            p_btn.setFixedWidth(34)
            p_btn.setToolTip(f"Set stay duration to {n} night{'s' if n > 1 else ''}")
            p_btn.clicked.connect(lambda _, i=idx - 1, nights_count=n: self.on_select_duration_pill(i, nights_count))
            r_duration.addWidget(p_btn)
            pill_buttons[n] = p_btn

        self._style_duration_pills(pill_buttons, cur_nights)
        r_duration.addStretch()

        # Direct Hotel Booking shortcut right on the stay card
        hotel_btn = QPushButton(f"🏨 Hotels ({cur_nights}N)")
        hotel_btn.setProperty("class", "secondaryBtn")
        hotel_btn.setFixedHeight(24)
        hotel_btn.setStyleSheet(self._btn_sec_style("10px", "2px 8px"))
        hotel_btn.setToolTip(f"Search Booking.com for {leg['to_city']} ({leg['depart_date']} to {leg['leave_date']})")
        hotel_btn.clicked.connect(lambda _, i=idx - 1: self.on_open_stay_hotel(i))
        r_duration.addWidget(hotel_btn)

        cl.addLayout(r_duration)

        # Dates Row (Arrive date & Leave Date Editor)
        r_dates = QHBoxLayout()
        r_dates.setSpacing(8)

        lbl_arr = QLabel(f"<b>Arrive:</b> {leg['depart_date']}")
        lbl_arr.setStyleSheet(f"font-size: 11px; color: {text_sub};")
        r_dates.addWidget(lbl_arr)

        lbl_leave = QLabel("<b>Leave Date:</b>")
        lbl_leave.setStyleSheet(f"font-size: 11px; color: {text_main};")
        r_dates.addWidget(lbl_leave)

        leave_edit = QDateEdit()
        leave_edit.setCalendarPopup(True)
        leave_edit.setFixedHeight(30)
        leave_edit.setFixedWidth(135)
        leave_edit.setDisplayFormat("yyyy-MM-dd")
        leave_edit.setStyleSheet(
            "QDateEdit { background: #181c2b; color: #ffffff; border: 1px solid rgba(255, 255, 255, 0.22); "
            "border-radius: 6px; padding: 1px 4px; font-size: 12px; font-weight: 600; } "
            "QDateEdit:focus { border: 1.5px solid #38bdf8; } "
            "QDateEdit QLineEdit { color: #ffffff; background: transparent; border: none; font-size: 12px; font-weight: 600; } "
            "QDateEdit::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 22px; border-left: 1px solid rgba(255,255,255,0.15); background: rgba(255,255,255,0.06); }"
            if self.is_dark else
            "QDateEdit { background: #ffffff; color: #0f172a; border: 1px solid #cbd5e1; "
            "border-radius: 6px; padding: 1px 4px; font-size: 12px; font-weight: 600; } "
            "QDateEdit:focus { border: 1.5px solid #0284c7; } "
            "QDateEdit QLineEdit { color: #0f172a; background: transparent; border: none; font-size: 12px; font-weight: 600; } "
            "QDateEdit::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 22px; border-left: 1px solid #e2e8f0; background: #f8fafc; }"
        )
        try:
            d_arr = QDate.fromString(leg["depart_date"], "yyyy-MM-dd")
            leave_edit.setMinimumDate(d_arr.addDays(1))
            leave_edit.setDate(QDate.fromString(leg["leave_date"], "yyyy-MM-dd"))
        except Exception:
            leave_edit.setDate(QDate.currentDate().addDays(2))
        leave_edit.userDateChanged.connect(
            lambda qd, i=idx - 1: self.on_leg_leave_date_picker_changed(i, qd.toString("yyyy-MM-dd"))
        )
        r_dates.addWidget(leave_edit)

        lbl_nights_badge = QLabel(f"({cur_nights}N)")
        lbl_nights_badge.setObjectName("dhBadge")
        r_dates.addWidget(lbl_nights_badge)

        r_dates.addStretch()
        cl.addLayout(r_dates)

        # Border Tip / Route Hack
        if leg.get("tip"):
            tip_lbl = QLabel(f"💡 <i>{leg['tip']}</i>")
            tip_lbl.setStyleSheet(f"font-size: 10.5px; color: {'#38bdf8' if self.is_dark else '#0284c7'};")
            tip_lbl.setWordWrap(True)
            cl.addWidget(tip_lbl)

        # Live Hockey Matches Section
        fix_container = QFrame()
        fix_container.setObjectName(f"fixBox_{idx}")
        fix_container.setStyleSheet(f"QFrame#fixBox_{idx} {{ background: {'#141721' if self.is_dark else '#f1f5f9'}; border-radius: 6px; }}")
        ffl = QVBoxLayout(fix_container)
        ffl.setContentsMargins(8, 6, 8, 6)
        ffl.setSpacing(4)
        self._populate_fixtures_box(ffl, leg)
        cl.addWidget(fix_container)

        refs = {
            "leg_idx": idx - 1,
            "card": card,
            "conn_lbl": conn_lbl,
            "b_btn": b_btn,
            "hotel_btn": hotel_btn,
            "lbl_arr": lbl_arr,
            "leave_edit": leave_edit,
            "lbl_nights_num": lbl_nights_num,
            "lbl_nights_badge": lbl_nights_badge,
            "pill_buttons": pill_buttons,
            "fix_container": fix_container,
            "ffl": ffl
        }

        return card, refs

    def _style_duration_pills(self, pill_buttons, active_nights):
        """Highlights the active night duration pill."""
        for n, btn in pill_buttons.items():
            if n == active_nights:
                btn.setStyleSheet(
                    "QPushButton { background: #0284c7; color: #ffffff; border: 1px solid #38bdf8; "
                    "border-radius: 4px; font-weight: bold; font-size: 11px; padding: 2px 4px; }"
                )
            else:
                btn.setStyleSheet(
                    "QPushButton { background: rgba(255, 255, 255, 0.08); color: #f8fafc; border: 1px solid rgba(255, 255, 255, 0.20); "
                    "border-radius: 4px; font-weight: bold; font-size: 11px; padding: 2px 4px; } "
                    "QPushButton:hover { background: rgba(255, 255, 255, 0.18); color: #ffffff; border-color: #38bdf8; }"
                    if self.is_dark else
                    "QPushButton { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; "
                    "border-radius: 4px; font-weight: bold; font-size: 11px; padding: 2px 4px; } "
                    "QPushButton:hover { background: #e2e8f0; color: #0f172a; border-color: #94a3b8; }"
                )

    def _populate_fixtures_box(self, ffl, leg):
        """Fills the matchday box with live matches or pure travel notes."""
        while ffl.count():
            item = ffl.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                while item.layout().count():
                    sub = item.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

        text_main = "#ffffff" if self.is_dark else "#0f172a"
        text_sub = "#cbd5e1" if self.is_dark else "#64748b"

        fixtures = leg.get("hockey_fixtures", [])
        if self.match_sync:
            if fixtures:
                ff_hdr = QLabel(f"🏒 <b>Live Matches in {leg['to_country']} during your stay ({len(fixtures)}):</b>")
                ff_hdr.setStyleSheet(f"font-size: 11px; color: {'#4ade80' if self.is_dark else '#16a34a'};")
                ffl.addWidget(ff_hdr)

                for f in fixtures[:3]:
                    f_row = QHBoxLayout()
                    m_title = f.get("matchup") or f.get("title") or "Hockey Game"
                    lg = f.get("league") or "Top League"
                    dt = f.get("dates") or f.get("start_date")
                    ar = f.get("arena") or f.get("city")

                    lbl_m = QLabel(f"• <b>{m_title}</b> ({lg}) — {dt} @ {ar}")
                    lbl_m.setStyleSheet(f"font-size: 10.5px; color: {text_main};")
                    f_row.addWidget(lbl_m)
                    f_row.addStretch()

                    if f.get("ticket_agent_url"):
                        tk_btn = QPushButton("Tickets")
                        tk_btn.setProperty("class", "secondaryBtn")
                        tk_btn.setFixedHeight(20)
                        tk_btn.setStyleSheet(self._btn_sec_style("9px", "1px 4px"))
                        url = f["ticket_agent_url"]
                        tk_btn.clicked.connect(lambda _, u=url: webbrowser.open(u))
                        f_row.addWidget(tk_btn)

                    ffl.addLayout(f_row)
            else:
                no_fix_lbl = QLabel("🏒 No matches scheduled for these exact dates (adjust duration/dates or toggle Pure Travel).")
                no_fix_lbl.setStyleSheet(f"font-size: 10.5px; color: {text_sub}; font-style: italic;")
                ffl.addWidget(no_fix_lbl)
        else:
            all_fix = self.engine.get_matching_fixtures(leg["to_country"], leg["depart_date"], leg["leave_date"], city_name=leg.get("to_city"))
            if all_fix:
                lbl_opt = QLabel(f"💡 <i>Bonus event in {leg['to_country']}: {all_fix[0].get('matchup', all_fix[0].get('title'))} ({all_fix[0].get('dates')})</i>")
                lbl_opt.setStyleSheet(f"font-size: 10px; color: {'#38bdf8' if self.is_dark else '#0284c7'};")
                ffl.addWidget(lbl_opt)
            else:
                lbl_pure = QLabel("🌍 <i>Pure Travel Mode: Direct city/airport & high-speed rail connections on your chosen dates.</i>")
                lbl_pure.setStyleSheet(f"font-size: 10px; color: {text_sub};")
                ffl.addWidget(lbl_pure)

    def render_onward_hops(self):
        """Populates the right pane with either the Onward Hop Finder ('explore') or the Booking Command Center ('book')."""
        if self.right_pane_mode == "book":
            self.render_booking_command_center()
            return

        while self.hops_vbox.count() > 1:
            child = self.hops_vbox.takeAt(0)
            if child.widget():
                w = child.widget()
                w.hide()
                w.setParent(None)
                w.deleteLater()

        current_country = self.tour.legs[-1]["to_country"] if self.tour.legs else self.tour.start_country
        current_city = self.tour.legs[-1]["to_city"] if self.tour.legs else self.tour.start_city
        current_hub_id = self.tour.legs[-1].get("to_hub") if self.tour.legs else self.tour.start_hub
        current_date = self.tour.legs[-1]["leave_date"] if self.tour.legs else self.tour.start_date
        next_step_num = len(self.tour.legs) + 2

        cur_flag = COUNTRY_FLAGS.get(current_country, "🌍")
        self.hops_hdr_lbl.setText(
            f"<b style='font-size: 13px;'>✨ Choose Stop {next_step_num} (From {cur_flag} {current_city})</b>"
        )
        if self.match_sync:
            self.hops_sub_lbl.setText(f"Departing on <b>{current_date}</b> (Ranked by live matches & date-calibrated fare):")
        else:
            self.hops_sub_lbl.setText(f"Departing on <b>{current_date}</b> (Date-calibrated carrier fares & travel times):")

        candidate_hops = self.engine.get_available_onward_hops(
            current_country,
            current_date,
            match_sync=self.match_sync,
            current_city=current_hub_id or current_city,
            origin_iata=self.current_origin
        )

        card_bg = "#1a1e2b" if self.is_dark else "#ffffff"
        border_col = "rgba(255, 255, 255, 0.12)" if self.is_dark else "#e2e8f0"
        text_main = "#ffffff" if self.is_dark else "#0f172a"
        text_sub = "#cbd5e1" if self.is_dark else "#64748b"

        visited_hubs = {self.tour.start_hub} | {l.get("to_hub") for l in self.tour.legs if l.get("to_hub")}
        filtered_hops = [
            h for h in candidate_hops
            if (h.get("to_hub") not in visited_hubs)
        ]

        if self.hop_country_filter and self.hop_country_filter != "ALL":
            target_c = self.engine.normalize_country(self.hop_country_filter)
            filtered_hops = [h for h in filtered_hops if self.engine.normalize_country(h.get("to_country")) == target_c]

        if self.hop_mode_filter == "train":
            filtered_hops = [h for h in filtered_hops if h.get("mode") == "train"]
        elif self.hop_mode_filter == "flight":
            filtered_hops = [h for h in filtered_hops if h.get("mode") == "flight"]

        if self.hop_search_query:
            q = self.hop_search_query
            filtered_hops = [
                h for h in filtered_hops
                if q in h.get("to_country", "").lower()
                or q in h.get("to_city", "").lower()
                or q in h.get("from_city", "").lower()
                or q in str(h.get("to_iata", "")).lower()
                or q in str(h.get("from_iata", "")).lower()
                or q in h.get("operator", "").lower()
            ]

        if self.hop_sort_order == "price":
            filtered_hops.sort(key=lambda h: (h.get("price_gbp", 999), h.get("duration_mins", 999)))
        elif self.hop_sort_order == "duration":
            filtered_hops.sort(key=lambda h: (h.get("duration_mins", 999), h.get("price_gbp", 999)))
        elif self.hop_sort_order == "alpha":
            filtered_hops.sort(key=lambda h: (h.get("to_country", "").lower(), h.get("to_city", "").lower()))
        elif self.hop_sort_order == "matches":
            filtered_hops.sort(key=lambda h: (-h.get("hockey_count", 0), h.get("price_gbp", 999)))

        self.last_candidate_hops = filtered_hops
        self.last_candidate_date = current_date

        displayed = 0
        for hop in filtered_hops:
            to_country = hop["to_country"]
            to_city = hop.get("to_city", to_country)
            displayed += 1

            h_card = QFrame()
            h_card.setObjectName(f"hopCard_{displayed}")
            h_card.setStyleSheet(f"QFrame#hopCard_{displayed} {{ background: {card_bg}; border: 1px solid {border_col}; border-radius: 8px; }}")
            hcl = QVBoxLayout(h_card)
            hcl.setContentsMargins(12, 10, 12, 10)
            hcl.setSpacing(6)

            l1 = QHBoxLayout()
            flag = COUNTRY_FLAGS.get(to_country, "🌍")
            title = QLabel(
                f"<span style='font-size: 15px;'>{flag}</span> "
                f"<b style='font-size: 13px;'>{to_country} — {to_city}</b>"
            )
            title.setStyleSheet(f"color: {text_main};")
            title.setWordWrap(True)
            l1.addWidget(title)

            mode_icon = "🚆" if hop.get("mode") == "train" else ("⛴️" if hop.get("mode") == "ferry" else "✈️")
            mode_tag = QLabel(f"{mode_icon} {hop.get('mode', 'transit').upper()}")
            mode_tag.setObjectName("intelChipGreen" if hop.get("mode") == "train" else "intelChipBlue")
            l1.addWidget(mode_tag)

            l1.addStretch()

            is_verified = bool(hop.get("is_live")) or hop.get("mode") in ("train", "ferry")
            if is_verified:
                p_lbl = QLabel(f"{self._fmt_price(hop.get('price_gbp', 28))}")
                p_lbl.setObjectName("priceTag")
                p_lbl.setToolTip(f"Verified for {current_date}: {hop.get('price_badge', '')} (€{hop.get('price_eur', 33)})")
            else:
                p_lbl = QLabel("⚪ Unquoted")
                p_lbl.setStyleSheet(
                    "color: #94a3b8; background: rgba(148, 163, 184, 0.14); border: 1px solid rgba(148, 163, 184, 0.35); "
                    "border-radius: 6px; padding: 3px 8px; font-weight: bold; font-size: 11.5px;"
                )
                p_lbl.setToolTip(
                    f"Unquoted for {current_date} — no live API or webscrape quote cached. Click 🔄 Live-Sync Fares to quote."
                )
            l1.addWidget(p_lbl)

            hcl.addLayout(l1)

            l2 = QHBoxLayout()
            corridor_str = f"{hop.get('from_city', current_city)} ➔ {to_city}"
            badge_info = hop.get("price_badge", "")
            desc = QLabel(
                f"📍 <b>{corridor_str}</b> • {hop.get('operator')} • <b>{hop.get('duration_str')}</b> "
                f"<span style='color:{'#38bdf8' if self.is_dark else '#0284c7'};'>[{badge_info}]</span>"
            )
            desc.setStyleSheet(f"font-size: 10.5px; color: {text_sub};")
            desc.setWordWrap(True)
            l2.addWidget(desc)
            l2.addStretch()

            if self.match_sync and hop.get("hockey_count", 0) > 0:
                h_tag = QLabel(f"🏒 {hop['hockey_count']} Matches")
                h_tag.setObjectName("leagueTag")
                l2.addWidget(h_tag)

            hcl.addLayout(l2)

            if hop.get("tip"):
                tip_lbl = QLabel(f"💡 <i>{hop['tip']}</i>")
                tip_lbl.setStyleSheet(f"font-size: 10px; color: {'#38bdf8' if self.is_dark else '#0284c7'};")
                tip_lbl.setWordWrap(True)
                hcl.addWidget(tip_lbl)

            act_row = QHBoxLayout()
            direct_u = hop.get("direct_url")
            carrier_name = (hop.get("carrier") or hop.get("operator") or "").split("/")[0].strip()

            if direct_u and carrier_name:
                dir_btn = QPushButton(f"🔗 {carrier_name} Direct")
                dir_btn.setProperty("class", "primaryBtn")
                dir_btn.setFixedHeight(24)
                dir_btn.setStyleSheet(self._btn_pri_style("10px", "2px 6px"))
                dir_btn.setToolTip(f"Open direct carrier booking on {carrier_name}")
                dir_btn.clicked.connect(lambda _, url=direct_u: webbrowser.open(url))
                act_row.addWidget(dir_btn)

                alt_url = hop.get("booking_url") if hop.get("booking_url") != direct_u else self.engine.build_booking_url(hop, current_date, prefer_direct=False)
                if alt_url:
                    cmp_btn = QPushButton("✈️ Google Flights" if hop.get("mode") == "flight" else "🎫 Trainline")
                    cmp_btn.setProperty("class", "secondaryBtn")
                    cmp_btn.setFixedHeight(24)
                    cmp_btn.setStyleSheet(self._btn_sec_style("10px", "2px 6px"))
                    cmp_btn.setToolTip("Compare fares on Google Flights / Trainline")
                    cmp_btn.clicked.connect(lambda _, url=alt_url: webbrowser.open(url))
                    act_row.addWidget(cmp_btn)
            elif hop.get("booking_url"):
                chk_btn = QPushButton("✈️ Google Flights" if hop.get("mode") == "flight" else "🎫 Check Fare")
                chk_btn.setProperty("class", "secondaryBtn")
                chk_btn.setFixedHeight(24)
                chk_btn.setStyleSheet(self._btn_sec_style("10px", "2px 6px"))
                chk_btn.setToolTip(f"Open booking portal for {current_date}")
                u = hop["booking_url"]
                chk_btn.clicked.connect(lambda _, url=u: webbrowser.open(url))
                act_row.addWidget(chk_btn)

            act_row.addStretch()

            city_clean = to_city.split("(")[0].split("/")[0].strip()
            add_btn = QPushButton(f"+ Hop to {city_clean} ({to_country}) ➔")
            add_btn.setProperty("class", "primaryBtn")
            add_btn.setFixedHeight(26)
            add_btn.setStyleSheet(self._btn_pri_style("11px", "3px 10px"))
            add_btn.clicked.connect(lambda _, h=hop: self.on_add_hop(h))
            act_row.addWidget(add_btn)

            hcl.addLayout(act_row)
            self.hops_vbox.insertWidget(self.hops_vbox.count() - 1, h_card)

        if displayed == 0:
            if self.hop_search_query or self.hop_mode_filter != "all" or self.hop_country_filter != "ALL":
                none_lbl = QLabel("🔍 No onward airport/rail hubs match your filter. Try selecting 'All Countries' or 'All' modes above.")
            else:
                none_lbl = QLabel("🎉 You've explored all major hubs, or click 'Review & Book Tour' above to book your trip!")
            none_lbl.setStyleSheet(f"color: {text_sub}; font-style: italic; padding: 12px;")
            none_lbl.setWordWrap(True)
            self.hops_vbox.insertWidget(self.hops_vbox.count() - 1, none_lbl)

        # Automatically scan any uncached flight hops on the right-hand side when running interactively
        if os.environ.get("QT_QPA_PLATFORM") != "offscreen":
            has_uncached_flights = any(
                h.get("mode") == "flight" and not h.get("is_live")
                for h in filtered_hops[:12]
            )
            if has_uncached_flights:
                self.on_scan_live_fares()

    def render_booking_command_center(self):
        """Renders the step-by-step Booking Command Center & Checklist in the right pane."""
        while self.hops_vbox.count() > 1:
            child = self.hops_vbox.takeAt(0)
            if child.widget():
                w = child.widget()
                w.hide()
                w.setParent(None)
                w.deleteLater()

        card_bg = "#1a1e2b" if self.is_dark else "#ffffff"
        border_col = "rgba(255, 255, 255, 0.12)" if self.is_dark else "#e2e8f0"
        text_main = "#ffffff" if self.is_dark else "#0f172a"
        text_sub = "#cbd5e1" if self.is_dark else "#64748b"

        self.hops_hdr_lbl.setText("<b style='font-size: 13.5px;'>🎫 Tour Booking Command Center & Checklist</b>")
        self.hops_sub_lbl.setText("Book every flight, train, and hotel stay in chronological order with pre-filled dates:")

        if not self.tour.legs:
            empty_card = QFrame()
            empty_card.setObjectName("emptyBookCard")
            empty_card.setStyleSheet(f"QFrame#emptyBookCard {{ background: {card_bg}; border: 1px solid {border_col}; border-radius: 8px; }}")
            el = QVBoxLayout(empty_card)
            el.setContentsMargins(16, 16, 16, 16)
            el.setSpacing(8)
            lbl = QLabel("<b>No journeys added yet!</b><br>Switch to <b>➕ Add Next Stop</b> or pick a <b>Preset Tour Blueprint</b> above to start building your trip.")
            lbl.setStyleSheet(f"color: {text_sub}; font-size: 11.5px;")
            lbl.setWordWrap(True)
            el.addWidget(lbl)
            btn_go = QPushButton("➕ Browse Airport & Rail Hops")
            btn_go.setProperty("class", "primaryBtn")
            btn_go.setFixedHeight(28)
            btn_go.clicked.connect(lambda: self.set_right_pane_mode("explore"))
            el.addWidget(btn_go)
            self.hops_vbox.insertWidget(self.hops_vbox.count() - 1, empty_card)
            return

        # 1. All-In Cost & Quick Launch Summary Card
        summary_card = QFrame()
        summary_card.setObjectName("bookSummaryCard")
        summary_card.setStyleSheet(
            f"QFrame#bookSummaryCard {{ background: {'#131826' if self.is_dark else '#f8fafc'}; "
            f"border: 1px solid {'#38bdf8' if self.is_dark else '#0284c7'}; border-radius: 8px; }}"
        )
        sl = QVBoxLayout(summary_card)
        sl.setContentsMargins(14, 12, 14, 12)
        sl.setSpacing(8)

        transit_gbp = self.tour.total_cost_gbp()
        hotels_gbp = self.tour.total_hotels_cost_gbp(self.hotel_tier)
        all_in_gbp = transit_gbp + hotels_gbp

        total_items = len(self.tour.legs) * 2 + (1 if self.tour.return_leg else 0)
        done_items = sum(1 for k in self.booked_items if k.startswith("leg_") or k.startswith("stay_") or k == "return_leg")

        r_totals = QHBoxLayout()
        lbl_tot = QLabel(
            f"<b>💰 Transit:</b> {self._fmt_price(transit_gbp)} &nbsp;•&nbsp; "
            f"<b>🏨 Hotels ({self.tour.total_nights()}N):</b> ~{self._fmt_price(hotels_gbp)} &nbsp;•&nbsp; "
            f"<b style='color:#4ade80;'>All-In Est: {self._fmt_price(all_in_gbp)}</b>"
        )
        lbl_tot.setStyleSheet(f"color: {text_main}; font-size: 11.5px;")
        r_totals.addWidget(lbl_tot)
        r_totals.addStretch()

        prog_lbl = QLabel(f"☑️ {done_items}/{total_items} Booked")
        prog_lbl.setObjectName("intelChipGreen" if done_items == total_items and total_items > 0 else "intelChipBlue")
        r_totals.addWidget(prog_lbl)
        sl.addLayout(r_totals)

        # Data Provenance Breakdown
        r_prov = QHBoxLayout()
        r_prov.setSpacing(8)
        live_legs = sum(1 for l in self.tour.legs if l.get("is_live"))
        base_legs = len(self.tour.legs) - live_legs
        if self.tour.return_leg:
            if self.tour.return_leg.get("is_live"):
                live_legs += 1
            else:
                base_legs += 1

        prov_lbl = QLabel(
            f"<b>Data Sources:</b> "
            f"<span style='color:#38bdf8;'>🔵 {live_legs} Live Cache</span> • "
            f"<span style='color:#f59e0b;'>🟡 {base_legs} Baseline</span> • "
            f"<span style='color:#34d399;'>🏨 Booking.com Stays</span>"
        )
        prov_lbl.setStyleSheet(f"font-size: 11px; color: {text_sub};")
        r_prov.addWidget(prov_lbl)
        r_prov.addStretch()
        sl.addLayout(r_prov)

        # Hotel Tier Selector + Batch Launch Buttons
        r_tier = QHBoxLayout()
        r_tier.setSpacing(6)
        t_lbl = QLabel("Hotel Tier:")
        t_lbl.setStyleSheet(f"color: {text_sub}; font-size: 10.5px; font-weight: bold;")
        r_tier.addWidget(t_lbl)

        for t_key, t_name in [("budget", "🎒 Hostel/Budget"), ("standard", "🏨 3★ Standard"), ("premium", "✨ 4★ Premium")]:
            t_btn = QPushButton(t_name)
            t_btn.setFixedHeight(24)
            is_act = (self.hotel_tier == t_key)
            t_btn.setStyleSheet(
                "QPushButton { background: #0284c7; color: #fff; border: 1px solid #38bdf8; border-radius: 4px; font-size: 10px; font-weight: bold; padding: 2px 6px; }"
                if is_act else
                f"QPushButton {{ background: transparent; color: {text_sub}; border: 1px solid {border_col}; border-radius: 4px; font-size: 10px; padding: 2px 6px; }}"
            )
            t_btn.clicked.connect(lambda _, tk=t_key: self.on_set_hotel_tier(tk))
            r_tier.addWidget(t_btn)

        r_tier.addStretch()

        btn_open_all_transit = QPushButton("🚀 Open All Transit Links")
        btn_open_all_transit.setProperty("class", "primaryBtn")
        btn_open_all_transit.setFixedHeight(24)
        btn_open_all_transit.setStyleSheet(self._btn_pri_style("10px", "2px 8px"))
        btn_open_all_transit.setToolTip("Open pre-filled booking tabs for all flight & train legs in your browser")
        btn_open_all_transit.clicked.connect(self.on_open_all_transit_links)
        r_tier.addWidget(btn_open_all_transit)

        btn_open_all_hotels = QPushButton("🏨 Open All Hotel Links")
        btn_open_all_hotels.setProperty("class", "secondaryBtn")
        btn_open_all_hotels.setFixedHeight(24)
        btn_open_all_hotels.setStyleSheet(self._btn_sec_style("10px", "2px 8px"))
        btn_open_all_hotels.setToolTip("Open Booking.com search tabs for every stop with exact check-in & check-out dates")
        btn_open_all_hotels.clicked.connect(self.on_open_all_hotel_links)
        r_tier.addWidget(btn_open_all_hotels)

        sl.addLayout(r_tier)
        self.hops_vbox.insertWidget(self.hops_vbox.count() - 1, summary_card)

        # 2. Chronological Step-by-Step Cards: [Transit Leg i] -> [Hotel Stay i]
        for idx, leg in enumerate(self.tour.legs):
            # --- Card A: Transit Leg ---
            leg_key = f"leg_{idx}"
            is_leg_booked = leg_key in self.booked_items
            t_card = QFrame()
            t_card.setObjectName(f"bookLegCard_{idx}")
            t_card.setStyleSheet(
                f"QFrame#bookLegCard_{idx} {{ background: {card_bg}; "
                f"border: 1px solid {'#22c55e' if is_leg_booked else border_col}; border-radius: 8px; }}"
            )
            tl = QVBoxLayout(t_card)
            tl.setContentsMargins(12, 10, 12, 10)
            tl.setSpacing(6)

            tr1 = QHBoxLayout()
            mode_icon = "🚆" if leg.get("mode") == "train" else ("⛴️" if leg.get("mode") == "ferry" else "✈️")
            f_flag = COUNTRY_FLAGS.get(leg["from_country"], "🌍")
            t_flag = COUNTRY_FLAGS.get(leg["to_country"], "🌍")
            hdr_t = QLabel(
                f"<b>{mode_icon} Leg {idx + 1} ({leg['depart_date']}):</b> "
                f"{f_flag} {leg['from_city']} ➔ {t_flag} {leg['to_city']}"
            )
            hdr_t.setStyleSheet(f"color: {text_main}; font-size: 12px;")
            hdr_t.setWordWrap(True)
            tr1.addWidget(hdr_t, 1)

            is_leg_verified = bool(leg.get("is_live")) or leg.get("mode") in ("train", "ferry")
            if is_leg_verified:
                p_chip = QLabel(f"{self._fmt_price(leg.get('price_gbp', 0))}")
                p_chip.setObjectName("priceTag")
            else:
                p_chip = QLabel("⚪ Unquoted")
                p_chip.setStyleSheet(
                    "color: #94a3b8; background: rgba(148, 163, 184, 0.14); border: 1px solid rgba(148, 163, 184, 0.35); "
                    "border-radius: 6px; padding: 3px 8px; font-weight: bold; font-size: 11.5px;"
                )
                p_chip.setToolTip("No live API or webscrape quote cached for this flight leg yet.")
            tr1.addWidget(p_chip)

            chk_btn = QPushButton("✅ Booked" if is_leg_booked else "⬜ Mark Booked")
            chk_btn.setFixedHeight(22)
            chk_btn.setStyleSheet(
                "QPushButton { background: #16a34a; color: #fff; border-radius: 4px; font-size: 10px; font-weight: bold; padding: 2px 6px; }"
                if is_leg_booked else
                f"QPushButton {{ background: transparent; color: {text_sub}; border: 1px solid {border_col}; border-radius: 4px; font-size: 10px; padding: 2px 6px; }}"
            )
            chk_btn.clicked.connect(lambda _, k=leg_key: self.on_toggle_booked_item(k))
            tr1.addWidget(chk_btn)
            tl.addLayout(tr1)

            # Carrier & Duration info
            sub_t = QLabel(
                f"<b>Carrier:</b> {leg.get('operator')} • <b>Duration:</b> {leg.get('duration_str')} • "
                f"<span style='color:{'#38bdf8' if self.is_dark else '#0284c7'};'>{leg.get('price_badge', '')}</span>"
            )
            sub_t.setStyleSheet(f"color: {text_sub}; font-size: 10.5px;")
            tl.addWidget(sub_t)

            # Multi-Portal Booking Buttons Row
            portals = self.engine.build_leg_booking_portals(leg)
            p_row = QHBoxLayout()
            p_row.setSpacing(6)
            for p in portals:
                p_btn = QPushButton(p["label"])
                p_btn.setProperty("class", "primaryBtn" if p.get("primary") else "secondaryBtn")
                p_btn.setFixedHeight(25)
                p_btn.setStyleSheet(self._btn_pri_style("10px", "2px 8px") if p.get("primary") else self._btn_sec_style("10px", "2px 8px"))
                u = p["url"]
                p_btn.clicked.connect(lambda _, url=u, k=leg_key: self.on_launch_portal_and_mark(url, k))
                p_row.addWidget(p_btn)
            p_row.addStretch()
            tl.addLayout(p_row)

            self.hops_vbox.insertWidget(self.hops_vbox.count() - 1, t_card)

            # --- Card B: Hotel Stay at Destination ---
            stay_key = f"stay_{idx}"
            is_stay_booked = stay_key in self.booked_items
            stay_info = self.engine.build_stay_hotel_portals(leg, hotel_tier=self.hotel_tier)

            s_card = QFrame()
            s_card.setObjectName(f"bookStayCard_{idx}")
            s_card.setStyleSheet(
                f"QFrame#bookStayCard_{idx} {{ background: {'#151925' if self.is_dark else '#f8fafc'}; "
                f"border: 1px solid {'#22c55e' if is_stay_booked else border_col}; border-radius: 8px; margin-left: 10px; }}"
            )
            sl_stay = QVBoxLayout(s_card)
            sl_stay.setContentsMargins(12, 8, 12, 8)
            sl_stay.setSpacing(5)

            sr1 = QHBoxLayout()
            badge_txt = stay_info.get("source_badge", "🏨 Booking.com Curated")
            hdr_s = QLabel(
                f"🏨 <b>Stay {idx + 1}: {stay_info['nights']} {'Night' if stay_info['nights'] == 1 else 'Nights'} in {stay_info['city']}</b> "
                f"<span style='color:{text_sub}; font-size:10.5px;'>({stay_info['checkin']} ➔ {stay_info['checkout']})</span> "
                f"<span style='color:{'#38bdf8' if stay_info.get('is_live_hotel') else '#34d399'}; font-size:10px; font-weight:bold;'>[{badge_txt}]</span>"
            )
            hdr_s.setStyleSheet(f"color: {text_main}; font-size: 11.5px;")
            sr1.addWidget(hdr_s, 1)

            h_price_lbl = QLabel(f"~{self._fmt_price(stay_info['total_stay_gbp'])} ({stay_info['tier_label']})")
            h_price_lbl.setStyleSheet(f"color: {'#38bdf8' if self.is_dark else '#0284c7'}; font-size: 10.5px; font-weight: bold;")
            sr1.addWidget(h_price_lbl)

            s_chk = QPushButton("✅ Booked" if is_stay_booked else "⬜ Mark Booked")
            s_chk.setFixedHeight(22)
            s_chk.setStyleSheet(
                "QPushButton { background: #16a34a; color: #fff; border-radius: 4px; font-size: 10px; font-weight: bold; padding: 2px 6px; }"
                if is_stay_booked else
                f"QPushButton {{ background: transparent; color: {text_sub}; border: 1px solid {border_col}; border-radius: 4px; font-size: 10px; padding: 2px 6px; }}"
            )
            s_chk.clicked.connect(lambda _, k=stay_key: self.on_toggle_booked_item(k))
            sr1.addWidget(s_chk)
            sl_stay.addLayout(sr1)

            fh = stay_info.get("featured_hotel")
            if fh:
                fh_lbl = QLabel(f"⭐ <b>Featured Property:</b> {fh['name']} ({fh['stars']}★, {fh['score']}) • ~£{fh['nightly_rate']}/night")
                fh_lbl.setStyleSheet(f"color: {'#38bdf8' if self.is_dark else '#0284c7'}; font-size: 10.5px;")
                sl_stay.addWidget(fh_lbl)

            vibe_lbl = QLabel(f"📍 <i>{stay_info['district_vibe']}</i>")
            vibe_lbl.setStyleSheet(f"color: {text_sub}; font-size: 10px;")
            vibe_lbl.setWordWrap(True)
            sl_stay.addWidget(vibe_lbl)

            hp_row = QHBoxLayout()
            hp_row.setSpacing(6)
            for hp in stay_info["portals"]:
                hp_btn = QPushButton(hp["label"])
                hp_btn.setProperty("class", "primaryBtn" if hp.get("primary") else "secondaryBtn")
                hp_btn.setFixedHeight(24)
                hp_btn.setStyleSheet(self._btn_pri_style("10px", "2px 8px") if hp.get("primary") else self._btn_sec_style("10px", "2px 8px"))
                u = hp["url"]
                hp_btn.clicked.connect(lambda _, url=u, k=stay_key: self.on_launch_portal_and_mark(url, k))
                hp_row.addWidget(hp_btn)
            hp_row.addStretch()
            sl_stay.addLayout(hp_row)

            self.hops_vbox.insertWidget(self.hops_vbox.count() - 1, s_card)

        # 3. Return Leg Card (or Prompt to Add Return Leg)
        if self.tour.return_leg:
            r = self.tour.return_leg
            ret_key = "return_leg"
            is_ret_booked = ret_key in self.booked_items

            r_card = QFrame()
            r_card.setObjectName("bookReturnCard")
            r_card.setStyleSheet(
                f"QFrame#bookReturnCard {{ background: {card_bg}; "
                f"border: 1px dashed {'#22c55e' if is_ret_booked else '#38bdf8'}; border-radius: 8px; }}"
            )
            rl = QVBoxLayout(r_card)
            rl.setContentsMargins(12, 10, 12, 10)
            rl.setSpacing(6)

            rr1 = QHBoxLayout()
            mode_icon = "🚆" if r.get("mode") == "train" else "✈️"
            hdr_r = QLabel(
                f"<b>🏠 Return Home ({r.get('depart_date', self.tour.legs[-1]['leave_date'])}):</b> "
                f"{mode_icon} {r['from_city']} ➔ {r['to_city']}"
            )
            hdr_r.setStyleSheet(f"color: {text_main}; font-size: 12px;")
            rr1.addWidget(hdr_r, 1)

            is_ret_verified = bool(r.get("is_live")) or r.get("mode") in ("train", "ferry")
            if is_ret_verified:
                rp_chip = QLabel(f"{self._fmt_price(r.get('price_gbp', 0))}")
                rp_chip.setObjectName("priceTag")
            else:
                rp_chip = QLabel("⚪ Unquoted")
                rp_chip.setStyleSheet(
                    "color: #94a3b8; background: rgba(148, 163, 184, 0.14); border: 1px solid rgba(148, 163, 184, 0.35); "
                    "border-radius: 6px; padding: 3px 8px; font-weight: bold; font-size: 11.5px;"
                )
                rp_chip.setToolTip("No live API or webscrape quote cached for this return flight leg yet.")
            rr1.addWidget(rp_chip)

            r_chk = QPushButton("✅ Booked" if is_ret_booked else "⬜ Mark Booked")
            r_chk.setFixedHeight(22)
            r_chk.setStyleSheet(
                "QPushButton { background: #16a34a; color: #fff; border-radius: 4px; font-size: 10px; font-weight: bold; padding: 2px 6px; }"
                if is_ret_booked else
                f"QPushButton {{ background: transparent; color: {text_sub}; border: 1px solid {border_col}; border-radius: 4px; font-size: 10px; padding: 2px 6px; }}"
            )
            r_chk.clicked.connect(lambda _, k=ret_key: self.on_toggle_booked_item(k))
            rr1.addWidget(r_chk)
            rl.addLayout(rr1)

            ret_portals = self.engine.build_leg_booking_portals(r)
            rp_row = QHBoxLayout()
            rp_row.setSpacing(6)
            for rp in ret_portals:
                rp_btn = QPushButton(rp["label"])
                rp_btn.setProperty("class", "primaryBtn" if rp.get("primary") else "secondaryBtn")
                rp_btn.setFixedHeight(25)
                rp_btn.setStyleSheet(self._btn_pri_style("10px", "2px 8px") if rp.get("primary") else self._btn_sec_style("10px", "2px 8px"))
                u = rp["url"]
                rp_btn.clicked.connect(lambda _, url=u, k=ret_key: self.on_launch_portal_and_mark(url, k))
                rp_row.addWidget(rp_btn)
            rp_row.addStretch()
            rl.addLayout(rp_row)

            self.hops_vbox.insertWidget(self.hops_vbox.count() - 1, r_card)
        else:
            start_hub_info = EUROPEAN_HUBS.get(self.tour.start_hub, {})
            origin_short = start_hub_info.get("city", self.tour.start_country)
            add_ret_btn = QPushButton(f"🏠 + Add Return Flight / Train Back to {origin_short}")
            add_ret_btn.setProperty("class", "primaryBtn")
            add_ret_btn.setFixedHeight(30)
            add_ret_btn.setStyleSheet(self._btn_pri_style("11px", "4px 12px"))
            add_ret_btn.clicked.connect(self.toggle_loop)
            self.hops_vbox.insertWidget(self.hops_vbox.count() - 1, add_ret_btn)

        # Auto-sync any uncached flight legs when Booking Command Center opens
        if os.environ.get("QT_QPA_PLATFORM") != "offscreen":
            has_uncached_legs = any(
                l.get("mode") == "flight" and not l.get("is_live")
                for l in (self.tour.legs + ([self.tour.return_leg] if self.tour.return_leg else []))
            )
            if has_uncached_legs:
                self.on_scan_live_fares()

    def on_set_hotel_tier(self, tier_key):
        self.hotel_tier = tier_key
        self.render_view()

    def on_toggle_booked_item(self, item_key):
        if item_key in self.booked_items:
            self.booked_items.remove(item_key)
        else:
            self.booked_items.add(item_key)
        self.render_booking_command_center()

    def on_launch_portal_and_mark(self, url, item_key):
        """Opens a booking URL in the browser and automatically marks that checklist item as booked."""
        if url:
            webbrowser.open(url)
        if item_key:
            self.booked_items.add(item_key)
            if self.right_pane_mode == "book":
                self.render_booking_command_center()

    def on_open_stay_hotel(self, leg_index):
        """Opens Booking.com pre-filled for the given leg stay."""
        if 0 <= leg_index < len(self.tour.legs):
            stay = self.engine.build_stay_hotel_portals(self.tour.legs[leg_index], hotel_tier=self.hotel_tier)
            if stay["portals"]:
                webbrowser.open(stay["portals"][0]["url"])

    def on_open_all_transit_links(self):
        """Opens the primary booking portal tab for every transit leg in the tour."""
        for idx, leg in enumerate(self.tour.legs):
            portals = self.engine.build_leg_booking_portals(leg)
            if portals:
                webbrowser.open(portals[0]["url"])
                self.booked_items.add(f"leg_{idx}")
        if self.tour.return_leg:
            ret_portals = self.engine.build_leg_booking_portals(self.tour.return_leg)
            if ret_portals:
                webbrowser.open(ret_portals[0]["url"])
                self.booked_items.add("return_leg")
        if self.right_pane_mode == "book":
            self.render_booking_command_center()

    def on_open_all_hotel_links(self):
        """Opens Booking.com pre-filled tabs for every city stay in the tour."""
        for idx, leg in enumerate(self.tour.legs):
            stay = self.engine.build_stay_hotel_portals(leg, hotel_tier=self.hotel_tier)
            if stay["portals"]:
                webbrowser.open(stay["portals"][0]["url"])
                self.booked_items.add(f"stay_{idx}")
        if self.right_pane_mode == "book":
            self.render_booking_command_center()

    def on_add_hop(self, hop_route):
        """Adds a candidate city/country hop to the tour and refreshes view."""
        self.tour.add_leg(hop_route)
        self.render_view()
        # Automatically scan live Google Flights in the background when running interactively
        if os.environ.get("QT_QPA_PLATFORM") != "offscreen" and hop_route.get("mode") == "flight":
            self.on_scan_live_fares()

    def on_remove_leg(self, leg_index):
        """Removes a leg from the tour and refreshes view."""
        self.tour.remove_leg(leg_index)
        self.render_view()

    def on_leg_hub_switched(self, leg_index, new_hub_id):
        """Handles switching the specific city/airport hub inside a hopped country."""
        if new_hub_id and 0 <= leg_index < len(self.tour.legs):
            if self.tour.legs[leg_index].get("to_hub") != new_hub_id:
                self.tour.change_leg_destination_hub(leg_index, new_hub_id)
                self.render_view()

    def on_open_leg_booking(self, leg_index):
        """Opens the exact date-stamped booking URL for a leg."""
        if 0 <= leg_index < len(self.tour.legs):
            url = self.tour.legs[leg_index].get("booking_url")
            if url:
                webbrowser.open(url)

    def on_open_return_booking(self):
        """Opens the exact date-stamped booking URL for the return leg."""
        if self.tour.return_leg and self.tour.return_leg.get("booking_url"):
            webbrowser.open(self.tour.return_leg["booking_url"])

    def on_start_country_changed(self, idx):
        """Changes the tour starting airport/rail hub and country."""
        if not hasattr(self, "origin_widgets") or "country_combo" not in self.origin_widgets:
            return
        hub_or_country = self.origin_widgets["country_combo"].currentData()
        if hub_or_country and hub_or_country != self.tour.start_hub:
            self.tour.set_start_country(hub_or_country)
            if self.tour.start_country == "United Kingdom":
                self.current_origin = self.tour.start_hub
            self.render_view()

    def on_shift_start_date(self, delta_days):
        """Quickly shifts departure date by delta_days without destroying UI."""
        self.tour.shift_start_date(delta_days)
        if "date_edit" in self.origin_widgets:
            self.origin_widgets["date_edit"].blockSignals(True)
            self.origin_widgets["date_edit"].setDate(QDate.fromString(self.tour.start_date, "yyyy-MM-dd"))
            self.origin_widgets["date_edit"].blockSignals(False)
        self.update_timeline_in_place()

    def on_jump_next_friday(self):
        """Quickly advances departure date to next Friday."""
        try:
            cur_d = datetime.strptime(self.tour.start_date, "%Y-%m-%d").date()
            days_ahead = (4 - cur_d.weekday()) % 7
            if days_ahead == 0:
                days_ahead = 7
            new_date = (cur_d + timedelta(days=days_ahead)).strftime("%Y-%m-%d")
            self.tour.update_start_date(new_date)
            if "date_edit" in self.origin_widgets:
                self.origin_widgets["date_edit"].blockSignals(True)
                self.origin_widgets["date_edit"].setDate(QDate.fromString(self.tour.start_date, "yyyy-MM-dd"))
                self.origin_widgets["date_edit"].blockSignals(False)
            self.update_timeline_in_place()
        except Exception:
            pass

    def on_start_date_changed(self, qdate):
        """Updates the tour start date in-place when user picks or types a date."""
        new_date = qdate.toString("yyyy-MM-dd")
        if new_date != self.tour.start_date:
            self.tour.update_start_date(new_date)
            self.update_timeline_in_place()

    def on_step_duration(self, leg_index, delta):
        """Increments or decrements the stay duration in nights for a leg."""
        cur_nights = self.tour.get_leg_duration_nights(leg_index)
        new_nights = max(1, min(14, cur_nights + delta))
        if new_nights != cur_nights:
            self.tour.set_leg_duration_nights(leg_index, new_nights)
            self.update_timeline_in_place()

    def on_select_duration_pill(self, leg_index, nights_count):
        """Sets stay duration to exactly N nights when user clicks a duration chip."""
        cur_nights = self.tour.get_leg_duration_nights(leg_index)
        if nights_count != cur_nights:
            self.tour.set_leg_duration_nights(leg_index, nights_count)
            self.update_timeline_in_place()

    def on_leg_leave_date_picker_changed(self, leg_index, new_leave_date):
        """Updates the leave date of a specific leg in-place when user uses calendar."""
        if 0 <= leg_index < len(self.tour.legs):
            if new_leave_date != self.tour.legs[leg_index]["leave_date"]:
                self.tour.update_leg_leave_date(leg_index, new_leave_date)
                self.update_timeline_in_place()

    def update_timeline_in_place(self):
        """Updates all timeline card labels, dynamic prices, date edit values, night counters, and right pane in-place."""
        text_sub = "#cbd5e1" if self.is_dark else "#64748b"

        for idx, refs in enumerate(self.leg_card_refs):
            if idx >= len(self.tour.legs):
                continue
            leg = self.tour.legs[idx]

            # 1. Update connector label & booking button text with recalculated dynamic price
            mode_icon = "🚆" if leg.get("mode") == "train" else ("⛴️" if leg.get("mode") == "ferry" else "✈️")
            is_verified = bool(leg.get("is_live")) or leg.get("mode") in ("train", "ferry")
            if is_verified:
                p_str = self._fmt_price(leg.get("price_gbp", 0))
                badge_str = leg.get("price_badge", "Calibrated")
                refs["conn_lbl"].setText(
                    f"⬇️ <b>{mode_icon} Leg {idx + 1}:</b> {leg['from_city']} ➔ {leg['to_city']} "
                    f"({leg['duration_str']}) • <b>{p_str}</b> <span style='font-size:10px; color:{text_sub};'>[{badge_str}]</span>"
                )
                if "b_btn" in refs and refs["b_btn"]:
                    refs["b_btn"].setText(leg.get("booking_label", "Book"))
            else:
                refs["conn_lbl"].setText(
                    f"⬇️ <b>{mode_icon} Leg {idx + 1}:</b> {leg['from_city']} ➔ {leg['to_city']} "
                    f"({leg['duration_str']}) • <span style='color: #94a3b8; font-weight: bold;'>Unquoted</span> <span style='font-size:10px; color:{text_sub};'>[⚪ Scan Needed]</span>"
                )
                if "b_btn" in refs and refs["b_btn"]:
                    carrier = leg.get("operator", "Flight").split("/")[0].strip()
                    refs["b_btn"].setText(f"Check Live on {carrier} ➔")

            # 2. Update Arrive label
            refs["lbl_arr"].setText(f"<b>Arrive:</b> {leg['depart_date']}")

            # 3. Update Leave Date Picker (block signals to avoid feedback loops)
            d_arr = QDate.fromString(leg["depart_date"], "yyyy-MM-dd")
            refs["leave_edit"].blockSignals(True)
            refs["leave_edit"].setMinimumDate(d_arr.addDays(1))
            refs["leave_edit"].setDate(QDate.fromString(leg["leave_date"], "yyyy-MM-dd"))
            refs["leave_edit"].blockSignals(False)

            # 4. Update Nights count, hotel button, and chips
            cur_nights = self.tour.get_leg_duration_nights(idx)
            refs["lbl_nights_num"].setText(f"<b>{cur_nights} Nights</b>")
            refs["lbl_nights_badge"].setText(f"({cur_nights}N)")
            if "hotel_btn" in refs and refs["hotel_btn"]:
                refs["hotel_btn"].setText(f"🏨 Hotels ({cur_nights}N)")
            self._style_duration_pills(refs["pill_buttons"], cur_nights)

            # 5. Refresh live matchday fixtures box
            self._populate_fixtures_box(refs["ffl"], leg)

        # 6. Update return leg card if present
        if self.tour.return_leg and "label" in self.return_leg_widgets:
            r = self.tour.return_leg
            mode_icon = "🚆" if r.get("mode") == "train" else "✈️"
            flag = COUNTRY_FLAGS.get(r['to_country'], "🇬🇧")
            is_ret_verified = bool(r.get("is_live")) or r.get("mode") in ("train", "ferry")
            if is_ret_verified:
                p_str = self._fmt_price(r.get("price_gbp", 0))
                self.return_leg_widgets["label"].setText(
                    f"🏠 <b>Return Home:</b> {mode_icon} {r['from_city']} ➔ {flag} {r['to_city']} • "
                    f"<b>{p_str}</b> ({r['duration_str']}) <span style='font-size:10px; color:{text_sub};'>[{r.get('price_badge', '')}]</span>"
                )
                if "btn" in self.return_leg_widgets and self.return_leg_widgets["btn"]:
                    self.return_leg_widgets["btn"].setText(r.get("booking_label", "Book Return"))
            else:
                self.return_leg_widgets["label"].setText(
                    f"🏠 <b>Return Home:</b> {mode_icon} {r['from_city']} ➔ {flag} {r['to_city']} • "
                    f"<span style='color: #94a3b8; font-weight: bold;'>Unquoted</span> ({r['duration_str']}) <span style='font-size:10px; color:{text_sub};'>[⚪ Scan Needed]</span>"
                )
                if "btn" in self.return_leg_widgets and self.return_leg_widgets["btn"]:
                    carrier = r.get("operator", "Flight").split("/")[0].strip()
                    self.return_leg_widgets["btn"].setText(f"Check Live on {carrier} ➔")

        # 7. Refresh breadcrumb bar, metrics, and right pane
        self._update_right_mode_buttons()
        self.update_breadcrumb_bar()
        self.update_summary_metrics()
        self.render_onward_hops()

    def on_scan_live_fares(self):
        """Scans live Google Flights one-way fares for active tour legs AND right-hand candidate flight cards."""
        if self.live_worker and self.live_worker.isRunning():
            return

        snapshot = [dict(l) for l in self.tour.legs]
        if self.tour.return_leg:
            snapshot.append(dict(self.tour.return_leg))

        cand_date = getattr(self, "last_candidate_date", self.tour.start_date)
        cand_hops = getattr(self, "last_candidate_hops", []) or []
        candidate_queries = []
        seen_q = set()
        for h in cand_hops[:14]:
            if h.get("mode") == "flight" and not h.get("is_live"):
                f_c = (h.get("from_iata") or "").split("/")[0].strip()
                t_c = (h.get("to_iata") or "").split("/")[0].strip()
                if f_c and t_c and f_c != t_c and (f_c, t_c, cand_date) not in seen_q:
                    seen_q.add((f_c, t_c, cand_date))
                    candidate_queries.append((f_c, t_c, cand_date))

        if not snapshot and not candidate_queries:
            return

        self.btn_live_scan.setText("⏳ Scanning Live...")
        self.btn_live_scan.setEnabled(False)

        self.live_worker = LiveHopScanWorker(self.engine, snapshot, candidate_queries, self)
        self.live_worker.leg_updated.connect(self._on_live_leg_updated)
        self.live_worker.scan_finished.connect(self._on_live_scan_finished)
        self.live_worker.start()

    def _on_live_leg_updated(self, idx, live_entry):
        if idx < len(self.tour.legs):
            self.tour._recalculate_leg_pricing(self.tour.legs[idx])
        elif self.tour.return_leg and idx == len(self.tour.legs):
            self.tour.close_loop()

    def _on_live_scan_finished(self, count):
        self.btn_live_scan.setEnabled(True)
        self.btn_live_scan.setText(f"✅ {count} Live Synced" if count > 0 else "🔄 Live-Sync Fares")
        for leg in self.tour.legs:
            self.tour._recalculate_leg_pricing(leg)
        if self.tour.return_leg:
            self.tour.close_loop()
        self.update_timeline_in_place()

    def toggle_loop(self):
        """Toggles return leg back to starting hub."""
        if self.tour.is_loop_closed:
            self.tour.open_loop()
        else:
            self.tour.close_loop()
        self.render_view()

    def on_reset_clicked(self):
        """Resets the tour to clean slate."""
        self.tour.clear()
        self.booked_items.clear()
        self.right_pane_mode = "explore"
        self.preset_combo.blockSignals(True)
        self.preset_combo.setCurrentIndex(0)
        self.preset_combo.blockSignals(False)
        self.render_view()

    def on_preset_selected(self, idx):
        """Loads a pre-configured multi-city & multi-country hop blueprint."""
        if idx <= 0:
            return
        preset_id = self.preset_combo.itemData(idx)
        presets = self.engine.get_preset_tours()
        target = next((p for p in presets if p["id"] == preset_id), None)
        if not target:
            return

        self.tour.clear()
        self.booked_items.clear()
        self.tour.set_start_country(target.get("start_hub") or target["start_country"])
        self.tour.start_date = target["start_date"]

        cur_from = target["start_country"]
        cur_hub = self.tour.start_hub
        for step in target["steps"]:
            target_hub_id = step.get("to_hub")
            r_match = next(
                (
                    r for r in HOPPER_ROUTES
                    if self.engine.normalize_country(r["from_country"]) == self.engine.normalize_country(cur_from)
                    and self.engine.normalize_country(r["to_country"]) == self.engine.normalize_country(step["to_country"])
                    and (not target_hub_id or r.get("to_hub") == target_hub_id)
                ),
                None
            )
            if not r_match:
                r_match = next(
                    (
                        r for r in HOPPER_ROUTES
                        if self.engine.normalize_country(r["from_country"]) == self.engine.normalize_country(cur_from)
                        and self.engine.normalize_country(r["to_country"]) == self.engine.normalize_country(step["to_country"])
                    ),
                    None
                )
            if not r_match:
                f_hub_obj = EUROPEAN_HUBS.get(cur_hub) or self.engine.resolve_hub(cur_from)
                t_hub_obj = EUROPEAN_HUBS.get(target_hub_id) if target_hub_id in EUROPEAN_HUBS else self.engine.resolve_hub(step.get("to_city"), step["to_country"])
                r_match = self.engine._synthesize_hub_to_hub_flight(f_hub_obj, t_hub_obj)

            self.tour.add_leg(r_match, leave_date_str=step["leave_date"])
            cur_from = step["to_country"]
            cur_hub = self.tour.legs[-1].get("to_hub")

        self.tour.close_loop()
        self.render_view()

    def on_copy_itinerary(self):
        """Copies the tour plan to clipboard and shows confirmation."""
        md = self.tour.export_itinerary_markdown()
        clipboard = QApplication.clipboard()
        if clipboard:
            clipboard.setText(md)
            QMessageBox.information(
                self,
                "Itinerary Copied",
                "Your complete Multi-City & Country Hopper Itinerary with airport/station codes, dates, calibrated fares, and booking links has been copied to your clipboard!"
            )

    def on_show_on_map(self):
        """Emits signal to switch to Map View and highlight all hopped countries."""
        all_countries = [self.tour.start_country] + [l["to_country"] for l in self.tour.legs]
        self.show_on_map_requested.emit(all_countries)
