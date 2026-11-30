# -*- coding: utf-8 -*-
"""Fixtures Radar View Component.
Displays the Hero Quick-Stats ribbon and a modern multi-column card grid (Airbnb style)
of matchday fixture cards.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QScrollArea, QLabel, QGridLayout
)
from ui.hero_ribbon import HeroRibbon
from ui.fixture_card import FixtureCard

class FixturesView(QWidget):
    view_dossier_requested = pyqtSignal(dict)
    custom_budget_requested = pyqtSignal(dict, dict)
    flight_matrix_requested = pyqtSignal(dict)
    toggle_watchlist_requested = pyqtSignal(str)
    sort_requested = pyqtSignal(str)

    def __init__(self, pricing_engine, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.columns = 2
        self.cards_by_id = {}
        self.current_cards = []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        # 1. Hero Telemetry Ribbon
        self.hero_ribbon = HeroRibbon(self)
        self.hero_ribbon.sort_requested.connect(self.sort_requested.emit)
        layout.addWidget(self.hero_ribbon)

        # 2. Scrollable Cards Area with Multi-Column Grid
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setObjectName("cardsScroll")
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        from ui.smooth_scroll import setup_fast_scrolling
        setup_fast_scrolling(self.scroll, base_step=80)

        self.container = QWidget()
        self.cards_layout = QGridLayout(self.container)
        self.cards_layout.setContentsMargins(8, 8, 12, 12)
        self.cards_layout.setSpacing(14)
        self.cards_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll.setWidget(self.container)
        layout.addWidget(self.scroll)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Adapt column count based on available viewport width
        w = self.width()
        if w >= 1650:
            new_cols = 4
        elif w >= 1200:
            new_cols = 3
        elif w >= 780:
            new_cols = 2
        else:
            new_cols = 1
        if new_cols != self.columns:
            self.columns = new_cols
            self.rearrange_grid()

    def rearrange_grid(self):
        if not getattr(self, "current_cards", None):
            return
        self.container.setUpdatesEnabled(False)
        while self.cards_layout.count():
            self.cards_layout.takeAt(0)

        for c in range(5):
            self.cards_layout.setColumnStretch(c, 0)
        for c in range(self.columns):
            self.cards_layout.setColumnStretch(c, 1)

        for idx, card in enumerate(self.current_cards):
            r = idx // self.columns
            c = idx % self.columns
            self.cards_layout.addWidget(card, r, c)
        self.container.setUpdatesEnabled(True)

    def render_items(self, items, filter_bar, is_dark=True, watchlist_only=False):
        # 1. Cleanly hide, unparent, and delete all existing cards to avoid ghost/overlapping cards
        for card in getattr(self, "current_cards", []):
            try:
                card.hide()
                card.setParent(None)
                card.deleteLater()
            except Exception:
                pass
        self.current_cards = []
        self.cards_by_id.clear()

        # Clear layout items cleanly
        while self.cards_layout.count():
            child = self.cards_layout.takeAt(0)
            if child.widget():
                w = child.widget()
                w.hide()
                w.setParent(None)
                w.deleteLater()

        # Purge any remaining orphan QWidget children in container
        for child in list(self.container.children()):
            if isinstance(child, QWidget):
                child.hide()
                child.setParent(None)
                child.deleteLater()

        # Filter items
        filtered = [x for x in items if filter_bar.matches(x, watchlist_only)]

        # Sort
        sort_mode = filter_bar.current_sort
        if sort_mode == "total_price":
            filtered.sort(
                key=lambda x: (
                    self.pricing_engine.get_trip_pricing(x).get("all_in_standing_gbp") is None,
                    self.pricing_engine.get_trip_pricing(x).get("all_in_standing_gbp")
                    or self.pricing_engine.get_trip_pricing(x).get("total_standing_gbp")
                    or 99999
                )
            )
        elif sort_mode == "flight_price":
            filtered.sort(
                key=lambda x: (
                    self.pricing_engine.get_trip_pricing(x).get("flight_gbp") is None,
                    self.pricing_engine.get_trip_pricing(x).get("flight_gbp") or 99999
                )
            )
        elif sort_mode == "atmosphere":
            filtered.sort(key=lambda x: x.get("atmosphere_stars", 0), reverse=True)
        elif sort_mode == "beer_price":
            filtered.sort(key=lambda x: x.get("pint_index_gbp", 5.0))
        else: # date
            filtered.sort(key=lambda x: x.get("start_date", "2026-11-01"))

        # Update hero ribbon with current sort indicator
        self.hero_ribbon.update_metrics(filtered, self.pricing_engine, current_sort=sort_mode)

        if not filtered:
            msg = "No trips in your Watchlist yet! Click the star ⭐ on any match tile to add it." if watchlist_only else "No trips found matching these filters. Try clicking 'Reset' in the top bar."
            empty_lbl = QLabel(msg)
            empty_lbl.setStyleSheet(f"color: {'#94a3b8' if is_dark else '#64748b'}; font-size: 13px; padding: 60px;")
            empty_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cards_layout.addWidget(empty_lbl, 0, 0, 1, self.columns)
        else:
            w = self.width() if self.width() > 0 else 1100
            if w >= 1350:
                self.columns = 3
            elif w >= 860:
                self.columns = 2
            else:
                self.columns = 1

            for c in range(4):
                self.cards_layout.setColumnStretch(c, 0)
            for c in range(self.columns):
                self.cards_layout.setColumnStretch(c, 1)

            for idx, item in enumerate(filtered):
                is_break = item.get("status") == "break"
                pricing = self.pricing_engine.get_trip_pricing(item) if not is_break else {}
                card = FixtureCard(item, pricing, self.pricing_engine, is_dark=is_dark)
                card.view_dossier_requested.connect(self.view_dossier_requested.emit)
                card.custom_budget_requested.connect(self.custom_budget_requested.emit)
                card.flight_matrix_requested.connect(self.flight_matrix_requested.emit)
                card.toggle_watchlist_requested.connect(self.toggle_watchlist_requested.emit)
                if item.get("id"):
                    self.cards_by_id[item["id"]] = card

                self.current_cards.append(card)
                row = idx // self.columns
                col = idx % self.columns
                self.cards_layout.addWidget(card, row, col)

    def update_card_pricing(self, trip_id, new_pricing):
        card = self.cards_by_id.get(trip_id)
        if card:
            card.update_pricing(new_pricing)
