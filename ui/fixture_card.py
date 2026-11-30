# -*- coding: utf-8 -*-
"""Modern Visual Match Tile Component (Airbnb / Event Card Style).
Displays key matchday info, travel patterns, groundhopper telemetry,
and actionable booking buttons in an elegant, responsive card format
with tactile shadows, subtle gradient fades, and regional hockey league trims.
"""

import webbrowser
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy
)
from PyQt6.QtGui import QColor, QCursor

class FixtureCard(QFrame):
    view_dossier_requested = pyqtSignal(dict)
    custom_budget_requested = pyqtSignal(dict, dict)
    flight_matrix_requested = pyqtSignal(dict)
    toggle_watchlist_requested = pyqtSignal(str)

    def __init__(self, item, pricing, pricing_engine, is_dark=True, parent=None):
        super().__init__(parent)
        self.item = item
        self.pricing = pricing
        self.pricing_engine = pricing_engine
        self.is_dark = is_dark
        self.setObjectName("fixtureCard")
        self.setProperty("class", "modernTile")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.setMinimumWidth(320)
        self.is_expanded = False

        # Clean CSS elevation styling without heavy CPU Gaussian blur (60fps smooth scrolling)
        self.shadow = None

        self.init_ui()

    def enterEvent(self, event):
        super().enterEvent(event)

    def leaveEvent(self, event):
        super().leaveEvent(event)

    def update_pricing(self, new_pricing):
        self.pricing = new_pricing
        if hasattr(self, 'price_lbl') and self.price_lbl:
            all_in_gbp = self.pricing.get("all_in_standing_gbp") or self.pricing.get("total_standing_gbp")
            flight_gbp = self.pricing.get("flight_gbp")
            is_quoted = bool(self.pricing.get("is_api") or self.pricing.get("is_live")) and flight_gbp is not None
            source = self.pricing.get("source", "Unquoted (Live Scan Required)")
            ground_gbp = self.pricing.get("ground_standing_gbp") or (
                (self.pricing.get('standing_gbp') or 18) +
                (self.pricing.get('hotel_est_gbp') or 60) +
                (self.pricing.get('transit_est_gbp') or 18) +
                (self.pricing.get('food_beer_est_gbp') or 25)
            )

            if self.pricing.get("is_api"):
                live_status = "🟢 Official Live Flight API Fare"
                prov_text = "🟢 Live API"
                prov_style = "font-size: 9.5px; font-weight: bold; color: #22c55e; background: rgba(34, 197, 94, 0.15); border: 1px solid rgba(34, 197, 94, 0.35); padding: 2px 6px; border-radius: 4px;"
                prov_tip = "Fare retrieved in real-time from official airline GDS / Flight API"
            elif self.pricing.get("is_live"):
                live_status = "🔵 Verified Scraped / Sync Fare"
                prov_text = "🔵 Live Cache"
                prov_style = "font-size: 9.5px; font-weight: bold; color: #38bdf8; background: rgba(56, 189, 248, 0.15); border: 1px solid rgba(56, 189, 248, 0.35); padding: 2px 6px; border-radius: 4px;"
                prov_tip = "Fare verified against live booking portals within 24h"
            else:
                live_status = "⚪ Unquoted (No Live Fare Cached)"
                prov_text = "⚪ Unquoted"
                prov_style = "font-size: 9.5px; font-weight: 600; color: #94a3b8; background: rgba(148, 163, 184, 0.15); border: 1px solid rgba(148, 163, 184, 0.35); padding: 2px 6px; border-radius: 4px;"
                prov_tip = "No verified API or webscrape quote cached. Click to compare live flight portals."

            if is_quoted:
                self.price_lbl.setText(
                    f"Flights from {self.pricing_engine.format_money(flight_gbp)} rtn • All-in ~{self.pricing_engine.format_money(all_in_gbp)}"
                )
                self.price_lbl.setToolTip(
                    f"Estimated Package Breakdown:\n"
                    f"• Return Flights: {self.pricing_engine.format_money(flight_gbp)} ({live_status})\n"
                    f"• Match Ticket (Standing): {self.pricing_engine.format_money(self.pricing.get('standing_gbp', 18))}\n"
                    f"• 2 Nights Accommodation: {self.pricing_engine.format_money(self.pricing.get('hotel_est_gbp', 60))}\n"
                    f"• Airport / Match Transit: {self.pricing_engine.format_money(self.pricing.get('transit_est_gbp', 18))}\n"
                    f"• Matchday Food & Beer: {self.pricing_engine.format_money(self.pricing.get('food_beer_est_gbp', 25))}\n"
                    f"• Total Estimated Weekend: ~{self.pricing_engine.format_money(all_in_gbp)}\n\n"
                    f"• Telemetry: {source}\n\n"
                    f"Click to compare provider sites (Google Flights, Skyscanner, Kayak, Momondo & Airlines)!"
                )
            else:
                self.price_lbl.setText(
                    f"✈️ Flights Unquoted • Tkt+Hotel ~{self.pricing_engine.format_money(ground_gbp)}"
                )
                self.price_lbl.setToolTip(
                    f"Flight Status: Unquoted\n"
                    f"No live API or webscrape price has been recorded for this route yet.\n\n"
                    f"Estimated Ground Package Breakdown:\n"
                    f"• Match Ticket (Standing): {self.pricing_engine.format_money(self.pricing.get('standing_gbp', 18))}\n"
                    f"• Accommodation: {self.pricing_engine.format_money(self.pricing.get('hotel_est_gbp', 60))}\n"
                    f"• Transit: {self.pricing_engine.format_money(self.pricing.get('transit_est_gbp', 18))}\n"
                    f"• Matchday Food & Beer: {self.pricing_engine.format_money(self.pricing.get('food_beer_est_gbp', 25))}\n"
                    f"• Ground Package Total: ~{self.pricing_engine.format_money(ground_gbp)}\n\n"
                    f"Click to check live flight prices across booking portals (Google Flights, Skyscanner, Kayak)!"
                )

            if hasattr(self, 'prov_badge') and self.prov_badge:
                self.prov_badge.setText(prov_text)
                self.prov_badge.setStyleSheet(prov_style)
                self.prov_badge.setToolTip(prov_tip)

    def on_price_clicked(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            self.open_price_sources_dialog()

    def open_price_sources_dialog(self):
        try:
            from ui.dialogs.price_sources_dialog import FlightPriceSourcesDialog
            origin = self.pricing.get("origin") or self.pricing_engine.config.get("origin", "BRS")
            gw = self.pricing.get("out_airport") or self.item.get("out_airport", "BER")
            ret_gw = self.pricing.get("ret_airport") or self.item.get("ret_airport", gw)
            city = self.item.get("city", "European City")
            country = self.item.get("country", "")
            s_date = self.item.get("start_date") or self.pricing.get("start_date", "2026-11-20")
            e_date = self.item.get("end_date") or self.pricing.get("end_date", "2026-11-22")
            price_gbp = self.pricing.get("flight_gbp", 0)
            is_live = bool(self.pricing.get("is_live"))
            carriers = self.item.get("flights") or ""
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
                is_dark=self.is_dark,
                on_price_updated=self.on_flight_price_reloaded,
                parent=self.window()
            )
            dlg.exec()
        except Exception as e:
            import logging
            logging.error(f"Failed to open price sources dialog from fixture card: {e}", exc_info=True)

    def on_flight_price_reloaded(self, new_price_gbp):
        if not new_price_gbp:
            return
        self.pricing["flight_gbp"] = new_price_gbp
        self.pricing["is_live"] = True
        hotel = self.pricing.get("hotel_est_gbp", 60)
        standing = self.pricing.get("standing_gbp", 18)
        transit = self.pricing.get("transit_est_gbp", 18)
        food_beer = self.pricing.get("food_beer_est_gbp", 25)
        self.pricing["all_in_standing_gbp"] = new_price_gbp + hotel + standing + transit + food_beer
        self.update_pricing(self.pricing)

    def mousePressEvent(self, event):
        # Allow clicking anywhere on the card to toggle Quick Matchday Intel
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle_quick_intel()
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event):
        # Double-clicking opens the full 5-tab Trip Guide
        if event.button() == Qt.MouseButton.LeftButton:
            self.view_dossier_requested.emit(self.item)
        super().mouseDoubleClickEvent(event)

    def toggle_quick_intel(self):
        if not hasattr(self, "quick_intel_frame"):
            return
        self.is_expanded = not self.is_expanded
        self.quick_intel_frame.setVisible(self.is_expanded)
        if hasattr(self, "btn_intel_toggle"):
            if self.is_expanded:
                self.btn_intel_toggle.setText("▲ Hide Intel")
                self.btn_intel_toggle.setStyleSheet(
                    "background: #0284c7; color: #ffffff; font-weight: 700; border-radius: 4px; padding: 2px 8px; border: none;"
                )
            else:
                self.btn_intel_toggle.setText("▼ Quick Intel")
                self.btn_intel_toggle.setStyleSheet("")

    def _get_league_accent_gradient(self):
        """Returns a bespoke horizontal gradient representing the regional hockey culture."""
        league = str(self.item.get("league", "")).upper()
        league_name = str(self.item.get("league_name", "")).upper()
        country = str(self.item.get("country", "")).upper()

        if "NHL" in league or "NHL" in league_name or "GLOBAL" in league:
            # NHL Global Series: Star sapphire & platinum ice
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8b5cf6, stop:0.5 #38bdf8, stop:1 #ec4899)"
        elif "DEL" in league or "GERMANY" in country:
            # German DEL: Stadium gold & ember
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #f59e0b, stop:0.5 #ef4444, stop:1 #334155)"
        elif "NL" in league or "NATIONAL LEAGUE" in league_name or "SWITZERLAND" in country:
            # Swiss National League: Alpine red & snow
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #ef4444, stop:0.7 #f87171, stop:1 #ffffff)"
        elif "EXTRALIGA" in league or "CZECH" in country:
            # Czech Tipsport Extraliga: Bohemian royal blue & garnet
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #2563eb, stop:0.5 #38bdf8, stop:1 #ef4444)"
        elif "SHL" in league or "SWEDEN" in country:
            # Swedish SHL: Nordic cobalt & sun gold
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0284c7, stop:0.6 #f59e0b, stop:1 #38bdf8)"
        elif "LIIGA" in league or "FINLAND" in country:
            # Finnish Liiga: Frost cyan & Suomi blue
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #06b6d4, stop:0.5 #3b82f6, stop:1 #93c5fd)"
        elif "ICEHL" in league or "AUSTRIA" in country:
            # Austrian ICEHL: Red-white-red alpine stripes
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #dc2626, stop:0.5 #fca5a5, stop:1 #dc2626)"
        else:
            # Default European ice glow
            return "qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0ea5e9, stop:0.5 #6366f1, stop:1 #a855f7)"

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 10, 14, 12)
        layout.setSpacing(6)

        is_break = self.item.get("status") == "break"

        # -------------------------------------------------------------
        # Top Accent: Regional League Identity Hairline
        # -------------------------------------------------------------
        accent_stripe = QFrame()
        accent_stripe.setFixedHeight(3)
        accent_stripe.setStyleSheet(f"background: {self._get_league_accent_gradient()}; border-radius: 2px;")
        layout.addWidget(accent_stripe)

        # -------------------------------------------------------------
        # Line 1: Header (League Pill | Price Tag | Watchlist Star)
        # -------------------------------------------------------------
        l1 = QHBoxLayout()
        l1.setSpacing(6)

        league_raw = self.item.get("league") or self.item.get("league_name", "League")
        full_league = self.item.get("league_name") or league_raw
        display_league = league_raw if len(league_raw) <= 16 else (league_raw[:14] + "…")
        league_lbl = QLabel(display_league)
        league_lbl.setObjectName("leagueTag")
        league_lbl.setToolTip(f"League: {full_league}")
        l1.addWidget(league_lbl)

        if self.item.get("is_double_header"):
            dh_badge = QLabel("Double-Header")
            dh_badge.setObjectName("dhBadge")
            l1.addWidget(dh_badge)

        l1.addStretch()

        # Pricing Tag
        self.price_lbl = None
        self.prov_badge = None
        if not is_break and self.pricing:
            all_in_gbp = self.pricing.get("all_in_standing_gbp") or self.pricing.get("total_standing_gbp")
            flight_gbp = self.pricing.get("flight_gbp")
            is_quoted = bool(self.pricing.get("is_api") or self.pricing.get("is_live")) and flight_gbp is not None
            source = self.pricing.get("source", "Unquoted (Live Scan Required)")
            ground_gbp = self.pricing.get("ground_standing_gbp") or (
                (self.pricing.get('standing_gbp') or 18) +
                (self.pricing.get('hotel_est_gbp') or 60) +
                (self.pricing.get('transit_est_gbp') or 18) +
                (self.pricing.get('food_beer_est_gbp') or 25)
            )

            if self.pricing.get("is_api"):
                live_status = "🟢 Official Live Flight API Fare"
                prov_text = "🟢 Live API"
                prov_style = "font-size: 9.5px; font-weight: bold; color: #22c55e; background: rgba(34, 197, 94, 0.15); border: 1px solid rgba(34, 197, 94, 0.35); padding: 2px 6px; border-radius: 4px;"
                prov_tip = f"Price Source: {source}\nFare retrieved in real-time from official airline GDS / Flight API"
            elif self.pricing.get("is_live"):
                live_status = "🔵 Verified Live Web Fare"
                src_l = source.lower()
                if "google" in src_l:
                    prov_text = "🔵 Google Flights"
                elif "user" in src_l:
                    prov_text = "🔵 User Verified"
                else:
                    prov_text = "🔵 Live Cache"
                prov_style = "font-size: 9.5px; font-weight: bold; color: #38bdf8; background: rgba(56, 189, 248, 0.15); border: 1px solid rgba(56, 189, 248, 0.35); padding: 2px 6px; border-radius: 4px;"
                prov_tip = f"Price Source: {source}\nFare verified against live booking portals within 24h"
            else:
                live_status = "⚪ Unquoted (No Live Fare Cached)"
                prov_text = "⚪ Unquoted"
                prov_style = "font-size: 9.5px; font-weight: 600; color: #94a3b8; background: rgba(148, 163, 184, 0.15); border: 1px solid rgba(148, 163, 184, 0.35); padding: 2px 6px; border-radius: 4px;"
                prov_tip = "No verified API or webscrape quote cached. Click to compare live flight portals."

            if is_quoted:
                price_text = f"Flights from {self.pricing_engine.format_money(flight_gbp)} rtn • All-in ~{self.pricing_engine.format_money(all_in_gbp)}"
                tool_tip_text = (
                    f"Estimated Package Breakdown:\n"
                    f"• Return Flights: {self.pricing_engine.format_money(flight_gbp)} ({live_status})\n"
                    f"  Source: {source}\n"
                    f"• Match Ticket (Standing): {self.pricing_engine.format_money(self.pricing.get('standing_gbp', 18))} (Club Official Tariff)\n"
                    f"• 2 Nights Accommodation: {self.pricing_engine.format_money(self.pricing.get('hotel_est_gbp', 60))} (Booking.com City Index)\n"
                    f"• Airport / Match Transit: {self.pricing_engine.format_money(self.pricing.get('transit_est_gbp', 18))}\n"
                    f"• Matchday Food & Beer: {self.pricing_engine.format_money(self.pricing.get('food_beer_est_gbp', 25))}\n"
                    f"• Total Estimated Weekend: ~{self.pricing_engine.format_money(all_in_gbp)}\n\n"
                    f"Click to compare provider sites (Google Flights, Skyscanner, Kayak, Momondo & Airlines)!"
                )
            else:
                price_text = f"✈️ Flights Unquoted • Tkt+Hotel ~{self.pricing_engine.format_money(ground_gbp)}"
                tool_tip_text = (
                    f"Flight Status: Unquoted\n"
                    f"No live API or webscrape price has been recorded for this route yet.\n\n"
                    f"Estimated Ground Package Breakdown:\n"
                    f"• Match Ticket (Standing): {self.pricing_engine.format_money(self.pricing.get('standing_gbp', 18))}\n"
                    f"• Accommodation: {self.pricing_engine.format_money(self.pricing.get('hotel_est_gbp', 60))}\n"
                    f"• Transit: {self.pricing_engine.format_money(self.pricing.get('transit_est_gbp', 18))}\n"
                    f"• Matchday Food & Beer: {self.pricing_engine.format_money(self.pricing.get('food_beer_est_gbp', 25))}\n"
                    f"• Ground Package Total: ~{self.pricing_engine.format_money(ground_gbp)}\n\n"
                    f"Click to check live flight prices across booking portals (Google Flights, Skyscanner, Kayak)!"
                )

            self.price_lbl = QLabel(price_text)
            self.price_lbl.setObjectName("priceTag")
            self.price_lbl.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            self.price_lbl.setToolTip(tool_tip_text)
            self.price_lbl.mousePressEvent = self.on_price_clicked
            l1.addWidget(self.price_lbl)

            self.prov_badge = QLabel(prov_text)
            self.prov_badge.setStyleSheet(prov_style)
            self.prov_badge.setToolTip(prov_tip)
            l1.addWidget(self.prov_badge)

        # Watchlist Star Button (Kept in code, hidden from UI)
        is_watched = self.pricing_engine.is_watched(self.item.get("id"))
        self.star_btn = QPushButton("★" if is_watched else "☆")
        self.star_btn.setObjectName("starBtn")
        self.star_btn.setToolTip("Add / Remove from Watchlist")
        self.star_btn.clicked.connect(lambda: self.toggle_watchlist_requested.emit(self.item.get("id")))
        l1.addWidget(self.star_btn)
        self.star_btn.hide()

        layout.addLayout(l1)

        # -------------------------------------------------------------
        # Line 2: Matchup Headline (Bold Team vs Team)
        # -------------------------------------------------------------
        matchup_title = self.item.get("matchup") or self.item.get("title")
        title_lbl = QLabel(matchup_title)
        title_lbl.setObjectName("matchupTitle")
        title_lbl.setWordWrap(True)
        layout.addWidget(title_lbl)

        # -------------------------------------------------------------
        # Line 3: Arena & City Location
        # -------------------------------------------------------------
        arena_city = f"<b>{self.item.get('arena', '')}</b> • {self.item.get('city', '')}"
        arena_lbl = QLabel(arena_city)
        arena_lbl.setObjectName("arenaSubtitle")
        arena_lbl.setWordWrap(True)
        layout.addWidget(arena_lbl)

        # -------------------------------------------------------------
        # Line 4: Dates & Travel Summary
        # -------------------------------------------------------------
        dates_str = self.item.get("dates", "")
        pattern = self.item.get("pattern", "Direct")
        flight_brief = self.item.get("flights", "")
        if "easyJet" in flight_brief:
            airline = "easyJet"
        elif "Ryanair" in flight_brief:
            airline = "Ryanair"
        elif "Lufthansa" in flight_brief:
            airline = "Lufthansa"
        elif "Swiss" in flight_brief:
            airline = "Swiss"
        elif "Finnair" in flight_brief:
            airline = "Finnair"
        elif "airBaltic" in flight_brief:
            airline = "airBaltic"
        elif "Norwegian" in flight_brief:
            airline = "Norwegian"
        else:
            airline = "Direct Flight"

        out_ap = self.item.get("out_airport", "EU")
        curr_orig = self.pricing_engine.config.get("origin", "BRS")
        route_text = f"<b>{dates_str}</b>  •  {curr_orig} ➔ {out_ap} ({airline}, {pattern})"
        route_lbl = QLabel(route_text)
        route_lbl.setObjectName("routeSummary")
        route_lbl.setWordWrap(True)
        layout.addWidget(route_lbl)

        # -------------------------------------------------------------
        # Line 5: Groundhopper Telemetry Quick Chips
        # -------------------------------------------------------------
        chip_row = QHBoxLayout()
        chip_row.setSpacing(6)

        # Beer Chip (Warm brew tint) - compact price on badge, full notes in tooltip
        beer_val = str(self.item.get("beer_price", "€4.50"))
        if "(" in beer_val:
            short_beer = beer_val.split("(")[0].strip()
        else:
            short_beer = beer_val.strip()
        if len(short_beer) > 14:
            short_beer = short_beer[:12] + "…"
        beer_chip = QLabel(f"Beer: {short_beer}")
        beer_chip.setObjectName("beerChip")
        beer_chip.setToolTip(f"Matchday Beer & Brewery: {beer_val}")
        chip_row.addWidget(beer_chip)

        # Atmosphere Stars (Energetic stadium rose tint)
        stars_cnt = self.item.get("atmosphere_stars", 4)
        stars_chip = QLabel(f"{'★' * stars_cnt} Atmos")
        stars_chip.setObjectName("atmosChip")
        stars_chip.setToolTip(
            f"Matchday Atmosphere: {stars_cnt}/5 Stars\n"
            f"Rates crowd noise, singing terraces, drums, ultras curve energy, and stadium passion."
        )
        chip_row.addWidget(stars_chip)

        # Football Add-on Chip (Pitch emerald)
        if self.item.get("football_double_header") and self.pricing_engine.is_football_stacker_enabled():
            fb_chip = QLabel("+Football")
            fb_chip.setObjectName("intelChipGreen")
            chip_row.addWidget(fb_chip)

        # Basketball Add-on Chip (Arena court blue)
        if self.item.get("basketball_double_header") and self.pricing_engine.is_basketball_stacker_enabled():
            bb_chip = QLabel("+EuroLeague")
            bb_chip.setObjectName("intelChipBlue")
            chip_row.addWidget(bb_chip)

        # Live Gig Chip (Electric concert purple)
        gigs_info = self.pricing_engine.get_gig_and_event_info(self.item)
        if gigs_info.get("has_gigs") and self.pricing_engine.is_gigs_enabled():
            gig_chip = QLabel("+Live Gig")
            gig_chip.setObjectName("intelChipPurple")
            chip_row.addWidget(gig_chip)

        chip_row.addStretch()
        layout.addLayout(chip_row)

        # -------------------------------------------------------------
        # Line 6: Action Footer Dock
        # -------------------------------------------------------------
        act_row = QHBoxLayout()
        act_row.setSpacing(6)

        budget_btn = QPushButton("Budget")
        budget_btn.setProperty("class", "secondaryBtn")
        budget_btn.setMinimumHeight(28)
        budget_btn.setToolTip("Customize trip costs, duration, accommodation tiers & extra baggage")
        budget_btn.clicked.connect(lambda: self.custom_budget_requested.emit(self.item, self.pricing))
        act_row.addWidget(budget_btn)

        matrix_btn = QPushButton("Airports")
        matrix_btn.setProperty("class", "secondaryBtn")
        matrix_btn.setMinimumHeight(28)
        matrix_btn.setToolTip("Compare UK departure airports (Bristol, London, Birmingham, Manchester, Cardiff, Edinburgh, etc.)")
        matrix_btn.clicked.connect(lambda: self.flight_matrix_requested.emit(self.item))
        act_row.addWidget(matrix_btn)

        self.btn_intel_toggle = QPushButton("▼ Quick Intel")
        self.btn_intel_toggle.setProperty("class", "secondaryBtn")
        self.btn_intel_toggle.setMinimumHeight(28)
        self.btn_intel_toggle.setToolTip("Expand matchday details, flight hours, standing terrace, transit & pubs")
        self.btn_intel_toggle.clicked.connect(self.toggle_quick_intel)
        act_row.addWidget(self.btn_intel_toggle)

        act_row.addStretch()

        view_btn = QPushButton("Trip Guide ➔")
        view_btn.setProperty("class", "primaryBtn")
        view_btn.setMinimumHeight(28)
        view_btn.setMinimumWidth(95)
        view_btn.clicked.connect(lambda: self.view_dossier_requested.emit(self.item))
        act_row.addWidget(view_btn)

        layout.addLayout(act_row)

        # -------------------------------------------------------------
        # Line 7: Expandable Quick Matchday & Travel Intel Drawer
        # -------------------------------------------------------------
        self.quick_intel_frame = QFrame()
        self.quick_intel_frame.setObjectName("quickIntelDrawer")
        self.quick_intel_frame.setStyleSheet(
            f"background: {'#181c28' if self.is_dark else '#f1f5f9'}; "
            f"border-radius: 8px; padding: 10px 12px; border: 1px solid {'#2e3446' if self.is_dark else '#cbd5e1'}; margin-top: 4px;"
        )
        self.quick_intel_frame.hide()

        qil = QVBoxLayout(self.quick_intel_frame)
        qil.setContentsMargins(0, 0, 0, 0)
        qil.setSpacing(8)

        # 1. Flight Schedule Telemetry
        f_time = self.item.get("flight_time") or (self.pricing.get("flight_time") if self.pricing else "")
        f_details = self.item.get("flights", "")
        f_box = QFrame()
        f_box.setStyleSheet(
            f"background: {'#1e2334' if self.is_dark else '#ffffff'}; "
            f"border-radius: 6px; padding: 8px 10px; border: 1px solid {'#333a4d' if self.is_dark else '#e2e8f0'};"
        )
        fbl = QVBoxLayout(f_box)
        fbl.setContentsMargins(0, 0, 0, 0)
        fbl.setSpacing(3)
        f_title = QLabel("<b>✈️ Flight Schedule & Operating Telemetry:</b>")
        f_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#38bdf8' if self.is_dark else '#0284c7'};")
        fbl.addWidget(f_title)

        flight_gbp = self.pricing.get("flight_gbp") if self.pricing else None
        is_quoted = bool(self.pricing and (self.pricing.get("is_api") or self.pricing.get("is_live")) and flight_gbp is not None)
        if self.pricing and self.pricing.get("is_api"):
            src_str = self.pricing.get("source", "Amadeus Live GDS")
            live_mode = f"🟢 Official Real-Time API"
        elif self.pricing and self.pricing.get("is_live"):
            src_str = self.pricing.get("source", "Live Google Flights")
            live_mode = "🔵 Verified Live Web Fare"
        else:
            src_str = "None (Unquoted)"
            live_mode = "⚪ Unquoted"
        f_info_txt = f"• <b>Route:</b> {f_details}\n"
        if f_time and f_time != "N/A":
            f_info_txt += f"• <b>Schedule:</b> {f_time}\n"
        if is_quoted:
            f_info_txt += f"• <b>Fare:</b> From {self.pricing_engine.format_money(flight_gbp)} return ({live_mode})\n"
            f_info_txt += f"• <b>Price Source:</b> <span style='color: {'#38bdf8' if self.is_dark else '#0284c7'}; font-weight: 600;'>{src_str}</span>"
        else:
            f_info_txt += f"• <b>Fare:</b> <span style='color: #94a3b8;'>Unquoted (No live API or webscrape quote cached)</span> • <i>Click 'Compare Flight Portals' below to check live prices</i>"
        f_desc = QLabel(f_info_txt)
        f_desc.setStyleSheet(f"font-size: 11px; color: {'#cccccc' if self.is_dark else '#334155'}; line-height: 1.3;")
        f_desc.setWordWrap(True)
        fbl.addWidget(f_desc)
        qil.addWidget(f_box)

        # 2. Matchday Atmosphere & Standing Terrace Kop
        kop_name = self.item.get("terrace_stand_name") or "Main Standing Curve / Sektor"
        stars_cnt = self.item.get("atmosphere_stars", 4)
        kop_box = QFrame()
        kop_box.setStyleSheet(
            f"background: {'#1e2334' if self.is_dark else '#ffffff'}; "
            f"border-radius: 6px; padding: 8px 10px; border: 1px solid {'#333a4d' if self.is_dark else '#e2e8f0'};"
        )
        kbl = QVBoxLayout(kop_box)
        kbl.setContentsMargins(0, 0, 0, 0)
        kbl.setSpacing(3)
        kop_title = QLabel("<b>🏟️ Standing Kop & Fan Culture:</b>")
        kop_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#f59e0b' if self.is_dark else '#d97706'};")
        kbl.addWidget(kop_title)

        kop_txt = f"• <b>Home Terrace Kop:</b> {kop_name}\n• <b>Atmosphere:</b> {'★' * stars_cnt} ({stars_cnt}/5 Stars)\n"
        if self.item.get("fan_pubs"):
            pubs_str = ", ".join(self.item.get("fan_pubs", [])[:3])
            kop_txt += f"• <b>Matchday Pubs:</b> {pubs_str}\n"
        if self.item.get("food_item"):
            kop_txt += f"• <b>Arena Food:</b> {self.item.get('food_item')}\n"
        if self.item.get("beer_price"):
            kop_txt += f"• <b>Pint Index:</b> {self.item.get('beer_price')}\n"
        if self.item.get("jersey_guidance"):
            kop_txt += f"• <b>Terrace Etiquette:</b> {self.item.get('jersey_guidance')}"

        kop_desc = QLabel(kop_txt)
        kop_desc.setStyleSheet(f"font-size: 11px; color: {'#cccccc' if self.is_dark else '#334155'}; line-height: 1.3;")
        kop_desc.setWordWrap(True)
        kbl.addWidget(kop_desc)
        qil.addWidget(kop_box)

        # 3. Transit & Ticket On-Sale Rules
        trans_box = QFrame()
        trans_box.setStyleSheet(
            f"background: {'#1e2334' if self.is_dark else '#ffffff'}; "
            f"border-radius: 6px; padding: 8px 10px; border: 1px solid {'#333a4d' if self.is_dark else '#e2e8f0'};"
        )
        tbl = QVBoxLayout(trans_box)
        tbl.setContentsMargins(0, 0, 0, 0)
        tbl.setSpacing(3)
        trans_title = QLabel("<b>🚆 Transit & Ticket Access:</b>")
        trans_title.setStyleSheet(f"font-size: 11px; font-weight: 700; color: {'#10b981' if self.is_dark else '#059669'};")
        tbl.addWidget(trans_title)

        trans_txt = (
            f"• <b>Airport to Arena:</b> {self.item.get('transit', 'Regional rail or tram directly to arena.')}\n"
            f"• <b>Ticket On-Sale Rule:</b> {self.item.get('ticket_release_rule', 'Official club ticket shop')}"
        )
        trans_desc = QLabel(trans_txt)
        trans_desc.setStyleSheet(f"font-size: 11px; color: {'#cccccc' if self.is_dark else '#334155'}; line-height: 1.3;")
        trans_desc.setWordWrap(True)
        tbl.addWidget(trans_desc)
        qil.addWidget(trans_box)

        # 4. Action Row inside the drawer
        q_act_row = QHBoxLayout()
        q_act_row.setSpacing(6)

        tkt_url = self.item.get("ticket_url") or self.item.get("ticket_agent_url")
        if tkt_url:
            tkt_btn = QPushButton("🎫 Buy Match Tickets ➔")
            tkt_btn.setProperty("class", "primaryBtn")
            tkt_btn.setMinimumHeight(28)
            tkt_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            tkt_btn.clicked.connect(lambda _, u=tkt_url: webbrowser.open(u))
            q_act_row.addWidget(tkt_btn)

        flt_btn = QPushButton("✈️ Compare Flight Portals ➔")
        flt_btn.setProperty("class", "secondaryBtn")
        flt_btn.setMinimumHeight(28)
        flt_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        flt_btn.clicked.connect(self.open_price_sources_dialog)
        q_act_row.addWidget(flt_btn)

        q_act_row.addStretch()
        qil.addLayout(q_act_row)

        layout.addWidget(self.quick_intel_frame)
