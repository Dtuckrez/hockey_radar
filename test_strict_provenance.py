# -*- coding: utf-8 -*-
"""Verification tests for Strict Provenance & Zero-Guess Mode.
Verifies that routes without official API quotes or live webscrapes do not display guessed flight prices.
"""
import sys
import os
import unittest
from PyQt6.QtWidgets import QApplication

from core import PricingEngine, DATA_WEEKENDS
from core.country_hopper_engine import CountryHopperEngine
from ui.fixture_card import FixtureCard

app = QApplication.instance() or QApplication(sys.argv)

class TestStrictProvenance(unittest.TestCase):
    def setUp(self):
        self.pricing = PricingEngine()
        self.dummy_item = {
            "id": "test_dummy_trip_001",
            "title": "Strict Provenance Test Fixture",
            "arena": "Test Arena",
            "city": "Reykjavik",
            "country": "Iceland",
            "out_airport": "KEF",
            "ret_airport": "KEF",
            "start_date": "2027-12-11",
            "end_date": "2027-12-13",
            "ticket_price": "€30",
            "hotel_est_gbp": 120,
            "transit_est_gbp": 20,
            "pint_index_gbp": 7.0,
            "price": "£55 rtn",  # Old fallback baseline in json
            "alt_origins": {"BRS": 75, "LON": 60}
        }

    def test_unquoted_trip_has_no_flight_price(self):
        """Uncached trip must have flight_gbp = None and not display a price."""
        cache_key = "BRS_KEF_KEF_2027-12-11_2027-12-13"
        if cache_key in self.pricing.cache:
            del self.pricing.cache[cache_key]

        pricing_res = self.pricing.get_trip_pricing(self.dummy_item, origin_override="BRS")
        self.assertIsNone(pricing_res["flight_gbp"])
        self.assertIsNone(pricing_res["total_flight_gbp"])
        self.assertIsNone(pricing_res["all_in_standing_gbp"])
        self.assertFalse(pricing_res["is_live"])
        self.assertFalse(pricing_res["is_api"])
        self.assertEqual(pricing_res["flight_str"], "Unquoted")
        self.assertEqual(self.pricing.format_money(pricing_res["flight_gbp"]), "Unquoted")

    def test_quoted_trip_displays_verified_price(self):
        """When a real quote is cached, flight_gbp is present and is_live is True."""
        cache_key = "BRS_KEF_KEF_2027-12-11_2027-12-13"
        self.pricing.cache[cache_key] = {
            "price_gbp": 142,
            "out_price": 70,
            "ret_price": 72,
            "source": "Live Google Flights Test",
            "flight_time": "Direct easyJet 2h 45m"
        }
        try:
            pricing_res = self.pricing.get_trip_pricing(self.dummy_item, origin_override="BRS")
            self.assertEqual(pricing_res["flight_gbp"], 142)
            self.assertTrue(pricing_res["is_live"])
            self.assertIsNotNone(pricing_res["all_in_standing_gbp"])
            self.assertIn("142", pricing_res["flight_str"])
        finally:
            if cache_key in self.pricing.cache:
                del self.pricing.cache[cache_key]

    def test_fixture_card_unquoted_badge_and_labels(self):
        """FixtureCard displays 'Flights Unquoted' and '⚪ Unquoted' badge when unquoted."""
        cache_key = "BRS_KEF_KEF_2027-12-11_2027-12-13"
        if cache_key in self.pricing.cache:
            del self.pricing.cache[cache_key]

        pricing_res = self.pricing.get_trip_pricing(self.dummy_item, origin_override="BRS")
        card = FixtureCard(self.dummy_item, pricing_res, self.pricing, is_dark=True)
        self.assertIn("Flights Unquoted", card.price_lbl.text())
        self.assertEqual(card.prov_badge.text(), "⚪ Unquoted")

    def test_country_hopper_unquoted_hops(self):
        """Country hopper flight legs without live cache display 'Unquoted'."""
        ch_engine = CountryHopperEngine(self.pricing, DATA_WEEKENDS)
        # Choose a far-future date guaranteed not to have a live cache entry
        bcn_mxp = next(r for r in ch_engine.get_onward_routes("Spain", "BCN") if r.get("to_hub") == "MXP")
        hop_price = ch_engine.calculate_accurate_hop_price(bcn_mxp, "2029-05-18")
        self.assertFalse(hop_price["is_live"])
        # Format price on unquoted flight
        fmt = self.pricing.format_money(None)
        self.assertEqual(fmt, "Unquoted")

    def test_budget_dialog_provenance_and_source_tags(self):
        """BudgetCustomizerDialog shows exact price source, source tags, and compare action."""
        from budget_dialog import BudgetCustomizerDialog
        cache_key = "BRS_KEF_KEF_2027-12-11_2027-12-13"
        self.pricing.cache[cache_key] = {
            "price_gbp": 142,
            "out_price": 70,
            "ret_price": 72,
            "source": "Live Google Flights (easyJet Direct)",
            "is_live": True,
            "updated_at": "2026-11-29T20:00:00"
        }
        try:
            pricing_res = self.pricing.get_trip_pricing(self.dummy_item, origin_override="BRS")
            dlg = BudgetCustomizerDialog(self.dummy_item, pricing_res, self.pricing)
            # Check price source line in Card 1
            self.assertTrue(hasattr(dlg, "f_prov_lbl"))
            self.assertIn("Price Source", dlg.f_prov_lbl.text())
            self.assertIn("Live Google Flights", dlg.f_prov_lbl.text())

            # Check footer breakdown source tags
            self.assertIn("[Google Flights]", dlg.breakdown_detail.text())
            self.assertIn("[Booking.com]", dlg.breakdown_detail.text())
            self.assertIn("[Club Tariff]", dlg.breakdown_detail.text())

            # Check compare action exists
            self.assertTrue(hasattr(dlg, "open_flight_price_sources"))
        finally:
            if cache_key in self.pricing.cache:
                del self.pricing.cache[cache_key]

    def test_fixture_card_exact_source_badge(self):
        """FixtureCard displays '🔵 Google Flights' when source is Google Flights."""
        cache_key = "BRS_KEF_KEF_2027-12-11_2027-12-13"
        self.pricing.cache[cache_key] = {
            "price_gbp": 142,
            "out_price": 70,
            "ret_price": 72,
            "source": "Live Google Flights (easyJet Direct)",
            "is_live": True
        }
        try:
            pricing_res = self.pricing.get_trip_pricing(self.dummy_item, origin_override="BRS")
            card = FixtureCard(self.dummy_item, pricing_res, self.pricing, is_dark=True)
            self.assertEqual(card.prov_badge.text(), "🔵 Google Flights")
            self.assertIn("Source: Live Google Flights", card.price_lbl.toolTip())
        finally:
            if cache_key in self.pricing.cache:
                del self.pricing.cache[cache_key]

if __name__ == "__main__":
    unittest.main()
