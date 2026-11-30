# -*- coding: utf-8 -*-
"""Unit tests for the FlightSyncDialog and FlightSyncWorker components."""

import sys
import unittest
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from core.pricing_engine import PricingEngine
from ui.dialogs.flight_sync_dialog import FlightSyncDialog, FlightSyncWorker

app = QApplication.instance()
if not app:
    app = QApplication(sys.argv)

class TestFlightSyncDialog(unittest.TestCase):
    def setUp(self):
        self.pricing_engine = PricingEngine()
        self.sample_trips = [
            {
                "id": "berlin-test",
                "city": "Berlin",
                "gateway": "BER",
                "date": "2026-12-04"
            },
            {
                "id": "munich-test",
                "city": "Munich",
                "gateway": "MUC",
                "date": "2026-12-11"
            }
        ]
        self.dialog = FlightSyncDialog(self.pricing_engine, all_trips=self.sample_trips)

    def tearDown(self):
        self.dialog.close()

    def test_dialog_initialization(self):
        self.assertIsNotNone(self.dialog)
        self.assertEqual(self.dialog.origin_combo.count(), 5)
        self.assertEqual(self.dialog.scope_combo.count(), 2)
        self.assertEqual(self.dialog.table.columnCount(), 5)
        self.assertTrue(self.dialog.btn_start.isEnabled())
        self.assertFalse(self.dialog.btn_stop.isEnabled())

    def test_assemble_routes_fixtures_scope(self):
        self.dialog.scope_combo.setCurrentIndex(0) # fixtures
        routes = self.dialog._assemble_routes()
        self.assertGreater(len(routes), 0)
        destinations = [r["destination"] for r in routes]
        self.assertIn("BER", destinations)
        self.assertIn("MUC", destinations)

    def test_assemble_routes_all_corridors_scope(self):
        self.dialog.scope_combo.setCurrentIndex(1) # all_corridors
        routes = self.dialog._assemble_routes()
        self.assertGreaterEqual(len(routes), 12)
        destinations = [r["destination"] for r in routes]
        self.assertIn("PRG", destinations)
        self.assertIn("ZRH", destinations)
        self.assertIn("VIE", destinations)

    def test_table_row_insertion(self):
        sample_info = {
            "origin": "LON",
            "destination": "BER",
            "city": "Berlin",
            "start_date": "2026-12-04",
            "end_date": "2026-12-06",
            "price_gbp": 48,
            "carrier": "Ryanair",
            "flight_time": "1h 50m",
            "source": "Google Flights",
            "success": True
        }
        self.dialog._on_route_synced(sample_info)
        self.assertEqual(self.dialog.table.rowCount(), 1)
        self.assertIn("LON ➔ BER", self.dialog.table.item(0, 0).text())
        self.assertEqual(self.dialog.table.item(0, 3).text(), "£48")
        self.assertIn("Google Flights", self.dialog.table.item(0, 4).text())

    def test_worker_signals_and_run(self):
        mock_routes = [{
            "origin": "LON",
            "destination": "BER",
            "city": "Berlin",
            "start_date": "2026-12-04",
            "end_date": "2026-12-06"
        }]
        worker = FlightSyncWorker(self.pricing_engine, mock_routes, allow_api=False, force=False)
        worker.cancel()
        self.assertTrue(worker.is_cancelled)

if __name__ == "__main__":
    unittest.main()
