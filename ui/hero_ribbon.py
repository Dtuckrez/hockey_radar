# -*- coding: utf-8 -*-
"""Hero Quick-Stats Analytics Ribbon Component.
Displays 4 real-time interactive telemetry tiles:
1. Active Fixtures (Sort by Soonest Date)
2. Cheapest Flight (Sort by Lowest Flight Price)
3. Lowest All-in Total (Sort by Lowest Total Package Cost)
4. Pint Index Leader (Sort by Cheapest Matchday Beer)
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel

class ClickableTile(QFrame):
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "heroTile")
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class HeroRibbon(QFrame):
    sort_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "heroRibbon")
        self.setObjectName("heroRibbonFrame")
        self.active_sort = "date"
        self.init_ui()

    def init_ui(self):
        self.setMinimumHeight(48)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(6)

        # Tile 1: Total matches / Soonest Date
        self.tile1 = ClickableTile(self)
        self.tile1.setToolTip("Click to sort fixtures by Soonest Date")
        self.tile1.clicked.connect(lambda: self.on_tile_clicked("date"))
        t1_l = QVBoxLayout(self.tile1)
        t1_l.setContentsMargins(8, 4, 8, 4)
        t1_l.setSpacing(1)
        t1_t = QLabel("ACTIVE FIXTURES")
        t1_t.setObjectName("heroTileTitle")
        t1_t.setWordWrap(True)
        self.t1_val = QLabel("28 Fixtures")
        self.t1_val.setObjectName("heroTileValCyan")
        self.t1_val.setWordWrap(True)
        t1_l.addWidget(t1_t)
        t1_l.addWidget(self.t1_val)
        layout.addWidget(self.tile1)

        # Tile 2: Lowest flight
        self.tile2 = ClickableTile(self)
        self.tile2.setToolTip("Click to sort fixtures by Cheapest Flight Price")
        self.tile2.clicked.connect(lambda: self.on_tile_clicked("flight_price"))
        t2_l = QVBoxLayout(self.tile2)
        t2_l.setContentsMargins(8, 4, 8, 4)
        t2_l.setSpacing(1)
        t2_t = QLabel("CHEAPEST FLIGHT")
        t2_t.setObjectName("heroTileTitle")
        t2_t.setWordWrap(True)
        self.t2_val = QLabel("From £48 rtn")
        self.t2_val.setObjectName("heroTileValGreen")
        self.t2_val.setWordWrap(True)
        t2_l.addWidget(t2_t)
        t2_l.addWidget(self.t2_val)
        layout.addWidget(self.tile2)

        # Tile 3: Lowest All-in Total
        self.tile3 = ClickableTile(self)
        self.tile3.setToolTip("Click to sort fixtures by Lowest All-in Package Cost")
        self.tile3.clicked.connect(lambda: self.on_tile_clicked("total_price"))
        t3_l = QVBoxLayout(self.tile3)
        t3_l.setContentsMargins(8, 4, 8, 4)
        t3_l.setSpacing(1)
        t3_t = QLabel("LOWEST ALL-IN")
        t3_t.setObjectName("heroTileTitle")
        t3_t.setWordWrap(True)
        self.t3_val = QLabel("From £174")
        self.t3_val.setObjectName("heroTileValAmber")
        self.t3_val.setWordWrap(True)
        t3_l.addWidget(t3_t)
        t3_l.addWidget(self.t3_val)
        layout.addWidget(self.tile3)

        # Tile 4: Pint Index
        self.tile4 = ClickableTile(self)
        self.tile4.setToolTip("Click to sort fixtures by Cheapest Pint / Beer Price")
        self.tile4.clicked.connect(lambda: self.on_tile_clicked("beer_price"))
        t4_l = QVBoxLayout(self.tile4)
        t4_l.setContentsMargins(8, 4, 8, 4)
        t4_l.setSpacing(1)
        t4_t = QLabel("PINT INDEX")
        t4_t.setObjectName("heroTileTitle")
        t4_t.setWordWrap(True)
        self.t4_val = QLabel("€2.10 (Prague)")
        self.t4_val.setObjectName("heroTileValPurple")
        self.t4_val.setWordWrap(True)
        t4_l.addWidget(t4_t)
        t4_l.addWidget(self.t4_val)
        layout.addWidget(self.tile4)

    def on_tile_clicked(self, sort_key):
        self.set_active_sort(sort_key)
        self.sort_requested.emit(sort_key)

    def set_active_sort(self, sort_key):
        self.active_sort = sort_key
        self.tile1.setProperty("active", "true" if sort_key == "date" else "false")
        self.tile2.setProperty("active", "true" if sort_key == "flight_price" else "false")
        self.tile3.setProperty("active", "true" if sort_key == "total_price" else "false")
        self.tile4.setProperty("active", "true" if sort_key == "beer_price" else "false")
        for t in (self.tile1, self.tile2, self.tile3, self.tile4):
            t.style().unpolish(t)
            t.style().polish(t)

    def update_metrics(self, filtered_items, pricing_engine, current_sort=None):
        if current_sort:
            self.set_active_sort(current_sort)

        if not filtered_items:
            self.t1_val.setText("0 Fixtures")
            self.t2_val.setText("N/A")
            self.t3_val.setText("N/A")
            self.t4_val.setText("N/A")
            return

        valid_items = [x for x in filtered_items if x.get("status") != "break"]
        if valid_items:
            # Pre-calculate pricing dictionaries for valid items
            trip_pricings = [pricing_engine.get_trip_pricing(x) for x in valid_items]

            quoted_flights = [p["flight_gbp"] for p in trip_pricings if p.get("flight_gbp") is not None]
            cheapest_flight = min(quoted_flights) if quoted_flights else None

            quoted_all_in = [
                (p.get("all_in_standing_gbp") or p.get("total_standing_gbp"))
                for p in trip_pricings
                if (p.get("all_in_standing_gbp") or p.get("total_standing_gbp")) is not None
            ]
            cheapest_all_in = min(quoted_all_in) if quoted_all_in else None
            cheapest_beer_item = min(valid_items, key=lambda x: x.get("pint_index_gbp", 5.0))

            self.t1_val.setText(f"{len(filtered_items)} Fixtures")
            if cheapest_flight is not None:
                self.t2_val.setText(f"From {pricing_engine.format_money(cheapest_flight)} rtn")
            else:
                self.t2_val.setText("Scan Flights")

            if cheapest_all_in is not None:
                self.t3_val.setText(f"From {pricing_engine.format_money(cheapest_all_in)}")
            else:
                self.t3_val.setText("Check Live")
            self.t4_val.setText(f"{cheapest_beer_item.get('beer_price', '€2.10')} ({cheapest_beer_item.get('city')})")
        else:
            self.t1_val.setText(f"{len(filtered_items)} Fixtures (Breaks)")
            self.t2_val.setText("N/A")
            self.t3_val.setText("N/A")
            self.t4_val.setText("N/A")
