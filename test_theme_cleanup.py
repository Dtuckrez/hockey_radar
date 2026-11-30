# -*- coding: utf-8 -*-
"""Verification test suite for UI Clean Up and Full Theme Consistency."""
import os
import sys

# Force offscreen for headless CI/testing
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication
from ui.app_window import AppWindow
from ui.theme import DARK_THEME, LIGHT_THEME
from ui.dialogs.filters_dialog import FiltersDialog
from ui.dialogs.country_flights_dialog import CountryFlightsDialog
from ui.dialogs.price_sources_dialog import FlightPriceSourcesDialog
from ui.dialogs.flight_matrix_dialog import FlightMatrixDialog
from ui.dialogs.budget_dialog import BudgetCustomizerDialog
from ui.dialogs.checkin_dialog import CheckInDialog
from settings_dialog import SettingsDialog

def run_tests():
    app = QApplication.instance() or QApplication(sys.argv)
    window = AppWindow()
    window.show()

    print("[1/5] Verifying Initial Dark Theme state...")
    assert window.is_dark is True
    assert window.map_view.map_widget.is_dark is True
    assert window.map_view.deals_view.is_dark is True
    assert window.top_nav.theme_btn.text() == "☀️"
    assert app.styleSheet() == DARK_THEME
    print("      Initial Dark Theme verified.")

    print("[2/5] Toggling to Light Theme...")
    window.on_theme_toggled()
    assert window.is_dark is False
    assert window.map_view.map_widget.is_dark is False
    assert window.map_view.deals_view.is_dark is False
    assert window.top_nav.theme_btn.text() == "🌙"
    assert app.styleSheet() == LIGHT_THEME
    assert window.styleSheet() == LIGHT_THEME

    # Verify deals view elements in light theme
    sample_deal = {
        "city": "Madrid",
        "gateway": "MAD",
        "price_gbp": 48,
        "is_hockey": False,
        "is_direct": True,
        "is_live": True,
        "airlines": "Ryanair / Iberia"
    }
    window.map_view.deals_view.add_or_update_country("Spain", "found", sample_deal)
    if "Spain" in window.map_view.deals_view.cards_by_country:
        spain_card = window.map_view.deals_view.cards_by_country["Spain"]
        assert spain_card.is_dark is False
    print("      Light Theme toggling and component propagation verified.")

    print("[3/5] Testing Dialogs in Light Mode...")
    item = window.items[0]
    pricing = window.pricing_engine.get_trip_pricing(item)

    dlg_settings = SettingsDialog(window.pricing_engine, window)
    assert dlg_settings is not None
    dlg_settings.close()

    dlg_matrix = FlightMatrixDialog(item, window.pricing_engine, window)
    assert dlg_matrix is not None
    dlg_matrix.close()

    dlg_budget = BudgetCustomizerDialog(item, pricing, window.pricing_engine, window)
    assert dlg_budget is not None
    dlg_budget.close()

    dlg_filters = FiltersDialog(window.filter_bar, window.pricing_engine, window)
    assert dlg_filters is not None
    dlg_filters.close()

    dlg_country = CountryFlightsDialog("Germany", window.pricing_engine, window.items, is_dark=window.is_dark, parent=window)
    assert dlg_country.is_dark is False
    dlg_country.close()

    dlg_sources = FlightPriceSourcesDialog(
        origin="BRS", gateway="BER", country_name="Germany", city_name="Berlin",
        price_gbp=140, pricing_engine=window.pricing_engine, is_dark=window.is_dark, parent=window
    )
    assert dlg_sources.is_dark is False
    dlg_sources.close()

    dlg_checkin = CheckInDialog(item, window.passport, window)
    assert dlg_checkin is not None
    dlg_checkin.close()
    print("      All dialogs instantiated cleanly in Light Mode.")

    print("[4/5] Toggling back to Dark Theme...")
    window.on_theme_toggled()
    assert window.is_dark is True
    assert window.map_view.map_widget.is_dark is True
    assert window.map_view.deals_view.is_dark is True
    assert window.top_nav.theme_btn.text() == "☀️"
    assert app.styleSheet() == DARK_THEME
    assert window.styleSheet() == DARK_THEME
    if "Spain" in window.map_view.deals_view.cards_by_country:
        spain_card = window.map_view.deals_view.cards_by_country["Spain"]
        assert spain_card.is_dark is True
    print("      Dark Theme restoration verified.")

    print("[5/5] Testing View Switching across tabs...")
    for idx in range(5):
        window.top_nav.select_tab(idx)
        assert window.stack.currentIndex() == idx
    print("      All navigation tabs render cleanly.")

    print("\n=======================================================")
    print("ALL UI CLEAN UP & THEME CONSISTENCY TESTS PASSED (5/5)!")
    print("=======================================================")

if __name__ == "__main__":
    run_tests()

