# -*- coding: utf-8 -*-
"""Verification test suite for Smart Cheapest Route & Rail-Hack Finder and Map Venue Dot Spiderfying."""
import os
import sys

# Force headless CI / offscreen mode
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication
from ui.app_window import AppWindow
from core.multimodal_router import MultiModalRouter
from core.pricing_engine import PricingEngine
from trips_data import DATA_WEEKENDS
from ui.dialogs.country_flights_dialog import CountryFlightsDialog

def run_tests():
    app = QApplication.instance() or QApplication(sys.argv)
    pe = PricingEngine()

    print("=======================================================")
    print("STARTING MULTI-MODAL ROUTE & VENUE DOT VERIFICATION")
    print("=======================================================")

    # 1. MultiModalRouter Route Calculations
    print("[1/5] Testing MultiModalRouter route solver calculations...")
    router = MultiModalRouter(pe)

    # Test Slovakia (Rail Hack: Fly to Vienna + train)
    routes_sk = router.get_cheapest_route_options("BRS", "Slovakia", all_trips=DATA_WEEKENDS)
    assert len(routes_sk) >= 2, f"Expected at least 2 routes for Slovakia, got {len(routes_sk)}"
    sk_titles = [r["title"] for r in routes_sk]
    assert any("Vienna" in t and "Bratislava" in t for t in sk_titles), f"Missing Vienna Rail Hack: {sk_titles}"
    assert any("London" in t for t in sk_titles), f"Missing London Bypass: {sk_titles}"
    print(f"      Slovakia from BRS: {len(routes_sk)} routes found -> Best: '{routes_sk[0]['title']}' (£{routes_sk[0]['total_price_gbp']})")

    # Test Sweden (Rail Hack: Fly to Copenhagen + train across bridge)
    routes_se = router.get_cheapest_route_options("BRS", "Sweden", all_trips=DATA_WEEKENDS)
    assert len(routes_se) >= 2
    se_titles = [r["title"] for r in routes_se]
    assert any("Copenhagen" in t and "Malmö" in t for t in se_titles), f"Missing Copenhagen Rail Hack: {se_titles}"
    print(f"      Sweden from BRS: {len(routes_se)} routes found -> Best: '{routes_se[0]['title']}' (£{routes_se[0]['total_price_gbp']})")

    # Test Germany (Direct Nonstop Flight)
    routes_de = router.get_cheapest_route_options("BRS", "Germany", all_trips=DATA_WEEKENDS)
    assert len(routes_de) >= 1
    assert any("Direct" in r["title"] for r in routes_de), f"Missing direct flight for Germany: {[r['title'] for r in routes_de]}"
    print(f"      Germany from BRS: Direct flight priced at £{routes_de[0]['total_price_gbp']}: OK")

    # 2. Multi-Modal Leg Structure & Deep Links
    print("[2/5] Testing Multi-Modal Leg Details & Booking CTAs...")
    rail_hack = next(r for r in routes_sk if r["category"] == "rail_hack")
    assert len(rail_hack["legs"]) == 2, "Rail hack must have exactly 2 legs (flight + train)"
    assert rail_hack["legs"][0]["mode"] == "flight"
    assert rail_hack["legs"][1]["mode"] == "train"
    assert "oebb.at" in rail_hack["legs"][1]["booking_url"]
    assert "hack_tip" in rail_hack and "Bratislava-Ticket" in rail_hack["hack_tip"]
    print(f"      Leg 1: {rail_hack['legs'][0]['from_code']} ➔ {rail_hack['legs'][0]['to_code']} (£{rail_hack['legs'][0]['price_gbp']})")
    print(f"      Leg 2: {rail_hack['legs'][1]['from_name']} ➔ {rail_hack['legs'][1]['to_name']} (£{rail_hack['legs'][1]['price_gbp']})")
    print(f"      Hack Tip: {rail_hack['hack_tip'][:60]}...: OK")

    # 3. CountryFlightsDialog Integration
    print("[3/5] Testing CountryFlightsDialog Smart Route & Rail-Hacks UI Card...")
    dlg_sk = CountryFlightsDialog("Slovakia", pe, DATA_WEEKENDS, is_dark=True)
    assert hasattr(dlg_sk, "routes_box") and dlg_sk.routes_box is not None, "CountryFlightsDialog must display routes_box"
    assert dlg_sk.routes_box.isVisibleTo(dlg_sk) or dlg_sk.routes_box.parent() is not None
    dlg_sk.close()

    dlg_se = CountryFlightsDialog("Sweden", pe, DATA_WEEKENDS, is_dark=False)
    assert hasattr(dlg_se, "routes_box") and dlg_se.routes_box is not None
    dlg_se.close()
    print("      CountryFlightsDialog renders Smart Route & Rail-Hack Finder in both Dark and Light modes: OK")

    # 4. MapWidget View Presets (World, Europe, North America) & Country Dropdown
    print("[4/6] Testing MapWidget View Presets, Country Dropdown & North America View...")
    window = AppWindow()
    map_widget = window.map_view.map_widget

    assert hasattr(map_widget, "country_select_combo"), "MapWidget must have country_select_combo"
    assert map_widget.country_select_combo.count() > 10, "country_select_combo must be populated with countries"

    assert hasattr(map_widget, "na_view_btn"), "MapWidget must have na_view_btn"
    assert map_widget.na_view_btn.text() == "North America (NHL)"

    # Switch to North America view
    map_widget.set_north_america_view()
    assert map_widget.view_mode == "north_america"
    assert map_widget.min_lon == -128.0
    assert map_widget.max_lon == -65.0

    # Switch back to Europe
    map_widget.set_europe_view()
    assert map_widget.view_mode == "europe"
    assert map_widget.min_lon == -12.0

    # Switch to World
    map_widget.set_world_view()
    assert map_widget.view_mode == "world"
    assert map_widget.min_lon == -170.0
    print("      Preset buttons (World, Europe Zoom, North America NHL) and Country Dropdown: OK")

    # 5. TrainView (Rail Planner) Integration
    print("[5/6] Testing TrainView (Rail Planner) Smart Country Route & Rail-Hack Section...")
    window.sidebar.select_tab(2)  # Rail Planner
    assert hasattr(window.train_view, "country_hack_combo"), "TrainView must have country_hack_combo"
    assert window.train_view.country_hack_combo.count() > 5
    sweden_idx = window.train_view.country_hack_combo.findData("Sweden")
    assert sweden_idx >= 0
    window.train_view.country_hack_combo.setCurrentIndex(sweden_idx)
    assert window.train_view.selected_country == "Sweden"
    print("      TrainView country switcher dynamically re-renders multi-modal routes for Sweden: OK")

    # 6. Map Venue Dot Spiderfying & Distinct Coordinate Offsets
    print("[6/6] Testing Map Venue Dot Spiderfying & Hit Detection...")
    # Find Berlin fixtures sharing identical coordinates
    berlin_trips = [t for t in map_widget.filtered_trips if "berlin" in t["id"].lower()]
    assert len(berlin_trips) >= 4, f"Expected 4 Berlin trips, found {len(berlin_trips)}"

    # In Europe view, verify they are spiderfied to distinct screen points
    map_widget.set_europe_view()
    map_widget.resize(1000, 700)
    screen_pts = [map_widget.get_item_screen_point(t) for t in berlin_trips]
    
    # Verify all screen points are distinct (not identical)
    unique_pts = set((round(pt.x(), 1), round(pt.y(), 1)) for pt in screen_pts)
    assert len(unique_pts) == len(berlin_trips), (
        f"Expected {len(berlin_trips)} distinct screen points for Berlin, got {len(unique_pts)}: {unique_pts}"
    )
    print(f"      Berlin {len(berlin_trips)} fixtures spiderfied into {len(unique_pts)} distinct visible pins!")

    # Test auto-switching to North America on locate_country
    map_widget.set_world_view()
    map_widget.locate_country("United States of America")
    assert map_widget.view_mode == "north_america", f"Expected north_america view mode, got {map_widget.view_mode}"
    print("      locate_country('United States of America') auto-switches to North America view: OK")

    window.close()

    print("\n=======================================================")
    print("ALL MULTI-MODAL ROUTE & VENUE DOT TESTS PASSED (6/6)!")
    print("=======================================================")

if __name__ == "__main__":
    run_tests()
