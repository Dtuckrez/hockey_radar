# -*- coding: utf-8 -*-
"""Interactive European Hockey Map & World Deals View Component.
Wraps the custom QPainter European arena and railway vector map,
along with the sortable World Deals Leaderboard.
"""

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QStackedWidget
from map_widget import EuropeanHockeyMapWidget
from ui.world_deals_view import WorldDealsListView

class MapView(QWidget):
    trip_selected = pyqtSignal(dict)
    filter_country_requested = pyqtSignal(str)

    def __init__(self, pricing_engine, items, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.items = items
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.stack = QStackedWidget()

        # Page 0: Interactive Vector Map
        self.map_widget = EuropeanHockeyMapWidget(self.pricing_engine, self.items)
        self.map_widget.trip_selected.connect(self.trip_selected.emit)
        self.map_widget.filter_country_requested.connect(self.filter_country_requested.emit)
        self.map_widget.show_deals_requested.connect(self.show_deals_view)

        # Page 1: Deals Leaderboard List View
        is_dark = self.pricing_engine.config.get("theme", "dark") == "dark"
        self.deals_view = WorldDealsListView(self.pricing_engine, self.items, is_dark=is_dark)
        self.deals_view.country_selected.connect(self.on_deal_country_selected)
        self.deals_view.locate_on_map_requested.connect(self.locate_on_map)
        self.deals_view.switch_to_map_requested.connect(self.show_map_view)

        # Wire background queue events to deals view
        if hasattr(self.map_widget, "queue_worker") and self.map_widget.queue_worker:
            self.map_widget.queue_worker.country_status_changed.connect(self.on_country_status_changed)
            self.map_widget.queue_worker.queue_finished.connect(self.on_queue_finished)

        self.stack.addWidget(self.map_widget)
        self.stack.addWidget(self.deals_view)
        layout.addWidget(self.stack)

    def show_deals_view(self):
        """Switches to the World Flight Deals Leaderboard immediately and progressively streams deals."""
        # 1. Show the window/view immediately first
        self.stack.setCurrentIndex(1)

        # 2. Progressively stream in deals without layout freeze or flicker
        if hasattr(self, "deals_view"):
            source_data = self.deals_view.deals_data
            if not source_data and hasattr(self.map_widget, "country_prices"):
                source_data = self.map_widget.country_prices
            if source_data:
                self.deals_view.start_progressive_load(source_data)
            else:
                self.deals_view.apply_filter_and_sort()

    def show_map_view(self):
        """Switches back to the Vector Map."""
        self.stack.setCurrentIndex(0)

    def on_deal_country_selected(self, country_name, flight_data):
        self.map_widget.open_country_dialog(country_name)

    def locate_on_map(self, country_name):
        self.show_map_view()
        self.map_widget.locate_country(country_name)

    def on_country_status_changed(self, country_name, status, flight_data):
        if status == "found" and flight_data:
            self.deals_view.add_or_update_country(country_name, status, flight_data)

    def on_queue_finished(self):
        if hasattr(self.map_widget, "country_prices"):
            if self.deals_view.isVisible():
                self.deals_view.start_progressive_load(self.map_widget.country_prices)
            else:
                self.deals_view.deals_data.update(self.map_widget.country_prices)
                self.deals_view._dirty = True

    def update_trips(self, matching_items):
        self.map_widget.update_trips(matching_items)

    def set_theme(self, is_dark):
        self.map_widget.set_theme(is_dark)
        if hasattr(self, "deals_view"):
            self.deals_view.set_theme(is_dark)

    def enable_rail_lines(self):
        if hasattr(self.map_widget, "show_trains") and not self.map_widget.show_trains:
            self.map_widget.show_trains = True
            if hasattr(self.map_widget, "train_toggle_btn"):
                self.map_widget.train_toggle_btn.setChecked(True)
                self.map_widget.train_toggle_btn.setText("Rail Lines: ON")
            self.map_widget.update()

    def drop_and_repopulate_queue(self, new_origin=None):
        if hasattr(self.map_widget, "drop_and_repopulate_queue"):
            self.map_widget.drop_and_repopulate_queue(new_origin)
        if hasattr(self, "deals_view"):
            self.deals_view.clear_deals()

