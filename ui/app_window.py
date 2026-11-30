import os
# -*- coding: utf-8 -*-
"""Main Application Window for EU Hockey Weekend Radar.
Coordinates the Top Navigation Bar, Smart Filter Strip, and Stacked Views.
"""

from PyQt6.QtCore import Qt, QSize, QTimer
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QStackedWidget
)
from core import PricingEngine, DATA_WEEKENDS, TrainEngine
from groundhopper_passport import GroundhopperPassport
from ui.top_nav import TopNav
from ui.filter_bar import FilterBar
from ui.views.fixtures_view import FixturesView
from ui.views.map_view import MapView
from ui.views.train_view import TrainView
from ui.views.passport_view import PassportView
from ui.dialogs.dossier_view import DossierView
from ui.dialogs.budget_dialog import BudgetCustomizerDialog
from ui.dialogs.flight_matrix_dialog import FlightMatrixDialog
from ui.dialogs.checkin_dialog import CheckInDialog
from ui.dialogs.roulette_dialog import PuckDropRouletteDialog
from ui.theme import DARK_THEME, LIGHT_THEME
from settings_dialog import SettingsDialog
from ui.workers import LiveScanWorker

class AppWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.pricing_engine = PricingEngine()
        self.train_engine = TrainEngine()
        self.passport = GroundhopperPassport()
        self.items = list(DATA_WEEKENDS)

        self.previous_nav_idx = 0
        self.current_dossier_item = None

        self.setWindowTitle("Random Hockey Flight Idea")
        self.resize(1220, 840)
        self.setMinimumSize(QSize(780, 560))

        self.init_ui()
        self.apply_theme()
        self.connect_signals()

        self.scan_worker = None

        # Initial render
        self.refresh_fixtures()

        # Non-blocking background flight fare sync (skips in offscreen test mode)
        if os.environ.get("QT_QPA_PLATFORM") != "offscreen":
            QTimer.singleShot(1200, self.start_background_live_scan)

    @property
    def is_dark(self):
        return self.pricing_engine.config.get("theme", "dark") == "dark"

    def init_ui(self):
        root_widget = QWidget(self)
        root_widget.setObjectName("rootContainer")
        self.setCentralWidget(root_widget)

        root_layout = QVBoxLayout(root_widget)
        root_layout.setContentsMargins(12, 10, 12, 10)
        root_layout.setSpacing(8)

        # 1. Top Navigation Bar (replaces the left sidebar for full-width layout)
        self.top_nav = TopNav(self.pricing_engine, self)
        self.sidebar = self.top_nav # Backwards compatibility alias for test suite
        root_layout.addWidget(self.top_nav)

        # 2. 1-Row Smart Pill Filter Bar
        self.filter_bar = FilterBar(self.pricing_engine, self)
        root_layout.addWidget(self.filter_bar)

        # 3. Stacked Views Area
        self.stack = QStackedWidget(self)

        # 0: Fixtures Radar (Modern Airbnb-style Multi-Column Grid)
        self.fixtures_view = FixturesView(self.pricing_engine, self)
        self.stack.addWidget(self.fixtures_view)

        # 1: Arena & Rail Map
        self.map_view = MapView(self.pricing_engine, self.items, self)
        self.stack.addWidget(self.map_view)

        # 2: Inter-City Rail Planner
        self.train_view = TrainView(self.pricing_engine, self)
        self.stack.addWidget(self.train_view)

        # 3: Groundhopper Passport
        self.passport_view = PassportView(self.passport, self)
        self.stack.addWidget(self.passport_view)

        # 4: Watchlist Radar (Modern Grid)
        self.watchlist_view = FixturesView(self.pricing_engine, self)
        self.stack.addWidget(self.watchlist_view)

        # 5: Matchday Trip Guide (Dedicated 5-Tab Guide)
        self.dossier_view = DossierView(self.pricing_engine, self.train_engine, self)
        self.stack.addWidget(self.dossier_view)

        # 6: Multi-Country Hopper Itinerary Planner
        from ui.views.country_hopper_view import CountryHopperView
        self.hopper_view = CountryHopperView(self.pricing_engine, self.items, self)
        self.stack.addWidget(self.hopper_view)

        # 7: Travel Fare Alert Planner (Flights & Rail)
        from ui.views.alert_planner_view import AlertPlannerView
        self.alert_planner_view = AlertPlannerView(self.pricing_engine, self, is_dark=self.is_dark)
        self.stack.addWidget(self.alert_planner_view)

        root_layout.addWidget(self.stack)

    def connect_signals(self):
        # Top Nav / Sidebar Signals
        self.top_nav.nav_changed.connect(self.on_nav_changed)
        self.top_nav.origin_changed.connect(self.on_origin_changed)
        self.top_nav.currency_changed.connect(self.on_currency_changed)
        self.top_nav.theme_toggled.connect(self.on_theme_toggled)
        self.top_nav.open_settings_requested.connect(self.open_settings)
        self.top_nav.roulette_requested.connect(self.open_roulette_dialog)
        self.top_nav.sync_flights_requested.connect(self.open_flight_sync_dialog)

        # Filter Bar Signals
        self.filter_bar.filters_changed.connect(self.refresh_fixtures)
        self.filter_bar.roulette_requested.connect(self.open_roulette_dialog)

        # Fixtures View Signals
        self.fixtures_view.view_dossier_requested.connect(self.show_dossier)
        self.fixtures_view.custom_budget_requested.connect(self.open_budget_dialog)
        self.fixtures_view.flight_matrix_requested.connect(self.open_flight_matrix)
        self.fixtures_view.toggle_watchlist_requested.connect(self.toggle_watchlist)
        self.fixtures_view.sort_requested.connect(self.on_sort_requested)

        # Watchlist View Signals
        self.watchlist_view.view_dossier_requested.connect(self.show_dossier)
        self.watchlist_view.custom_budget_requested.connect(self.open_budget_dialog)
        self.watchlist_view.flight_matrix_requested.connect(self.open_flight_matrix)
        self.watchlist_view.toggle_watchlist_requested.connect(self.toggle_watchlist)
        self.watchlist_view.sort_requested.connect(self.on_sort_requested)

        # Map Signals
        self.map_view.trip_selected.connect(self.show_dossier)
        self.map_view.filter_country_requested.connect(self.on_filter_country_requested)

        # Train View Signals
        self.train_view.show_on_map_requested.connect(self.show_train_on_map)

        # Country Hopper Signals
        self.hopper_view.show_on_map_requested.connect(self.show_hopper_on_map)
        self.hopper_view.view_dossier_requested.connect(self.show_dossier)

        # Trip Guide Signals
        self.dossier_view.back_requested.connect(self.back_from_dossier)
        self.dossier_view.open_budget_requested.connect(self.open_budget_dialog)
        self.dossier_view.open_matrix_requested.connect(self.open_flight_matrix)
        self.dossier_view.open_rail_planner_requested.connect(self.open_rail_planner)
        self.dossier_view.open_checkin_requested.connect(self.open_checkin_dialog)
        self.dossier_view.toggle_watchlist_requested.connect(self.toggle_watchlist_from_dossier)

    def on_nav_changed(self, idx):
        if idx in (0, 1, 2, 3, 4, 6, 7):
            self.previous_nav_idx = idx

        if idx == 0:
            self.filter_bar.show()
            self.refresh_fixtures()
        elif idx == 1:
            self.filter_bar.hide()
            filtered = [x for x in self.items if self.filter_bar.matches(x)]
            self.map_view.update_trips(filtered)
        elif idx == 2:
            self.filter_bar.hide()
            self.train_view.render_view()
        elif idx == 3:
            self.filter_bar.hide()
            self.passport_view.render_view()
        elif idx == 4:
            self.filter_bar.show()
            self.refresh_fixtures()
        elif idx == 6:
            self.filter_bar.hide()
            self.hopper_view.render_view()
        elif idx == 7:
            self.filter_bar.hide()
            if hasattr(self, "alert_planner_view"):
                self.alert_planner_view.render_view()

        self.stack.setCurrentIndex(idx)

    def refresh_fixtures(self):
        is_dark = self.is_dark
        # Render main fixtures
        self.fixtures_view.render_items(self.items, self.filter_bar, is_dark=is_dark, watchlist_only=False)
        # Render watchlist
        self.watchlist_view.render_items(self.items, self.filter_bar, is_dark=is_dark, watchlist_only=True)
        # Keep map in sync
        filtered = [x for x in self.items if self.filter_bar.matches(x)]
        self.map_view.update_trips(filtered)

        # Update badge counters in top navigation
        watchlist_cnt = len([x for x in self.items if self.pricing_engine.is_watched(x.get("id"))])
        self.top_nav.update_badge_counts(len(self.items), watchlist_cnt)

    def show_dossier(self, item):
        self.current_dossier_item = item
        self.filter_bar.hide()
        self.dossier_view.load_item(item, is_dark=self.is_dark)
        self.stack.setCurrentIndex(5)

    def show_hopper_on_map(self, countries):
        self.top_nav.select_tab(1)
        if countries and hasattr(self, "map_view"):
            self.map_view.locate_on_map(countries[-1])

    def back_from_dossier(self):
        target_idx = self.previous_nav_idx if self.previous_nav_idx in (0, 4) else 0
        self.top_nav.select_tab(target_idx)

    def open_budget_dialog(self, item, pricing):
        dlg = BudgetCustomizerDialog(item, pricing, self.pricing_engine, self)
        dlg.exec()

    def open_roulette_dialog(self):
        dlg = PuckDropRouletteDialog(self.pricing_engine, self)
        dlg.trip_selected.connect(self.show_dossier)
        dlg.exec()

    def open_flight_matrix(self, item):
        dlg = FlightMatrixDialog(item, self.pricing_engine, self)
        dlg.origin_changed.connect(self.on_origin_changed)
        dlg.exec()

    def open_rail_planner(self, item):
        city = item.get("city", "Europe").split(",")[0].strip()
        self.top_nav.select_tab(2)
        if city in self.train_engine.CORRIDORS:
            corr = self.train_engine.CORRIDORS[city]
            if corr:
                dest = corr[0].get("dest")
                self.train_view.set_corridor(city, dest)

    def open_checkin_dialog(self, item):
        dlg = CheckInDialog(item, self.passport, self)
        dlg.visit_saved.connect(self.on_visit_saved)
        dlg.exec()

    def on_visit_saved(self, item_id):
        self.passport_view.render_view()
        self.dossier_view.passport_btn.setText("Stamping Visited...")
        self.dossier_view.passport_btn.setEnabled(False)

    def toggle_watchlist(self, item_id):
        self.pricing_engine.toggle_watchlist(item_id)
        self.refresh_fixtures()

    def toggle_watchlist_from_dossier(self, item_id, btn):
        is_now_watched = self.pricing_engine.toggle_watchlist(item_id)
        btn.setText("★ Watched" if is_now_watched else "☆ Add to Watchlist")
        self.refresh_fixtures()

    def on_filter_country_requested(self, country_name):
        self.filter_bar.set_country(country_name)
        self.top_nav.select_tab(0)

    def on_origin_changed(self, new_origin):
        self.pricing_engine.config["origin"] = new_origin
        self.pricing_engine.save_config()
        self.refresh_fixtures()
        if hasattr(self, "map_view"):
            self.map_view.drop_and_repopulate_queue(new_origin)
        if os.environ.get("QT_QPA_PLATFORM") != "offscreen":
            self.start_background_live_scan()

        orig_idx = self.top_nav.origin_combo.findData(new_origin)
        if orig_idx >= 0 and self.top_nav.origin_combo.currentIndex() != orig_idx:
            self.top_nav.origin_combo.blockSignals(True)
            self.top_nav.origin_combo.setCurrentIndex(orig_idx)
            self.top_nav.origin_combo.blockSignals(False)

        self.refresh_fixtures()
        if hasattr(self, "alert_planner_view"):
            self.alert_planner_view.set_departure_origin(new_origin)
        if hasattr(self, "hopper_view"):
            self.hopper_view.current_origin = new_origin
            self.hopper_view.tour.home_airport = new_origin
            self.hopper_view.render_view()
        if self.stack.currentWidget() == self.dossier_view and self.current_dossier_item:
            self.dossier_view.load_item(self.current_dossier_item, is_dark=self.is_dark)

    def on_currency_changed(self, new_curr):
        self.pricing_engine.config["currency"] = new_curr
        self.pricing_engine.save_config()

        curr_idx = self.top_nav.curr_combo.findData(new_curr)
        if curr_idx >= 0 and self.top_nav.curr_combo.currentIndex() != curr_idx:
            self.top_nav.curr_combo.blockSignals(True)
            self.top_nav.curr_combo.setCurrentIndex(curr_idx)
            self.top_nav.curr_combo.blockSignals(False)

        self.refresh_fixtures()
        if hasattr(self, "hopper_view"):
            self.hopper_view.render_view()
        if self.stack.currentWidget() == self.dossier_view and self.current_dossier_item:
            self.dossier_view.load_item(self.current_dossier_item, is_dark=self.is_dark)

    def on_theme_toggled(self):
        new_theme = "light" if self.is_dark else "dark"
        self.pricing_engine.config["theme"] = new_theme
        self.pricing_engine.save_config()

        self.apply_theme()
        theme_icon = "☀️" if self.is_dark else "🌙"
        self.top_nav.theme_btn.setText(theme_icon)

        is_dark = self.is_dark
        self.refresh_fixtures()
        if hasattr(self, "map_view"):
            self.map_view.set_theme(is_dark)
        if hasattr(self, "train_view"):
            self.train_view.set_theme(is_dark)
        if hasattr(self, "passport_view"):
            self.passport_view.set_theme(is_dark)
        if hasattr(self, "hopper_view"):
            self.hopper_view.set_theme(is_dark)
        if hasattr(self, "alert_planner_view"):
            self.alert_planner_view.set_theme(is_dark)
        if self.stack.currentWidget() == self.dossier_view and self.current_dossier_item:
            self.dossier_view.load_item(self.current_dossier_item, is_dark=is_dark)

    def apply_theme(self):
        sheet = DARK_THEME if self.is_dark else LIGHT_THEME
        self.setStyleSheet(sheet)
        from PyQt6.QtWidgets import QApplication
        q_app = QApplication.instance()
        if q_app:
            q_app.setStyleSheet(sheet)
        if hasattr(self, "map_view") and hasattr(self.map_view, "set_theme"):
            self.map_view.set_theme(self.is_dark)
        if hasattr(self, "train_view") and hasattr(self.train_view, "set_theme"):
            self.train_view.set_theme(self.is_dark)
        if hasattr(self, "passport_view") and hasattr(self.passport_view, "set_theme"):
            self.passport_view.set_theme(self.is_dark)
        if hasattr(self, "hopper_view") and hasattr(self.hopper_view, "set_theme"):
            self.hopper_view.set_theme(self.is_dark)
        if hasattr(self, "alert_planner_view") and hasattr(self.alert_planner_view, "set_theme"):
            self.alert_planner_view.set_theme(self.is_dark)

    def show_train_on_map(self):
        self.top_nav.select_tab(1)
        self.map_view.enable_rail_lines()

    def open_settings(self):
        dlg = SettingsDialog(self.pricing_engine, self)
        if dlg.exec():
            self.filter_bar.populate_strategies()
            self.filter_bar.populate_sports()
            self.refresh_fixtures()

    def open_flight_sync_dialog(self):
        """Opens the modular live flight scanner & cache synchronizer."""
        from ui.dialogs.flight_sync_dialog import FlightSyncDialog
        dlg = FlightSyncDialog(self.pricing_engine, all_trips=self.items, parent=self)
        dlg.sync_completed.connect(lambda count: self.on_sync_dialog_completed(count))
        dlg.exec()

    def on_sync_dialog_completed(self, count):
        """Refreshes fixtures and views after live sync finishes."""
        self.refresh_fixtures()
        if hasattr(self, "hopper_view"):
            self.hopper_view.render_view()
        if hasattr(self, "fixtures_view") and hasattr(self.fixtures_view, "hero_ribbon"):
            filtered = [x for x in self.items if self.filter_bar.matches(x)]
            self.fixtures_view.hero_ribbon.update_metrics(filtered, self.pricing_engine, current_sort=self.filter_bar.current_sort)

    def start_background_live_scan(self):
        """Starts asynchronous background scan to refresh stale flights across European routes."""
        if hasattr(self, "scan_worker") and self.scan_worker and self.scan_worker.isRunning():
            self.scan_worker.stop()
            self.scan_worker.wait(500)

        self.scan_worker = LiveScanWorker(
            self.pricing_engine,
            self.items,
            parent=self,
            max_workers=3,
            ttl_hours=24
        )
        self.scan_worker.trip_updated.connect(self.on_live_trip_updated)
        self.scan_worker.finished_scan.connect(self.on_live_scan_finished)
        self.scan_worker.start()

    def on_sort_requested(self, sort_key):
        """Triggered when a user clicks any of the 4 Hero Ribbon telemetry tiles."""
        idx = self.filter_bar.sort_combo.findData(sort_key)
        if idx >= 0:
            if self.filter_bar.sort_combo.currentIndex() == idx:
                self.refresh_fixtures()
            else:
                self.filter_bar.sort_combo.setCurrentIndex(idx)
        else:
            self.filter_bar.current_sort = sort_key
            self.refresh_fixtures()

    def on_live_trip_updated(self, trip_id, pricing):
        """Smoothly updates cards across views without rebuilding the entire UI."""
        try:
            self.fixtures_view.update_card_pricing(trip_id, pricing)
            self.watchlist_view.update_card_pricing(trip_id, pricing)

            # Update hero ribbon telemetry in real time as fresh prices arrive
            filtered = [x for x in self.items if self.filter_bar.matches(x)]
            self.fixtures_view.hero_ribbon.update_metrics(filtered, self.pricing_engine, current_sort=self.filter_bar.current_sort)

            if self.current_dossier_item and self.current_dossier_item.get("id") == trip_id:
                self.dossier_view.pricing = pricing
                if hasattr(self.dossier_view, "active_extension_opt") and self.dossier_view.active_extension_opt:
                    self.dossier_view.set_flight_schedule(self.dossier_view.active_extension_opt)
        except Exception as e:
            print("Safe handle on_live_trip_updated:", e)

    def on_live_scan_finished(self, updated_count):
        """Called when background flight scan completes."""
        if updated_count > 0:
            filtered = [x for x in self.items if self.filter_bar.matches(x)]
            self.fixtures_view.hero_ribbon.update_metrics(filtered, self.pricing_engine, current_sort=self.filter_bar.current_sort)

    def closeEvent(self, event):
        if hasattr(self, "scan_worker") and self.scan_worker and self.scan_worker.isRunning():
            self.scan_worker.stop()
            self.scan_worker.wait(200)
        if hasattr(self, "map_view") and hasattr(self.map_view, "map_widget"):
            mw = self.map_view.map_widget
            if hasattr(mw, "queue_worker") and mw.queue_worker and mw.queue_worker.isRunning():
                mw.queue_worker.stop()
                mw.queue_worker.wait(200)
        event.accept()
        from PyQt6.QtWidgets import QApplication
        app = QApplication.instance()
        if app:
            app.quit()
        super().closeEvent(event)
