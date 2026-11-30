# -*- coding: utf-8 -*-
"""Comprehensive verification test suite for Country Hopper multi-leg tour planner."""

import os
import sys

# Set offscreen for headless verification
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication
app = QApplication.instance() or QApplication(sys.argv)

from core.pricing_engine import PricingEngine
from core.trips_data import DATA_WEEKENDS
from core.country_hopper_engine import CountryHopperEngine, CountryHopperTour, HOPPER_ROUTES
from ui.app_window import AppWindow

def test_country_hopper_engine():
    print("[1/5] Testing CountryHopperEngine and Multi-Leg Routing...")
    pricing = PricingEngine()
    engine = CountryHopperEngine(pricing, DATA_WEEKENDS)

    # 1. Test routes out of UK
    uk_hops = engine.get_available_onward_hops("United Kingdom", "2026-11-20")
    assert len(uk_hops) >= 8, f"Expected >= 8 hops from UK, found {len(uk_hops)}"
    dest_names = [h["to_country"] for h in uk_hops]
    assert "Germany" in dest_names
    assert "Czechia" in dest_names
    assert "France" in dest_names
    print(f"      Found {len(uk_hops)} onward destinations from UK: OK")

    # 2. Test routes out of Germany
    de_hops = engine.get_available_onward_hops("Germany", "2026-11-22")
    de_dests = [h["to_country"] for h in de_hops]
    assert "Czechia" in de_dests
    assert "Austria" in de_dests
    assert "Switzerland" in de_dests
    assert any(h["mode"] == "train" for h in de_hops)
    print(f"      Found {len(de_hops)} onward destinations from Germany (EuroCity & ICE rail): OK")

    # 3. Test Tour Construction (UK -> Germany -> Czechia -> Austria -> Return)
    tour = CountryHopperTour("United Kingdom", start_date="2026-11-20", engine=engine)

    # Add Country 2: Germany (Berlin)
    hop_de = next(h for h in uk_hops if h["to_country"] == "Germany")
    tour.add_leg(hop_de, leave_date_str="2026-11-22")
    assert len(tour.legs) == 1
    assert tour.legs[0]["to_country"] == "Germany"
    assert tour.legs[0]["depart_date"] == "2026-11-20"
    assert tour.legs[0]["leave_date"] == "2026-11-22"
    print("      Step 1 ➔ Step 2: UK to Germany (Berlin) added: OK")

    # Add Country 3: Czechia (Prague) from Germany
    cz_hops = engine.get_available_onward_hops("Germany", "2026-11-22")
    hop_cz = next(h for h in cz_hops if h["to_country"] == "Czechia")
    tour.add_leg(hop_cz, leave_date_str="2026-11-24")
    assert len(tour.legs) == 2
    assert tour.legs[1]["to_country"] == "Czechia"
    assert tour.legs[1]["depart_date"] == "2026-11-22"
    assert tour.legs[1]["leave_date"] == "2026-11-24"
    assert tour.legs[1]["mode"] == "train"
    print("      Step 2 ➔ Step 3: Germany to Czechia (Prague EuroCity) added: OK")

    # Add Country 4: Austria (Vienna) from Czechia
    at_hops = engine.get_available_onward_hops("Czechia", "2026-11-24")
    hop_at = next(h for h in at_hops if h["to_country"] == "Austria")
    tour.add_leg(hop_at, leave_date_str="2026-11-26")
    assert len(tour.legs) == 3
    assert tour.legs[2]["to_country"] == "Austria"
    print("      Step 3 ➔ Step 4: Czechia to Austria (Vienna Railjet) added: OK")

    # Loop back home
    tour.close_loop()
    assert tour.is_loop_closed is True
    assert tour.return_leg is not None
    assert tour.return_leg["to_country"] == "United Kingdom"
    print(f"      Loop closed: Return flight back to UK (£{tour.return_leg['price_gbp']}): OK")

    # Metrics
    assert tour.total_countries_count() == 4 # UK, Germany, Czechia, Austria
    assert tour.total_cost_gbp() > 0
    assert tour.total_nights() == 6
    print(f"      Tour Metrics: 4 Countries, {tour.total_nights()} Nights, Total Cost: £{tour.total_cost_gbp()}: OK")

    # Markdown itinerary export
    md = tour.export_itinerary_markdown()
    assert "# 🧳 European Country Hopper Tour Itinerary" in md
    assert "Germany" in md
    assert "Czechia" in md
    assert "Austria" in md
    print("      Markdown export with leg deep links: OK")

def test_matching_hockey_fixtures():
    print("[2/5] Testing Matchday Fixture Matching for Country Stays...")
    pricing = PricingEngine()
    engine = CountryHopperEngine(pricing, DATA_WEEKENDS)

    # Germany fixtures Nov 20-22, 2026
    de_fixtures = engine.get_matching_fixtures("Germany", "2026-11-20", "2026-11-22")
    assert len(de_fixtures) > 0, "Expected live fixtures in Germany for Nov 20-22"
    print(f"      Discovered {len(de_fixtures)} matching matchday packages in Germany: OK")

    # Czechia fixtures Nov 27-29, 2026
    cz_fixtures = engine.get_matching_fixtures("Czechia", "2026-11-27", "2026-11-29")
    assert len(cz_fixtures) > 0, "Expected live fixtures in Czechia"
    print(f"      Discovered {len(cz_fixtures)} matching matchday packages in Czechia: OK")

def test_full_app_integration():
    print("[3/5] Testing AppWindow and TopNav Country Hopper Tab Integration...")
    window = AppWindow()
    window.show()
    app.processEvents()

    # Tab 6 is Country Hopper
    assert hasattr(window, "hopper_view")
    assert window.stack.count() >= 7

    # Select tab 6
    window.top_nav.select_tab(6)
    app.processEvents()
    assert window.stack.currentIndex() == 6
    assert window.filter_bar.isHidden()
    print("      Switching to Tab 6 (🧳 Country Hopper): OK (FilterBar hidden)")

    # Verify UI elements in hopper view
    hv = window.hopper_view
    assert hv.title_lbl.text() != ""
    assert hv.badge_cost.text() != ""
    assert hv.badge_countries.text() != ""
    assert hv.badge_nights.text() != ""
    assert hv.splitter.count() == 2
    print("      CountryHopperView layout (Splitter, Timeline & Onward Hops): OK")

    # Test adding a hop via UI
    hops = hv.engine.get_available_onward_hops(hv.tour.start_country, hv.tour.start_date)
    assert len(hops) > 0
    hv.on_add_hop(hops[0])
    app.processEvents()
    assert len(hv.tour.legs) == 1
    print(f"      UI on_add_hop added {hv.tour.legs[0]['to_country']}: OK")

    # Test toggling loop
    hv.toggle_loop()
    assert hv.tour.is_loop_closed is True
    assert hv.tour.return_leg is not None
    print("      UI toggle_loop closed loop with UK return leg: OK")

    # Test removing leg
    hv.on_remove_leg(0)
    assert len(hv.tour.legs) == 0
    print("      UI on_remove_leg cleanly removed leg: OK")

    window.close()

def test_preset_tours_loading():
    print("[4/5] Testing Preset Tour Blueprints...")
    window = AppWindow()
    hv = window.hopper_view

    # Load 'golden_triangle' preset
    idx = hv.preset_combo.findData("golden_triangle")
    assert idx >= 0
    hv.preset_combo.setCurrentIndex(idx)
    app.processEvents()

    assert len(hv.tour.legs) == 3
    assert hv.tour.legs[0]["to_country"] == "Germany"
    assert hv.tour.legs[1]["to_country"] == "Czechia"
    assert hv.tour.legs[2]["to_country"] == "Austria"
    assert hv.tour.is_loop_closed is True
    print("      Preset 'Central European Golden Triangle' loaded successfully (3 Countries + Loop): OK")

    # Load 'rhine_lowlands' preset
    idx_rl = hv.preset_combo.findData("rhine_lowlands")
    assert idx_rl >= 0
    hv.preset_combo.setCurrentIndex(idx_rl)
    app.processEvents()

    assert len(hv.tour.legs) == 3
    assert hv.tour.legs[0]["to_country"] == "Netherlands"
    assert hv.tour.legs[1]["to_country"] == "Germany"
    assert hv.tour.legs[2]["to_country"] == "Belgium"
    print("      Preset 'The Lowlands & Rhine Rail Corridor' loaded successfully: OK")

    window.close()

def test_theme_and_origin_switching():
    print("[5/5] Testing Theme and Origin Propagation to Country Hopper...")
    window = AppWindow()
    window.top_nav.select_tab(6)
    app.processEvents()

    # Toggle to Light Theme
    window.on_theme_toggled()
    assert window.hopper_view.is_dark is False
    print("      Toggled to Light Theme: OK")

    # Toggle back to Dark Theme
    window.on_theme_toggled()
    assert window.hopper_view.is_dark is True
    print("      Restored Dark Theme: OK")

    # Switch Origin Airport to BRS
    window.on_origin_changed("BRS")
    assert window.hopper_view.current_origin == "BRS"
    assert window.hopper_view.tour.home_airport == "BRS"
    print("      Origin Airport propagation (BRS): OK")

    window.close()

if __name__ == "__main__":
    print("=======================================================")
    print("STARTING COUNTRY HOPPER VERIFICATION SUITE")
    print("=======================================================")
    test_country_hopper_engine()
    test_matching_hockey_fixtures()
    test_full_app_integration()
    test_preset_tours_loading()
    test_theme_and_origin_switching()
    print("\n=======================================================")
    print("ALL 5 COUNTRY HOPPER TEST SUITES PASSED SUCCESSFULLY!")
    print("=======================================================")
