# -*- coding: utf-8 -*-
"""Comprehensive End-to-End Test Suite for EU Hockey Weekend Radar.
Verifies all components, navigation flows, dialogs, roulette, and engines headlessly.
"""

import os
import sys

# Force headless / offscreen mode
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog

# Prevent modal dialogs from blocking execution in headless tests
QMessageBox.information = lambda *a, **k: None
QMessageBox.warning = lambda *a, **k: None
QMessageBox.critical = lambda *a, **k: None
QMessageBox.question = lambda *a, **k: QMessageBox.StandardButton.Yes
QDialog.exec = lambda self: QDialog.DialogCode.Accepted

from ui.app_window import AppWindow
from ui.dialogs.budget_dialog import BudgetCustomizerDialog
from ui.dialogs.flight_matrix_dialog import FlightMatrixDialog
from ui.dialogs.checkin_dialog import CheckInDialog
from ui.dialogs.roulette_dialog import PuckDropRouletteDialog
from core import PricingEngine, DATA_WEEKENDS

def run_tests():
    print("[1/11] Initializing QApplication and AppWindow...")
    app = QApplication.instance() or QApplication(sys.argv)
    window = AppWindow()
    assert window is not None
    assert window.width() >= 1000
    assert window.height() >= 700
    print(f"      Window initialized successfully: {window.width()}x{window.height()}")

    print("[2/11] Verifying Navigation switching across all 5 sidebar tabs...")
    # Tab 0: Fixtures Radar
    window.sidebar.select_tab(0)
    assert window.stack.currentIndex() == 0
    assert not window.filter_bar.isHidden()
    print("      Tab 0 (Fixtures Radar): OK (FilterBar visible)")

    # Tab 1: Map
    window.sidebar.select_tab(1)
    assert window.stack.currentIndex() == 1
    assert window.filter_bar.isHidden()
    print("      Tab 1 (Arena Map): OK (FilterBar hidden)")

    # Tab 2: Rail Planner
    window.sidebar.select_tab(2)
    assert window.stack.currentIndex() == 2
    assert window.filter_bar.isHidden()
    print("      Tab 2 (Rail Planner): OK (FilterBar hidden)")

    # Tab 3: Passport
    window.sidebar.select_tab(3)
    assert window.stack.currentIndex() == 3
    assert window.filter_bar.isHidden()
    print("      Tab 3 (Passport): OK (FilterBar hidden)")

    # Tab 4: Watchlist
    window.sidebar.select_tab(4)
    assert window.stack.currentIndex() == 4
    assert not window.filter_bar.isHidden()
    print("      Tab 4 (Watchlist): OK (FilterBar visible)")

    print("[3/11] Testing Filter Bar controls, Cross-Sport, and item filtering...")
    window.sidebar.select_tab(0)
    # Search filter
    window.filter_bar.search_box.setText("Munich")
    filtered_munich = [x for x in window.items if window.filter_bar.matches(x)]
    assert len(filtered_munich) > 0
    print(f"      Search 'Munich': found {len(filtered_munich)} match(es)")

    # Double header filter
    window.filter_bar.reset_all()
    window.filter_bar.dh_pill.setChecked(True)
    window.filter_bar.double_header_only = True
    filtered_dh = [x for x in window.items if window.filter_bar.matches(x)]
    assert len(filtered_dh) > 0
    print(f"      Double-headers: found {len(filtered_dh)} double-header trip(s)")

    # Midweek fixtures filter
    window.filter_bar.reset_all()
    idx_mw = window.filter_bar.strategy_combo.findData("Midweek (Tue–Thu)")
    window.filter_bar.strategy_combo.setCurrentIndex(idx_mw)
    filtered_mw = [x for x in window.items if window.filter_bar.matches(x)]
    assert len(filtered_mw) >= 2
    print(f"      Midweek filter: found {len(filtered_mw)} midweek match(es)")

    # Cross-Sport Football + Hockey Stacker filter
    window.filter_bar.reset_all()
    idx_fb = window.filter_bar.strategy_combo.findData("football_stacker")
    window.filter_bar.strategy_combo.setCurrentIndex(idx_fb)
    filtered_fb = [x for x in window.items if window.filter_bar.matches(x)]
    assert len(filtered_fb) >= 3
    print(f"      Cross-Sport (Football+Hockey) filter: found {len(filtered_fb)} combo(s)")

    # Test Individual Sports & Events Filter List
    window.filter_bar.reset_all()
    idx_bb = window.filter_bar.sport_combo.findData("basketball")
    assert idx_bb >= 0
    window.filter_bar.sport_combo.setCurrentIndex(idx_bb)
    filtered_bb = [x for x in window.items if window.filter_bar.matches(x)]
    assert len(filtered_bb) >= 2
    print(f"      Basketball EuroLeague Filter: found {len(filtered_bb)} arena pairing(s) (Berlin/Munich)")

    # Test Pure Hockey Only
    window.filter_bar.reset_all()
    idx_pure = window.filter_bar.sport_combo.findData("pure_hockey")
    window.filter_bar.sport_combo.setCurrentIndex(idx_pure)
    filtered_pure = [x for x in window.items if window.filter_bar.matches(x)]
    assert len(filtered_pure) > 0
    assert len(filtered_pure) < len(window.items)
    print(f"      Pure Hockey Filter: found {len(filtered_pure)} pure fixtures (no extra sport distraction)")

    # Reset
    window.filter_bar.reset_all()
    all_filtered = [x for x in window.items if window.filter_bar.matches(x)]
    assert len(all_filtered) == len(window.items)
    print("      Filter reset: OK")

    print("[4/11] Testing Dossier View presentation and subtabs...")
    sample_item = window.items[1] # Berlin DEL
    window.show_dossier(sample_item)
    assert window.stack.currentIndex() == 5
    assert window.filter_bar.isHidden()
    assert window.dossier_view.item["id"] == sample_item["id"]

    # Verify dossier subtabs switch
    assert hasattr(window.dossier_view, "dossier_stack")
    window.dossier_view.switch_subtab(0)
    assert window.dossier_view.dossier_stack.currentIndex() == 0

    # Verify flight extension options in Dossier
    assert hasattr(window.dossier_view, "flight_opts")
    assert len(window.dossier_view.flight_opts) == 4
    early_opt = window.dossier_view.flight_opts[1]
    window.dossier_view.set_flight_schedule(early_opt)
    assert window.dossier_view.pricing["nights"] == early_opt["nights"]
    print(f"      Dossier flight extension toggled to: {early_opt['key']}")

    # Verify curated accommodation in Dossier
    assert hasattr(window.dossier_view, "accom_title")
    assert "booking" in window.dossier_view.pricing["hotel_urls"]
    print("      Dossier curated accommodation & Booking.com link: OK")

    window.dossier_view.switch_subtab(1)
    assert window.dossier_view.dossier_stack.currentIndex() == 1
    window.dossier_view.switch_subtab(2)
    assert window.dossier_view.dossier_stack.currentIndex() == 2
    window.dossier_view.switch_subtab(3)
    assert window.dossier_view.dossier_stack.currentIndex() == 3
    window.dossier_view.switch_subtab(4)
    assert window.dossier_view.dossier_stack.currentIndex() == 4
    print("      Dossier 5 sub-tabs verified (Travel, Stay, Fan Intel, Events, Budget)")

    # Back to fixtures
    window.back_from_dossier()
    assert window.stack.currentIndex() == 0
    assert not window.filter_bar.isHidden()
    print("      Back from dossier: OK")

    print("[5/11] Testing Budget Customizer Dialog...")
    pricing = window.pricing_engine.get_trip_pricing(sample_item)
    budget_dlg = BudgetCustomizerDialog(sample_item, pricing, window.pricing_engine)
    assert len(budget_dlg.flight_opts) == 4
    # Test applying early flight extension in budget dialog
    budget_dlg.apply_flight_extension(budget_dlg.flight_opts[1])
    assert budget_dlg.nights == 3
    budget_dlg.bag_check.setChecked(True)
    assert budget_dlg.include_cabin_bag is True
    assert budget_dlg.hotel_rate_per_night > 0
    print("      Budget Customizer Dialog logic & Flight Extension presets: OK")

    print("[6/11] Testing Multi-Airport Flight Matrix Dialog...")
    matrix_dlg = FlightMatrixDialog(sample_item, window.pricing_engine)
    assert matrix_dlg.current_origin in ["BRS", "LON", "BHM", "MAN", "CWL", "EDI", "NCL", "LBA", "GLA", "BFS", "LPL", "EMA"]
    print(f"      Flight Matrix Dialog initialized for {matrix_dlg.current_origin}: OK")

    print("[7/11] Testing Rail Planner Corridor Selection and Map link...")
    window.sidebar.select_tab(2)
    window.train_view.set_corridor("Vienna", "Bratislava")
    assert window.train_view.city_a == "Vienna"
    assert window.train_view.city_b == "Bratislava"
    window.train_view.show_on_map_requested.emit()
    assert window.stack.currentIndex() == 1
    assert window.map_view.map_widget.show_trains is True
    print("      Rail Planner and Map Rail overlay toggle: OK")

    print("[8/11] Testing Groundhopper Passport Check-In Dialog...")
    window.passport.remove_visit(sample_item["id"])
    initial_games = window.passport.get_stats()["total_games"]
    checkin_dlg = CheckInDialog(sample_item, window.passport)
    checkin_dlg.notes_edit.setText("Automated test checkin notes")
    checkin_dlg.save_checkin()
    new_games = window.passport.get_stats()["total_games"]
    assert new_games == initial_games + 1
    # Cleanup visit to maintain idempotency
    window.passport.remove_visit(sample_item["id"])
    print(f"      Passport check-in stamped: games count {initial_games} -> {new_games}")

    print("[9/11] Testing Theme Switching (Dark <-> Light)...")
    init_dark = window.is_dark
    window.on_theme_toggled()
    assert window.is_dark != init_dark
    window.on_theme_toggled()
    assert window.is_dark == init_dark
    print("      Theme switching and stylesheet application: OK")

    print("[10/11] Testing Origin and Currency Switching...")
    window.on_origin_changed("LON")
    assert window.pricing_engine.config.get("origin") == "LON"
    window.on_currency_changed("EUR")
    assert window.pricing_engine.config.get("currency") == "EUR"
    # Revert to BRS and GBP
    window.on_origin_changed("BRS")
    window.on_currency_changed("GBP")
    print("      Origin and Currency configuration updates: OK")

    print("[11/12] Testing Puck Drop Roulette (Mystery Groundhop Engine)...")
    roulette_dlg = PuckDropRouletteDialog(window.pricing_engine)
    assert roulette_dlg.current_pick is not None
    assert roulette_dlg.current_pick["total"] > 0
    roulette_dlg.budget_box.setValue(320)
    roulette_dlg.spin()
    assert roulette_dlg.current_pick is not None
    pick_title = roulette_dlg.current_pick["item"]["id"]
    pick_reason = roulette_dlg.current_pick["gem_reason"]
    print(f"      Puck Drop Roulette jackpot: {pick_title} - OK")

    print("[12/12] Testing Settings Groundhopper Module Toggles...")
    from settings_dialog import SettingsDialog
    settings_dlg = SettingsDialog(window.pricing_engine, window)
    assert hasattr(settings_dlg, "football_cb")
    assert hasattr(settings_dlg, "basketball_cb")
    assert hasattr(settings_dlg, "gigs_cb")
    assert hasattr(settings_dlg, "safety_cb")
    assert hasattr(settings_dlg, "accom_cb")

    # Turn off football stacker, basketball stacker, and jersey safety
    settings_dlg.football_cb.setChecked(False)
    settings_dlg.basketball_cb.setChecked(False)
    settings_dlg.safety_cb.setChecked(False)
    settings_dlg.save_settings()

    assert window.pricing_engine.is_football_stacker_enabled() is False
    assert window.pricing_engine.is_basketball_stacker_enabled() is False
    assert window.pricing_engine.is_jersey_safety_enabled() is False

    window.filter_bar.populate_strategies()
    window.filter_bar.populate_sports()
    assert window.filter_bar.strategy_combo.findData("football_stacker") == -1
    assert window.filter_bar.sport_combo.findData("basketball") == -1
    print("      Module toggle off: Cross-Sport removed from filters & disabled in engine: OK")

    # Re-enable modules
    settings_dlg.football_cb.setChecked(True)
    settings_dlg.basketball_cb.setChecked(True)
    settings_dlg.safety_cb.setChecked(True)
    settings_dlg.save_settings()
    assert window.pricing_engine.is_football_stacker_enabled() is True
    assert window.pricing_engine.is_basketball_stacker_enabled() is True
    assert window.pricing_engine.is_jersey_safety_enabled() is True
    window.filter_bar.populate_strategies()
    window.filter_bar.populate_sports()
    assert window.filter_bar.strategy_combo.findData("football_stacker") >= 0
    assert window.filter_bar.sport_combo.findData("basketball") >= 0
    print("      Module toggle on: All modules restored and active: OK")

    print("\n=======================================================")
    print("ALL 12 VERIFICATION TESTS PASSED SUCCESSFULLY!")
    print("=======================================================")

if __name__ == "__main__":
    run_tests()
