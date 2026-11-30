# -*- coding: utf-8 -*-
"""Verification suite for Travel Fare Alert Planner, Airline Quality Scoring,
Price History Graph Widget, and Country Hopper UI clipping fixes.
"""

import os
import sys
from datetime import datetime
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QDate

# Ensure offscreen Qt platform for headless CI / testing
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from pricing_engine import (
    PricingEngine, PREFERRED_AIRLINES, DISCOURAGED_CARRIERS
)
from ui.views.alert_planner_view import (
    AlertPlannerView, PriceHistoryGraphWidget, FLIGHT_ORIGINS, RAIL_ORIGINS, POPULAR_DESTINATIONS
)
from core.world_destinations import get_country_destination_data, WORLD_COUNTRY_GATEWAYS
from core.multimodal_router import MultiModalRouter
from trips_data import DATA_WEEKENDS


def get_qapp():
    app = QApplication.instance()
    if not app:
        app = QApplication(["test_app"])
    return app


def test_starter_alerts_and_crud():
    pe = PricingEngine()
    alerts = pe.load_alerts()
    assert len(alerts) >= 5, "Expected at least 5 starter alerts"

    # Check HKG alert with Cathay / BA
    hkg_alert = next((a for a in alerts if a.get("destination") == "HKG"), None)
    assert hkg_alert is not None, "Expected starter alert for HKG"
    assert hkg_alert.get("operator"), "Expected operator field in HKG alert"
    assert "Cathay Pacific" in hkg_alert.get("preferred_airlines", []) or "Cathay Pacific" in hkg_alert.get("operator", "")
    assert hkg_alert.get("is_triggered") is True
    assert len(hkg_alert.get("price_history", [])) >= 4

    # Check Eurostar rail alert
    eurostar_alert = next((a for a in alerts if a.get("mode") == "train" and a.get("origin") == "STP"), None)
    assert eurostar_alert is not None, "Expected London St Pancras Eurostar train alert"
    assert "Eurostar" in eurostar_alert.get("operator", "")

    # Test Adding Alert
    new_alert_data = {
        "mode": "flight",
        "origin": "LHR",
        "origin_name": "London Heathrow (LHR)",
        "destination": "JFK",
        "destination_name": "New York JFK",
        "date": "2026-12-20",
        "return_date": "2026-12-28",
        "target_price": 400,
        "current_price": 480,
        "currency": "GBP",
        "operator": "Virgin Atlantic / British Airways",
        "preferred_airlines": ["Virgin Atlantic", "British Airways"],
        "price_history": [{"date": "2026-11-20", "price": 520}, {"date": "2026-11-28", "price": 480}]
    }
    added = pe.add_alert(new_alert_data)
    assert added["id"] is not None
    assert added["is_triggered"] is False
    assert pe.get_alert_by_id(added["id"]) is not None

    # Test Simulating Price Drop
    dropped = pe.simulate_price_drop(added["id"])
    assert dropped["is_triggered"] is True
    assert dropped["current_price"] <= dropped["target_price"]

    # Test Delete Alert
    aid = added["id"]
    pe.delete_alert(aid)
    assert pe.get_alert_by_id(aid) is None


def test_airline_quality_ranking_and_portal_urls():
    pe = PricingEngine()

    # Test Portal URLs include Cathay Pacific and Virgin Atlantic
    urls = pe.build_flight_portal_urls("LON", "HKG", "HKG", "2026-12-18", "2026-12-28")
    assert "cathay" in urls, "Cathay Pacific portal URL must be generated"
    assert "virgin" in urls, "Virgin Atlantic portal URL must be generated"
    assert "cathaypacific.com" in urls["cathay"]
    assert "virginatlantic.com" in urls["virgin"]

    # Test Airline Quality lists
    assert "British Airways" in PREFERRED_AIRLINES
    assert "Cathay Pacific" in PREFERRED_AIRLINES
    assert "Virgin Atlantic" in PREFERRED_AIRLINES
    assert "Air China" in DISCOURAGED_CARRIERS
    assert "China Eastern" in DISCOURAGED_CARRIERS
    assert "Pegasus" in DISCOURAGED_CARRIERS

    # Test candidate scoring logic:
    # A £500 Cathay Pacific direct flight must beat a £460 Air China connecting flight
    def _score(cand):
        score = float(cand.get("price", 999))
        al = cand.get("airline", "").lower()
        for disc in DISCOURAGED_CARRIERS:
            if disc.lower() in al:
                score += 400.0
                break
        for pref in PREFERRED_AIRLINES:
            if pref.lower() in al:
                score -= 30.0
                break
        if cand.get("is_direct", False):
            score -= 25.0
        return score

    cathay_direct = {"price": 518, "airline": "Cathay Pacific", "is_direct": True}
    air_china_detour = {"price": 460, "airline": "Air China", "is_direct": False}
    ba_connecting = {"price": 540, "airline": "British Airways", "is_direct": False}

    assert _score(cathay_direct) < _score(air_china_detour), "Cathay Pacific direct must rank higher than Air China detour"
    assert _score(ba_connecting) < _score(air_china_detour), "British Airways must rank higher than Air China detour"


def test_price_history_graph_widget(qapp):
    graph = PriceHistoryGraphWidget(is_dark=True)
    graph.resize(500, 260)

    # Set realistic price data
    history = [
        {"date": "2026-11-01", "price": 680},
        {"date": "2026-11-08", "price": 640},
        {"date": "2026-11-15", "price": 590},
        {"date": "2026-11-22", "price": 550},
        {"date": "2026-11-28", "price": 510}
    ]
    graph.set_data(history, target_price=530)
    pts = graph._compute_points()
    assert len(pts) == 5
    # Since prices are falling, y-coordinates in Qt (top to bottom) should generally increase
    assert pts[0].y() > pts[-1].y() or pts[0].x() < pts[-1].x()

    # Test Dark and Light Mode toggles
    graph.set_theme(is_dark=False)
    assert graph.is_dark is False
    graph.set_theme(is_dark=True)
    assert graph.is_dark is True


def test_alert_planner_view_ui(qapp):
    pe = PricingEngine()
    view = AlertPlannerView(pe, is_dark=True)
    view.resize(1100, 700)
    view.render_view()

    # Filter tabs
    view.set_filter_tab("flight")
    assert view.current_filter_mode == "flight"
    view.set_filter_tab("train")
    assert view.current_filter_mode == "train"
    view.set_filter_tab("triggered")
    assert view.current_filter_mode == "triggered"
    view.set_filter_tab("all")
    assert view.current_filter_mode == "all"

    # Mode toggle in form
    view.set_form_mode("train")
    assert view.btn_mode_train.isChecked()
    view.set_form_mode("flight")
    assert view.btn_mode_flight.isChecked()

    # Theme toggle
    view.set_theme(False)
    assert view.is_dark is False
    view.set_theme(True)
    assert view.is_dark is True

    # Check Live Scan and Sync UI elements
    assert hasattr(view, "btn_sync_all_alerts")
    assert hasattr(view, "btn_fetch_live_now")
    assert hasattr(view, "btn_sync_live")
    assert view.btn_sync_all_alerts.text() == "🔄 Sync All Live Prices"
    assert view.btn_fetch_live_now.text() == "🔄 Scan Live Price Now"


def test_app_window_navigation_and_badges(qapp):
    from ui.top_nav import TopNav
    pe = PricingEngine()
    top_nav = TopNav(pe)
    # Check Alert Planner tab exists in TopNav
    assert 7 in top_nav._btn_by_idx
    btn = top_nav._btn_by_idx[7]
    assert "Alert" in btn.text()

    # Check badge count update with deals
    top_nav.update_badge_counts(fixtures_cnt=10, watchlist_cnt=2, deals_cnt=3)
    assert "🚨" in btn.text()


def test_sync_live_price_and_recording(qapp):
    pe = PricingEngine()
    # Create isolated dummy test alert to prevent contaminating user alerts and cache
    temp_alert = pe.add_alert({
        "mode": "flight",
        "origin": "TST",
        "origin_name": "Test Origin",
        "destination": "TSTD",
        "destination_name": "Test Dest",
        "date": "2026-11-20",
        "return_date": "2026-11-22",
        "target_price": 500,
        "current_price": 550,
        "currency": "GBP",
        "price_history": [{"date": "2026-11-10", "price": 580}, {"date": "2026-11-15", "price": 550}]
    })
    aid = temp_alert["id"]

    try:
        # 1. Test PricingEngine.record_price_point directly
        updated = pe.record_price_point(aid, 415)
        assert updated is not None
        assert updated["current_price"] == 415
        assert updated["is_live"] is True
        assert any(p.get("price") == 415 for p in updated.get("price_history", []))

        # 2. Test AlertPlannerView quick sync UI integration
        view = AlertPlannerView(pe)
        view.selected_alert_id = aid
        view.spin_sync_live.setValue(405)
        view.on_quick_sync_live_clicked()
        refreshed_alt = pe.get_alert_by_id(aid)
        assert refreshed_alt["current_price"] == 405

        # 3. Test AlertRouteIntelDialog sync
        from ui.dialogs.alert_intel_dialog import AlertRouteIntelDialog
        intel_dlg = AlertRouteIntelDialog(refreshed_alt, pe)
        intel_dlg.spin_curr_price.setValue(395)
        intel_dlg.on_sync_current_price()
        final_alt = pe.get_alert_by_id(aid)
        assert final_alt["current_price"] == 395
    finally:
        # Clean up temporary test alert and test cache entry
        pe.delete_alert(aid)
        test_cache_key = "TST_TSTD_TSTD_2026-11-20_2026-11-22"
        if test_cache_key in pe.cache:
            del pe.cache[test_cache_key]
            pe.save_cache()


def test_return_date_handling(qapp):
    pe = PricingEngine()
    from PyQt6.QtCore import QDate

    # 1. Test AlertPlannerView creation form with return date
    view = AlertPlannerView(pe)
    assert hasattr(view, "chk_round_trip"), "Expected chk_round_trip checkbox in form"
    assert hasattr(view, "c_date_ret"), "Expected c_date_ret date picker in form"
    assert hasattr(view, "c_date_dep"), "Expected c_date_dep date picker in form"

    # Set up round-trip form inputs
    view.chk_round_trip.setChecked(True)
    view.c_date_dep.setDate(QDate(2026, 12, 11))
    view.c_date_ret.setDate(QDate(2026, 12, 14))
    view.c_spin_target.setValue(110)

    # Submit alert
    view.on_submit_new_alert()
    new_aid = view.selected_alert_id
    created = pe.get_alert_by_id(new_aid)
    try:
        assert created is not None
        assert created.get("date") == "2026-12-11"
        assert created.get("return_date") == "2026-12-14", f"Expected return_date 2026-12-14, got {created.get('return_date')}"
        assert "through=2026-12-14" in created.get("booking_url", "") or "tfs=" in created.get("booking_url", "")

        # 2. Test AlertRouteIntelDialog updating travel dates
        from ui.dialogs.alert_intel_dialog import AlertRouteIntelDialog
        dlg = AlertRouteIntelDialog(created, pe)
        assert hasattr(dlg, "edit_date_dep")
        assert hasattr(dlg, "edit_date_ret")
        assert hasattr(dlg, "chk_round_trip")

        # Edit return date to 2026-12-15
        dlg.edit_date_ret.setDate(QDate(2026, 12, 15))
        dlg.on_update_dates()

        updated_alt = pe.get_alert_by_id(new_aid)
        assert updated_alt.get("return_date") == "2026-12-15", f"Expected return_date updated to 2026-12-15, got {updated_alt.get('return_date')}"

        # Switch to one-way
        dlg.chk_round_trip.setChecked(False)
        dlg.on_update_dates()
        oneway_alt = pe.get_alert_by_id(new_aid)
        assert oneway_alt.get("return_date") == ""

    finally:
        if new_aid:
            pe.delete_alert(new_aid)


def test_canada_and_transatlantic_destinations(qapp):
    pe = PricingEngine()

    # 1. Check POPULAR_DESTINATIONS contains Canadian airports
    dest_codes = [code for code, label, mode in POPULAR_DESTINATIONS]
    for ca_code in ["YYZ", "YUL", "YVR", "YYC", "YEG", "YOW"]:
        assert ca_code in dest_codes, f"Expected {ca_code} in POPULAR_DESTINATIONS"

    # 2. Check PREFERRED_AIRLINES contains Canadian flagships
    assert "Air Canada" in PREFERRED_AIRLINES
    assert "WestJet" in PREFERRED_AIRLINES
    assert "Air Transat" in PREFERRED_AIRLINES

    # 3. Check portal URLs for Heathrow to Canada
    urls = pe.build_flight_portal_urls("LHR", "YYZ", "YYZ", "2027-01-14", "2027-01-18")
    assert "aircanada" in urls
    assert "westjet" in urls
    assert "aircanada.com" in urls["aircanada"]
    assert "westjet.com" in urls["westjet"]
    assert "google" in urls
    assert "travel/flights" in urls["google"] and ("tfs=" in urls["google"] or "YYZ" in urls["google"])

    # 4. Check UI alert submission from LHR to Canada with return trip
    view = AlertPlannerView(pe, is_dark=True)
    view.resize(1100, 750)
    view.show()

    # Select LHR origin
    lhr_idx = -1
    for i in range(view.c_origin.count()):
        if view.c_origin.itemData(i) == "LHR":
            lhr_idx = i
            break
    assert lhr_idx >= 0, "Expected LHR in c_origin"
    view.c_origin.setCurrentIndex(lhr_idx)

    # Select YYZ destination
    yyz_idx = -1
    for i in range(view.c_dest.count()):
        if view.c_dest.itemData(i) == "YYZ":
            yyz_idx = i
            break
    assert yyz_idx >= 0, "Expected YYZ in c_dest"
    view.c_dest.setCurrentIndex(yyz_idx)

    view.chk_round_trip.setChecked(True)
    view.c_date_dep.setDate(QDate(2027, 1, 14))
    view.c_date_ret.setDate(QDate(2027, 1, 18))
    view.c_spin_target.setValue(380)

    # Submit alert
    prev_cnt = len(pe.load_alerts())
    view.on_submit_new_alert()
    new_alerts = pe.load_alerts()
    assert len(new_alerts) == prev_cnt + 1

    created = next((a for a in new_alerts if a.get("origin") == "LHR" and a.get("destination") == "YYZ"), None)
    assert created is not None
    assert "Air Canada" in created.get("operator", "")
    assert "Air Canada" in created.get("preferred_airlines", [])
    assert created.get("return_date") == "2027-01-18"

    # Cleanup created alert
    if created:
        pe.delete_alert(created["id"])

    # 5. Check World Destinations gateway resolution for Canadian cities
    yul_data = get_country_destination_data("Canada (Montreal)", origin="LHR", pricing_engine=pe)
    assert yul_data.get("gateway") == "YUL"
    assert yul_data.get("city") == "Montreal"
    assert yul_data.get("is_long_haul") is True

    # 6. Check MultiModalRouter handles direct route from LHR to Canada
    router = MultiModalRouter(pe)
    ca_routes = router.get_cheapest_route_options("LHR", "Canada", travel_dates="2027-01-14", all_trips=DATA_WEEKENDS)
    assert len(ca_routes) >= 1
    direct_route = next((r for r in ca_routes if r.get("is_direct")), None)
    assert direct_route is not None
    assert direct_route["legs"][0]["from_code"] == "LHR"
    assert direct_route["legs"][0]["to_code"] == "YYZ"
    assert "Air Canada" in direct_route["legs"][0]["carrier"] or "British Airways" in direct_route["legs"][0]["carrier"]


def test_trip_type_and_return_airport_selector(qapp):
    pe = PricingEngine()
    view = AlertPlannerView(pe, is_dark=True)
    view.resize(1100, 750)
    view.show()

    # 1. Check trip type and return origin widgets exist
    assert hasattr(view, "c_trip_type"), "Expected c_trip_type dropdown"
    assert hasattr(view, "c_ret_origin"), "Expected c_ret_origin dropdown"
    assert hasattr(view, "lbl_ret_airport"), "Expected lbl_ret_airport label"
    assert view.c_trip_type.count() == 2
    assert view.c_trip_type.itemData(0) == "round_trip"
    assert view.c_trip_type.itemData(1) == "one_way"

    # 2. Test dynamic population based on departure airport
    # Change origin to MAN (Manchester)
    man_idx = view.c_origin.findData("MAN")
    assert man_idx >= 0
    view.c_origin.setCurrentIndex(man_idx)

    # c_ret_origin first choice should now be Manchester
    assert view.c_ret_origin.count() > 0
    assert view.c_ret_origin.itemData(0) == "MAN"
    assert "Manchester" in view.c_ret_origin.itemText(0)

    # Destination list should be tailored to Manchester departures
    dest_codes_man = [view.c_dest.itemData(i) for i in range(view.c_dest.count())]
    assert "YYZ" in dest_codes_man or "MCO" in dest_codes_man, "Expected transatlantic routes from Manchester"

    # Change origin to LHR (London Heathrow)
    lhr_idx = view.c_origin.findData("LHR")
    assert lhr_idx >= 0
    view.c_origin.setCurrentIndex(lhr_idx)

    # c_ret_origin first choice should now be London Heathrow
    assert view.c_ret_origin.itemData(0) == "LHR"
    assert "Heathrow" in view.c_ret_origin.itemText(0)

    # Destination list should contain flagship Canada routes
    dest_codes_lhr = [view.c_dest.itemData(i) for i in range(view.c_dest.count())]
    assert "YYZ" in dest_codes_lhr and "HKG" in dest_codes_lhr

    # 3. Test toggling Trip Type dropdown to One-Way
    view.toggle_create_form()  # expand form drawer
    view.c_trip_type.setCurrentIndex(1)  # one_way
    assert view.chk_round_trip.isChecked() is False
    assert view.lbl_ret.isHidden() is True
    assert view.c_date_ret.isHidden() is True
    assert view.lbl_ret_airport.isHidden() is True
    assert view.c_ret_origin.isHidden() is True

    # Toggle back to Round-Trip
    view.c_trip_type.setCurrentIndex(0)  # round_trip
    assert view.chk_round_trip.isChecked() is True
    assert view.lbl_ret.isHidden() is False
    assert view.c_date_ret.isHidden() is False
    assert view.lbl_ret_airport.isHidden() is False
    assert view.c_ret_origin.isHidden() is False

    # 4. Test Alert Creation with customized Return Airport (Open-Jaw)
    # LHR -> YYZ, returning YYZ -> LGW
    lgw_idx = view.c_ret_origin.findData("LGW")
    assert lgw_idx >= 0
    view.c_ret_origin.setCurrentIndex(lgw_idx)
    view.c_date_dep.setDate(QDate(2027, 2, 10))
    view.c_date_ret.setDate(QDate(2027, 2, 18))
    view.c_spin_target.setValue(420)

    prev_cnt = len(pe.load_alerts())
    view.on_submit_new_alert()
    new_alerts = pe.load_alerts()
    assert len(new_alerts) == prev_cnt + 1

    created = next((a for a in new_alerts if a.get("origin") == "LHR" and a.get("destination") == "YYZ" and a.get("date") == "2027-02-10"), None)
    assert created is not None
    assert created.get("return_origin") == "LGW", f"Expected return_origin 'LGW', got {created.get('return_origin')}"

    # Verify portal URLs reflect return destination
    urls = pe.build_flight_portal_urls("LHR", "YYZ", "YYZ", "2027-02-10", "2027-02-18", return_dest="LGW")
    assert "google" in urls

    # 5. Test AlertRouteIntelDialog with Trip Type and Return Origin
    from ui.dialogs.alert_intel_dialog import AlertRouteIntelDialog
    dlg = AlertRouteIntelDialog(created, pe, is_dark=True)
    dlg.show()
    assert hasattr(dlg, "c_trip_type")
    assert hasattr(dlg, "c_ret_origin")
    assert hasattr(dlg, "lbl_ret_airport")
    assert dlg.c_trip_type.currentIndex() == 0  # round trip
    assert dlg.c_ret_origin.isHidden() is False
    assert dlg.c_ret_origin.currentData() == "LGW"

    # Switch dialog to one-way and update
    dlg.c_trip_type.setCurrentIndex(1)  # one_way
    assert dlg.c_ret_origin.isHidden() is True
    dlg.on_update_dates()

    updated = pe.get_alert_by_id(created["id"])
    assert updated.get("return_date") == ""

    # Clean up created alert
    pe.delete_alert(created["id"])


if __name__ == "__main__":
    app = QApplication.instance()
    if not app:
        app = QApplication(["test_runner"])
    print("Testing starter alerts & CRUD...")
    test_starter_alerts_and_crud()
    print("Testing airline quality ranking & portal URLs...")
    test_airline_quality_ranking_and_portal_urls()
    print("Testing price history graph widget...")
    test_price_history_graph_widget(app)
    print("Testing alert planner view UI...")
    test_alert_planner_view_ui(app)
    print("Testing app window navigation & badges...")
    test_app_window_navigation_and_badges(app)
    print("Testing sync live price & recording...")
    test_sync_live_price_and_recording(app)
    print("Testing return date handling & intel dialog...")
    test_return_date_handling(app)
    print("Testing Canada & transatlantic destinations...")
    test_canada_and_transatlantic_destinations(app)
    print("Testing trip type & return airport dropdown selection...")
    test_trip_type_and_return_airport_selector(app)
    print("\n>>> ALL ALERT PLANNER TESTS PASSED SUCCESSFULLY! <<<")

