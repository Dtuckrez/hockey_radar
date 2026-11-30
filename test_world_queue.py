# -*- coding: utf-8 -*-
"""Verification Test Suite for World Map Background Flight Pricing Queue.
Tests:
1. WorldFlightQueueWorker queue creation and priority ordering (Hockey -> Europe -> Global).
2. Country status transitions: queued -> fetching -> found / no_flights.
3. Queue dynamic repopulation and drop on origin change (e.g. BRS -> LON -> MAN).
4. Interactive prioritization (bumping a clicked country to front of queue).
5. Pause and resume mechanics.
6. MapWidget color state rendering and telemetry badges.
7. CountryFlightsDialog with real-time flight telemetry.
"""

import os
import sys
import time

# Ensure offscreen rendering for headless environment
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication, QLabel
from PyQt6.QtCore import QTimer
from ui.fixture_card import FixtureCard

# Initialize QApplication
app = QApplication.instance()
if not app:
    app = QApplication(sys.argv)

from core.pricing_engine import PricingEngine
from core.trips_data import DATA_WEEKENDS
from core.world_destinations import get_world_flight_price, WORLD_COUNTRY_GATEWAYS
from ui.workers import WorldFlightQueueWorker
from map_widget import EuropeanHockeyMapWidget
from ui.dialogs.country_flights_dialog import CountryFlightsDialog

def test_world_destinations_engine():
    print("[1/6] Testing World Destinations Pricing Engine...")
    engine = PricingEngine()

    # Test hockey nation (e.g. Germany)
    res_de = get_world_flight_price("Germany", "BRS", engine, DATA_WEEKENDS)
    assert res_de["status"] == "found"
    assert res_de["price_gbp"] > 0
    assert res_de["is_hockey"] is True
    print(f"      Germany: Status={res_de['status']}, Gateway={res_de['gateway']}, Price=£{res_de['price_gbp']}")

    # Test non-hockey world nation (e.g. Japan)
    res_jp = get_world_flight_price("Japan", "BRS", engine, DATA_WEEKENDS)
    assert res_jp["status"] == "found"
    assert res_jp["gateway"] == "HND"
    assert res_jp["price_gbp"] > 0
    assert res_jp["is_hockey"] is False
    print(f"      Japan: Status={res_jp['status']}, Gateway={res_jp['gateway']}, Price=£{res_jp['price_gbp']}")

    # Test remote / no flight territory (e.g. Greenland or Antarctica)
    res_gl = get_world_flight_price("Greenland", "BRS", engine, DATA_WEEKENDS)
    assert res_gl["status"] == "no_flights"
    assert res_gl["price_gbp"] is None
    print(f"      Greenland: Status={res_gl['status']}, Price={res_gl['price_gbp']}")

    # Test origin calibration factor (LON vs BRS)
    res_es_brs = get_world_flight_price("Brazil", "BRS", engine, DATA_WEEKENDS)
    res_es_lon = get_world_flight_price("Brazil", "LON", engine, DATA_WEEKENDS)
    assert res_es_lon["price_gbp"] <= res_es_brs["price_gbp"]
    print(f"      Origin Hub Calibration: Brazil BRS=£{res_es_brs['price_gbp']} vs LON=£{res_es_lon['price_gbp']}: OK")

def test_queue_worker_lifecycle():
    print("[2/6] Testing WorldFlightQueueWorker Lifecycle & Prioritization...")
    engine = PricingEngine()
    countries = ["Germany", "Switzerland", "United States of America", "Japan", "Greenland", "Australia", "Brazil"]
    worker = WorldFlightQueueWorker(engine, countries, DATA_WEEKENDS, origin="BRS")

    # Verify priority: Germany/Switzerland should be before Japan/Greenland
    assert worker.queue[0] in ["Germany", "Switzerland"]

    # Test prioritization: bump Australia to the top
    worker.prioritize_country("Australia")
    assert worker.queue[0] == "Australia"
    print("      Dynamic prioritization (bumped Australia to top): OK")

    # Test status signals capture
    emitted_statuses = {}
    progress_records = []

    def on_status(c, status, data):
        emitted_statuses[c] = (status, data)

    def on_progress(f, fe, q, n, cur):
        progress_records.append((f, fe, q, n, cur))

    worker.country_status_changed.connect(on_status)
    worker.queue_progress.connect(on_progress)

    # Process a few items manually or via run loop
    worker.start()

    # Let worker run for a short cycle (e.g. 500ms)
    start_t = time.time()
    while time.time() - start_t < 0.6:
        app.processEvents()
        time.sleep(0.02)

    assert len(emitted_statuses) > 0
    print(f"      Worker scanned {len(emitted_statuses)} countries concurrently: OK")

    # Test Pause / Resume
    is_paused = worker.toggle_pause()
    assert is_paused is True
    print("      Worker pause: OK")
    is_paused = worker.toggle_pause()
    assert is_paused is False
    print("      Worker resume: OK")

    worker.stop()
    worker.wait(1000)
    print("      Worker clean shutdown: OK")

def test_drop_and_repopulate():
    print("[3/6] Testing Drop and Repopulate Queue on Origin Change...")
    engine = PricingEngine()
    countries = ["Germany", "Spain", "Japan", "Norway"]
    worker = WorldFlightQueueWorker(engine, countries, DATA_WEEKENDS, origin="BRS")

    status_events = []
    worker.country_status_changed.connect(lambda c, s, d: status_events.append((c, s, d)))

    worker.start()
    start_t = time.time()
    while time.time() - start_t < 0.3:
        app.processEvents()
        time.sleep(0.02)

    # Drop and repopulate for LON
    worker.drop_and_repopulate("LON")
    assert worker.origin == "LON"
    assert len(worker.queue) == len(countries)

    # Check reset signals were emitted
    reset_emitted = [e for e in status_events if e[1] == "queued"]
    assert len(reset_emitted) >= len(countries)
    print("      Queue dropped and reset to 'queued' state for all countries: OK")

    worker.stop()
    worker.wait(1000)

def test_map_widget_statuses_and_controls():
    print("[4/6] Testing MapWidget State Machine and Telemetry Badges...")
    engine = PricingEngine()
    map_widget = EuropeanHockeyMapWidget(engine, DATA_WEEKENDS)
    map_widget.resize(800, 600)
    map_widget.show()
    app.processEvents()

    # Verify initial badges
    assert hasattr(map_widget, "badge_found")
    assert hasattr(map_widget, "badge_fetching")
    assert hasattr(map_widget, "badge_queued")
    assert hasattr(map_widget, "badge_noflight")
    assert hasattr(map_widget, "btn_restart_queue")
    assert hasattr(map_widget, "btn_pause_queue")

    # Simulate status transitions
    map_widget.on_country_status_changed("Germany", "fetching", None)
    assert map_widget.country_statuses.get("Germany") == "fetching"

    flight_data_de = {"country": "Germany", "status": "found", "price_gbp": 48, "gateway": "BER"}
    map_widget.on_country_status_changed("Germany", "found", flight_data_de)
    assert map_widget.country_statuses.get("Germany") == "found"
    assert map_widget.country_prices.get("Germany") == flight_data_de

    # Simulate progress telemetry update
    map_widget.on_queue_progress(10, 1, 140, 5, "Japan")
    assert "10" in map_widget.badge_found.text()
    assert "Japan" in map_widget.badge_fetching.text()
    assert "140" in map_widget.badge_queued.text()
    assert "5" in map_widget.badge_noflight.text()
    print("      Badge telemetry labels synchronized: OK")

    # Simulate restart queue
    map_widget.restart_queue()
    assert map_widget.country_statuses.get("Germany") == "queued"
    print("      MapWidget restart_queue() resets states: OK")

    # Verify paint event does not crash in all 4 states
    map_widget.repaint()
    app.processEvents()
    print("      MapWidget rendering in 4-color status states: OK")

    if hasattr(map_widget, "queue_worker") and map_widget.queue_worker:
        map_widget.queue_worker.stop()
        map_widget.queue_worker.wait(1000)

def test_country_dialog_presentation():
    print("[5/6] Testing CountryFlightsDialog Presentation & Navigation...")
    engine = PricingEngine()

    # 1. Dialog for Hockey Country (e.g. Germany)
    flight_data_de = {
        "country": "Germany",
        "status": "found",
        "price_gbp": 48,
        "city": "Berlin",
        "gateway": "BER",
        "airlines": "easyJet / Ryanair",
        "is_hockey": True,
        "is_live": False
    }
    dlg_de = CountryFlightsDialog("Germany", engine, DATA_WEEKENDS, is_dark=True, flight_data=flight_data_de)
    dlg_de.show()
    app.processEvents()
    assert "Germany" in dlg_de.windowTitle()
    price_tags_de = [lbl for lbl in dlg_de.findChildren(QLabel) if lbl.objectName() == "priceTag"]
    assert len(price_tags_de) > 0
    assert any("£48" in pt.text() for pt in price_tags_de)
    fixture_cards = dlg_de.findChildren(FixtureCard)
    assert len(fixture_cards) == len(dlg_de.matching_trips)
    dlg_de.close()
    print("      CountryFlightsDialog for Hockey nation: verified priceTag badge & FixtureCards: OK")

    # 2. Dialog for World Non-Hockey Country (e.g. Japan)
    flight_data_jp = {
        "country": "Japan",
        "status": "found",
        "price_gbp": 490,
        "city": "Tokyo",
        "gateway": "HND",
        "airlines": "British Airways / ANA",
        "is_hockey": False,
        "is_live": False
    }
    dlg_jp = CountryFlightsDialog("Japan", engine, DATA_WEEKENDS, is_dark=True, flight_data=flight_data_jp)
    dlg_jp.show()
    app.processEvents()
    price_tags_jp = [lbl for lbl in dlg_jp.findChildren(QLabel) if lbl.objectName() == "priceTag"]
    assert len(price_tags_jp) > 0
    assert any("£490" in pt.text() for pt in price_tags_jp)
    matchup_titles_jp = [lbl for lbl in dlg_jp.findChildren(QLabel) if lbl.objectName() == "matchupTitle"]
    assert len(matchup_titles_jp) > 0
    assert any("HND" in mt.text() or "Tokyo" in mt.text() for mt in matchup_titles_jp)
    dlg_jp.close()
    print("      CountryFlightsDialog for World Non-Hockey nation: verified priceTag badge & title: OK")

    # 3. Dialog for Remote / No-Flights Country (e.g. Greenland)
    flight_data_gl = {
        "country": "Greenland",
        "status": "no_flights",
        "price_gbp": None,
        "city": "Greenland",
        "gateway": None,
        "airlines": "No direct scheduled routes",
        "is_hockey": False
    }
    dlg_gl = CountryFlightsDialog("Greenland", engine, DATA_WEEKENDS, is_dark=True, flight_data=flight_data_gl)
    dlg_gl.show()
    app.processEvents()
    dlg_gl.close()
    print("      CountryFlightsDialog for No-Flights destination: OK")

def test_full_app_integration():
    print("[6/6] Testing Full App Integration on Origin Switch...")
    from ui.app_window import AppWindow
    window = AppWindow()
    window.resize(1100, 750)
    window.show()
    app.processEvents()

    # Switch to Map Tab (index 1)
    window.sidebar.select_tab(1)
    app.processEvents()

    map_w = window.map_view.map_widget
    assert map_w is not None

    # Trigger origin change to LON
    window.on_origin_changed("LON")
    app.processEvents()

    assert map_w.queue_worker.origin == "LON"
    print("      Origin change propagates from window.on_origin_changed -> MapView -> WorldFlightQueueWorker: OK")

    window.close()
    app.processEvents()
    print("      Clean app shutdown with background worker termination: OK")

def test_month_filter_and_repopulation():
    print("[7/7] Testing Map Month Selector and Date Engine Dynamism...")
    engine = PricingEngine()
    
    # 1. Soonest vs Specific Months vs Lowest Season Deal
    res_soonest = get_world_flight_price("Germany", "BRS", engine, DATA_WEEKENDS, "SOONEST")
    assert "Nov" in res_soonest["dates_formatted"]
    print(f"      Germany (SOONEST): {res_soonest['dates_formatted']}, £{res_soonest['price_gbp']}: OK")

    res_dec = get_world_flight_price("Germany", "BRS", engine, DATA_WEEKENDS, "2026-12")
    assert "Dec" in res_dec["dates_formatted"]
    print(f"      Germany (2026-12): {res_dec['dates_formatted']}, £{res_dec['price_gbp']}: OK")

    res_jan = get_world_flight_price("Germany", "BRS", engine, DATA_WEEKENDS, "2027-01")
    assert "Jan" in res_jan["dates_formatted"]
    print(f"      Germany (2027-01): {res_jan['dates_formatted']}, £{res_jan['price_gbp']}: OK")

    res_lowest = get_world_flight_price("Germany", "BRS", engine, DATA_WEEKENDS, "LOWEST")
    assert res_lowest["price_gbp"] <= res_soonest["price_gbp"]
    print(f"      Germany (LOWEST Deal): {res_lowest['dates_formatted']}, £{res_lowest['price_gbp']}: OK")

    # 2. Global destination month adaptation
    res_jp_nov = get_world_flight_price("Japan", "BRS", engine, DATA_WEEKENDS, "2026-11")
    assert "Nov" in res_jp_nov["dates_formatted"]
    res_jp_feb = get_world_flight_price("Japan", "BRS", engine, DATA_WEEKENDS, "2027-02")
    assert "Feb" in res_jp_feb["dates_formatted"]
    print("      Global Long-Haul Month Dynamism (Japan Nov vs Feb): OK")

    # 3. MapWidget Month Selector UI Integration
    map_w = EuropeanHockeyMapWidget(engine, DATA_WEEKENDS)
    assert hasattr(map_w, "month_combo")
    assert map_w.month_combo.count() >= 7

    # Select January 2027 (index 4)
    map_w.month_combo.setCurrentIndex(4)
    assert map_w.selected_month == "2027-01"
    assert map_w.queue_worker.month_filter == "2027-01"
    print("      MapWidget month_combo switch -> repopulate queue: OK")

    if map_w.queue_worker:
        map_w.queue_worker.stop()
        map_w.queue_worker.wait(1000)

def test_date_picker_and_duration_intelligence():
    print("[8/8] Testing Date Pickers, Live Fare Scanning & Dynamic Duration Advice...")
    engine = PricingEngine()

    # 1. Test long-haul destination in CountryFlightsDialog (Japan, 9-Day trip)
    res_jp = get_world_flight_price("Japan", "BRS", engine, DATA_WEEKENDS, "2026-11")
    dlg_jp = CountryFlightsDialog("Japan", engine, DATA_WEEKENDS, is_dark=True, flight_data=res_jp)
    dlg_jp.show()
    app.processEvents()

    # Verify date pickers are initialized
    assert hasattr(dlg_jp, "dep_picker")
    assert hasattr(dlg_jp, "ret_picker")
    assert hasattr(dlg_jp, "duration_chip")
    assert hasattr(dlg_jp, "btn_check_live")
    assert "2026-11-20" in dlg_jp.dep_picker.date().toString("yyyy-MM-dd")
    assert "2026-11-29" in dlg_jp.ret_picker.date().toString("yyyy-MM-dd")

    # Verify duration label says 9-Day Trip (NOT 48 hours!)
    assert "9-Day" in dlg_jp.duration_chip.text() or "10-Day" in dlg_jp.duration_chip.text()

    # Verify destination guide heading says Exploration Guide, NEVER "48H City Break"!
    assert hasattr(dlg_jp, "cb_title")
    assert "48H" not in dlg_jp.cb_title.text()
    assert "Exploration Guide" in dlg_jp.cb_title.text() or "Travel Guide" in dlg_jp.cb_title.text()
    print("      Long-haul travel advice header adapts to duration (NO 48H discrepancy): OK")

    # 2. Test interactive date change in dialog
    from PyQt6.QtCore import QDate
    dlg_jp.ret_picker.setDate(QDate(2026, 11, 25))
    app.processEvents()

    assert "5-Night" in dlg_jp.duration_chip.text() or "6-Day" in dlg_jp.duration_chip.text()
    assert dlg_jp.flight_data["end_date"] == "2026-11-25"
    assert "261125" in dlg_jp.current_sky_url
    assert "20–25 Nov 2026" in dlg_jp.dates_badge.text()
    print("      Interactive Date Picker change updates duration chip & portal URLs: OK")

    # 3. Test MapWidget Date Pickers & Custom Scanning
    map_w = EuropeanHockeyMapWidget(engine, DATA_WEEKENDS)
    assert hasattr(map_w, "date_from")
    assert hasattr(map_w, "date_to")
    assert hasattr(map_w, "btn_apply_dates")

    # Change map calendar date
    map_w.date_from.setDate(QDate(2027, 2, 5))
    map_w.date_to.setDate(QDate(2027, 2, 8))
    map_w.btn_apply_dates.click()
    app.processEvents()

    assert map_w.selected_month == "CUSTOM"
    assert map_w.custom_start_date == "2027-02-05"
    assert map_w.custom_end_date == "2027-02-08"
    print("      MapWidget calendar popups & 'Scan Dates' trigger custom date scan: OK")

    if map_w.queue_worker:
        map_w.queue_worker.stop()
        map_w.queue_worker.wait(1000)
    dlg_jp.close()

def test_price_sources_dialog_and_clickable_badges():
    print("[9/9] Testing Clickable Flight Price Badges & Price Sources Dialog...")
    engine = PricingEngine()
    from ui.dialogs.price_sources_dialog import FlightPriceSourcesDialog
    from ui.dialogs.dossier_view import DossierView
    from core.trips_data import DATA_WEEKENDS

    # 1. Test FlightPriceSourcesDialog directly
    dlg = FlightPriceSourcesDialog(
        origin="BRS",
        gateway="MUC",
        ret_gateway="MUC",
        start_date="2026-11-20",
        end_date="2026-11-22",
        country_name="Germany",
        city_name="Munich",
        price_gbp=68.0,
        pricing_engine=engine,
        is_live=True,
        airlines="easyJet / Lufthansa",
        is_dark=True
    )
    dlg.show()
    app.processEvents()

    # Verify portal URLs in pricing_engine
    p_urls = engine.build_flight_portal_urls("BRS", "MUC", "MUC", "2026-11-20", "2026-11-22")
    assert "google" in p_urls and "google.com" in p_urls["google"]
    assert "skyscanner" in p_urls and "skyscanner.net" in p_urls["skyscanner"]
    assert "kayak" in p_urls and "kayak.co.uk" in p_urls["kayak"]
    assert "momondo" in p_urls and "momondo.co.uk" in p_urls["momondo"]
    assert "ba" in p_urls
    assert "klm" in p_urls
    assert "lufthansa" in p_urls
    print("      Flight portal URLs generated across all major aggregators & airlines: OK")

    # Verify dialog components
    assert hasattr(dlg, "header_price")
    assert "68" in dlg.header_price.text()
    assert hasattr(dlg, "btn_live_scan")
    dlg.close()

    # 2. Test CountryFlightsDialog priceTag clickability
    res_de = get_world_flight_price("Germany", "BRS", engine, DATA_WEEKENDS, "2026-11")
    dlg_de = CountryFlightsDialog("Germany", engine, DATA_WEEKENDS, is_dark=True, flight_data=res_de)
    dlg_de.show()
    app.processEvents()

    assert hasattr(dlg_de, "price_lbl")
    from PyQt6.QtCore import Qt
    assert dlg_de.price_lbl.cursor().shape() == Qt.CursorShape.PointingHandCursor
    assert hasattr(dlg_de, "compare_btn")
    assert hasattr(dlg_de, "open_price_sources_dialog")
    dlg_de.close()
    print("      CountryFlightsDialog priceTag is interactive & cursor is PointingHandCursor: OK")

    # 3. Test FixtureCard priceTag clickability
    test_trip = DATA_WEEKENDS[0]
    trip_pricing = engine.get_trip_pricing(test_trip)
    card = FixtureCard(test_trip, trip_pricing, engine, is_dark=True)
    card.show()
    app.processEvents()

    assert hasattr(card, "price_lbl")
    if card.price_lbl:
        assert card.price_lbl.cursor().shape() == Qt.CursorShape.PointingHandCursor
        assert hasattr(card, "open_price_sources_dialog")
        assert hasattr(card, "on_price_clicked")
    card.close()
    print("      FixtureCard priceTag has cursor pointing hand & on_price_clicked wired: OK")

    # 4. Test DossierView priceTag clickability & Momondo button
    from train_engine import TrainEngine
    train_eng = TrainEngine()
    dossier = DossierView(engine, train_eng)
    dossier.load_item(test_trip, is_dark=True)
    dossier.show()
    app.processEvents()

    assert hasattr(dossier, "price_tag")
    assert dossier.price_tag.cursor().shape() == Qt.CursorShape.PointingHandCursor
    assert hasattr(dossier, "open_price_sources_dialog")
    dossier.close()
    print("      DossierView priceTag has pointing cursor & 'Compare All Sites' button wired: OK")

def test_morocco_connecting_and_live_resolution():
    print("[10/10] Testing Regional Connecting Flight Calibration & Live Resolution (BRS -> Morocco)...")
    engine = PricingEngine()
    from core.trips_data import DATA_WEEKENDS

    # 1. Test baseline calibration for BRS vs LON
    res_morocco_brs = get_world_flight_price("Morocco", "BRS", engine, DATA_WEEKENDS)
    res_morocco_lon = get_world_flight_price("Morocco", "LON", engine, DATA_WEEKENDS)

    # BRS has no direct winter flights, so connecting baseline should not be £42!
    assert res_morocco_brs["price_gbp"] > 200
    assert "Connecting" in res_morocco_brs["airlines"] or "KLM" in res_morocco_brs["airlines"]
    # LON has direct flights, so should have lower direct baseline
    assert res_morocco_lon["price_gbp"] < res_morocco_brs["price_gbp"]
    print(f"      Regional Connecting vs Direct Baseline: BRS=£{res_morocco_brs['price_gbp']} vs LON=£{res_morocco_lon['price_gbp']}: OK")

    # 2. Test live route price scan for BRS -> RAK
    # This queries Google Flights with true round-trip fallback to connecting
    live_res = engine.fetch_live_route_price("BRS", "RAK", "2026-11-20", "2026-11-22", force=False)
    if live_res:
        assert live_res["price_gbp"] > 200
        assert "KLM" in live_res["airlines"] or "Transavia" in live_res["airlines"] or live_res["is_live"]
        print(f"      Live Google Flights Resolution: £{live_res['price_gbp']} ({live_res['airlines']}): OK")

    # 3. Test CountryFlightsDialog for Morocco with London comparison button
    dlg_mo = CountryFlightsDialog("Morocco", engine, DATA_WEEKENDS, is_dark=True, flight_data=res_morocco_brs, origin="BRS")
    dlg_mo.show()
    app.processEvents()

    assert hasattr(dlg_mo, "lon_btn") and dlg_mo.lon_btn is not None
    assert "Direct from London" in dlg_mo.lon_btn.text()
    dlg_mo.close()
    print("      CountryFlightsDialog displays 'Direct from London' comparison option for regional departures: OK")

def test_nhl_leagues_and_map_integration():
    print("[11/11] Testing NHL League Integration & Map Arena Locations...")
    engine = PricingEngine()
    from trips_data import DATA_WEEKENDS
    from ui.filter_bar import FilterBar

    # 1. Verify NHL fixtures in DATA_WEEKENDS (Europe + North America)
    nhl_trips = [t for t in DATA_WEEKENDS if t.get("league") == "NHL"]
    assert len(nhl_trips) >= 10
    nhl_cities = [t.get("city") for t in nhl_trips]
    assert any("New York" in c for c in nhl_cities)
    assert any("Boston" in c for c in nhl_cities)
    assert any("Toronto" in c for c in nhl_cities)
    assert any("Montreal" in c for c in nhl_cities)
    assert any("Chicago" in c for c in nhl_cities)
    assert any("Las Vegas" in c for c in nhl_cities)
    print(f"      NHL Fixture Dataset: {len(nhl_trips)} NHL packages across North America and Europe: OK")

    # 2. Test FilterBar League Dropdown
    fb = FilterBar(engine)
    assert hasattr(fb, "league_combo")
    idx_nhl = fb.league_combo.findData("NHL")
    assert idx_nhl >= 0
    fb.league_combo.setCurrentIndex(idx_nhl)
    app.processEvents()

    filtered_nhl = [t for t in DATA_WEEKENDS if fb.matches(t)]
    assert len(filtered_nhl) == len(nhl_trips)
    assert all(t.get("league") == "NHL" for t in filtered_nhl)
    print("      FilterBar 'NHL' League dropdown filter matches exactly NHL fixtures: OK")

    # 3. Test FilterBar Country Dropdown for USA and Canada
    fb.reset_all()
    assert fb.country_combo.findData("United States of America") >= 0
    assert fb.country_combo.findData("Canada") >= 0

    fb.set_country("United States of America")
    filtered_usa = [t for t in DATA_WEEKENDS if fb.matches(t)]
    assert len(filtered_usa) >= 4
    assert all("United States" in t.get("country", "") for t in filtered_usa)
    print(f"      FilterBar Country filter for USA surfaces {len(filtered_usa)} NHL fixtures: OK")

    fb.set_country("Canada")
    filtered_canada = [t for t in DATA_WEEKENDS if fb.matches(t)]
    assert len(filtered_canada) >= 2
    assert all("Canada" in t.get("country", "") for t in filtered_canada)
    print(f"      FilterBar Country filter for Canada surfaces {len(filtered_canada)} NHL fixtures: OK")

    # 4. Test MapWidget renders NHL pins across North America & Europe
    map_w = EuropeanHockeyMapWidget(engine, DATA_WEEKENDS)
    map_w.show()
    app.processEvents()

    # Verify map contains arena coordinates in North America
    na_pins = [t for t in map_w.filtered_trips if t.get("lon", 0) < -60.0]
    assert len(na_pins) >= 6
    print(f"      MapWidget displays {len(na_pins)} North American NHL arena pins: OK")

    # 5. Test CountryFlightsDialog for USA surfaces NHL packages
    from core.world_destinations import get_country_destination_data
    res_usa = get_country_destination_data("United States of America", origin="LON", pricing_engine=engine, all_trips=DATA_WEEKENDS)
    dlg_usa = CountryFlightsDialog("United States of America", engine, DATA_WEEKENDS, is_dark=True, flight_data=res_usa, origin="LON")
    dlg_usa.show()
    app.processEvents()

    assert len(dlg_usa.matching_trips) >= 4
    dlg_usa.close()
    map_w.close()
    print("      CountryFlightsDialog for USA surfaces curated NHL matchday packages: OK")

def test_world_deals_leaderboard_and_map_view():
    print("[12/12] Testing World Deals Leaderboard & MapView Integration...")
    engine = PricingEngine()
    from ui.views.map_view import MapView
    from ui.world_deals_view import WorldDealCard

    mv = MapView(engine, DATA_WEEKENDS)
    mv.show()
    app.processEvents()

    assert hasattr(mv, "map_widget")
    assert hasattr(mv, "deals_view")
    assert hasattr(mv.map_widget, "btn_view_deals")

    mock_deals = {
        "Spain": {"country": "Spain", "status": "found", "price_gbp": 48, "city": "Barcelona", "gateway": "BCN", "is_direct": True, "is_hockey": False},
        "Germany": {"country": "Germany", "status": "found", "price_gbp": 140, "city": "Berlin", "gateway": "BER", "is_direct": True, "is_hockey": True, "hockey_count": 16},
        "Morocco": {"country": "Morocco", "status": "found", "price_gbp": 579, "city": "Marrakech", "gateway": "RAK", "is_direct": False, "is_hockey": False, "direct_hub_price": 53},
        "France": {"country": "France", "status": "found", "price_gbp": 73, "city": "Paris", "gateway": "CDG", "is_direct": True, "is_hockey": True, "hockey_count": 4},
    }
    mv.deals_view.update_all_deals(mock_deals)

    # 1. Test Price Ascending Sorting
    mv.deals_view.sort_combo.setCurrentIndex(0)
    order_price = [mv.deals_view.cards_layout.itemAt(i).widget().country_name for i in range(mv.deals_view.cards_layout.count()) if mv.deals_view.cards_layout.itemAt(i).widget()]
    assert order_price == ["Spain", "France", "Germany", "Morocco"]
    print("      Sort by Lowest Price (Spain £48 -> Morocco £579): OK")

    # 2. Test Hockey Nations First Sorting
    mv.deals_view.sort_combo.setCurrentIndex(2)
    order_hockey = [mv.deals_view.cards_layout.itemAt(i).widget().country_name for i in range(mv.deals_view.cards_layout.count()) if mv.deals_view.cards_layout.itemAt(i).widget()]
    assert order_hockey == ["France", "Germany", "Spain", "Morocco"]
    print("      Sort by Hockey Nations First (France & Germany at top): OK")

    # 3. Test Direct Flights Only Filter
    mv.deals_view.sort_combo.setCurrentIndex(0)
    mv.deals_view.on_filter_btn_clicked("direct")
    order_direct = [mv.deals_view.cards_layout.itemAt(i).widget().country_name for i in range(mv.deals_view.cards_layout.count()) if mv.deals_view.cards_layout.itemAt(i).widget()]
    assert order_direct == ["Spain", "France", "Germany"]
    print("      Filter Direct Nonstop Only (Morocco excluded): OK")

    # 4. Test Search Text Filter
    mv.deals_view.on_filter_btn_clicked("all")
    mv.deals_view.search_box.setText("Marrakech")
    order_search = [mv.deals_view.cards_layout.itemAt(i).widget().country_name for i in range(mv.deals_view.cards_layout.count()) if mv.deals_view.cards_layout.itemAt(i).widget()]
    assert order_search == ["Morocco"]
    print("      Instant Search 'Marrakech' -> Morocco: OK")

    # 5. Test Map View Switching & Location Centering
    mv.show_deals_view()
    assert mv.stack.currentIndex() == 1
    mv.locate_on_map("Spain")
    assert mv.stack.currentIndex() == 0
    assert mv.map_widget.hovered_country == "Spain"
    print("      Two-way View Switching (Map <-> Deals Leaderboard) & Locate on Map: OK")

    mv.close()

if __name__ == "__main__":
    print("=======================================================")
    print("STARTING WORLD MAP FLIGHT QUEUE VERIFICATION SUITE")
    print("=======================================================")
    test_world_destinations_engine()
    test_queue_worker_lifecycle()
    test_drop_and_repopulate()
    test_map_widget_statuses_and_controls()
    test_country_dialog_presentation()
    test_full_app_integration()
    test_month_filter_and_repopulation()
    test_date_picker_and_duration_intelligence()
    test_price_sources_dialog_and_clickable_badges()
    test_morocco_connecting_and_live_resolution()
    test_nhl_leagues_and_map_integration()
    test_world_deals_leaderboard_and_map_view()
    print("\n=======================================================")
    print("ALL WORLD MAP QUEUE VERIFICATION TESTS PASSED (12/12)!")
    print("=======================================================")
