# -*- coding: utf-8 -*-
"""Country Flights & Travel Guide Modal Dialog.
Opens when any country is clicked on the interactive World Vector Map.
Displays verified return flight prices on a modern card component matching the main hockey cards,
alongside curated European weekend fixture packages, city break intel, and direct flight portal links.
"""

import webbrowser
from datetime import datetime, timedelta
from PyQt6.QtCore import Qt, pyqtSignal, QDate, QTimer
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QScrollArea, QWidget, QGraphicsDropShadowEffect, QDateEdit, QComboBox
)
from PyQt6.QtGui import QColor, QCursor
from core.city_intel import get_city_intel
from core.world_destinations import get_country_destination_data
from core.multimodal_router import MultiModalRouter
from ui.fixture_card import FixtureCard

FLIGHT_DEPARTURE_AIRPORTS = [
    ("LON", "London All (LON - LHR/LGW/STN)"),
    ("LHR", "London Heathrow (LHR)"),
    ("LGW", "London Gatwick (LGW)"),
    ("MAN", "Manchester (MAN)"),
    ("BRS", "Bristol (BRS)"),
    ("BHX", "Birmingham (BHX)"),
    ("EDI", "Edinburgh (EDI)"),
    ("GLA", "Glasgow (GLA)"),
    ("NCL", "Newcastle (NCL)"),
    ("DUB", "Dublin (DUB)"),
]

COUNTRY_FLAGS = {
    "Germany": "🇩🇪",
    "Switzerland": "🇨🇭",
    "Czech Republic": "🇨🇿",
    "Czechia": "🇨🇿",
    "Austria": "🇦🇹",
    "Sweden": "🇸🇪",
    "Finland": "🇫🇮",
    "France": "🇫🇷",
    "Italy": "🇮🇹",
    "Poland": "🇵🇱",
    "United Kingdom": "🇬🇧",
    "UK (EIHL)": "🇬🇧",
    "Hungary": "🇭🇺",
    "Slovakia": "🇸🇰",
    "United States of America": "🇺🇸",
    "United States": "🇺🇸",
    "Canada": "🇨🇦",
    "Spain": "🇪🇸",
    "Netherlands": "🇳🇱",
    "Norway": "🇳🇴",
    "Denmark": "🇩🇰",
    "Belgium": "🇧🇪",
    "Ireland": "🇮🇪",
    "Japan": "🇯🇵",
    "Australia": "🇦🇺",
    "Portugal": "🇵🇹",
    "Greece": "🇬🇷",
    "Croatia": "🇭🇷",
    "Iceland": "🇮🇸",
    "Turkey": "🇹🇷",
}

class CountryFlightsDialog(QDialog):
    filter_country_requested = pyqtSignal(str)
    trip_selected = pyqtSignal(dict)

    def __init__(self, country_name, pricing_engine, all_trips, is_dark=True, flight_data=None, custom_start_date=None, custom_end_date=None, origin=None, parent=None):
        super().__init__(parent)
        self.country_name = country_name
        self.pricing_engine = pricing_engine
        self.all_trips = all_trips
        self.is_dark = is_dark
        self.origin = origin or self.pricing_engine.config.get("origin", "BRS")
        self.selected_trip = None
        self.selected_country_filter = None
        self.custom_start_date = custom_start_date
        self.custom_end_date = custom_end_date
        self.current_sky_url = None
        self.current_gf_url = None
        self.current_lon_url = None

        # Filter curated hockey packages in this country
        norm_name = self.country_name.lower()
        self.matching_trips = [
            t for t in self.all_trips
            if norm_name in t.get("country", "").lower()
            or t.get("country", "").lower() in norm_name
            or (norm_name in ["czech republic", "czechia"] and "czech" in t.get("country", "").lower())
            or (norm_name in ["united kingdom", "uk", "uk (eihl)"] and "uk" in t.get("country", "").lower())
        ]

        # Resolve flight data immediately if not provided
        self.flight_data = flight_data
        if not self.flight_data:
            try:
                self.flight_data = get_country_destination_data(
                    self.country_name,
                    origin=self.origin,
                    pricing_engine=self.pricing_engine,
                    all_trips=self.all_trips,
                    custom_start_date=self.custom_start_date,
                    custom_end_date=self.custom_end_date
                )
            except Exception:
                self.flight_data = {
                    "country": self.country_name,
                    "status": "no_flights",
                    "price_gbp": None,
                    "city": self.country_name,
                    "gateway": None,
                    "airlines": "No direct scheduled routes",
                    "is_hockey": False
                }

        flag = COUNTRY_FLAGS.get(country_name, "🌍")
        self.setWindowTitle(f"{flag} {country_name} • Flights & Travel Guide")
        self.resize(880, 720)
        self.setMinimumSize(780, 560)
        self.init_ui()

    def _get_country_accent_gradient(self):
        """Returns a bespoke horizontal gradient representing the country's national colours / regional identity."""
        c = (self.country_name or "").lower()
        if "germany" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #111827, stop:0.45 #dc2626, stop:1 #f59e0b)"
        elif "switzerland" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:0.5 #ffffff, stop:1 #ef4444)"
        elif "czech" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2563eb, stop:0.5 #ffffff, stop:1 #ef4444)"
        elif "austria" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:0.5 #ffffff, stop:1 #dc2626)"
        elif "sweden" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284c7, stop:0.55 #f59e0b, stop:1 #0284c7)"
        elif "finland" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffffff, stop:0.35 #1d4ed8, stop:0.65 #1d4ed8, stop:1 #ffffff)"
        elif "france" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1d4ed8, stop:0.5 #ffffff, stop:1 #dc2626)"
        elif "italy" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #16a34a, stop:0.5 #ffffff, stop:1 #dc2626)"
        elif "spain" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:0.5 #f59e0b, stop:1 #dc2626)"
        elif "united kingdom" in c or "uk" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e3a8a, stop:0.5 #ffffff, stop:1 #dc2626)"
        elif "united states" in c or "usa" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e3a8a, stop:0.5 #ffffff, stop:1 #dc2626)"
        elif "canada" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:0.5 #ffffff, stop:1 #dc2626)"
        elif "japan" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffffff, stop:0.5 #dc2626, stop:1 #ffffff)"
        elif "netherlands" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:0.5 #ffffff, stop:1 #1d4ed8)"
        elif "ireland" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #16a34a, stop:0.5 #ffffff, stop:1 #f97316)"
        elif "poland" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffffff, stop:1 #dc2626)"
        elif "slovakia" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ffffff, stop:0.5 #1d4ed8, stop:1 #dc2626)"
        elif "hungary" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:0.5 #ffffff, stop:1 #16a34a)"
        elif "norway" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:0.5 #1e3a8a, stop:1 #dc2626)"
        elif "denmark" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:0.5 #ffffff, stop:1 #dc2626)"
        elif "australia" in c:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #1e3a8a, stop:0.6 #f59e0b, stop:1 #16a34a)"
        else:
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0ea5e9, stop:0.5 #6366f1, stop:1 #a855f7)"

    def create_country_flight_card(self, flight_data):
        """Creates an elegant hero card displaying verified return flight prices for this country,
        styled identically to the main hockey cards with tactile shadows, price tag, and telemetry chips.
        """
        card = QFrame()
        card.setObjectName("fixtureCard")
        card.setProperty("class", "modernTile")
        card.setCursor(Qt.CursorShape.PointingHandCursor)

        # Ambient tactile elevation shadow
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setBlurRadius(16)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 110) if self.is_dark else QColor(15, 23, 42, 28))
        card.setGraphicsEffect(shadow)

        cl = QVBoxLayout(card)
        cl.setContentsMargins(14, 10, 14, 12)
        cl.setSpacing(6)

        # Top Accent: Regional Hairline Stripe
        accent_stripe = QFrame()
        accent_stripe.setFixedHeight(3)
        accent_stripe.setStyleSheet(f"background: {self._get_country_accent_gradient()}; border-radius: 2px;")
        cl.addWidget(accent_stripe)

        # Line 1: Header (Category Pill | Dates Badge | Price Tag)
        l1 = QHBoxLayout()
        l1.setSpacing(6)

        cat_title = "European Hockey Gateway" if self.matching_trips else "Global Flight Gateway"
        league_lbl = QLabel(cat_title)
        league_lbl.setObjectName("leagueTag")
        l1.addWidget(league_lbl)

        dates_str = flight_data.get("dates_formatted") or "Weekend Return"
        self.dates_badge = QLabel(f"Dates: {dates_str}")
        self.dates_badge.setObjectName("dhBadge")
        l1.addWidget(self.dates_badge)

        if self.matching_trips:
            h_badge = QLabel(f"{len(self.matching_trips)} Fixtures")
            h_badge.setObjectName("dhBadge")
            l1.addWidget(h_badge)

        l1.addStretch()

        # Price Tag (styled with QLabel#priceTag!)
        price_gbp = flight_data.get("price_gbp")
        if price_gbp:
            formatted_p = self.pricing_engine.format_money(price_gbp)
            self.price_lbl = QLabel(f"Flights from {formatted_p} rtn")
            self.price_lbl.setObjectName("priceTag")
            self.price_lbl.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            self.price_lbl.setToolTip(
                f"Return Flight Route Telemetry:\n"
                f"• Origin Airport: {self.origin}\n"
                f"• Destination Hub: {flight_data.get('gateway')} ({flight_data.get('city')})\n"
                f"• Country: {self.country_name}\n"
                f"• Travel Dates: {dates_str}\n"
                f"• Return Flight: {formatted_p}\n"
                f"• Carriers: {flight_data.get('airlines')}\n"
                f"• Pricing Mode: {'Verified Live Fare' if flight_data.get('is_live') else f'Calibrated Baseline from {self.origin}'}\n\n"
                f"Click to compare booking sites (Google Flights, Skyscanner, Kayak, Momondo & Airlines)!"
            )
            self.price_lbl.mousePressEvent = lambda e: self.open_price_sources_dialog()
            l1.addWidget(self.price_lbl)
        elif flight_data.get("status") == "no_flights":
            no_lbl = QLabel("No Direct Flights")
            no_lbl.setObjectName("dhBadge")
            l1.addWidget(no_lbl)

        cl.addLayout(l1)

        # Line 2: Headline
        gw = flight_data.get("gateway", "")
        city = flight_data.get("city", self.country_name)
        if gw:
            title_text = f"{self.origin} ➔ {city} ({gw})"
        else:
            title_text = f"{self.origin} ➔ {self.country_name}"
        title_lbl = QLabel(title_text)
        title_lbl.setObjectName("matchupTitle")
        title_lbl.setWordWrap(True)
        cl.addWidget(title_lbl)

        # Line 3: Subtitle with Dates
        self.card_sub_lbl = QLabel(f"<b>Primary Gateway:</b> {gw} ({city}) • {self.country_name} • <b>Travel Dates:</b> {dates_str}")
        self.card_sub_lbl.setObjectName("arenaSubtitle")
        self.card_sub_lbl.setWordWrap(True)
        cl.addWidget(self.card_sub_lbl)

        # Line 4: Route Summary
        airlines = flight_data.get("airlines", "Commercial Airlines")
        self.route_lbl = QLabel(f"<b>{dates_str}</b>  •  {self.origin} ➔ {gw} (Operated by {airlines})")
        self.route_lbl.setObjectName("routeSummary")
        self.route_lbl.setWordWrap(True)
        cl.addWidget(self.route_lbl)

        # Line 5: Telemetry Chips
        chip_row = QHBoxLayout()
        chip_row.setSpacing(6)

        # Dates Chip
        self.chip_dates = QLabel(f"Dates: {dates_str}")
        self.chip_dates.setObjectName("atmosChip")
        chip_row.addWidget(self.chip_dates)

        # Route Type Chip (Direct Nonstop vs Connecting Route)
        is_direct = flight_data.get("is_direct", True)
        self.chip_route_type = QLabel("Direct Nonstop" if is_direct else "Connecting Route")
        self.chip_route_type.setObjectName("intelChipGreen" if is_direct else "dhBadge")
        chip_row.addWidget(self.chip_route_type)

        # Fare Status Chip
        fare_mode = "Live Google Flights Fare" if flight_data.get("is_live") else "Weekend Return Est. (Fri–Sun)"
        self.chip_fare = QLabel(fare_mode)
        self.chip_fare.setObjectName("intelChipGreen" if flight_data.get("is_live") else "intelChipBlue")
        chip_row.addWidget(self.chip_fare)

        # Hub Chip
        if gw:
            chip_hub = QLabel(f"Hub: {gw}")
            chip_hub.setObjectName("intelChip")
            chip_row.addWidget(chip_hub)

        # Local Beer Chip (from city intel)
        intel = get_city_intel(city) or get_city_intel(self.country_name)
        if intel and intel.get("beer_price"):
            chip_beer = QLabel(f"Beer: {intel['beer_price']}")
            chip_beer.setObjectName("beerChip")
            chip_row.addWidget(chip_beer)

        # Neighborhood Vibe Chip
        if intel and intel.get("neighborhoods"):
            nh = intel["neighborhoods"][0]
            chip_vibe = QLabel(nh["name"])
            chip_vibe.setObjectName("intelChipPurple")
            chip_vibe.setToolTip(f"{nh['name']}: {nh.get('vibe', '')}")
            chip_row.addWidget(chip_vibe)

        if self.matching_trips:
            chip_match = QLabel(f"{len(self.matching_trips)} Fixtures")
            chip_match.setObjectName("dhBadge")
            chip_row.addWidget(chip_match)

        chip_row.addStretch()
        cl.addLayout(chip_row)

        # Line 6: Action Footer Buttons Dock (Organized 2-tier layout so buttons never clip)
        act_col = QVBoxLayout()
        act_col.setSpacing(6)

        s_date = flight_data.get("start_date") or "2026-11-20"
        e_date = flight_data.get("end_date") or "2026-11-22"
        ret_gw = flight_data.get("ret_gateway") or gw

        if gw:
            p_urls = self.pricing_engine.build_flight_portal_urls(self.origin, gw, ret_gw, s_date, e_date)
            self.current_sky_url = p_urls.get("skyscanner")
            self.current_gf_url = p_urls.get("google")
        else:
            self.current_sky_url = f"https://www.skyscanner.net/transport/flights/{self.origin.lower()}/?query={self.country_name}"
            self.current_gf_url = f"https://www.google.com/travel/flights?q=flights+from+{self.origin}+to+{self.country_name}"

        dest_query = gw if gw else self.country_name

        # Tier 1: Primary Search & Comparison Portals
        r1 = QHBoxLayout()
        r1.setSpacing(8)

        self.gf_btn = QPushButton(f"Google Flights ({self.origin} ➔ {dest_query})")
        self.gf_btn.setProperty("class", "primaryBtn")
        self.gf_btn.setMinimumHeight(30)
        self.gf_btn.clicked.connect(lambda: webbrowser.open(self.current_gf_url))
        r1.addWidget(self.gf_btn)

        self.sky_btn = QPushButton(f"Skyscanner ({self.origin} ➔ {dest_query})")
        self.sky_btn.setProperty("class", "secondaryBtn")
        self.sky_btn.setMinimumHeight(30)
        self.sky_btn.clicked.connect(lambda: webbrowser.open(self.current_sky_url))
        r1.addWidget(self.sky_btn)

        self.compare_btn = QPushButton("Compare All Sites (Google / Sky / Kayak / Airlines)")
        self.compare_btn.setProperty("class", "secondaryBtn")
        self.compare_btn.setMinimumHeight(30)
        self.compare_btn.setToolTip("Compare live fares across Google Flights, Skyscanner, Kayak, Momondo, and direct airlines")
        self.compare_btn.clicked.connect(self.open_price_sources_dialog)
        r1.addWidget(self.compare_btn)
        r1.addStretch()
        act_col.addLayout(r1)

        # Tier 2: London Comparison Option & Radar Filters (when available)
        self.lon_btn = None
        needs_lon_compare = (
            flight_data.get("is_long_haul")
            or not flight_data.get("is_direct", True)
            or self.country_name in ["Morocco", "Egypt", "Tunisia", "Turkey", "Iceland", "Cyprus", "Israel"]
        )
        if (needs_lon_compare and self.origin != "LON" and gw) or self.matching_trips:
            r2 = QHBoxLayout()
            r2.setSpacing(8)

            if needs_lon_compare and self.origin != "LON" and gw:
                lon_urls = self.pricing_engine.build_flight_portal_urls("LON", gw, ret_gw, s_date, e_date)
                self.current_lon_url = lon_urls.get("google")
                lon_p = flight_data.get("direct_hub_price")
                lon_p_str = f" • From £{lon_p}" if lon_p else ""
                self.lon_btn = QPushButton(f"Direct from London (LON ➔ {gw}){lon_p_str}")
                self.lon_btn.setProperty("class", "secondaryBtn")
                self.lon_btn.setMinimumHeight(30)
                self.lon_btn.setToolTip(f"Compare direct budget fares departing from London Heathrow/Gatwick/Stansted to {gw}{lon_p_str}")
                self.lon_btn.clicked.connect(lambda: webbrowser.open(self.current_lon_url))
                r2.addWidget(self.lon_btn)

            if self.matching_trips:
                filt_btn = QPushButton(f"Filter Radar ({len(self.matching_trips)} Fixtures)")
                filt_btn.setProperty("class", "secondaryBtn")
                filt_btn.setMinimumHeight(30)
                filt_btn.clicked.connect(self.on_filter_clicked)
                r2.addWidget(filt_btn)

            r2.addStretch()
            act_col.addLayout(r2)

        cl.addLayout(act_col)

        return card

    def create_multimodal_routes_section(self):
        """Creates the Smart Cheapest Route & Rail-Hack Finder section,
        comparing Direct Flights, Fly + Train Border Hacks, and Megahub Ground Bypasses.
        """
        router = MultiModalRouter(self.pricing_engine)
        s_date = self.custom_start_date or self.flight_data.get("start_date") or "2026-11-20"
        e_date = self.custom_end_date or self.flight_data.get("end_date") or "2026-11-22"
        travel_dates = {"start_date": s_date, "end_date": e_date}

        routes = router.get_cheapest_route_options(
            self.origin,
            self.country_name,
            travel_dates=travel_dates,
            all_trips=self.all_trips
        )
        if not routes:
            return None

        container = QFrame()
        container.setObjectName("multimodalSection")
        container.setStyleSheet(
            f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
            f"border-radius: 10px; padding: 14px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
        )
        cl = QVBoxLayout(container)
        cl.setContentsMargins(14, 12, 14, 14)
        cl.setSpacing(10)

        # Header with icon and title
        hdr = QHBoxLayout()
        hdr.setSpacing(8)

        sec_title = QLabel("💡 Smart Route & Rail-Hack Finder")
        sec_title.setStyleSheet(f"font-size: 14px; font-weight: 700; color: {'#60cdff' if self.is_dark else '#0067c0'};")
        hdr.addWidget(sec_title)

        hdr.addStretch()

        routes_count = QLabel(f"{len(routes)} Routes Evaluated")
        routes_count.setObjectName("dhBadge")
        hdr.addWidget(routes_count)

        cl.addLayout(hdr)

        sub_desc = QLabel(
            f"Smart routing engine comparing direct routes, cross-border train connections, and "
            f"megahub bypasses from <b>{self.origin}</b> to <b>{self.country_name}</b>:"
        )
        sub_desc.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        sub_desc.setWordWrap(True)
        cl.addWidget(sub_desc)

        # Route Cards
        for r in routes:
            rc = QFrame()
            is_best = r.get("is_cheapest", False)
            border_color = "#10b981" if is_best else ("#38bdf8" if r.get("is_fastest") else ("#3b82f6" if self.is_dark else "#cbd5e1"))
            bg_color = ("#13241b" if is_best else "#1e2230") if self.is_dark else ("#ecfdf5" if is_best else "#f8fafc")

            rc.setStyleSheet(
                f"background: {bg_color}; border-radius: 8px; padding: 10px; "
                f"border: 1.5px solid {border_color};"
            )
            rcl = QVBoxLayout(rc)
            rcl.setContentsMargins(10, 8, 10, 10)
            rcl.setSpacing(6)

            # Row 1: Header (Title, Badges, Price, Duration)
            r1 = QHBoxLayout()
            r1.setSpacing(8)

            r_title = QLabel(f"<b>{r['title']}</b>")
            r_title.setStyleSheet(f"font-size: 13px; color: {'#ffffff' if self.is_dark else '#0f172a'};")
            r1.addWidget(r_title)

            if is_best:
                b_best = QLabel("🥇 CHEAPEST ROUTE")
                b_best.setStyleSheet("background: #059669; color: #ffffff; padding: 2px 7px; border-radius: 4px; font-weight: 700; font-size: 10px;")
                r1.addWidget(b_best)
                if r.get("savings_gbp", 0) > 0:
                    b_sav = QLabel(f"SAVE £{r['savings_gbp']}")
                    b_sav.setStyleSheet("background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid #10b981; padding: 2px 6px; border-radius: 4px; font-weight: 700; font-size: 10px;")
                    r1.addWidget(b_sav)

            if r.get("is_fastest"):
                b_fast = QLabel("⚡ FASTEST")
                b_fast.setStyleSheet("background: #0284c7; color: #ffffff; padding: 2px 7px; border-radius: 4px; font-weight: 700; font-size: 10px;")
                r1.addWidget(b_fast)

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
            p_lbl.setStyleSheet(f"font-size: 15px; font-weight: 800; color: {'#34d399' if is_best else ('#60cdff' if self.is_dark else '#0284c7')};")
            r1.addWidget(p_lbl)

            dur_lbl = QLabel(f"⏱️ {r['duration_str']}")
            dur_lbl.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {'#cbd5e1' if self.is_dark else '#64748b'};")
            r1.addWidget(dur_lbl)

            rcl.addLayout(r1)

            # Row 2: Step-by-Step Leg Details & Direct Booking Buttons
            legs_box = QFrame()
            legs_box.setStyleSheet(f"QFrame {{ background: {'rgba(0,0,0,0.2)' if self.is_dark else 'rgba(255,255,255,0.7)'}; border-radius: 6px; }}")
            lbl = QVBoxLayout(legs_box)
            lbl.setContentsMargins(8, 6, 8, 6)
            lbl.setSpacing(4)

            for i, leg in enumerate(r.get("legs", [])):
                leg_row = QHBoxLayout()
                leg_row.setSpacing(8)

                mode_icon = "✈️" if leg.get("mode") == "flight" else ("🚆" if leg.get("mode") == "train" else "🚌")
                mode_lbl = QLabel(f"{mode_icon} Leg {i+1}: <b>{leg['from_name']} ➔ {leg['to_name']}</b>")
                mode_lbl.setStyleSheet(f"font-size: 11px; color: {'#e2e8f0' if self.is_dark else '#1e293b'};")
                leg_row.addWidget(mode_lbl)

                details_lbl = QLabel(f"({leg.get('carrier', '')} • {leg.get('duration_str', '')} • £{leg.get('price_gbp', 0)})")
                details_lbl.setStyleSheet(f"font-size: 10px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
                leg_row.addWidget(details_lbl)

                leg_row.addStretch()

                if leg.get("booking_url"):
                    b_btn = QPushButton(leg.get("booking_label") or "Book Leg")
                    b_btn.setFixedHeight(24)
                    b_btn.setProperty("class", "primaryBtn" if is_best else "secondaryBtn")
                    if is_best:
                        b_btn.setStyleSheet("QPushButton { background: #0284c7; color: #ffffff; border: 1px solid #38bdf8; border-radius: 5px; font-size: 10px; font-weight: bold; padding: 2px 8px; } QPushButton:hover { background: #0369a1; }")
                    else:
                        b_btn.setStyleSheet(
                            "QPushButton { background: #24283b; color: #f8fafc; border: 1px solid rgba(255, 255, 255, 0.2); border-radius: 5px; font-size: 10px; font-weight: 600; padding: 2px 8px; } QPushButton:hover { background: #323852; color: #ffffff; border-color: #38bdf8; }"
                            if self.is_dark else
                            "QPushButton { background: #f1f5f9; color: #0f172a; border: 1px solid #cbd5e1; border-radius: 5px; font-size: 10px; font-weight: 600; padding: 2px 8px; } QPushButton:hover { background: #e2e8f0; color: #0f172a; }"
                        )
                    b_btn.clicked.connect(lambda checked=False, url=leg["booking_url"]: webbrowser.open(url))
                    leg_row.addWidget(b_btn)

                lbl.addLayout(leg_row)

            rcl.addWidget(legs_box)

            # Row 3: Groundhopper Hack Tip
            if r.get("hack_tip"):
                tip_lbl = QLabel(f"💡 <b>Groundhopper Intel:</b> {r['hack_tip']}")
                tip_lbl.setStyleSheet(f"font-size: 10.5px; color: {'#fbbf24' if self.is_dark else '#b45309'}; padding-top: 2px;")
                tip_lbl.setWordWrap(True)
                rcl.addWidget(tip_lbl)

            cl.addWidget(rc)

        return container

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        flag = COUNTRY_FLAGS.get(self.country_name, "🌍")

        # 1. Header Banner
        h_frame = QFrame()
        h_frame.setObjectName("countryHeaderFrame")
        h_frame.setStyleSheet(
            f"background: {'#1e2230' if self.is_dark else '#ffffff'}; "
            f"border-radius: 10px; padding: 12px; border: 1px solid {'#333a4d' if self.is_dark else '#e2e8f0'};"
        )
        hl = QVBoxLayout(h_frame)
        hl.setSpacing(8)

        title_lbl = QLabel(f"<span style='font-size: 22px;'>{flag}</span> <b style='font-size: 18px;'>{self.country_name}</b>")
        title_lbl.setStyleSheet(f"color: {'#ffffff' if self.is_dark else '#0f172a'};")
        hl.addWidget(title_lbl)

        sub_text = f"Direct & Connecting Flights from <b>{self.origin}</b> • European Weekend Travel Guide"
        if self.flight_data and self.flight_data.get("price_gbp"):
            dates_hint = f" • <b>{self.flight_data.get('dates_formatted')}</b>" if self.flight_data.get("dates_formatted") else ""
            sub_text = (
                f"<b>Return Flights from {self.pricing_engine.format_money(self.flight_data['price_gbp'])}</b> "
                f"from <b>{self.origin}</b> to <b>{self.flight_data.get('city', '')} ({self.flight_data.get('gateway', '')})</b>{dates_hint} • Travel Guide"
            )
        self.sub_lbl = QLabel(sub_text)
        self.sub_lbl.setStyleSheet(f"font-size: 12px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
        self.sub_lbl.setWordWrap(True)
        hl.addWidget(self.sub_lbl)

        # Interactive Calendar Date Picker & Live Fare Bar
        s_date = self.custom_start_date or self.flight_data.get("start_date") or "2026-11-20"
        e_date = self.custom_end_date or self.flight_data.get("end_date") or "2026-11-22"

        date_bar = QHBoxLayout()
        date_bar.setSpacing(8)

        lbl_orig = QLabel("<b>From:</b>")
        lbl_orig.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#475569'};")
        date_bar.addWidget(lbl_orig)

        self.origin_combo = QComboBox()
        self.origin_combo.setFixedHeight(30)
        self.origin_combo.setMinimumWidth(165)
        for code, label in FLIGHT_DEPARTURE_AIRPORTS:
            self.origin_combo.addItem(f"✈️ {label}", code)
        orig_idx = self.origin_combo.findData(self.origin)
        if orig_idx >= 0:
            self.origin_combo.setCurrentIndex(orig_idx)
        else:
            self.origin_combo.insertItem(0, f"✈️ {self.origin}", self.origin)
            self.origin_combo.setCurrentIndex(0)
        self.origin_combo.currentIndexChanged.connect(self._on_origin_combo_changed)
        date_bar.addWidget(self.origin_combo)

        lbl_dep = QLabel("<b>Outbound:</b>")
        lbl_dep.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#475569'};")
        date_bar.addWidget(lbl_dep)

        self.dep_picker = QDateEdit()
        self.dep_picker.setCalendarPopup(True)
        self.dep_picker.setDisplayFormat("yyyy-MM-dd")
        self.dep_picker.setDate(QDate.fromString(s_date, "yyyy-MM-dd"))
        self.dep_picker.setMinimumHeight(30)
        self.dep_picker.setFixedWidth(115)
        self.dep_picker.setToolTip("Select outbound departure date")
        self.dep_picker.dateChanged.connect(self.on_dialog_dates_changed)
        date_bar.addWidget(self.dep_picker)

        lbl_ret = QLabel("<b>Return:</b>")
        lbl_ret.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#475569'};")
        date_bar.addWidget(lbl_ret)

        self.ret_picker = QDateEdit()
        self.ret_picker.setCalendarPopup(True)
        self.ret_picker.setDisplayFormat("yyyy-MM-dd")
        self.ret_picker.setDate(QDate.fromString(e_date, "yyyy-MM-dd"))
        self.ret_picker.setMinimumHeight(30)
        self.ret_picker.setFixedWidth(115)
        self.ret_picker.setToolTip("Select return travel date")
        self.ret_picker.dateChanged.connect(self.on_dialog_dates_changed)
        date_bar.addWidget(self.ret_picker)

        self.duration_chip = QLabel("Trip Duration")
        self.duration_chip.setObjectName("dhBadge")
        date_bar.addWidget(self.duration_chip)

        date_bar.addStretch()

        self.btn_check_live = QPushButton("Check Live Fare")
        self.btn_check_live.setMinimumHeight(30)
        self.btn_check_live.setToolTip("Query Google Flights in real-time for live airline prices on these dates")
        self.btn_check_live.clicked.connect(self.check_live_fare_now)
        date_bar.addWidget(self.btn_check_live)

        hl.addLayout(date_bar)
        layout.addWidget(h_frame)

        # 2. Scrollable Content Area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        scroll_content = QWidget()
        self.scroll_content_widget = scroll_content
        scl = QVBoxLayout(scroll_content)
        scl.setContentsMargins(0, 0, 6, 0)
        scl.setSpacing(12)
        self.scroll_layout = scl

        # Dynamic Content Container (Flight Card + Multimodal Routes + Fixture Packages)
        self.dynamic_container = QWidget()
        self.dynamic_layout = QVBoxLayout(self.dynamic_container)
        self.dynamic_layout.setContentsMargins(0, 0, 0, 0)
        self.dynamic_layout.setSpacing(12)
        scl.addWidget(self.dynamic_container)

        self._populate_dynamic_content()

        # Section: Curated Weekend Packages or Destination Highlights
        if not self.matching_trips:
            # Destination Guide Highlights (adapted to duration)
            city_target = self.flight_data.get("city") or self.country_name
            intel = get_city_intel(city_target) or get_city_intel(self.country_name)
            if intel and intel.get("neighborhoods"):
                cb_box = QFrame()
                cb_box.setStyleSheet(
                    f"background: {'#181a24' if self.is_dark else '#ffffff'}; "
                    f"border-radius: 8px; padding: 14px; border: 1px solid {'#2e3446' if self.is_dark else '#e2e8f0'};"
                )
                cbl = QVBoxLayout(cb_box)
                cbl.setSpacing(6)

                self.cb_title = QLabel("")
                self.cb_title.setStyleSheet(f"font-size: 12px; font-weight: 700; color: {'#f59e0b' if self.is_dark else '#d97706'};")
                cbl.addWidget(self.cb_title)

                if intel.get("tagline"):
                    cb_tag = QLabel(f"<i>{intel['tagline']}</i>")
                    cb_tag.setStyleSheet(f"font-size: 11px; color: {'#cbd5e1' if self.is_dark else '#475569'};")
                    cb_tag.setWordWrap(True)
                    cbl.addWidget(cb_tag)

                for nh in intel.get("neighborhoods", [])[:2]:
                    nh_lbl = QLabel(f"• <b>Quarter:</b> {nh['name']} — {nh.get('vibe', '')}")
                    nh_lbl.setWordWrap(True)
                    nh_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
                    cbl.addWidget(nh_lbl)

                if intel.get("sights_vs_traps", {}).get("must_do"):
                    md = intel["sights_vs_traps"]["must_do"]
                    md_lbl = QLabel(f"• <b>Must-Do Itinerary Highlight:</b> {md}")
                    md_lbl.setWordWrap(True)
                    md_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
                    cbl.addWidget(md_lbl)

                if intel.get("companion_guide", {}).get("spas_baths"):
                    spa = intel["companion_guide"]["spas_baths"][0]
                    spa_lbl = QLabel(f"• <b>Thermal Spa & Relaxation:</b> {spa['name']} — {spa.get('detail', '')}")
                    spa_lbl.setWordWrap(True)
                    spa_lbl.setStyleSheet(f"font-size: 11px; color: {'#94a3b8' if self.is_dark else '#64748b'};")
                    cbl.addWidget(spa_lbl)

                scl.addWidget(cb_box)

        scl.addStretch()
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        # 3. Bottom Close Row
        bot_row = QHBoxLayout()
        bot_row.addStretch()
        close_btn = QPushButton("Close")
        close_btn.setProperty("class", "secondaryBtn")
        close_btn.setFixedWidth(100)
        close_btn.clicked.connect(self.accept)
        bot_row.addWidget(close_btn)
        layout.addLayout(bot_row)

        # Auto-query live fare in background if not yet verified live
        if not self.flight_data.get("is_live") and self.flight_data.get("gateway"):
            QTimer.singleShot(150, self.check_live_fare_now)

        # Initialize labels with date state
        self.on_dialog_dates_changed()

    def _populate_dynamic_content(self):
        """Builds or rebuilds the hero flight card, smart routes box, and curated fixture cards."""
        while self.dynamic_layout.count():
            item = self.dynamic_layout.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)
                w.deleteLater()

        # Section: Hero Country Flight Card
        self.flight_card = self.create_country_flight_card(self.flight_data)
        self.dynamic_layout.addWidget(self.flight_card)

        # Section: Smart Cheapest Route & Rail-Hack Finder
        self.routes_box = self.create_multimodal_routes_section()
        if self.routes_box:
            self.dynamic_layout.addWidget(self.routes_box)

        # Section: Curated Weekend Packages (if this country has hockey matches)
        if self.matching_trips:
            sec_lbl = QLabel(f"<b>Curated Weekend Packages in {self.country_name} ({len(self.matching_trips)} Destinations):</b>")
            sec_lbl.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#60cdff' if self.is_dark else '#0067c0'}; margin-top: 6px;")
            self.dynamic_layout.addWidget(sec_lbl)

            for trip in self.matching_trips:
                pricing = self.pricing_engine.get_trip_pricing(trip, origin_override=self.origin)
                card = FixtureCard(trip, pricing, self.pricing_engine, is_dark=self.is_dark, parent=self.dynamic_container)
                card.view_dossier_requested.connect(self.on_trip_clicked)
                card.custom_budget_requested.connect(self.on_budget_requested)
                card.flight_matrix_requested.connect(self.on_matrix_requested)
                self.dynamic_layout.addWidget(card)

    def _on_origin_combo_changed(self, idx):
        """Triggered when the user chooses a different departure airport from the dialog's origin dropdown."""
        new_origin = self.origin_combo.currentData()
        if not new_origin or new_origin == self.origin:
            return
        self.origin = new_origin

        # Re-fetch flight destination data for new departure airport
        s_date = self.dep_picker.date().toString("yyyy-MM-dd")
        e_date = self.ret_picker.date().toString("yyyy-MM-dd")
        new_fd = get_country_destination_data(
            self.country_name,
            origin=self.origin,
            pricing_engine=self.pricing_engine,
            all_trips=self.all_trips,
            custom_start_date=s_date,
            custom_end_date=e_date
        )
        if new_fd:
            self.flight_data = new_fd

        # Update header subtitle banner
        sub_text = f"Direct & Connecting Flights from <b>{self.origin}</b> • European Weekend Travel Guide"
        if self.flight_data and self.flight_data.get("price_gbp"):
            dates_hint = f" • <b>{self.flight_data.get('dates_formatted')}</b>" if self.flight_data.get("dates_formatted") else ""
            sub_text = (
                f"<b>Return Flights from {self.pricing_engine.format_money(self.flight_data['price_gbp'])}</b> "
                f"from <b>{self.origin}</b> to <b>{self.flight_data.get('city', '')} ({self.flight_data.get('gateway', '')})</b>{dates_hint} • Travel Guide"
            )
        self.sub_lbl.setText(sub_text)

        # Repopulate dynamic flight sections & update date labels
        self._populate_dynamic_content()
        self.on_dialog_dates_changed()

        # Trigger live scan if not cached live
        if not self.flight_data.get("is_live") and self.flight_data.get("gateway"):
            QTimer.singleShot(150, self.check_live_fare_now)

    def update_guide_title(self, days, is_long):
        if hasattr(self, "cb_title") and self.cb_title:
            city_target = self.flight_data.get("city") or self.country_name
            if is_long or days > 3:
                self.cb_title.setText(f"<b>{days}-Day Exploration Guide: {city_target}</b>")
            else:
                self.cb_title.setText(f"<b>Weekend Break Highlights: {city_target}</b>")

    def on_dialog_dates_changed(self):
        s_date = self.dep_picker.date().toString("yyyy-MM-dd")
        e_date = self.ret_picker.date().toString("yyyy-MM-dd")

        try:
            d1 = datetime.strptime(s_date, "%Y-%m-%d")
            d2 = datetime.strptime(e_date, "%Y-%m-%d")
            if d2 < d1:
                d2 = d1 + timedelta(days=2)
                self.ret_picker.blockSignals(True)
                self.ret_picker.setDate(QDate.fromString(d2.strftime("%Y-%m-%d"), "yyyy-MM-dd"))
                self.ret_picker.blockSignals(False)
                e_date = d2.strftime("%Y-%m-%d")

            nights = max(1, (d2 - d1).days)
            days = nights + 1
            is_long = nights > 3 or self.flight_data.get("is_long_haul", False)

            if nights <= 3:
                dates_str = f"{d1.day}–{d2.day} {d1.strftime('%b %Y')} ({nights}-Night Weekend Break)"
                dur_text = f"{nights}-Night Weekend Break"
            else:
                dates_str = f"{d1.day}–{d2.day} {d1.strftime('%b %Y')} ({days}-Day Trip / {nights} Nights)"
                dur_text = f"{days}-Day Trip ({nights} Nights)"
        except Exception:
            dates_str = f"{s_date} to {e_date}"
            dur_text = "Custom Travel Dates"
            days = 2
            is_long = False

        self.flight_data["start_date"] = s_date
        self.flight_data["end_date"] = e_date
        self.flight_data["dates_formatted"] = dates_str

        if hasattr(self, "duration_chip"):
            self.duration_chip.setText(dur_text)
        if hasattr(self, "dates_badge"):
            self.dates_badge.setText(f"Dates: {dates_str}")
        if hasattr(self, "chip_dates"):
            self.chip_dates.setText(f"Dates: {dates_str}")
        if hasattr(self, "route_lbl"):
            gw = self.flight_data.get("gateway", "")
            airlines = self.flight_data.get("airlines", "Commercial Airlines")
            self.route_lbl.setText(f"<b>{dates_str}</b>  •  {self.origin} ➔ {gw} (Operated by {airlines})")
        if hasattr(self, "card_sub_lbl"):
            city = self.flight_data.get("city", self.country_name)
            gw = self.flight_data.get("gateway", "")
            self.card_sub_lbl.setText(f"<b>Primary Gateway:</b> {gw} ({city}) • {self.country_name} • <b>Travel Dates:</b> {dates_str}")

        # Refresh Portal Search URLs
        gw = self.flight_data.get("gateway", "")
        ret_gw = self.flight_data.get("ret_gateway") or gw
        if gw:
            p_urls = self.pricing_engine.build_flight_portal_urls(self.origin, gw, ret_gw, s_date, e_date)
            self.current_sky_url = p_urls.get("skyscanner")
            self.current_gf_url = p_urls.get("google")
            if hasattr(self, "lon_btn") and self.lon_btn:
                lon_urls = self.pricing_engine.build_flight_portal_urls("LON", gw, ret_gw, s_date, e_date)
                self.current_lon_url = lon_urls.get("google")

        self.update_guide_title(days, is_long)

    def check_live_fare_now(self):
        gw = self.flight_data.get("gateway")
        if not gw:
            return
        s_date = self.dep_picker.date().toString("yyyy-MM-dd")
        e_date = self.ret_picker.date().toString("yyyy-MM-dd")
        self.btn_check_live.setEnabled(False)
        self.btn_check_live.setText("Scanning Flights...")

        def run_query():
            res = self.pricing_engine.fetch_live_route_price(self.origin, gw, s_date, e_date, force=True)
            def update_ui():
                self.btn_check_live.setEnabled(True)
                if res and res.get("price_gbp"):
                    p = res["price_gbp"]
                    airlines = res.get("airlines") or self.flight_data.get("airlines", "Commercial Carriers")
                    is_direct = res.get("is_direct", True)
                    self.flight_data["price_gbp"] = p
                    self.flight_data["is_live"] = True
                    self.flight_data["airlines"] = airlines
                    self.flight_data["is_direct"] = is_direct
                    formatted_p = self.pricing_engine.format_money(p)
                    direct_str = "Direct Nonstop" if is_direct else "Connecting Flights"
                    if hasattr(self, "price_lbl"):
                        self.price_lbl.setText(f"Flights from {formatted_p} rtn")
                        self.price_lbl.setToolTip(
                            f"Return Flight Route Telemetry:\n"
                            f"• Origin Airport: {self.origin}\n"
                            f"• Destination Hub: {gw} ({self.flight_data.get('city')})\n"
                            f"• Country: {self.country_name}\n"
                            f"• Travel Dates: {self.flight_data.get('dates_formatted')}\n"
                            f"• Return Flight: {formatted_p} ({direct_str})\n"
                            f"• Carriers: {airlines}\n"
                            f"• Pricing Mode: Verified Live Google Flights Fare\n\n"
                            f"Click to compare booking sites (Google Flights, Skyscanner, Kayak, Momondo & Airlines)!"
                        )
                    if hasattr(self, "chip_fare"):
                        self.chip_fare.setText(f"Live Google Flights ({direct_str})")
                        self.chip_fare.setObjectName("intelChipGreen")
                        self.chip_fare.style().unpolish(self.chip_fare)
                        self.chip_fare.style().polish(self.chip_fare)
                    if hasattr(self, "route_lbl"):
                        self.route_lbl.setText(f"<b>{self.flight_data.get('dates_formatted')}</b>  •  {self.origin} ➔ {gw} ({direct_str} via {airlines})")
                    self.btn_check_live.setText(f"Live: {formatted_p}")
                else:
                    self.btn_check_live.setText("Check Live Fare")
            QTimer.singleShot(0, update_ui)

        import threading
        threading.Thread(target=run_query, daemon=True).start()

    def on_trip_clicked(self, trip):
        self.selected_trip = trip
        self.accept()
        self.trip_selected.emit(trip)

    def on_filter_clicked(self):
        name_map = {
            "czech republic": "Czechia",
            "united kingdom": "UK (EIHL)",
        }
        mapped = name_map.get(self.country_name.lower(), self.country_name)
        self.selected_country_filter = mapped
        self.accept()
        self.filter_country_requested.emit(mapped)

    def on_budget_requested(self, trip, pricing):
        try:
            from budget_dialog import BudgetCustomizerDialog
            dlg = BudgetCustomizerDialog(trip, pricing, self.pricing_engine, parent=self)
            dlg.exec()
        except Exception as e:
            print("Error opening budget customizer dialog:", e)

    def on_matrix_requested(self, trip):
        try:
            from flight_matrix_dialog import FlightMatrixDialog
            dlg = FlightMatrixDialog(trip, self.pricing_engine, parent=self)
            dlg.exec()
        except Exception as e:
            print("Error opening flight matrix dialog:", e)

    def open_price_sources_dialog(self):
        try:
            from ui.dialogs.price_sources_dialog import FlightPriceSourcesDialog
            gw = self.flight_data.get("gateway") or self.country_name
            ret_gw = self.flight_data.get("ret_gateway") or gw
            city = self.flight_data.get("city") or self.country_name
            s_date = self.flight_data.get("start_date") or "2026-11-20"
            e_date = self.flight_data.get("end_date") or "2026-11-22"
            price_gbp = self.flight_data.get("price_gbp") or 0.0
            is_live = bool(self.flight_data.get("is_live"))
            carriers = self.flight_data.get("airlines") or ""

            dlg = FlightPriceSourcesDialog(
                origin=self.origin,
                gateway=gw,
                ret_gateway=ret_gw,
                start_date=s_date,
                end_date=e_date,
                country_name=self.country_name,
                city_name=city,
                price_gbp=price_gbp,
                pricing_engine=self.pricing_engine,
                is_live=is_live,
                airlines=carriers,
                is_dark=self.is_dark,
                on_price_updated=self.on_flight_price_reloaded,
                parent=self
            )
            dlg.exec()
        except Exception as e:
            import logging
            logging.error(f"Failed to open price sources dialog: {e}", exc_info=True)

    def on_flight_price_reloaded(self, new_price_gbp):
        if not new_price_gbp:
            return
        self.flight_data["price_gbp"] = new_price_gbp
        self.flight_data["is_live"] = True
        formatted_p = self.pricing_engine.format_money(new_price_gbp)
        if hasattr(self, "price_lbl") and self.price_lbl:
            self.price_lbl.setText(f"Flights from {formatted_p} rtn")
        if hasattr(self, "chip_fare") and self.chip_fare:
            self.chip_fare.setText("Live Google Flights Fare")
            self.chip_fare.setObjectName("intelChipGreen")
            self.chip_fare.style().unpolish(self.chip_fare)
            self.chip_fare.style().polish(self.chip_fare)
