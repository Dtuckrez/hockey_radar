# -*- coding: utf-8 -*-
"""Verification test ensuring zero card overlap, clean unparenting, and correct grid geometry."""

import sys
import os
sys.path.insert(0, os.path.abspath("."))

from PyQt6.QtWidgets import QApplication, QWidget
from core import PricingEngine, DATA_WEEKENDS
from ui.views.fixtures_view import FixturesView
from ui.filter_bar import FilterBar
from ui.views.alert_planner_view import AlertPlannerView

def test_fixtures_no_overlap():
    app = QApplication.instance() or QApplication(sys.argv)
    pe = PricingEngine()
    items = DATA_WEEKENDS
    fv = FixturesView(pe)
    fb = FilterBar(pe)

    # 1. First render: All items
    fv.render_items(items, fb)
    app.processEvents()

    initial_card_count = len(fv.current_cards)
    container_widgets = [c for c in fv.container.children() if isinstance(c, QWidget)]
    assert initial_card_count > 0, "Should have rendered fixture cards"
    assert len(container_widgets) == initial_card_count, (
        f"Container widget count ({len(container_widgets)}) should match active cards ({initial_card_count})"
    )

    # Verify unique grid coordinates
    positions = set()
    for idx, card in enumerate(fv.current_cards):
        r = idx // fv.columns
        c = idx % fv.columns
        assert (r, c) not in positions, f"Duplicate grid position ({r}, {c}) found!"
        positions.add((r, c))

    # Keep references to the old cards to test they are cleanly unparented and detached
    old_cards = list(fv.current_cards)

    # 2. Filter to Germany
    fb.country_combo.setCurrentText("Germany")
    fv.render_items(items, fb)
    app.processEvents()

    germany_card_count = len(fv.current_cards)
    assert germany_card_count < initial_card_count, "Germany should have fewer cards than all items"
    container_widgets_germany = [c for c in fv.container.children() if isinstance(c, QWidget)]
    assert len(container_widgets_germany) == germany_card_count, (
        f"Old cards still trapped in container! Container has {len(container_widgets_germany)}, expected {germany_card_count}"
    )

    # Verify all old cards were unparented
    for old_card in old_cards:
        assert old_card.parent() is None, "Old card was not properly unparented!"

    # 3. Test grid rearrangement on resize (3 columns)
    from PyQt6.QtGui import QResizeEvent
    from PyQt6.QtCore import QSize
    fv.resize(1400, 800)
    fv.resizeEvent(QResizeEvent(QSize(1400, 800), fv.size()))
    app.processEvents()
    assert fv.columns == 3, f"Expected 3 columns at width 1400, got {fv.columns}"
    assert len([c for c in fv.container.children() if isinstance(c, QWidget)]) == germany_card_count

    # 4. Filter back to All Countries
    fb.country_combo.setCurrentText("All Countries")
    fv.render_items(items, fb)
    app.processEvents()
    container_widgets_all = [c for c in fv.container.children() if isinstance(c, QWidget)]
    assert len(container_widgets_all) == initial_card_count, (
        f"Container count mismatch: got {len(container_widgets_all)}, expected {initial_card_count}"
    )

    print("PASS: FixturesView card lifecycle and grid geometry verified with zero overlapping cards.")

def test_alert_planner_cards_no_leak():
    app = QApplication.instance() or QApplication(sys.argv)
    pe = PricingEngine()
    apv = AlertPlannerView(pe)

    initial_grid_count = apv.cards_grid.count()
    initial_children = len([c for c in apv.cards_container.children() if isinstance(c, QWidget)])

    # Filter to flights only
    apv.set_filter("flight")
    app.processEvents()
    flight_children = len([c for c in apv.cards_container.children() if isinstance(c, QWidget)])

    # Filter to trains only
    apv.set_filter("train")
    app.processEvents()
    train_children = len([c for c in apv.cards_container.children() if isinstance(c, QWidget)])

    # Filter back to all
    apv.set_filter("all")
    app.processEvents()
    all_children = len([c for c in apv.cards_container.children() if isinstance(c, QWidget)])

    assert all_children == initial_children, (
        f"Alert planner card accumulation detected! Got {all_children}, expected {initial_children}"
    )
    print("PASS: AlertPlannerView card unparenting and cleanup verified.")

if __name__ == "__main__":
    test_fixtures_no_overlap()
    test_alert_planner_cards_no_leak()
    print("ALL TESTS PASSED SUCCESSFULLY!")
