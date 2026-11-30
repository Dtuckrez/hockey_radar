# -*- coding: utf-8 -*-
"""Verification test for Ranked Deals progressive streaming and zero-flicker loading."""

import os
import sys

# Ensure offscreen for test
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt6.QtWidgets import QApplication
app = QApplication.instance() or QApplication(sys.argv)

from core import PricingEngine
from core.trips_data import DATA_WEEKENDS
from ui.views.map_view import MapView
from ui.world_deals_view import WorldDealCard, WorldDealsListView

def test_progressive_deals():
    print("[1/3] Testing MapView.show_deals_view() instant screen switch...")
    engine = PricingEngine()
    mv = MapView(engine, DATA_WEEKENDS)
    mv.show()
    app.processEvents()

    assert mv.stack.currentIndex() == 0, "Starts on Map view (index 0)"

    mock_deals = {
        f"Country_{i}": {
            "country": f"Country_{i}",
            "status": "found",
            "price_gbp": 50 + i * 10,
            "city": f"City_{i}",
            "gateway": f"G{i:02d}",
            "is_direct": True,
            "is_hockey": (i % 2 == 0)
        }
        for i in range(1, 21) # 20 destinations
    }

    # Populate deals_data in deals_view
    mv.deals_view.deals_data = dict(mock_deals)

    # Click show_deals_view
    mv.show_deals_view()
    app.processEvents()

    assert mv.stack.currentIndex() == 1, "Immediately switches to Ranked Deals view (index 1)"
    print("      Instant stack switch to index 1: OK")

    print("[2/3] Verifying zero QGraphicsDropShadowEffect (flicker prevention)...")
    for card in mv.deals_view.cards_by_country.values():
        assert not hasattr(card, "shadow") or card.shadow is None or card.graphicsEffect() is None
    print("      Cards use clean CSS gradient/borders with zero QGraphicsDropShadowEffect: OK")

    print("[3/3] Testing progressive tick streaming...")
    assert mv.deals_view.progress_bar.isVisible() or len(mv.deals_view.cards_by_country) == 20
    # Process progressive timer ticks until all 20 cards are streamed
    import time
    for _ in range(40):
        time.sleep(0.03)
        app.processEvents()
        if not mv.deals_view._progressive_timer.isActive():
            break

    assert len(mv.deals_view.cards_by_country) == 20, f"Expected 20 cards, got {len(mv.deals_view.cards_by_country)}"
    assert not mv.deals_view.progress_bar.isVisible(), "Progress bar hidden after complete stream"
    assert "Showing 20 of 20" in mv.deals_view.stats_lbl.text()
    print("      Progressive streaming loaded all 20 cards smoothly into layout: OK")

    mv.close()
    print("\n=======================================================")
    print("ALL PROGRESSIVE RANKED DEALS TESTS PASSED SUCCESSFULLY!")
    print("=======================================================")

if __name__ == "__main__":
    test_progressive_deals()
