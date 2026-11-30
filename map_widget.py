# -*- coding: utf-8 -*-
"""Interactive World & European Vector Map Widget for PyQt6.
Renders real geographic country polygons from GeoJSON using Mercator projection,
departure airport flight arcs, inter-city railway tracks with toggle,
glowing arena location pins, clickable country flight search, hover tooltips,
and click-to-view itinerary interactions.
"""

import os
import json
import math
import webbrowser
from PyQt6.QtCore import Qt, QRectF, QPointF, pyqtSignal, QDate
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QComboBox, QDateEdit
)
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QPainterPath, QFont, QFontMetrics, QCursor
)
from trips_data import AIRPORT_COORDINATES
from train_engine import TRAIN_ROUTES

COUNTRY_FLAGS = {
    "Germany": "🇩🇪",
    "Switzerland": "🇨🇭",
    "Czech Republic": "🇨🇿",
    "Czechia": "🇨🇿",
    "Austria": "🇦🇹",
    "Sweden": "🇸🇪",
    "Finland": "🇫🇮",
    "France": "🇫🇷",
    "Italy": "🇮🇹",
    "Poland": "🇵🇱",
    "United Kingdom": "🇬🇧",
    "UK (EIHL)": "🇬🇧",
    "Hungary": "🇭🇺",
    "Slovakia": "🇸🇰",
    "United States of America": "🇺🇸",
    "United States": "🇺🇸",
    "Canada": "🇨🇦",
    "Spain": "🇪🇸",
    "Netherlands": "🇳🇱",
    "Norway": "🇳🇴",
    "Denmark": "🇩🇰",
    "Belgium": "🇧🇪",
    "Ireland": "🇮🇪",
    "Japan": "🇯🇵",
}

WORLD_GEOJSON_PATH = os.path.join(os.path.dirname(__file__), "world_geo.json")
EUROPE_GEOJSON_PATH = os.path.join(os.path.dirname(__file__), "europe_geo.json")

COUNTRY_COLORS = {
    "Germany": "#f59e0b",
    "Switzerland": "#ef4444",
    "Czech Republic": "#3b82f6",
    "Czechia": "#3b82f6",
    "Austria": "#f97316",
    "Sweden": "#06b6d4",
    "France": "#a855f7",
    "Poland": "#ec4899",
    "Italy": "#10b981",
    "Hungary": "#14b8a6",
    "Finland": "#38bdf8",
    "United Kingdom": "#22c55e",
    "UK (EIHL)": "#22c55e",
    "United States of America": "#38bdf8",
    "United States": "#38bdf8",
    "USA": "#38bdf8",
    "Canada": "#ef4444",
    "Emerging": "#eab308"
}

BOUNDS_WORLD = {
    "min_lon": -170.0,
    "max_lon": 180.0,
    "min_lat": -58.0,
    "max_lat": 78.0
}

BOUNDS_EUROPE = {
    "min_lon": -12.0,
    "max_lon": 34.0,
    "min_lat": 35.0,
    "max_lat": 69.0
}

BOUNDS_NORTH_AMERICA = {
    "min_lon": -128.0,
    "max_lon": -65.0,
    "min_lat": 24.0,
    "max_lat": 56.0
}

def mercator_project(lat, lon):
    """Accurate Spherical Mercator projection coordinates."""
    rlat = math.radians(max(-85.0, min(85.0, lat)))
    rlon = math.radians(lon)
    x = rlon
    tan_val = math.tan(max(0.001, math.pi / 4.0 + rlat / 2.0))
    y = math.log(max(1e-7, tan_val))
    return x, y

def point_to_segment_distance(px, py, x1, y1, x2, y2):
    """Calculates perpendicular distance from point (px, py) to line segment (x1, y1) - (x2, y2)."""
    dx = x2 - x1
    dy = y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    t = ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)
    t = max(0.0, min(1.0, t))
    proj_x = x1 + t * dx
    proj_y = y1 + t * dy
    return math.hypot(px - proj_x, py - proj_y)

class EuropeanHockeyMapWidget(QWidget):
    trip_selected = pyqtSignal(dict)
    filter_country_requested = pyqtSignal(str)
    show_deals_requested = pyqtSignal()

    def __init__(self, pricing_engine, trips, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.trips = trips
        self.filtered_trips = list(trips)
        self._coord_clusters = {}
        self._rebuild_coord_clusters()
        self.is_dark = self.pricing_engine.config.get("theme", "dark") == "dark" if self.pricing_engine else True
        self.show_trains = True
        self.view_mode = "world"

        # Initialize to World Bounds
        self.min_lon = BOUNDS_WORLD["min_lon"]
        self.max_lon = BOUNDS_WORLD["max_lon"]
        self.min_lat = BOUNDS_WORLD["min_lat"]
        self.max_lat = BOUNDS_WORLD["max_lat"]

        self.m_x0, self.m_y0 = mercator_project(self.min_lat, self.min_lon)
        self.m_x1, self.m_y1 = mercator_project(self.max_lat, self.max_lon)

        self.zoom = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.last_mouse_pos = None
        self.press_pos = None

        self.hovered_item = None
        self.hovered_train = None
        self.hovered_country = None
        self.hover_pos = None

        self.country_render_paths = {}
        self.country_statuses = {}
        self.country_prices = {}

        self.geo_features = self.load_geojson()
        self.country_names = [
            f.get("properties", {}).get("name")
            for f in self.geo_features
            if f.get("properties", {}).get("name")
        ]
        for c in self.country_names:
            self.country_statuses[c] = "queued"

        self.selected_month = "SOONEST"
        self.custom_start_date = "2026-11-20"
        self.custom_end_date = "2026-11-22"
        self.setMouseTracking(True)
        self.setMinimumSize(450, 420)
        self.init_overlay_controls()
        self.set_theme(self.is_dark)

        # Initialize background world flight queue worker
        from ui.workers import WorldFlightQueueWorker
        origin = self.pricing_engine.config.get("origin", "BRS")
        self.queue_worker = WorldFlightQueueWorker(
            self.pricing_engine,
            self.country_names,
            self.trips,
            origin=origin,
            month_filter=self.selected_month,
            custom_start_date=self.custom_start_date,
            custom_end_date=self.custom_end_date,
            parent=self
        )
        self.queue_worker.country_status_changed.connect(self.on_country_status_changed)
        self.queue_worker.queue_progress.connect(self.on_queue_progress)

        if os.environ.get("QT_QPA_PLATFORM") != "offscreen":
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(700, self._auto_start_queue)

    def _auto_start_queue(self):
        """Starts background world flight scanner after initial window frame is shown."""
        if hasattr(self, "queue_worker") and self.queue_worker and not self.queue_worker.isRunning():
            self.queue_worker.start()

    def load_geojson(self):
        target = WORLD_GEOJSON_PATH if os.path.exists(WORLD_GEOJSON_PATH) else EUROPE_GEOJSON_PATH
        if os.path.exists(target):
            try:
                with open(target, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    return data.get("features", [])
            except Exception as e:
                print("Error loading geojson:", e)
        return []

    def init_overlay_controls(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        
        top_row = QHBoxLayout()
        top_row.setSpacing(6)

        # Quick View Preset Buttons (World vs Europe vs North America)
        self.world_view_btn = QPushButton("World Map")
        self.world_view_btn.setFixedHeight(28)
        self.world_view_btn.setToolTip("View full global world map")
        self.world_view_btn.clicked.connect(self.set_world_view)
        top_row.addWidget(self.world_view_btn)

        self.europe_view_btn = QPushButton("Europe Zoom")
        self.europe_view_btn.setFixedHeight(28)
        self.europe_view_btn.setToolTip("Zoom to European hockey heartlands")
        self.europe_view_btn.clicked.connect(self.set_europe_view)
        top_row.addWidget(self.europe_view_btn)

        self.na_view_btn = QPushButton("North America (NHL)")
        self.na_view_btn.setFixedHeight(28)
        self.na_view_btn.setToolTip("Zoom to North American NHL arenas across USA and Canada")
        self.na_view_btn.clicked.connect(self.set_north_america_view)
        top_row.addWidget(self.na_view_btn)

        # Month and Season selection dropdown
        self.month_combo = QComboBox()
        self.month_combo.setObjectName("pillCombo")
        self.month_combo.setFixedHeight(28)
        self.month_combo.setToolTip("Filter map flight prices and hockey trips by month or best season deal")
        self.month_combo.addItem("Soonest (Nov 2026)", "SOONEST")
        self.month_combo.addItem("Best Deal (All Season)", "LOWEST")
        self.month_combo.addItem("November 2026", "2026-11")
        self.month_combo.addItem("December 2026", "2026-12")
        self.month_combo.addItem("January 2027", "2027-01")
        self.month_combo.addItem("February 2027", "2027-02")
        self.month_combo.addItem("March 2027", "2027-03")
        self.month_combo.addItem("Custom Dates...", "CUSTOM")
        self.month_combo.currentIndexChanged.connect(self.on_month_filter_changed)
        top_row.addWidget(self.month_combo)

        # Interactive Departure & Return Date Pickers (calendar popups)
        self.lbl_dep = QLabel("Out:")
        self.lbl_dep.setStyleSheet("color: #94a3b8; font-weight: bold; font-size: 11px;")
        top_row.addWidget(self.lbl_dep)

        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDisplayFormat("yyyy-MM-dd")
        self.date_from.setDate(QDate(2026, 11, 20))
        self.date_from.setToolTip("Select outbound travel departure date (calendar popup)")
        self.date_from.setFixedHeight(30)
        self.date_from.setFixedWidth(120)
        self.date_from.dateChanged.connect(self.on_date_pickers_changed)
        top_row.addWidget(self.date_from)

        self.lbl_ret = QLabel("Ret:")
        self.lbl_ret.setStyleSheet("color: #94a3b8; font-weight: bold; font-size: 11px;")
        top_row.addWidget(self.lbl_ret)

        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDisplayFormat("yyyy-MM-dd")
        self.date_to.setDate(QDate(2026, 11, 22))
        self.date_to.setToolTip("Select return travel date (calendar popup)")
        self.date_to.setFixedHeight(30)
        self.date_to.setFixedWidth(120)
        self.date_to.dateChanged.connect(self.on_date_pickers_changed)
        top_row.addWidget(self.date_to)

        self.btn_apply_dates = QPushButton("Scan Dates")
        self.btn_apply_dates.setProperty("class", "secondaryBtn")
        self.btn_apply_dates.setFixedHeight(30)
        self.btn_apply_dates.setToolTip("Scan map flight prices for selected calendar dates")
        self.btn_apply_dates.clicked.connect(self.on_apply_custom_dates)
        top_row.addWidget(self.btn_apply_dates)

        top_row.addStretch()

        # Railway toggle button
        self.train_toggle_btn = QPushButton("Rail Lines: ON")
        self.train_toggle_btn.setFixedHeight(28)
        self.train_toggle_btn.setCheckable(True)
        self.train_toggle_btn.setChecked(True)
        self.train_toggle_btn.setToolTip("Toggle inter-city railway tracks on/off")
        self.train_toggle_btn.clicked.connect(self.toggle_trains)
        top_row.addWidget(self.train_toggle_btn)

        self.zoom_in_btn = QPushButton("+")
        self.zoom_in_btn.setFixedSize(28, 28)
        self.zoom_in_btn.setToolTip("Zoom In")
        self.zoom_in_btn.clicked.connect(self.zoom_in)
        top_row.addWidget(self.zoom_in_btn)

        self.zoom_out_btn = QPushButton("-")
        self.zoom_out_btn.setFixedSize(28, 28)
        self.zoom_out_btn.setToolTip("Zoom Out")
        self.zoom_out_btn.clicked.connect(self.zoom_out)
        top_row.addWidget(self.zoom_out_btn)

        self.reset_btn = QPushButton("Reset")
        self.reset_btn.setFixedHeight(28)
        self.reset_btn.setToolTip("Reset Map View")
        self.reset_btn.clicked.connect(self.reset_view)
        top_row.addWidget(self.reset_btn)

        self.web_map_btn = QPushButton("Web Map")
        self.web_map_btn.setFixedHeight(28)
        self.web_map_btn.setToolTip("Open full interactive satellite & street map in browser")
        self.web_map_btn.clicked.connect(self.open_web_map)
        top_row.addWidget(self.web_map_btn)

        # Queue telemetry and controls row
        queue_row = QHBoxLayout()
        queue_row.setSpacing(6)

        self.badge_found = QLabel("● 0 Priced")
        self.badge_fetching = QLabel("● Scanner Idle")
        self.badge_queued = QLabel(f"● {len(self.country_names)} Queued")
        self.badge_noflight = QLabel("● 0 None")

        queue_row.addWidget(self.badge_found)
        queue_row.addWidget(self.badge_fetching)
        queue_row.addWidget(self.badge_queued)
        queue_row.addWidget(self.badge_noflight)

        queue_row.addStretch()

        self.country_select_combo = QComboBox()
        self.country_select_combo.setFixedHeight(26)
        self.country_select_combo.setToolTip("Select any country to find the cheapest route with connecting flights & trains")
        self.country_select_combo.addItem("💡 Route Finder: Select Country...", "")
        for c in sorted(self.country_names):
            flag = COUNTRY_FLAGS.get(c, "🌍")
            self.country_select_combo.addItem(f"{flag} {c}", c)
        self.country_select_combo.currentIndexChanged.connect(self.on_country_select_combo_changed)
        queue_row.addWidget(self.country_select_combo)

        self.btn_view_deals = QPushButton("Ranked Deals")
        self.btn_view_deals.setFixedHeight(26)
        self.btn_view_deals.setToolTip("View ranked and sortable flight deals leaderboard across all world destinations")
        self.btn_view_deals.clicked.connect(self.show_deals_requested.emit)
        queue_row.addWidget(self.btn_view_deals)

        self.btn_restart_queue = QPushButton("Restart Queue")
        self.btn_restart_queue.setFixedHeight(26)
        self.btn_restart_queue.setToolTip("Drop the current queue and re-scan all world flight prices")
        self.btn_restart_queue.clicked.connect(self.restart_queue)
        queue_row.addWidget(self.btn_restart_queue)

        self.btn_pause_queue = QPushButton("Pause")
        self.btn_pause_queue.setFixedHeight(26)
        self.btn_pause_queue.setToolTip("Pause or resume the background flight scanner")
        self.btn_pause_queue.clicked.connect(self.toggle_pause_queue)
        queue_row.addWidget(self.btn_pause_queue)

        layout.addLayout(top_row)
        layout.addLayout(queue_row)
        layout.addStretch()
        self.set_theme(self.is_dark)

    def set_world_view(self):
        self.view_mode = "world"
        self.min_lon = BOUNDS_WORLD["min_lon"]
        self.max_lon = BOUNDS_WORLD["max_lon"]
        self.min_lat = BOUNDS_WORLD["min_lat"]
        self.max_lat = BOUNDS_WORLD["max_lat"]
        self.m_x0, self.m_y0 = mercator_project(self.min_lat, self.min_lon)
        self.m_x1, self.m_y1 = mercator_project(self.max_lat, self.max_lon)
        self.reset_view()

    def set_europe_view(self):
        self.view_mode = "europe"
        self.min_lon = BOUNDS_EUROPE["min_lon"]
        self.max_lon = BOUNDS_EUROPE["max_lon"]
        self.min_lat = BOUNDS_EUROPE["min_lat"]
        self.max_lat = BOUNDS_EUROPE["max_lat"]
        self.m_x0, self.m_y0 = mercator_project(self.min_lat, self.min_lon)
        self.m_x1, self.m_y1 = mercator_project(self.max_lat, self.max_lon)
        self.reset_view()

    def set_north_america_view(self):
        self.view_mode = "north_america"
        self.min_lon = BOUNDS_NORTH_AMERICA["min_lon"]
        self.max_lon = BOUNDS_NORTH_AMERICA["max_lon"]
        self.min_lat = BOUNDS_NORTH_AMERICA["min_lat"]
        self.max_lat = BOUNDS_NORTH_AMERICA["max_lat"]
        self.m_x0, self.m_y0 = mercator_project(self.min_lat, self.min_lon)
        self.m_x1, self.m_y1 = mercator_project(self.max_lat, self.max_lon)
        self.reset_view()

    def toggle_trains(self):
        self.show_trains = self.train_toggle_btn.isChecked()
        self.train_toggle_btn.setText("Rail Lines: ON" if self.show_trains else "Rail Lines: OFF")
        self.update()

    def on_date_pickers_changed(self):
        s = self.date_from.date().toString("yyyy-MM-dd")
        e = self.date_to.date().toString("yyyy-MM-dd")
        self.custom_start_date = s
        self.custom_end_date = e
        idx = self.month_combo.findData("CUSTOM")
        if idx >= 0 and self.month_combo.currentIndex() != idx:
            self.month_combo.blockSignals(True)
            self.month_combo.setCurrentIndex(idx)
            self.month_combo.blockSignals(False)
            self.selected_month = "CUSTOM"

    def on_apply_custom_dates(self):
        s = self.date_from.date().toString("yyyy-MM-dd")
        e = self.date_to.date().toString("yyyy-MM-dd")
        self.custom_start_date = s
        self.custom_end_date = e
        self.selected_month = "CUSTOM"
        self.drop_and_repopulate_queue(custom_start_date=s, custom_end_date=e)

    def on_month_filter_changed(self, index):
        val = self.month_combo.currentData()
        if not val:
            val = "SOONEST"
        self.selected_month = val
        date_map = {
            "SOONEST": ("2026-11-20", "2026-11-22"),
            "LOWEST": ("2026-12-11", "2026-12-13"),
            "2026-11": ("2026-11-20", "2026-11-22"),
            "2026-12": ("2026-12-11", "2026-12-13"),
            "2027-01": ("2027-01-15", "2027-01-17"),
            "2027-02": ("2027-02-12", "2027-02-14"),
            "2027-03": ("2027-03-12", "2027-03-14"),
        }
        if val in date_map:
            s, e = date_map[val]
            self.custom_start_date = s
            self.custom_end_date = e
            if hasattr(self, "date_from") and hasattr(self, "date_to"):
                self.date_from.blockSignals(True)
                self.date_to.blockSignals(True)
                self.date_from.setDate(QDate.fromString(s, "yyyy-MM-dd"))
                self.date_to.setDate(QDate.fromString(e, "yyyy-MM-dd"))
                self.date_from.blockSignals(False)
                self.date_to.blockSignals(False)
            self.drop_and_repopulate_queue(new_month=val, custom_start_date=s, custom_end_date=e)
        elif val == "CUSTOM":
            s = self.date_from.date().toString("yyyy-MM-dd")
            e = self.date_to.date().toString("yyyy-MM-dd")
            self.custom_start_date = s
            self.custom_end_date = e
            self.drop_and_repopulate_queue(custom_start_date=s, custom_end_date=e)

    def on_country_status_changed(self, country_name, status, data):
        self.country_statuses[country_name] = status
        if data:
            self.country_prices[country_name] = data
        self.update()

    def on_queue_progress(self, found, fetching, queued, no_flights, current_country):
        if hasattr(self, "badge_found"):
            self.badge_found.setText(f"● {found} Priced")
            if current_country:
                self.badge_fetching.setText(f"● {current_country}...")
            elif fetching > 0:
                self.badge_fetching.setText(f"● {fetching} Scanning")
            else:
                self.badge_fetching.setText("● Scanner Idle")
            self.badge_queued.setText(f"● {queued} Queued")
            self.badge_noflight.setText(f"● {no_flights} None")
            if hasattr(self, "btn_view_deals"):
                if found > 0 and (queued > 0 or fetching > 0):
                    self.btn_view_deals.setText(f"Ranked Deals ({found})")
                elif queued == 0 and fetching == 0 and found > 0:
                    self.btn_view_deals.setText(f"🏆 Ranked Deals ({found})")
                    self.btn_view_deals.setStyleSheet("background: #0284c7; color: #fff; font-weight: 800; border: 1px solid #38bdf8;")

    def restart_queue(self):
        origin = self.pricing_engine.config.get("origin", "BRS")
        self.drop_and_repopulate_queue(origin, new_month=self.selected_month, custom_start_date=self.custom_start_date, custom_end_date=self.custom_end_date)

    def drop_and_repopulate_queue(self, new_origin=None, new_month=None, custom_start_date=None, custom_end_date=None):
        if new_month:
            self.selected_month = new_month
        if custom_start_date is not None:
            self.custom_start_date = custom_start_date
        if custom_end_date is not None:
            self.custom_end_date = custom_end_date
        if hasattr(self, "queue_worker") and self.queue_worker:
            self.queue_worker.drop_and_repopulate(
                new_origin=new_origin,
                new_month=self.selected_month,
                custom_start_date=self.custom_start_date,
                custom_end_date=self.custom_end_date
            )
            self.country_statuses = {c: "queued" for c in self.country_names}
            self.country_prices.clear()
            if not self.queue_worker.isRunning() and os.environ.get("QT_QPA_PLATFORM") != "offscreen":
                self.queue_worker.start()
            self.update()

    def on_country_select_combo_changed(self, idx):
        if idx <= 0:
            return
        country = self.country_select_combo.itemData(idx)
        if country:
            self.open_country_dialog(country)
            self.country_select_combo.blockSignals(True)
            self.country_select_combo.setCurrentIndex(0)
            self.country_select_combo.blockSignals(False)

    def toggle_pause_queue(self):
        if hasattr(self, "queue_worker") and self.queue_worker:
            is_paused = self.queue_worker.toggle_pause()
            if hasattr(self, "btn_pause_queue"):
                self.btn_pause_queue.setText("Resume" if is_paused else "Pause")

    def set_theme(self, is_dark):
        self.is_dark = is_dark
        btn_style = (
            "QPushButton { background: rgba(30, 34, 46, 0.9); color: #fff; border: 1px solid rgba(255,255,255,0.18); border-radius: 6px; font-weight: bold; padding: 2px 8px; } "
            "QPushButton:hover { background: #0284c7; }"
            if is_dark else
            "QPushButton { background: rgba(255, 255, 255, 0.95); color: #0f172a; border: 1px solid rgba(0,0,0,0.18); border-radius: 6px; font-weight: bold; padding: 2px 8px; } "
            "QPushButton:hover { background: #0284c7; color: #fff; }"
        )
        combo_style = (
            "QComboBox { background: rgba(30, 34, 46, 0.9); color: #fff; border: 1px solid rgba(255,255,255,0.18); border-radius: 6px; font-weight: bold; padding: 2px 10px; } "
            "QComboBox::drop-down { border: none; } "
            "QComboBox QAbstractItemView { background: #1e222e; color: #fff; selection-background-color: #0284c7; }"
            if is_dark else
            "QComboBox { background: rgba(255, 255, 255, 0.95); color: #0f172a; border: 1px solid rgba(0,0,0,0.18); border-radius: 6px; font-weight: bold; padding: 2px 10px; } "
            "QComboBox::drop-down { border: none; } "
            "QComboBox QAbstractItemView { background: #ffffff; color: #0f172a; selection-background-color: #0284c7; }"
        )
        date_style = (
            "QDateEdit { background: rgba(30, 34, 46, 0.9); color: #fff; border: 1px solid rgba(255,255,255,0.18); border-radius: 6px; font-weight: bold; padding: 2px 6px; } "
            "QDateEdit::drop-down { border: none; } "
            "QCalendarWidget QWidget { background: #1e222e; color: #fff; }"
            if is_dark else
            "QDateEdit { background: rgba(255, 255, 255, 0.95); color: #0f172a; border: 1px solid rgba(0,0,0,0.18); border-radius: 6px; font-weight: bold; padding: 2px 6px; } "
            "QDateEdit::drop-down { border: none; } "
            "QCalendarWidget QWidget { background: #ffffff; color: #0f172a; }"
        )
        ctrl_btns = [
            getattr(self, "world_view_btn", None),
            getattr(self, "europe_view_btn", None),
            getattr(self, "na_view_btn", None),
            getattr(self, "zoom_in_btn", None),
            getattr(self, "zoom_out_btn", None),
            getattr(self, "reset_btn", None),
            getattr(self, "web_map_btn", None),
            getattr(self, "train_toggle_btn", None),
            getattr(self, "btn_view_deals", None),
            getattr(self, "btn_restart_queue", None),
            getattr(self, "btn_pause_queue", None),
            getattr(self, "btn_apply_dates", None),
        ]
        for b in ctrl_btns:
            if b:
                b.setStyleSheet(btn_style)

        if hasattr(self, "month_combo"):
            self.month_combo.setStyleSheet(combo_style)
        if hasattr(self, "country_select_combo"):
            self.country_select_combo.setStyleSheet(combo_style)
        if hasattr(self, "date_from"):
            self.date_from.setStyleSheet(date_style)
        if hasattr(self, "date_to"):
            self.date_to.setStyleSheet(date_style)
        if hasattr(self, "lbl_dep"):
            self.lbl_dep.setStyleSheet(f"color: {'#94a3b8' if is_dark else '#475569'}; font-weight: bold; font-size: 11px;")
        if hasattr(self, "lbl_ret"):
            self.lbl_ret.setStyleSheet(f"color: {'#94a3b8' if is_dark else '#475569'}; font-weight: bold; font-size: 11px;")

        if hasattr(self, "badge_found"):
            if is_dark:
                self.badge_found.setStyleSheet("background: rgba(16, 185, 129, 0.25); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.5); padding: 2px 7px; border-radius: 5px; font-weight: 700; font-size: 11px;")
                self.badge_fetching.setStyleSheet("background: rgba(245, 158, 11, 0.25); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.5); padding: 2px 7px; border-radius: 5px; font-weight: 700; font-size: 11px;")
                self.badge_queued.setStyleSheet("background: rgba(99, 102, 241, 0.25); color: #818cf8; border: 1px solid rgba(99, 102, 241, 0.5); padding: 2px 7px; border-radius: 5px; font-weight: 700; font-size: 11px;")
                self.badge_noflight.setStyleSheet("background: rgba(100, 116, 139, 0.25); color: #94a3b8; border: 1px solid rgba(100, 116, 139, 0.5); padding: 2px 7px; border-radius: 5px; font-weight: 700; font-size: 11px;")
            else:
                self.badge_found.setStyleSheet("background: rgba(16, 185, 129, 0.15); color: #059669; border: 1px solid rgba(16, 185, 129, 0.4); padding: 2px 7px; border-radius: 5px; font-weight: 700; font-size: 11px;")
                self.badge_fetching.setStyleSheet("background: rgba(245, 158, 11, 0.15); color: #b45309; border: 1px solid rgba(245, 158, 11, 0.4); padding: 2px 7px; border-radius: 5px; font-weight: 700; font-size: 11px;")
                self.badge_queued.setStyleSheet("background: rgba(99, 102, 241, 0.15); color: #4338ca; border: 1px solid rgba(99, 102, 241, 0.4); padding: 2px 7px; border-radius: 5px; font-weight: 700; font-size: 11px;")
                self.badge_noflight.setStyleSheet("background: rgba(100, 116, 139, 0.15); color: #475569; border: 1px solid rgba(100, 116, 139, 0.4); padding: 2px 7px; border-radius: 5px; font-weight: 700; font-size: 11px;")
        self.update()

    def _rebuild_coord_clusters(self):
        """Groups filtered trips by approximate geographic coordinate to support spiderfying overlapping fixtures."""
        self._coord_clusters = {}
        for item in self.filtered_trips:
            lat = item.get("lat")
            lon = item.get("lon")
            if lat and lon:
                key = (round(lat, 3), round(lon, 3))
                if key not in self._coord_clusters:
                    self._coord_clusters[key] = []
                self._coord_clusters[key].append(item)

    def get_item_screen_point(self, item):
        """Calculates precise screen coordinates for an arena pin, applying radial spiderfy when fixtures share an arena."""
        lat = item.get("lat")
        lon = item.get("lon")
        if not lat or not lon:
            return None

        base_pt = self.geo_to_widget(lat, lon)
        key = (round(lat, 3), round(lon, 3))
        cluster = getattr(self, "_coord_clusters", {}).get(key, [])
        if len(cluster) <= 1:
            return base_pt

        offset_r = 12.5 if self.view_mode != "world" or self.zoom > 1.2 else 8.0
        try:
            idx = cluster.index(item)
        except ValueError:
            idx = 0

        angle = (2.0 * math.pi * idx) / len(cluster) - (math.pi / 2.0)
        return QPointF(base_pt.x() + offset_r * math.cos(angle), base_pt.y() + offset_r * math.sin(angle))

    def update_trips(self, active_trips):
        self.filtered_trips = active_trips
        self._rebuild_coord_clusters()
        self.update()

    def zoom_in(self):
        self.zoom = min(self.zoom * 1.3, 6.0)
        self.update()

    def zoom_out(self):
        self.zoom = max(self.zoom / 1.3, 0.6)
        self.update()

    def reset_view(self):
        self.zoom = 1.0
        self.pan_x = 0.0
        self.pan_y = 0.0
        self.update()

    def geo_to_widget(self, lat, lon):
        w = max(10, self.width())
        h = max(10, self.height())
        pad = 18

        mx, my = mercator_project(lat, lon)

        dx = (self.m_x1 - self.m_x0) or 1.0
        dy = (self.m_y1 - self.m_y0) or 1.0

        norm_x = (mx - self.m_x0) / dx
        norm_y = (self.m_y1 - my) / dy

        avail_w = w - 2 * pad
        avail_h = h - 2 * pad

        base_x = pad + norm_x * avail_w
        base_y = pad + norm_y * avail_h

        cx = w / 2.0 + self.pan_x
        cy = h / 2.0 + self.pan_y

        final_x = cx + (base_x - w / 2.0) * self.zoom
        final_y = cy + (base_y - h / 2.0) * self.zoom
        return QPointF(final_x, final_y)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w = self.width()
        h = self.height()

        # 1. Background Sea / Ocean
        sea_col = QColor("#11141c") if self.is_dark else QColor("#dbeafe")
        painter.fillRect(0, 0, w, h, sea_col)

        # Subtle Latitude/Longitude Grid
        grid_pen = QPen(QColor(255, 255, 255, 12) if self.is_dark else QColor(0, 0, 0, 16), 1, Qt.PenStyle.DashLine)
        painter.setPen(grid_pen)
        for lat_val in range(-40, 80, 20):
            p1 = self.geo_to_widget(lat_val, self.min_lon)
            p2 = self.geo_to_widget(lat_val, self.max_lon)
            painter.drawLine(p1, p2)
        for lon_val in range(-120, 180, 40):
            p1 = self.geo_to_widget(self.min_lat, lon_val)
            p2 = self.geo_to_widget(self.max_lat, lon_val)
            painter.drawLine(p1, p2)

        # 2. Render World Country Polygons & Build Hit-Test Paths
        self.country_render_paths.clear()

        # Identify countries with active hockey packages
        hockey_countries = {
            t.get("country", ""): True for t in self.trips if t.get("country")
        }

        default_land_fill = QColor("#1e2330") if self.is_dark else QColor("#f1f5f9")
        hockey_land_fill = QColor("#222c3f") if self.is_dark else QColor("#e0f2fe")
        hover_land_fill = QColor(56, 189, 248, 85) if self.is_dark else QColor(2, 132, 199, 70)

        land_stroke = QColor("#333b4e") if self.is_dark else QColor("#cbd5e1")
        hover_stroke = QColor("#38bdf8") if self.is_dark else QColor("#0284c7")

        for feat in self.geo_features:
            c_name = feat.get("properties", {}).get("name", "")
            if not c_name:
                continue

            geom = feat.get("geometry", {})
            g_type = geom.get("type")
            coords = geom.get("coordinates", [])

            c_path = QPainterPath()
            if g_type == "Polygon":
                for ring in coords:
                    self.append_ring_to_path(c_path, ring)
            elif g_type == "MultiPolygon":
                for poly in coords:
                    for ring in poly:
                        self.append_ring_to_path(c_path, ring)

            self.country_render_paths[c_name] = c_path

            # Determine polygon styling based on background queue state
            is_hover = (self.hovered_country == c_name)
            status = self.country_statuses.get(c_name, "queued")

            if is_hover:
                painter.setBrush(QBrush(hover_land_fill))
                painter.setPen(QPen(hover_stroke, 2.4))
            elif status == "found":
                # State 1: We have a price! (Vibrant Emerald / Ice Green)
                painter.setBrush(QBrush(QColor(16, 185, 129, 140) if self.is_dark else QColor(16, 185, 129, 110)))
                painter.setPen(QPen(QColor(52, 211, 153, 210) if self.is_dark else QColor(5, 150, 105, 210), 1.3))
            elif status == "fetching":
                # State 2: Actively getting the price! (Glowing Amber / Gold)
                painter.setBrush(QBrush(QColor(245, 158, 11, 190) if self.is_dark else QColor(217, 119, 6, 170)))
                painter.setPen(QPen(QColor(251, 191, 36, 255) if self.is_dark else QColor(180, 83, 9, 255), 2.2))
            elif status == "queued":
                # State 3: Queued, waiting to be fetched! (Blueprint Indigo / Muted Blue)
                painter.setBrush(QBrush(QColor(99, 102, 241, 75) if self.is_dark else QColor(99, 102, 241, 55)))
                painter.setPen(QPen(QColor(129, 140, 248, 140) if self.is_dark else QColor(79, 70, 229, 140), 1.0))
            elif status == "no_flights":
                # State 4: Did not get anything / No flights! (Muted Dark Slate / Faded Charcoal)
                painter.setBrush(QBrush(QColor(51, 65, 85, 110) if self.is_dark else QColor(148, 163, 184, 90)))
                painter.setPen(QPen(QColor(71, 85, 105, 140) if self.is_dark else QColor(100, 116, 139, 140), 0.9))
            else:
                painter.setBrush(QBrush(default_land_fill))
                painter.setPen(QPen(land_stroke, 0.9))

            painter.drawPath(c_path)

        # 3. Inter-City Railway Tracks (Toggleable, mainly Europe)
        if self.show_trains:
            for route in TRAIN_ROUTES:
                c1 = route["coords"][0]
                c2 = route["coords"][1]
                p1 = self.geo_to_widget(c1[0], c1[1])
                p2 = self.geo_to_widget(c2[0], c2[1])

                is_train_hover = (self.hovered_train == route)

                base_pen = QPen(QColor(217, 119, 6, 180 if is_train_hover else 120), 3.0 if is_train_hover else 2.0)
                base_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                painter.setPen(base_pen)
                painter.drawLine(p1, p2)

                tie_pen = QPen(QColor(251, 191, 36, 255 if is_train_hover else 180), 1.5, Qt.PenStyle.DashLine)
                painter.setPen(tie_pen)
                painter.drawLine(p1, p2)

        # 4. Departure Airport Pin & Glow (e.g. Bristol BRS / London LON)
        origin_code = self.pricing_engine.config.get("origin", "BRS")
        origin_info = AIRPORT_COORDINATES.get(origin_code, AIRPORT_COORDINATES["BRS"])
        origin_pt = self.geo_to_widget(origin_info["lat"], origin_info["lon"])

        painter.setBrush(QBrush(QColor(2, 132, 199, 45)))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(origin_pt, 16 * self.zoom, 16 * self.zoom)

        painter.setBrush(QBrush(QColor("#0284c7")))
        painter.setPen(QPen(QColor("#ffffff"), 2))
        painter.drawEllipse(origin_pt, 6, 6)

        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.setPen(QColor("#60cdff" if self.is_dark else "#0067c0"))
        painter.drawText(QPointF(origin_pt.x() + 9, origin_pt.y() - 6), f"✈️ {origin_code} ({origin_info['name']})")

        # 5. Flight Arcs from Departure Airport to Curated Destinations
        arc_pen = QPen(QColor(2, 132, 199, 70) if self.is_dark else QColor(2, 132, 199, 50), 1.4, Qt.PenStyle.DotLine)
        painter.setPen(arc_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        for item in self.filtered_trips:
            lat = item.get("lat")
            lon = item.get("lon")
            if lat and lon:
                dest_pt = self.geo_to_widget(lat, lon)
                arc_path = QPainterPath()
                arc_path.moveTo(origin_pt)
                mid_x = (origin_pt.x() + dest_pt.x()) / 2.0
                mid_y = min(origin_pt.y(), dest_pt.y()) - 22.0 * self.zoom
                arc_path.quadTo(QPointF(mid_x, mid_y), dest_pt)
                painter.drawPath(arc_path)

        # 6. Arena Location Pins
        # Draw spiderfy connector lines for venues with multiple fixtures
        if self.view_mode != "world" or self.zoom > 1.2:
            spoke_pen = QPen(QColor(56, 189, 248, 80) if self.is_dark else QColor(2, 132, 199, 80), 1.0, Qt.PenStyle.DashLine)
            painter.setPen(spoke_pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for key, cluster in getattr(self, "_coord_clusters", {}).items():
                if len(cluster) > 1 and len(cluster) <= 8:
                    base_pt = self.geo_to_widget(key[0], key[1])
                    for c_item in cluster:
                        s_pt = self.get_item_screen_point(c_item)
                        if s_pt:
                            painter.drawLine(base_pt, s_pt)

        for item in self.filtered_trips:
            pt = self.get_item_screen_point(item)
            if not pt:
                continue

            is_hover = (self.hovered_item == item)
            country = item.get("country", "Germany")
            is_nhl = ("NHL" in str(item.get("league", "")).upper() or "nhl" in item.get("id", "").lower())
            if is_nhl:
                c_hex = "#38bdf8" if country != "Canada" else "#ef4444"
            else:
                c_hex = COUNTRY_COLORS.get(country, "#f59e0b")
            base_col = QColor(c_hex)

            radius = 9.0 if is_hover else (7.0 if is_nhl else 6.0)
            halo_alpha = 130 if is_hover else (55 if is_nhl else 35)
            painter.setBrush(QBrush(QColor(base_col.red(), base_col.green(), base_col.blue(), halo_alpha)))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(pt, radius + (8 if is_hover else 3.5), radius + (8 if is_hover else 3.5))

            painter.setBrush(QBrush(base_col))
            painter.setPen(QPen(QColor("#ffffff"), 2.0 if is_hover else 1.4))
            painter.drawEllipse(pt, radius, radius)

            # High-contrast center pip for pin definition
            painter.setBrush(QBrush(QColor("#ffffff" if is_hover else "#0f172a")))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawEllipse(pt, 2.0, 2.0)

        # 7. Hover Tooltips
        if self.hovered_item and self.hover_pos:
            self.draw_tooltip(painter, self.hovered_item, self.hover_pos)
        elif self.hovered_train and self.hover_pos:
            self.draw_train_tooltip(painter, self.hovered_train, self.hover_pos)
        elif self.hovered_country and self.hover_pos:
            self.draw_country_tooltip(painter, self.hovered_country, self.hover_pos)

    def append_ring_to_path(self, path, ring):
        if not ring:
            return
        first = True
        for pt in ring:
            lon, lat = pt[0], pt[1]
            wp = self.geo_to_widget(lat, lon)
            if first:
                path.moveTo(wp)
                first = False
            else:
                path.lineTo(wp)
        path.closeSubpath()

    def draw_tooltip(self, painter, item, pos):
        pricing = self.pricing_engine.get_trip_pricing(item)
        matchup = item.get("matchup", item.get("title", ""))
        arena = item.get("arena", "")
        city = item.get("city", "")
        f_p = pricing.get("flight_gbp")
        a_p = pricing.get("all_in_standing_gbp") or pricing.get("total_standing_gbp")
        if f_p is not None:
            price_line = f"✈️ Flights from £{f_p} rtn • All-in ~£{a_p}"
        else:
            ground_gbp = pricing.get("ground_standing_gbp") or ((pricing.get('standing_gbp') or 18) + (pricing.get('hotel_est_gbp') or 60))
            price_line = f"✈️ Flights Unquoted • Tkt+Hotel ~£{ground_gbp}"

        lines = [
            f"🏒 {matchup}",
            f"📍 {arena} • {city}",
            price_line,
            "👉 Click to view full matchday itinerary"
        ]
        self.render_floating_card(painter, lines, pos)

    def draw_train_tooltip(self, painter, route, pos):
        name = route.get("name") or f"{route.get('city_a', '')} ➔ {route.get('city_b', '')}"
        dur = route.get("duration", "")
        freq = route.get("frequency", route.get("freq", "Every 30–60 mins"))
        price_gbp = route.get("price_gbp")
        price_eur = route.get("price_eur")
        if price_gbp:
            fare = f"£{price_gbp:.0f} (~€{price_eur or 0:.0f})"
        else:
            fare = route.get("fare", "Standard Regional Fare")

        lines = [
            f"🚆 {name}",
            f"⏱️ Duration: {dur} • Freq: {freq}",
            f"🎫 Standard Fare: {fare}",
            "👉 Click to search official train tickets"
        ]
        self.render_floating_card(painter, lines, pos)

    def draw_country_tooltip(self, painter, country_name, pos):
        origin = self.pricing_engine.config.get("origin", "BRS")
        status = self.country_statuses.get(country_name, "queued")
        data = self.country_prices.get(country_name, {})

        if status == "found":
            price = data.get("price_gbp", 0)
            city = data.get("city", country_name)
            gw = data.get("gateway", "")
            hockey_cnt = data.get("hockey_count", 0)
            dates_str = data.get("dates_formatted", "")
            dates_line = f"Dates: {dates_str}" if dates_str else ""
            if hockey_cnt > 0:
                lines = [
                    f"{country_name} • {hockey_cnt} Curated Weekend Packages",
                    f"Return Flights from £{price} from {origin} ({gw} • {city})",
                ]
                if dates_line:
                    lines.append(dates_line)
                lines.extend([
                    "Status: Verified Lowest Weekend Fare",
                    "Click for Full Travel Guide & Booking"
                ])
            else:
                lines = [
                    f"{country_name} • Return Flights from £{price}",
                    f"Flights from {origin} to {city} ({gw})",
                ]
                if dates_line:
                    lines.append(dates_line)
                lines.extend([
                    "Status: Verified Global Gateway Route",
                    "Click to compare live flights & book"
                ])
        elif status == "fetching":
            lines = [
                country_name,
                f"Scanning live flight prices from {origin}...",
                "Status: Background Radar Scanner Active",
                "Price will update automatically"
            ]
        elif status == "queued":
            lines = [
                country_name,
                f"In Queue for Flight Radar Scan from {origin}",
                "Status: Waiting in Background Queue",
                "Click to scan this country immediately"
            ]
        else: # no_flights
            lines = [
                country_name,
                f"No direct scheduled routes from {origin}",
                "Status: Route Unscheduled or Remote",
                "Click to search connecting flights on Skyscanner"
            ]

        self.render_floating_card(painter, lines, pos)

    def render_floating_card(self, painter, lines, pos):
        font = QFont("Segoe UI", 9)
        painter.setFont(font)
        fm = QFontMetrics(font)

        padding = 10
        line_height = fm.height() + 3
        card_w = max(fm.horizontalAdvance(l) for l in lines) + padding * 2
        card_h = len(lines) * line_height + padding * 2 - 3

        rx = pos.x() + 14
        ry = pos.y() + 14
        if rx + card_w > self.width() - 10:
            rx = pos.x() - card_w - 14
        if ry + card_h > self.height() - 10:
            ry = pos.y() - card_h - 14

        bg_col = QColor(15, 23, 42, 235) if self.is_dark else QColor(255, 255, 255, 245)
        border_col = QColor(56, 189, 248, 180) if self.is_dark else QColor(2, 132, 199, 180)

        painter.setBrush(QBrush(bg_col))
        painter.setPen(QPen(border_col, 1.2))
        painter.drawRoundedRect(QRectF(rx, ry, card_w, card_h), 8, 8)

        for i, text in enumerate(lines):
            ty = ry + padding + (i + 1) * line_height - 4
            if i == 0:
                painter.setPen(QColor("#ffffff" if self.is_dark else "#0f172a"))
                painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            elif i == len(lines) - 1:
                painter.setPen(QColor("#38bdf8" if self.is_dark else "#0284c7"))
                painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Medium))
            else:
                painter.setPen(QColor("#cbd5e1" if self.is_dark else "#334155"))
                painter.setFont(QFont("Segoe UI", 9))
            painter.drawText(QPointF(rx + padding, ty), text)

    def mouseMoveEvent(self, event):
        pos = event.position()
        found_item = None
        found_train = None
        found_country = None

        if event.buttons() & Qt.MouseButton.LeftButton and self.last_mouse_pos:
            diff = pos - self.last_mouse_pos
            self.pan_x += diff.x()
            self.pan_y += diff.y()
            self.last_mouse_pos = pos
            self.update()
            return

        # 1. Check Arenas first (highest priority for precision clicks)
        for item in self.filtered_trips:
            pt = self.get_item_screen_point(item)
            if pt:
                dist = math.hypot(pos.x() - pt.x(), pos.y() - pt.y())
                if dist <= 12:
                    found_item = item
                    break

        # 2. Check Train tracks if enabled
        if not found_item and self.show_trains:
            for route in TRAIN_ROUTES:
                c1 = route["coords"][0]
                c2 = route["coords"][1]
                p1 = self.geo_to_widget(c1[0], c1[1])
                p2 = self.geo_to_widget(c2[0], c2[1])
                dist = point_to_segment_distance(pos.x(), pos.y(), p1.x(), p1.y(), p2.x(), p2.y())
                if dist <= 7.0:
                    found_train = route
                    break

        # 3. Check Country Polygons (World Map Hit-Testing)
        if not found_item and not found_train:
            for c_name, path in list(self.country_render_paths.items()):
                if path.boundingRect().contains(pos) and path.contains(pos):
                    found_country = c_name
                    break

        needs_update = False
        if found_item != self.hovered_item:
            self.hovered_item = found_item
            needs_update = True
        if found_train != self.hovered_train:
            self.hovered_train = found_train
            needs_update = True
        if found_country != self.hovered_country:
            self.hovered_country = found_country
            needs_update = True

        if found_item or found_train or found_country:
            self.hover_pos = pos
            self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            if needs_update:
                self.update()
        else:
            self.hover_pos = None
            self.setCursor(QCursor(Qt.CursorShape.ArrowCursor))
            if needs_update:
                self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.press_pos = event.position()
            self.last_mouse_pos = event.position()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if getattr(self, "press_pos", None):
                diff = event.position() - self.press_pos
                if math.hypot(diff.x(), diff.y()) < 6.0:
                    if self.hovered_item:
                        item = self.hovered_item
                        from PyQt6.QtCore import QTimer
                        QTimer.singleShot(0, lambda: self.trip_selected.emit(item))
                    elif self.hovered_train and "booking_url" in self.hovered_train:
                        url = self.hovered_train["booking_url"]
                        from PyQt6.QtCore import QTimer
                        QTimer.singleShot(0, lambda: webbrowser.open(url))
                    elif self.hovered_country:
                        country = self.hovered_country
                        if hasattr(self, "queue_worker") and self.queue_worker:
                            self.queue_worker.prioritize_country(country)
                        from PyQt6.QtCore import QTimer
                        QTimer.singleShot(0, lambda: self.open_country_dialog(country))
            self.last_mouse_pos = None
            self.press_pos = None

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta > 0:
            self.zoom_in()
        else:
            self.zoom_out()

    def locate_country(self, country_name):
        """Highlights and centers the vector map on the requested country."""
        self.hovered_country = country_name

        # Auto-switch view preset based on country geography so venues are never off-screen
        is_na = country_name in ["United States of America", "United States", "USA", "Canada"]
        if is_na and self.view_mode != "north_america":
            self.set_north_america_view()
        elif not is_na and self.view_mode == "world":
            self.set_europe_view()

        for feat in self.geo_features:
            props = feat.get("properties", {})
            if props.get("name") == country_name:
                geom = feat.get("geometry", {})
                coords = geom.get("coordinates", [])
                pts = []
                def extract_pts(c_list):
                    if isinstance(c_list, list):
                        if len(c_list) == 2 and isinstance(c_list[0], (int, float)):
                            pts.append(c_list)
                        else:
                            for sub in c_list:
                                extract_pts(sub)
                extract_pts(coords)
                if pts:
                    avg_lon = sum(p[0] for p in pts) / len(pts)
                    avg_lat = sum(p[1] for p in pts) / len(pts)
                    mx, my = mercator_project(avg_lat, avg_lon)
                    self.zoom = 1.8
                    w = max(100, self.width())
                    h = max(100, self.height())
                    sx = w / (self.m_x1 - self.m_x0)
                    sy = h / (self.m_y1 - self.m_y0)
                    scale = min(sx, sy) * self.zoom
                    cx = (self.m_x0 + self.m_x1) / 2.0
                    cy = (self.m_y0 + self.m_y1) / 2.0
                    self.pan_x = (cx - mx) * scale
                    self.pan_y = (my - cy) * scale
                    break
        self.update()

    def open_country_dialog(self, country_name):
        from ui.dialogs.country_flights_dialog import CountryFlightsDialog
        parent_win = self.window() if self.window() else self
        flight_data = self.country_prices.get(country_name)
        if not flight_data:
            from core.world_destinations import get_country_destination_data
            origin = self.pricing_engine.config.get("origin", "BRS")
            flight_data = get_country_destination_data(
                country_name,
                origin,
                self.pricing_engine,
                self.trips,
                month_filter=self.selected_month,
                custom_start_date=self.custom_start_date,
                custom_end_date=self.custom_end_date
            )
            self.country_prices[country_name] = flight_data
            if flight_data.get("status") == "found":
                self.country_statuses[country_name] = "found"
            elif flight_data.get("status") == "no_flights":
                self.country_statuses[country_name] = "no_flights"
            self.update()

        dlg = CountryFlightsDialog(
            country_name,
            self.pricing_engine,
            self.trips,
            is_dark=self.is_dark,
            flight_data=flight_data,
            custom_start_date=self.custom_start_date,
            custom_end_date=self.custom_end_date,
            origin=self.origin if hasattr(self, "origin") and self.origin else None,
            parent=parent_win
        )
        dlg.exec()
        if getattr(dlg, "selected_trip", None):
            t = dlg.selected_trip
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(20, lambda: self.trip_selected.emit(t))
        elif getattr(dlg, "selected_country_filter", None):
            c = dlg.selected_country_filter
            from PyQt6.QtCore import QTimer
            QTimer.singleShot(20, lambda: self.filter_country_requested.emit(c))

    def open_web_map(self):
        """Generates a standalone Leaflet OpenStreetMap with arena pins and railway lines."""
        origin_code = self.pricing_engine.config.get("origin", "BRS")
        origin_info = AIRPORT_COORDINATES.get(origin_code, AIRPORT_COORDINATES["BRS"])
        
        markers_js = []
        markers_js.append(
            f"L.marker([{origin_info['lat']}, {origin_info['lon']}], {{title: 'Departure: {origin_code}'}})"
            f".bindPopup('<b>Departure Airport: {origin_code} ({origin_info['name']})</b>').addTo(map);"
        )

        for item in self.filtered_trips:
            lat = item.get("lat")
            lon = item.get("lon")
            if lat and lon:
                title = item.get("matchup", item.get("title", "")).replace("'", "\\'")
                arena = item.get("arena", "").replace("'", "\\'")
                city = item.get("city", "").replace("'", "\\'")
                p = self.pricing_engine.get_trip_pricing(item)
                flight_p = p.get("flight_gbp")
                all_in_p = p.get("all_in_standing_gbp") or p.get("total_standing_gbp")
                if flight_p is not None:
                    price_html = f"<b>Flights from:</b> £{flight_p} rtn • <b>All-in:</b> ~£{all_in_p}"
                else:
                    ground_gbp = p.get("ground_standing_gbp") or ((p.get('standing_gbp') or 18) + (p.get('hotel_est_gbp') or 60))
                    price_html = f"<b>Flights:</b> Unquoted • <b>Tkt+Hotel:</b> ~£{ground_gbp}"
                popup_html = (
                    f"<b>{title}</b><br>{arena} • {city}<br>"
                    f"{price_html}"
                )
                markers_js.append(
                    f"L.circleMarker([{lat}, {lon}], {{radius: 7, color: '#0284c7', fillColor: '#38bdf8', fillOpacity: 0.9}})"
                    f".bindPopup('{popup_html}').addTo(map);"
                )

        lines_js = []
        for route in TRAIN_ROUTES:
            c1 = route["coords"][0]
            c2 = route["coords"][1]
            r_name = (route.get("name") or f"{route.get('city_a', '')} ➔ {route.get('city_b', '')}").replace("'", "\\'")
            dur = route.get("duration", "")
            fare = f"£{route.get('price_gbp', 0):.0f}" if route.get("price_gbp") else route.get("fare", "")
            lines_js.append(
                f"L.polyline([[{c1[0]}, {c1[1]}], [{c2[0]}, {c2[1]}]], {{color: '#f59e0b', weight: 3, dashArray: '5, 8'}})"
                f".bindPopup('<b>{r_name}</b><br>{dur} • {fare}').addTo(map);"
            )

        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Global Flight & Hockey Radar Map</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        html, body, #map {{ height: 100%; margin: 0; padding: 0; background: #0f172a; }}
    </style>
</head>
<body>
    <div id="map"></div>
    <script>
        var map = L.map('map').setView([50.5, 10.0], 5);
        L.tileLayer('https://{{s}}.basemaps.cartocdn.com/dark_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{
            attribution: '&copy; OpenStreetMap &copy; CARTO',
            maxZoom: 18
        }}).addTo(map);

        {chr(10).join(markers_js)}
        {chr(10).join(lines_js)}
    </script>
</body>
</html>
"""
        web_map_path = os.path.join(os.path.dirname(__file__), "web_map.html")
        try:
            with open(web_map_path, "w", encoding="utf-8") as f:
                f.write(html_content)
            webbrowser.open(f"file://{os.path.abspath(web_map_path)}")
        except Exception as e:
            print("Error creating web map:", e)
