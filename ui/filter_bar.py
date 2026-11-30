# -*- coding: utf-8 -*-
"""Modern 1-Row Smart Pill Filter Bar Component.
Provides a clean, compact horizontal control strip with search, quick pill dropdowns,
and an advanced filter sheet for fine-tuning budgets and strategies.
"""

from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QPushButton, QSpinBox, QDateEdit
)
from ui.dialogs.filters_dialog import FiltersDialog

class FilterBar(QFrame):
    filters_changed = pyqtSignal()
    roulette_requested = pyqtSignal()

    def __init__(self, pricing_engine, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.setObjectName("filterBarFrame")
        self.setMinimumHeight(44)

        # Filter states
        self.search_term = ""
        self.current_pattern = "ALL"
        self.current_league = "ALL"
        self.current_country = "ALL"
        self.current_sport = "ALL"
        self.double_header_only = False
        self.max_budget = 2500
        self.current_sort = "date"
        self.current_month_key = "ALL"

        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        # 1. Search Box
        self.search_box = QLineEdit()
        self.search_box.setObjectName("searchBox")
        self.search_box.setPlaceholderText("Search teams, cities, arenas...")
        self.search_box.setMinimumWidth(110)
        self.search_box.textChanged.connect(self.on_search_changed)
        layout.addWidget(self.search_box, 2)

        # Helper to style and constrain compact combos
        def setup_combo(cb, max_w):
            cb.setObjectName("pillCombo")
            cb.setMaximumWidth(max_w)
            cb.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
            cb.setMinimumContentsLength(5)

        # 2. Month Pill Dropdown
        self.month_combo = QComboBox()
        setup_combo(self.month_combo, 115)
        months = [
            ("ALL", "All Months"),
            ("NOV", "Nov 2026"),
            ("DEC", "Dec 2026"),
            ("JAN", "Jan 2027"),
            ("FEB", "Feb 2027"),
            ("MAR", "Mar 2027"),
        ]
        for key, label in months:
            self.month_combo.addItem(label, key)
        self.month_combo.currentIndexChanged.connect(self.on_month_combo_changed)
        layout.addWidget(self.month_combo)

        # Hidden QDateEdit widgets for programmatic compatibility with tests
        self.date_from = QDateEdit()
        self.date_from.setDate(QDate(2026, 11, 1))
        self.date_from.hide()
        layout.addWidget(self.date_from)

        self.date_to = QDateEdit()
        self.date_to.setDate(QDate(2027, 3, 31))
        self.date_to.hide()
        layout.addWidget(self.date_to)

        # 3. Hockey League Pill Dropdown
        self.league_combo = QComboBox()
        setup_combo(self.league_combo, 120)
        leagues = [
            ("ALL", "All Leagues"),
            ("NHL", "NHL"),
            ("DEL", "DEL (Germany)"),
            ("NL", "NL (Swiss)"),
            ("Extraliga", "Extraliga (Czech)"),
            ("SHL", "SHL (Sweden)"),
            ("Liiga", "Liiga (Finland)"),
            ("ICEHL", "ICEHL (Austria)"),
            ("EIHL", "EIHL (UK)"),
            ("Magnus", "Magnus (France)"),
        ]
        for code, label in leagues:
            self.league_combo.addItem(label, code)
        self.league_combo.currentIndexChanged.connect(self.on_league_changed)
        layout.addWidget(self.league_combo)

        # 4. Individual Sports & Events Pill
        self.sport_combo = QComboBox()
        setup_combo(self.sport_combo, 115)
        self.populate_sports()
        self.sport_combo.currentIndexChanged.connect(self.on_sport_changed)
        layout.addWidget(self.sport_combo)

        # 5. Country Pill
        self.country_combo = QComboBox()
        setup_combo(self.country_combo, 115)
        countries = [
            ("ALL", "All Countries"),
            ("Germany", "Germany"),
            ("Switzerland", "Switzerland"),
            ("Czechia", "Czechia"),
            ("Austria", "Austria"),
            ("Sweden", "Sweden"),
            ("Finland", "Finland"),
            ("France", "France"),
            ("Poland", "Poland"),
            ("UK (EIHL)", "United Kingdom"),
            ("United States of America", "USA (NHL)"),
            ("Canada", "Canada (NHL)"),
        ]
        for code, label in countries:
            self.country_combo.addItem(label, code)
        self.country_combo.currentIndexChanged.connect(self.on_country_changed)
        layout.addWidget(self.country_combo)

        # 5. Sort Dropdown
        self.sort_combo = QComboBox()
        setup_combo(self.sort_combo, 115)
        self.sort_combo.addItem("Soonest Date", "date")
        self.sort_combo.addItem("Lowest Total", "total_price")
        self.sort_combo.addItem("Lowest Flight", "flight_price")
        self.sort_combo.addItem("Atmosphere", "atmosphere")
        self.sort_combo.addItem("Cheapest Pint", "beer_price")
        self.sort_combo.currentIndexChanged.connect(self.on_sort_changed)
        layout.addWidget(self.sort_combo)

        # 6. More Filters Popover Button
        self.filters_btn = QPushButton("Filters")
        self.filters_btn.setObjectName("pillBtn")
        self.filters_btn.setFixedWidth(70)
        self.filters_btn.setToolTip("Adjust maximum budget, toggle double-headers, and select flight strategies")
        self.filters_btn.clicked.connect(self.open_filters_sheet)
        layout.addWidget(self.filters_btn)

        # Hidden controls kept for programmatic compatibility
        self.strategy_combo = QComboBox()
        self.populate_strategies()
        self.strategy_combo.currentIndexChanged.connect(self.on_strategy_changed)
        self.strategy_combo.hide()
        layout.addWidget(self.strategy_combo)

        self.dh_pill = QPushButton("Double-Headers")
        self.dh_pill.setCheckable(True)
        self.dh_pill.clicked.connect(self.on_dh_toggled)
        self.dh_pill.hide()
        layout.addWidget(self.dh_pill)

        self.budget_box = QSpinBox()
        self.budget_box.setRange(80, 2500)
        self.budget_box.setValue(self.max_budget)
        self.budget_box.valueChanged.connect(self.on_budget_changed)
        self.budget_box.hide()
        layout.addWidget(self.budget_box)

        # 7. Reset Button
        reset_btn = QPushButton("Reset")
        reset_btn.setObjectName("pillBtn")
        reset_btn.clicked.connect(self.reset_all)
        layout.addWidget(reset_btn)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w = self.width()
        if hasattr(self, "sport_combo") and hasattr(self, "country_combo"):
            if w < 840:
                self.sport_combo.hide()
                self.country_combo.hide()
            elif w < 960:
                self.sport_combo.hide()
                self.country_combo.show()
            else:
                self.sport_combo.show()
                self.country_combo.show()

    def populate_strategies(self):
        prev = self.strategy_combo.currentData() if self.strategy_combo.count() > 0 else "ALL"
        self.strategy_combo.blockSignals(True)
        self.strategy_combo.clear()
        self.strategy_combo.addItem("All Flight Strategies", "ALL")
        self.strategy_combo.addItem("Fri–Sun Direct", "Fri–Sun Direct")
        if self.pricing_engine.is_football_stacker_enabled():
            self.strategy_combo.addItem("Cross-Sport (Football+Hockey)", "football_stacker")
        self.strategy_combo.addItem("Midweek / Weekday Games", "Midweek (Tue–Thu)")
        self.strategy_combo.addItem("Extended Weekend (Thu–Sun/Mon)", "Extended Weekend")
        self.strategy_combo.addItem("Open-Jaw / Split", "Open-Jaw / Split")
        self.strategy_combo.addItem("Cross-Border Rail Hacks", "Cross-Border Train")
        self.strategy_combo.addItem("Fri–Mon (3-Night)", "Fri–Mon (3-Night)")
        self.strategy_combo.addItem("NHL Global Series in Europe", "nhl")
        idx = self.strategy_combo.findData(prev)
        if idx >= 0:
            self.strategy_combo.setCurrentIndex(idx)
        else:
            self.strategy_combo.setCurrentIndex(0)
            self.current_pattern = "ALL"
        self.strategy_combo.blockSignals(False)

    def populate_sports(self):
        """Populates the individual sports & event filter list."""
        prev = self.sport_combo.currentData() if hasattr(self, "sport_combo") and self.sport_combo.count() > 0 else "ALL"
        self.sport_combo.blockSignals(True)
        self.sport_combo.clear()
        self.sport_combo.addItem("All Sports", "ALL")
        self.sport_combo.addItem("Pure Hockey", "pure_hockey")

        if self.pricing_engine.is_football_stacker_enabled():
            self.sport_combo.addItem("+ Football", "football")

        if self.pricing_engine.is_basketball_stacker_enabled():
            self.sport_combo.addItem("+ EuroLeague", "basketball")

        if self.pricing_engine.is_gigs_enabled():
            self.sport_combo.addItem("+ Gigs", "gigs")

        self.sport_combo.addItem("NHL Global", "nhl")

        idx = self.sport_combo.findData(prev)
        if idx >= 0:
            self.sport_combo.setCurrentIndex(idx)
        else:
            self.sport_combo.setCurrentIndex(0)
            self.current_sport = "ALL"
        self.sport_combo.blockSignals(False)

    def open_filters_sheet(self):
        dlg = FiltersDialog(self, self.pricing_engine, self)
        dlg.exec()
        self.update_filter_button_label()

    def update_filter_button_label(self):
        active_count = 0
        if self.max_budget < 2500:
            active_count += 1
        if self.double_header_only:
            active_count += 1
        if self.current_pattern != "ALL":
            active_count += 1

        if active_count > 0:
            self.filters_btn.setText(f"Filters ({active_count})")
            self.filters_btn.setStyleSheet("background-color: #0078d4; color: #ffffff; font-weight: 700;")
        else:
            self.filters_btn.setText("Filters")
            self.filters_btn.setStyleSheet("")

    def on_search_changed(self, text):
        self.search_term = text.strip().lower()
        self.filters_changed.emit()

    def on_month_combo_changed(self):
        key = self.month_combo.currentData()
        self.current_month_key = key
        month_ranges = {
            "ALL": (QDate(2026, 11, 1), QDate(2027, 3, 31)),
            "NOV": (QDate(2026, 11, 1), QDate(2026, 11, 30)),
            "DEC": (QDate(2026, 12, 1), QDate(2026, 12, 31)),
            "JAN": (QDate(2027, 1, 1), QDate(2027, 1, 31)),
            "FEB": (QDate(2027, 2, 1), QDate(2027, 2, 28)),
            "MAR": (QDate(2027, 3, 1), QDate(2027, 3, 31)),
        }
        if key in month_ranges:
            s, e = month_ranges[key]
            self.date_from.setDate(s)
            self.date_to.setDate(e)
        self.filters_changed.emit()

    def on_strategy_changed(self):
        self.current_pattern = self.strategy_combo.currentData()
        self.update_filter_button_label()
        self.filters_changed.emit()

    def on_league_changed(self):
        self.current_league = self.league_combo.currentData()
        self.filters_changed.emit()

    def set_league(self, league_code):
        idx = self.league_combo.findData(league_code)
        if idx >= 0:
            self.league_combo.setCurrentIndex(idx)

    def on_sport_changed(self):
        self.current_sport = self.sport_combo.currentData()
        self.filters_changed.emit()

    def on_country_changed(self):
        self.current_country = self.country_combo.currentData()
        self.filters_changed.emit()

    def set_country(self, country_code_or_name):
        norm = (country_code_or_name or "").strip().lower()
        alias_map = {
            "czech republic": "Czechia",
            "czechia": "Czechia",
            "united kingdom": "UK (EIHL)",
            "uk": "UK (EIHL)",
            "uk (eihl)": "UK (EIHL)",
            "germany": "Germany",
            "switzerland": "Switzerland",
            "austria": "Austria",
            "sweden": "Sweden",
            "finland": "Finland",
            "france": "France",
            "poland": "Poland",
            "united states of america": "United States of America",
            "united states": "United States of America",
            "usa": "United States of America",
            "canada": "Canada",
            "all": "ALL"
        }
        target = alias_map.get(norm, country_code_or_name)
        for i in range(self.country_combo.count()):
            data = self.country_combo.itemData(i)
            text = self.country_combo.itemText(i)
            if data == target or (isinstance(data, str) and data.lower() == norm) or text.lower() == norm:
                self.country_combo.setCurrentIndex(i)
                return True
        self.search_box.setText(country_code_or_name)
        return False

    def on_sort_changed(self):
        self.current_sort = self.sort_combo.currentData()
        self.filters_changed.emit()

    def on_dh_toggled(self):
        self.double_header_only = self.dh_pill.isChecked()
        self.update_filter_button_label()
        self.filters_changed.emit()

    def on_budget_changed(self, val):
        self.max_budget = val
        self.update_filter_button_label()
        self.filters_changed.emit()

    def reset_all(self):
        self.search_box.clear()
        self.month_combo.setCurrentIndex(0)
        self.league_combo.setCurrentIndex(0)
        self.current_league = "ALL"
        self.sport_combo.setCurrentIndex(0)
        self.country_combo.setCurrentIndex(0)
        self.sort_combo.setCurrentIndex(0)
        self.strategy_combo.setCurrentIndex(0)
        self.dh_pill.setChecked(False)
        self.double_header_only = False
        self.max_budget = 2500
        self.budget_box.setValue(self.max_budget)
        self.date_from.setDate(QDate(2026, 11, 1))
        self.date_to.setDate(QDate(2027, 3, 31))
        self.update_filter_button_label()
        self.filters_changed.emit()

    def matches(self, item, watchlist_only=False):
        if watchlist_only and not self.pricing_engine.is_watched(item.get("id")):
            return False

        if self.double_header_only and not item.get("is_double_header"):
            return False

        # Hockey League Filter Match
        if hasattr(self, "current_league") and self.current_league != "ALL":
            target = str(self.current_league).upper()
            item_league = str(item.get("league", "")).upper()
            item_league_name = str(item.get("league_name", "")).upper()
            if target == "NHL":
                if "NHL" not in item_league and "NHL" not in item_league_name and "nhl" not in item.get("id", "").lower():
                    return False
            elif target not in item_league and target not in item_league_name:
                return False

        # Individual Sports Filter Match
        if self.current_sport == "pure_hockey":
            if item.get("football_double_header") or item.get("basketball_double_header"):
                return False
        elif self.current_sport == "football":
            if not item.get("football_double_header"):
                return False
        elif self.current_sport == "basketball":
            if not item.get("basketball_double_header"):
                return False
        elif self.current_sport == "gigs":
            gigs = self.pricing_engine.get_gig_and_event_info(item)
            if not (gigs and gigs.get("venues")):
                return False
        elif self.current_sport == "nhl":
            if "NHL" not in item.get("league", "") and "nhl" not in item.get("id", ""):
                return False

        start_iso = item.get("start_date", "2026-11-01")
        item_qdate = QDate.fromString(start_iso, "yyyy-MM-dd")
        if item_qdate.isValid():
            if item_qdate < self.date_from.date() or item_qdate > self.date_to.date():
                return False

        if self.current_pattern != "ALL":
            pat = item.get("pattern", "")
            if self.current_pattern == "Midweek (Tue–Thu)":
                if not (pat.startswith("Midweek") or item.get("is_weekday") or "CHL" in item.get("league", "")):
                    return False
            elif self.current_pattern == "football_stacker":
                if not item.get("football_double_header"):
                    return False
            elif self.current_pattern == "nhl":
                if "NHL" not in item.get("league", "") and "nhl" not in item.get("id", ""):
                    return False
            elif self.current_pattern == "Extended Weekend":
                if not ("Extended" in pat or "3-Night" in pat or "Thu" in pat or item.get("weekday_bonus_game")):
                    return False
            elif pat != self.current_pattern:
                return False

        if self.current_country != "ALL":
            if item.get("country") != self.current_country and self.current_country not in item.get("country", ""):
                return False

        # Budget check (applies when budget is constrained below £2500)
        if self.max_budget < 2500:
            pricing = self.pricing_engine.get_trip_pricing(item)
            if (pricing.get("total_standing_gbp") or 0) > self.max_budget:
                return False

        if self.search_term:
            accom_data = item.get("accommodation", {})
            district = accom_data.get("district", "") if isinstance(accom_data, dict) else ""
            searchable = (
                item.get("title", "") + " " +
                item.get("matchup", "") + " " +
                item.get("arena", "") + " " +
                item.get("city", "") + " " +
                item.get("country", "") + " " +
                item.get("league_name", "") + " " +
                item.get("pattern", "") + " " +
                item.get("badge", "") + " " +
                item.get("transit", "") + " " +
                district + " " +
                item.get("beer_price", "") + " " +
                " ".join(item.get("fan_pubs", [])) + " " +
                (item.get("football_double_header", {}).get("match", "") if item.get("football_double_header") else "") + " " +
                (item.get("basketball_double_header", {}).get("match", "") if item.get("basketball_double_header") else "")
            ).lower()
            if self.search_term not in searchable:
                return False

        return True
