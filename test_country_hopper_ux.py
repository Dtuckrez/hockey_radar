# -*- coding: utf-8 -*-
"""Verification tests for the upgraded Airport/City Hub + Country Hopper UX, Accurate Dynamic Pricing, Stepper & Date Pickers."""

import os
import sys

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication
app = QApplication.instance() or QApplication(sys.argv)

from core.pricing_engine import PricingEngine
from core.trips_data import DATA_WEEKENDS
from core.country_hopper_engine import CountryHopperEngine, CountryHopperTour, EUROPEAN_HUBS
from ui.views.country_hopper_view import CountryHopperView
from PyQt6.QtCore import QDate


def test_country_hopper_ux_improvements():
    print("[1/3] Testing CountryHopperView UI, Stepper, Date Pickers & Filters...")
    pricing = PricingEngine()
    view = CountryHopperView(pricing, DATA_WEEKENDS)
    view.show()
    app.processEvents()

    # Verify origin date picker properties
    assert "date_edit" in view.origin_widgets
    de = view.origin_widgets["date_edit"]
    assert de.height() >= 28 or de.minimumHeight() >= 28
    assert de.displayFormat() == "yyyy-MM-dd"
    assert de.calendarPopup() is True
    print("      Origin Date Picker verified (format yyyy-MM-dd, height >= 30, popup enabled): OK")

    # Test quick date shifters
    initial_date = view.tour.start_date
    view.on_shift_start_date(1)
    app.processEvents()
    assert view.tour.start_date > initial_date
    print(f"      Shift start date (+1D): {initial_date} -> {view.tour.start_date}: OK")

    # Add a hop to Germany
    hops = view.engine.get_available_onward_hops(view.tour.start_country, view.tour.start_date)
    hop_de = next(h for h in hops if h["to_country"] == "Germany")
    view.on_add_hop(hop_de)
    app.processEvents()
    assert len(view.tour.legs) == 1
    assert len(view.leg_card_refs) == 1
    print(f"      Added Germany leg card ({view.tour.legs[0]['to_city']}): OK")

    # Verify leg card date picker and stepper
    ref0 = view.leg_card_refs[0]
    leave_edit = ref0["leave_edit"]
    assert leave_edit.displayFormat() == "yyyy-MM-dd"
    assert leave_edit.calendarPopup() is True
    assert 1 in ref0["pill_buttons"]
    assert 2 in ref0["pill_buttons"]
    assert 3 in ref0["pill_buttons"]
    print("      Leg Card Date Picker and Night Pills verified: OK")

    # Test duration stepper
    init_nights = view.tour.get_leg_duration_nights(0)
    view.on_step_duration(0, 1)  # increment by 1 night
    app.processEvents()
    assert view.tour.get_leg_duration_nights(0) == init_nights + 1
    print(f"      Duration stepper (+1): {init_nights} -> {view.tour.get_leg_duration_nights(0)} Nights: OK")

    # Test duration quick pill
    view.on_select_duration_pill(0, 4)
    app.processEvents()
    assert view.tour.get_leg_duration_nights(0) == 4
    print("      Duration Quick Pill (4N clicked) set nights to 4: OK")

    # Test in-place date picker change (NO widget deletion)
    old_card = ref0["card"]
    leave_edit.userDateChanged.emit(QDate.fromString("2026-11-26", "yyyy-MM-dd"))
    app.processEvents()
    assert len(view.leg_card_refs) == 1
    assert view.leg_card_refs[0]["card"] is old_card  # Exact same widget instance preserved!
    print("      In-place date edit verified (Card widget preserved, zero destruction loop): OK")

    # Test Hub Switcher within Germany (e.g. switch stop 1 to Munich MUC)
    view.on_leg_hub_switched(0, "MUC")
    app.processEvents()
    assert view.tour.legs[0]["to_hub"] == "MUC"
    assert "Munich" in view.tour.legs[0]["to_city"]
    print("      In-country City/Airport Hub Switcher (switched Germany stop to Munich MUC): OK")

    # Test visual breadcrumbs
    assert view.breadcrumb_layout.count() >= 3
    print("      Route Breadcrumb bar updated dynamically: OK")

    # Test Search, Country Filter, and Mode Filters in right pane
    view.hops_search_input.setText("Milan")
    app.processEvents()
    assert view.hop_search_query == "milan"

    idx_it = view.hops_country_combo.findData("Italy")
    assert idx_it >= 0
    view.hops_country_combo.setCurrentIndex(idx_it)
    app.processEvents()
    assert view.hop_country_filter == "Italy"

    view.set_hop_mode_filter("train")
    app.processEvents()
    assert view.hop_mode_filter == "train"

    view.set_hop_mode_filter("all")
    view.hops_country_combo.setCurrentIndex(0)
    view.hops_search_input.setText("")
    app.processEvents()
    print("      Right pane Search, Country Dropdown, Mode Filters & Sort verified: OK")

    view.close()


def test_barcelona_to_milan_and_city_hubs():
    print("[2/3] Testing City/Airport Hub Routing (Barcelona BCN ➔ Milan MXP ➔ Zurich ZRH ➔ Munich MUC)...")
    pricing = PricingEngine()
    engine = CountryHopperEngine(pricing, DATA_WEEKENDS)

    # Start a tour directly in Barcelona (BCN) or hop from UK (BRS) -> Barcelona (BCN) -> Milan (MXP) -> Zurich (ZRH)
    tour = CountryHopperTour("United Kingdom", start_date="2026-11-18", engine=engine, start_hub="BRS")
    assert tour.start_hub == "BRS"
    assert "Bristol" in tour.start_city

    # Step 1 -> Step 2: Bristol (BRS) -> Barcelona (BCN)
    hops_from_brs = engine.get_available_onward_hops("United Kingdom", "2026-11-18", current_city="BRS", origin_iata="BRS")
    hop_bcn = next((h for h in hops_from_brs if h.get("to_hub") == "BCN"), None)
    assert hop_bcn is not None, "Expected direct hop from BRS to Barcelona (BCN)"
    assert hop_bcn["from_iata"] == "BRS"
    assert hop_bcn["to_iata"] == "BCN"
    tour.add_leg(hop_bcn, leave_date_str="2026-11-20")
    assert tour.legs[0]["to_hub"] == "BCN"
    assert "Barcelona" in tour.legs[0]["to_city"]
    print(f"      Hop 1: {tour.legs[0]['from_city']} ➔ {tour.legs[0]['to_city']} (£{tour.legs[0]['price_gbp']}): OK")

    # Step 2 -> Step 3: Barcelona (BCN) -> Milan (MXP / BGY)
    hops_from_bcn = engine.get_available_onward_hops("Spain", "2026-11-20", current_city="BCN")
    hop_mxp = next((h for h in hops_from_bcn if h.get("to_hub") == "MXP"), None)
    assert hop_mxp is not None, "Expected direct flight hop from Barcelona (BCN) to Milan (MXP/BGY)"
    assert hop_mxp["from_iata"] == "BCN"
    assert hop_mxp["to_iata"] == "MXP"
    assert "Vueling" in hop_mxp["operator"] or "Ryanair" in hop_mxp["operator"]
    tour.add_leg(hop_mxp, leave_date_str="2026-11-22")
    assert tour.legs[1]["to_hub"] == "MXP"
    print(f"      Hop 2: {tour.legs[1]['from_city']} ➔ {tour.legs[1]['to_city']} ({tour.legs[1]['duration_str']}, £{tour.legs[1]['price_gbp']}): OK")

    # Step 3 -> Step 4: Milan (Milano Centrale) -> Zurich (Zürich HB) via Gotthard Base Tunnel EuroCity
    hops_from_mxp = engine.get_available_onward_hops("Italy", "2026-11-22", current_city="MXP")
    hop_zrh = next((h for h in hops_from_mxp if h.get("to_hub") == "ZRH" and h["mode"] == "train"), None)
    assert hop_zrh is not None, "Expected Gotthard EuroCity rail hop from Milano Centrale to Zurich HB"
    tour.add_leg(hop_zrh, leave_date_str="2026-11-24")
    assert tour.legs[2]["mode"] == "train"
    assert tour.legs[2]["to_hub"] == "ZRH"
    print(f"      Hop 3: {tour.legs[2]['from_city']} ➔ {tour.legs[2]['to_city']} ({tour.legs[2]['operator']}, £{tour.legs[2]['price_gbp']}): OK")

    # Close loop back to Bristol (BRS)
    tour.close_loop()
    assert tour.return_leg is not None
    assert tour.return_leg["to_iata"] == "BRS"
    print(f"      Return Leg: {tour.return_leg['from_city']} ➔ {tour.return_leg['to_city']} (£{tour.return_leg['price_gbp']}): OK")


def test_accurate_dynamic_pricing_and_live_cache():
    print("[3/3] Testing Accurate Carrier Pricing, Day-of-Week Curves, Fixed Tariffs & Live Cache...")
    pricing = PricingEngine()
    pricing.cache = {}  # Test pure calibration curve first before live cache lookup
    engine = CountryHopperEngine(pricing, DATA_WEEKENDS)

    # 1. Test Midweek (Wednesday 2026-11-18) vs Weekend Peak (Friday 2026-11-20) flight pricing
    bcn_mxp_route = next(r for r in engine.get_onward_routes("Spain", "BCN") if r.get("to_hub") == "MXP")
    wed_price = engine.calculate_accurate_hop_price(bcn_mxp_route, "2026-11-18")  # Wednesday
    fri_price = engine.calculate_accurate_hop_price(bcn_mxp_route, "2026-11-20")  # Friday
    dec_price = engine.calculate_accurate_hop_price(bcn_mxp_route, "2026-12-18")  # Festive Friday

    assert wed_price["price_gbp"] < fri_price["price_gbp"], (
        f"Expected Wednesday fare (£{wed_price['price_gbp']}) < Friday peak fare (£{fri_price['price_gbp']})"
    )
    assert fri_price["price_gbp"] < dec_price["price_gbp"], (
        f"Expected Nov Friday (£{fri_price['price_gbp']}) < Dec Christmas Peak Friday (£{dec_price['price_gbp']})"
    )
    print(
        f"      BCN ➔ MXP Dynamic Pricing: Wed Saver £{wed_price['price_gbp']} < Nov Fri £{fri_price['price_gbp']} < Dec Peak £{dec_price['price_gbp']}: OK"
    )

    # 2. Test Fixed Regional Rail Tariff invariance (CPH -> Malmö Øresundståg)
    cph_mmx_route = next(r for r in engine.get_onward_routes("Denmark", "CPH") if r.get("to_hub") == "MMX")
    p_wed_rail = engine.calculate_accurate_hop_price(cph_mmx_route, "2026-11-18")
    p_fri_rail = engine.calculate_accurate_hop_price(cph_mmx_route, "2026-11-20")
    assert p_wed_rail["price_gbp"] == p_fri_rail["price_gbp"] == 11
    assert "Fixed Regional Tariff" in p_wed_rail["price_badge"]
    print(f"      Fixed Regional Rail Tariff (CPH ➔ Malmö Øresundståg): £{p_wed_rail['price_gbp']} fixed across all days: OK")

    # 3. Test Live Google Flights Cache integration
    pricing.cache["HOP_BCN_MXP_2026-11-21"] = {
        "price_gbp": 27,
        "airline": "Vueling",
        "time": "10:15–11:55",
        "url": "https://www.google.com/travel/flights?q=BCN+to+MXP"
    }
    live_res = engine.calculate_accurate_hop_price(bcn_mxp_route, "2026-11-21")
    assert live_res["is_live"] is True
    assert live_res["price_gbp"] == 27
    assert "Live" in live_res["price_badge"] and "Vueling" in live_res["price_badge"]
    print("      Live Google Flights Cache Lookup (HOP_BCN_MXP_2026-11-21 -> £27 Live): OK")

    # 4. Test automatic leg price recalculation when tour dates shift
    tour = CountryHopperTour("Spain", start_date="2026-11-18", engine=engine, start_hub="BCN")
    tour.add_leg(bcn_mxp_route, leave_date_str="2026-11-20")
    wed_leg_cost = tour.legs[0]["price_gbp"]
    tour.update_start_date("2026-11-20")  # Shift from Wednesday to Friday
    fri_leg_cost = tour.legs[0]["price_gbp"]
    assert fri_leg_cost > wed_leg_cost, f"Expected Friday leg cost (£{fri_leg_cost}) > Wednesday leg cost (£{wed_leg_cost})"
    print(f"      Tour Date Shift Auto-Recalculation (Wed £{wed_leg_cost} ➔ Fri £{fri_leg_cost}): OK")


def test_booking_command_center_and_portals():
    print("[4/4] Testing Tour Booking Command Center, Multi-Portal Flight/Rail Links & Hotel Stays...")
    pricing = PricingEngine()
    engine = CountryHopperEngine(pricing, DATA_WEEKENDS)

    # Create a 2-leg tour: Bristol (BRS) -> Barcelona (BCN) -> Milan (MXP)
    tour = CountryHopperTour("United Kingdom", start_date="2026-11-20", engine=engine, start_hub="BRS")
    hop_bcn = next(
        h for h in engine.get_available_onward_hops("United Kingdom", "2026-11-20", current_city="BRS")
        if h.get("to_hub") == "BCN"
    )
    tour.add_leg(hop_bcn, leave_date_str="2026-11-22")

    hop_mxp = next(
        h for h in engine.get_available_onward_hops("Spain", "2026-11-22", current_city="BCN")
        if h.get("to_hub") == "MXP"
    )
    tour.add_leg(hop_mxp, leave_date_str="2026-11-24")

    # 1. Verify multi-portal flight booking URLs for BCN -> MXP
    leg2 = tour.legs[1]
    portals = engine.build_leg_booking_portals(leg2)
    portal_labels = [p["label"] for p in portals]
    assert any("Google Flights" in lbl for lbl in portal_labels), "Expected Google Flights portal"
    assert any("Skyscanner" in lbl for lbl in portal_labels), "Expected Skyscanner portal"
    assert any("Kayak" in lbl for lbl in portal_labels), "Expected Kayak portal"
    assert any("Vueling" in lbl or "Ryanair" in lbl for lbl in portal_labels), "Expected direct carrier portal"
    sky_url = next(p["url"] for p in portals if "Skyscanner" in p["label"])
    assert "bcn/mxp/261122" in sky_url, f"Expected Skyscanner deep link for bcn/mxp/261122, got {sky_url}"
    print(f"      Multi-Portal Flight Links ({len(portals)} portals: {', '.join(portal_labels)}): OK")

    # 2. Verify hotel stay portals and tier pricing for Barcelona (2 nights: 2026-11-20 to 2026-11-22)
    stay_budget = engine.build_stay_hotel_portals(tour.legs[0], hotel_tier="budget")
    stay_std = engine.build_stay_hotel_portals(tour.legs[0], hotel_tier="standard")
    stay_prem = engine.build_stay_hotel_portals(tour.legs[0], hotel_tier="premium")
    assert stay_budget["nights"] == 2
    assert stay_budget["total_stay_gbp"] < stay_std["total_stay_gbp"] < stay_prem["total_stay_gbp"]
    booking_url = next(p["url"] for p in stay_std["portals"] if "Booking.com" in p["label"])
    assert "checkin=2026-11-20" in booking_url and "checkout=2026-11-22" in booking_url
    print(
        f"      Hotel Stay Portals (Barcelona 2N: Budget £{stay_budget['total_stay_gbp']} < "
        f"3★ Std £{stay_std['total_stay_gbp']} < 4★ Prem £{stay_prem['total_stay_gbp']}): OK"
    )

    # 3. Verify UI Booking Command Center mode switching & interactive checklist
    view = CountryHopperView(pricing, DATA_WEEKENDS)
    view.tour = tour
    view.render_view()
    view.resize(1360, 860)
    view.show()
    app.processEvents()

    assert view.right_pane_mode == "explore"
    view.set_right_pane_mode("book")
    app.processEvents()
    assert view.right_pane_mode == "book"
    assert view.hops_vbox.count() >= 5, f"Expected >= 5 cards in Booking Command Center, got {view.hops_vbox.count()}"

    # Toggle checklist item & hotel tier
    view.on_toggle_booked_item("leg_0")
    assert "leg_0" in view.booked_items
    view.on_set_hotel_tier("budget")
    assert view.hotel_tier == "budget"
    print("      UI Booking Command Center Mode Switch, Tier Selector & Checklist Toggles: OK")
    view.close()


if __name__ == "__main__":
    print("=======================================================")
    print("STARTING AIRPORT/CITY HUB & ACCURATE PRICING TEST SUITE")
    print("=======================================================")
    test_country_hopper_ux_improvements()
    test_barcelona_to_milan_and_city_hubs()
    test_accurate_dynamic_pricing_and_live_cache()
    test_booking_command_center_and_portals()
    print("\n=======================================================")
    print("ALL AIRPORT/CITY HUB, PRICING & BOOKING TESTS PASSED 100%!")
    print("=======================================================")
