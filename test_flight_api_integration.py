# -*- coding: utf-8 -*-
"""Verification tests for Live Flight API integration, Settings API testing, and Provenance badges."""

import sys
import unittest
from PyQt6.QtWidgets import QApplication

# Ensure QApplication exists for widgets
app = QApplication.instance() or QApplication(sys.argv)

from core.flight_api_client import FlightApiClient, IATA_AIRLINE_NAMES
from pricing_engine import PricingEngine
from settings_dialog import SettingsDialog
from ui.fixture_card import FixtureCard
from ui.views.alert_planner_view import AlertPlannerView

class TestFlightApiIntegration(unittest.TestCase):

    def setUp(self):
        self.pricing_engine = PricingEngine()

    def test_iata_dictionary_coverage(self):
        """Verifies major European and global carriers are decoded."""
        self.assertEqual(IATA_AIRLINE_NAMES.get("CX"), "Cathay Pacific")
        self.assertEqual(IATA_AIRLINE_NAMES.get("BA"), "British Airways")
        self.assertEqual(IATA_AIRLINE_NAMES.get("U2"), "easyJet")
        self.assertEqual(IATA_AIRLINE_NAMES.get("FR"), "Ryanair")
        self.assertEqual(IATA_AIRLINE_NAMES.get("LH"), "Lufthansa")
        self.assertEqual(IATA_AIRLINE_NAMES.get("KL"), "KLM Royal Dutch Airlines")

    def test_flight_api_client_unconfigured_defaults(self):
        """Verifies unconfigured client behavior."""
        client = FlightApiClient({})
        self.assertFalse(client.is_configured())
        self.assertEqual(client.get_configured_provider_name(), "None (Baselines Only)")
        success, msg = client.test_connection()
        self.assertFalse(success)
        self.assertIn("No API credentials configured", msg)

    def test_kiwi_provider_detection(self):
        """Verifies Kiwi Tequila API key configuration detection and provider name."""
        client = FlightApiClient({"kiwi_api_key": "dummy_test_key_12345"})
        self.assertTrue(client.is_configured())
        self.assertEqual(client.get_configured_provider_name(), "Kiwi.com (Tequila API)")

    def test_pricing_engine_api_hooks(self):
        """Verifies PricingEngine exposes API status and testing methods."""
        self.assertTrue(hasattr(self.pricing_engine, "test_flight_api_connection"))
        self.assertTrue(hasattr(self.pricing_engine, "get_flight_api_provider_name"))
        success, msg = self.pricing_engine.test_flight_api_connection()
        self.assertFalse(success)  # Expected since default config has no keys

    def test_settings_dialog_api_fields(self):
        """Verifies SettingsDialog instantiates API credential inputs and test button."""
        dlg = SettingsDialog(self.pricing_engine)
        self.assertTrue(hasattr(dlg, "amadeus_env_combo"))
        self.assertTrue(hasattr(dlg, "amadeus_id"))
        self.assertTrue(hasattr(dlg, "amadeus_secret"))
        self.assertTrue(hasattr(dlg, "serpapi_edit"))
        self.assertTrue(hasattr(dlg, "btn_test_api"))
        self.assertTrue(hasattr(dlg, "lbl_api_status"))
        
        # Test clicking Test Connection without keys
        dlg.amadeus_id.setText("")
        dlg.amadeus_secret.setText("")
        dlg.searchapi_edit.setText("")
        dlg.serpapi_edit.setText("")
        dlg.on_test_api_clicked()
        self.assertIn("Enter Amadeus, SearchApi, or SerpApi", dlg.lbl_api_status.text())

        # Test Hotel API widgets
        self.assertTrue(hasattr(dlg, "rapidapi_edit"))
        self.assertTrue(hasattr(dlg, "btn_test_hotel"))
        self.assertTrue(hasattr(dlg, "lbl_hotel_status"))
        dlg.rapidapi_edit.setText("")
        dlg.on_test_hotel_clicked()
        self.assertIn("Enter RapidAPI Key", dlg.lbl_hotel_status.text())

    def test_hotel_api_client(self):
        """Verifies HotelApiClient modular initialization and test behavior."""
        from core.hotel_api_client import HotelApiClient
        client = HotelApiClient({})
        self.assertFalse(client.is_configured())
        self.assertEqual(client.get_configured_provider_name(), "None (Curated Baselines)")
        success, msg = client.test_connection()
        self.assertFalse(success)
        self.assertIn("No RapidAPI Key configured", msg)

    def test_fixture_card_provenance_badges(self):
        """Verifies FixtureCard renders appropriate provenance badges."""
        item = {
            "id": "test_card_1",
            "league": "DEL",
            "home_team": "Eisbären Berlin",
            "away_team": "Adler Mannheim",
            "date": "2026-11-20",
            "flights": "Bristol to Berlin",
            "city": "Berlin",
            "country": "Germany"
        }
        
        # 1. Unquoted / No Live API or Cache
        p_base = {"flight_gbp": None, "all_in_standing_gbp": None, "is_live": False, "is_api": False}
        card_base = FixtureCard(item, p_base, self.pricing_engine)
        self.assertIsNotNone(card_base.prov_badge)
        self.assertIn("Unquoted", card_base.prov_badge.text())

        # 2. Live Cache
        p_cache = {"flight_gbp": 82, "all_in_standing_gbp": 192, "is_live": True, "is_api": False}
        card_cache = FixtureCard(item, p_cache, self.pricing_engine)
        self.assertIn("Live Cache", card_cache.prov_badge.text())

        # 3. Live API
        p_api = {"flight_gbp": 79, "all_in_standing_gbp": 189, "is_live": True, "is_api": True, "source": "Amadeus GDS"}
        card_api = FixtureCard(item, p_api, self.pricing_engine)
        self.assertIn("Live API", card_api.prov_badge.text())

    def test_alert_planner_provenance_badges(self):
        """Verifies AlertPlannerView renders cards with provenance badges."""
        view = AlertPlannerView(self.pricing_engine)
        alerts = self.pricing_engine.alerts
        self.assertGreater(len(alerts), 0)
        view.render_view()
        # Ensure cards grid has rendered
        self.assertGreater(view.cards_grid.count(), 0)

if __name__ == "__main__":
    unittest.main()
