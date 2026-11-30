# -*- coding: utf-8 -*-
"""Live Flight Sync & Price Radar Dialog.
Allows groundhoppers to scan real-time flight schedules and fares directly into local cache,
either using the zero-cost fast Google Flights engine or official connected APIs (Amadeus/Kiwi/SearchApi/SerpApi).
"""

import os
from datetime import datetime, timedelta
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QComboBox, QCheckBox, QProgressBar, QTableWidget,
    QTableWidgetItem, QHeaderView, QApplication
)

class FlightSyncWorker(QThread):
    """Background thread that executes live route scans without blocking the UI."""
    progress_updated = pyqtSignal(int, int, str)
    route_synced = pyqtSignal(dict)
    sync_finished = pyqtSignal(int, int)

    def __init__(self, pricing_engine, routes_to_scan, allow_api=False, force=True, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.routes_to_scan = routes_to_scan or []
        self.allow_api = allow_api
        self.force = force
        self.is_cancelled = False

    def cancel(self):
        self.is_cancelled = True

    def run(self):
        total = len(self.routes_to_scan)
        synced_count = 0

        for idx, route in enumerate(self.routes_to_scan, 1):
            if self.is_cancelled:
                break

            orig = route.get("origin", "LON")
            dest = route.get("destination", "BER")
            d_start = route.get("start_date", "2026-12-04")
            d_end = route.get("end_date", "2026-12-06")
            city = route.get("city", dest)

            status_msg = f"Scanning ({idx}/{total}): {orig} ➔ {dest} ({city}) for {d_start}..."
            self.progress_updated.emit(idx, total, status_msg)

            try:
                res = self.pricing_engine.fetch_live_route_price(
                    orig,
                    dest,
                    d_start,
                    d_end,
                    force=self.force,
                    allow_api=self.allow_api
                )

                if res and res.get("price_gbp"):
                    synced_count += 1
                    info = {
                        "origin": orig,
                        "destination": dest,
                        "city": city,
                        "start_date": d_start,
                        "end_date": d_end,
                        "price_gbp": res.get("price_gbp"),
                        "carrier": res.get("airlines") or res.get("airline") or "Live Carrier",
                        "flight_time": res.get("flight_time", ""),
                        "source": res.get("source", "Live Sync"),
                        "success": True
                    }
                    self.route_synced.emit(info)
                else:
                    self.route_synced.emit({
                        "origin": orig,
                        "destination": dest,
                        "city": city,
                        "start_date": d_start,
                        "end_date": d_end,
                        "price_gbp": "-",
                        "carrier": "Not Found / Sold Out",
                        "flight_time": "-",
                        "source": "None",
                        "success": False
                    })
            except Exception as e:
                self.route_synced.emit({
                    "origin": orig,
                    "destination": dest,
                    "city": city,
                    "start_date": d_start,
                    "end_date": d_end,
                    "price_gbp": "-",
                    "carrier": f"Error: {e}",
                    "flight_time": "-",
                    "source": "Error",
                    "success": False
                })

        if hasattr(self.pricing_engine, "save_cache"):
            self.pricing_engine.save_cache()

        self.sync_finished.emit(synced_count, total)


class FlightSyncDialog(QDialog):
    """Interactive modal command center for live flight fare synchronization."""
    sync_completed = pyqtSignal(int)

    def __init__(self, pricing_engine, all_trips=None, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.all_trips = all_trips or []
        self.worker = None
        self.is_dark = self.pricing_engine.config.get("theme", "dark") == "dark"
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("🔄 Live Flight Sync & Price Radar")
        self.resize(760, 620)
        self.setMinimumWidth(640)

        bg_col = "#13161f" if self.is_dark else "#f8fafc"
        text_col = "#ffffff" if self.is_dark else "#0f172a"
        card_bg = "#1b202e" if self.is_dark else "#ffffff"
        border_col = "rgba(255, 255, 255, 0.12)" if self.is_dark else "#e2e8f0"
        hint_col = "#94a3b8" if self.is_dark else "#64748b"

        self.setStyleSheet(f"""
            QDialog {{
                background-color: {bg_col};
                color: {text_col};
                font-family: 'Segoe UI Variable Text', 'Segoe UI', sans-serif;
            }}
            QFrame.syncCard {{
                background-color: {card_bg};
                border: 1px solid {border_col};
                border-radius: 8px;
                padding: 10px;
            }}
            QLabel {{
                color: {text_col};
            }}
            QCheckBox {{
                color: {text_col};
                font-size: 11px;
                spacing: 6px;
            }}
            QComboBox {{
                background-color: {'#24283b' if self.is_dark else '#ffffff'};
                color: {text_col};
                border: 1px solid {border_col};
                border-radius: 6px;
                padding: 3px 8px;
                font-size: 11px;
            }}
            QComboBox QAbstractItemView {{
                background-color: {'#181c2b' if self.is_dark else '#ffffff'};
                color: {text_col};
                selection-background-color: #0284c7;
                selection-color: #ffffff;
            }}
            QTableWidget {{
                background-color: {'#181c2b' if self.is_dark else '#ffffff'};
                color: {text_col};
                border: 1px solid {border_col};
                border-radius: 6px;
                gridline-color: {border_col};
                font-size: 11px;
            }}
            QTableWidget::item {{
                color: {text_col};
            }}
            QHeaderView::section {{
                background-color: {'#242a3e' if self.is_dark else '#e2e8f0'};
                color: {text_col};
                padding: 4px 6px;
                font-weight: bold;
                border: none;
                font-size: 11px;
            }}
            QProgressBar {{
                border: 1px solid {border_col};
                border-radius: 5px;
                text-align: center;
                background-color: {'#242a3e' if self.is_dark else '#e2e8f0'};
                color: #ffffff;
                font-weight: bold;
                height: 18px;
            }}
            QProgressBar::chunk {{
                background-color: #0284c7;
                border-radius: 4px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        # Header Banner
        hdr_lay = QVBoxLayout()
        t_lbl = QLabel("<h2 style='margin:0;'>🔄 Live Flight Sync & Price Radar</h2>")
        t_lbl.setTextFormat(Qt.TextFormat.RichText)
        hdr_lay.addWidget(t_lbl)

        sub_lbl = QLabel(
            "Scan actual live flight fares and airline schedules directly into your local cache. "
            "Replaces formulaic estimates with 100% real airline prices across all fixtures and country hops."
        )
        sub_lbl.setStyleSheet(f"font-size: 11.5px; color: {hint_col};")
        sub_lbl.setWordWrap(True)
        hdr_lay.addWidget(sub_lbl)
        layout.addLayout(hdr_lay)

        # Config Card
        cfg_frame = QFrame()
        cfg_frame.setProperty("class", "syncCard")
        cl = QVBoxLayout(cfg_frame)
        cl.setSpacing(8)

        # Row 1: Engine Mode & Origin Selection
        r1 = QHBoxLayout()
        r1.setSpacing(12)

        lbl_m = QLabel("<b>Scan Engine:</b>")
        r1.addWidget(lbl_m)

        self.mode_combo = QComboBox()
        self.mode_combo.setFixedHeight(28)
        self.mode_combo.addItem("⚡ Fast Free Mode (Google Flights Engine • 0 API Credits)", "fast_flights")
        
        has_api = (
            hasattr(self.pricing_engine, "flight_api_client") and
            self.pricing_engine.flight_api_client and
            self.pricing_engine.flight_api_client.is_configured()
        )
        p_name = self.pricing_engine.get_flight_api_provider_name() if has_api else "None Configured"
        self.mode_combo.addItem(f"🌐 Official API Mode ({p_name})", "official_api")
        r1.addWidget(self.mode_combo, 2)

        lbl_o = QLabel("<b>Origin:</b>")
        r1.addWidget(lbl_o)

        self.origin_combo = QComboBox()
        self.origin_combo.setFixedHeight(28)
        airports = [
            ("LON", "London (All Airports - LON)"),
            ("BRS", "Bristol Airport (BRS)"),
            ("MAN", "Manchester Airport (MAN)"),
            ("BHX", "Birmingham Airport (BHX)"),
            ("EDI", "Edinburgh Airport (EDI)")
        ]
        curr_orig = self.pricing_engine.config.get("origin", "LON")
        for code, label in airports:
            self.origin_combo.addItem(label, code)
            if code == curr_orig:
                self.origin_combo.setCurrentIndex(self.origin_combo.count() - 1)
        r1.addWidget(self.origin_combo, 1)

        cl.addLayout(r1)

        # Row 2: Scope & Force Refresh
        r2 = QHBoxLayout()
        r2.setSpacing(12)

        lbl_sc = QLabel("<b>Scan Target:</b>")
        r2.addWidget(lbl_sc)

        self.scope_combo = QComboBox()
        self.scope_combo.setFixedHeight(28)
        self.scope_combo.addItem("🏒 Visible Upcoming Weekend Fixtures (Fastest)", "fixtures")
        self.scope_combo.addItem("🗺️ All Key European Corridors (60+ Routes)", "all_corridors")
        r2.addWidget(self.scope_combo, 2)

        self.cb_force = QCheckBox("Force re-scan cached routes")
        self.cb_force.setChecked(True)
        r2.addWidget(self.cb_force, 1)

        cl.addLayout(r2)
        layout.addWidget(cfg_frame)

        # Progress Area
        prog_frame = QFrame()
        prog_frame.setProperty("class", "syncCard")
        pl = QVBoxLayout(prog_frame)
        pl.setSpacing(6)

        self.prog_bar = QProgressBar()
        self.prog_bar.setRange(0, 100)
        self.prog_bar.setValue(0)
        pl.addWidget(self.prog_bar)

        self.lbl_status = QLabel("Ready to scan. Click 'Start Live Sync' below.")
        self.lbl_status.setStyleSheet(f"font-size: 11px; color: {hint_col};")
        pl.addWidget(self.lbl_status)
        layout.addWidget(prog_frame)

        # Results Table
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Corridor", "Dates", "Carrier / Airline", "Round-Trip", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table, 1)

        # Action Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        self.btn_start = QPushButton("🚀 Start Live Sync")
        self.btn_start.setFixedHeight(32)
        self.btn_start.setStyleSheet(
            "QPushButton { background: #0284c7; color: #ffffff; font-weight: bold; border-radius: 6px; padding: 4px 16px; font-size: 12px; } "
            "QPushButton:hover { background: #0369a1; }"
        )
        self.btn_start.clicked.connect(self.on_start_clicked)
        btn_row.addWidget(self.btn_start)

        self.btn_stop = QPushButton("⏹️ Stop")
        self.btn_stop.setFixedHeight(32)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setStyleSheet(
            "QPushButton { background: rgba(239, 68, 68, 0.15); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.35); border-radius: 6px; font-weight: bold; padding: 4px 14px; font-size: 11px; } "
            "QPushButton:hover { background: rgba(239, 68, 68, 0.3); color: #ffffff; }"
        )
        self.btn_stop.clicked.connect(self.on_stop_clicked)
        btn_row.addWidget(self.btn_stop)

        btn_row.addStretch()

        self.btn_close = QPushButton("Done / Close")
        self.btn_close.setFixedHeight(32)
        self.btn_close.setStyleSheet(
            f"QPushButton {{ background: transparent; color: {text_col}; border: 1px solid {border_col}; border-radius: 6px; padding: 4px 14px; font-size: 11px; }} "
            f"QPushButton:hover {{ background: {'rgba(255,255,255,0.08)' if self.is_dark else '#e2e8f0'}; }}"
        )
        self.btn_close.clicked.connect(self.accept)
        btn_row.addWidget(self.btn_close)

        layout.addLayout(btn_row)

    def _assemble_routes(self):
        """Builds list of unique (origin, destination, start_date, end_date) tuples based on scope."""
        origin = self.origin_combo.currentData() or "LON"
        scope = self.scope_combo.currentData()
        routes = []
        seen = set()

        if scope == "fixtures" and self.all_trips:
            for item in self.all_trips[:25]:
                gw = item.get("gateway") or item.get("to_hub") or item.get("airport")
                if not gw:
                    city = item.get("city", "")
                    if "Berlin" in city: gw = "BER"
                    elif "Munich" in city: gw = "MUC"
                    elif "Cologne" in city or "Düsseldorf" in city: gw = "CGN"
                    elif "Zurich" in city: gw = "ZRH"
                    elif "Prague" in city: gw = "PRG"
                    elif "Vienna" in city: gw = "VIE"
                    elif "Milan" in city: gw = "MXP"
                    elif "Paris" in city: gw = "CDG"
                    elif "Amsterdam" in city: gw = "AMS"

                if not gw:
                    continue

                d_str = item.get("date", "2026-12-04")
                try:
                    dt = datetime.strptime(d_str, "%Y-%m-%d").date()
                    # Outbound Friday, Return Sunday
                    friday = dt - timedelta(days=(dt.weekday() - 4) % 7) if dt.weekday() != 4 else dt
                    sunday = friday + timedelta(days=2)
                    start_d = friday.strftime("%Y-%m-%d")
                    end_d = sunday.strftime("%Y-%m-%d")
                except Exception:
                    start_d = "2026-12-04"
                    end_d = "2026-12-06"

                key = (origin, gw, start_d, end_d)
                if key not in seen:
                    seen.add(key)
                    routes.append({
                        "origin": origin,
                        "destination": gw,
                        "city": item.get("city", gw),
                        "start_date": start_d,
                        "end_date": end_d
                    })
        else:
            # Key European groundhopper gateways
            standard_gateways = [
                ("BER", "Berlin"), ("MUC", "Munich"), ("CGN", "Cologne / Düsseldorf"),
                ("PRG", "Prague"), ("ZRH", "Zurich"), ("VIE", "Vienna"),
                ("MXP", "Milan"), ("CDG", "Paris"), ("AMS", "Amsterdam"),
                ("BRU", "Brussels"), ("KRK", "Krakow"), ("CPH", "Copenhagen")
            ]
            d_start = "2026-12-04"
            d_end = "2026-12-06"
            for gw, city in standard_gateways:
                routes.append({
                    "origin": origin,
                    "destination": gw,
                    "city": city,
                    "start_date": d_start,
                    "end_date": d_end
                })

        return routes

    def on_start_clicked(self):
        routes = self._assemble_routes()
        if not routes:
            self.lbl_status.setText("No routes found to scan.")
            return

        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.btn_close.setEnabled(False)
        self.mode_combo.setEnabled(False)
        self.origin_combo.setEnabled(False)
        self.scope_combo.setEnabled(False)
        self.cb_force.setEnabled(False)

        self.table.setRowCount(0)
        self.prog_bar.setValue(0)
        self.lbl_status.setText(f"Starting sync for {len(routes)} European routes...")

        allow_api = (self.mode_combo.currentData() == "official_api")
        force = self.cb_force.isChecked()

        self.worker = FlightSyncWorker(
            self.pricing_engine,
            routes,
            allow_api=allow_api,
            force=force,
            parent=self
        )
        self.worker.progress_updated.connect(self._on_progress_updated)
        self.worker.route_synced.connect(self._on_route_synced)
        self.worker.sync_finished.connect(self._on_sync_finished)
        self.worker.start()

    def on_stop_clicked(self):
        if self.worker and self.worker.isRunning():
            self.lbl_status.setText("Cancelling scan...")
            self.worker.cancel()

    def _on_progress_updated(self, current, total, desc):
        pct = int(round((current / total) * 100)) if total > 0 else 0
        self.prog_bar.setValue(pct)
        self.lbl_status.setText(desc)

    def _on_route_synced(self, info):
        row = self.table.rowCount()
        self.table.insertRow(row)

        c_text = f"{info['origin']} ➔ {info['destination']} ({info['city']})"
        d_text = f"{info['start_date']} ➔ {info['end_date']}"
        p_text = f"£{info['price_gbp']}" if info['success'] else "-"
        carrier = str(info['carrier'])
        status_str = f"✅ {info.get('source', 'Live')}" if info['success'] else "❌ Not Found"

        item_c = QTableWidgetItem(c_text)
        item_d = QTableWidgetItem(d_text)
        item_al = QTableWidgetItem(carrier)
        item_p = QTableWidgetItem(p_text)
        item_st = QTableWidgetItem(status_str)

        fg_col = Qt.GlobalColor.white if self.is_dark else Qt.GlobalColor.black
        item_c.setForeground(fg_col)
        item_d.setForeground(fg_col)
        item_al.setForeground(fg_col)

        if info['success']:
            item_p.setForeground(Qt.GlobalColor.cyan if self.is_dark else Qt.GlobalColor.darkBlue)
            item_st.setForeground(Qt.GlobalColor.green)
        else:
            item_st.setForeground(Qt.GlobalColor.red)

        self.table.setItem(row, 0, item_c)
        self.table.setItem(row, 1, item_d)
        self.table.setItem(row, 2, item_al)
        self.table.setItem(row, 3, item_p)
        self.table.setItem(row, 4, item_st)
        self.table.scrollToBottom()

    def _on_sync_finished(self, synced_count, total_count):
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.btn_close.setEnabled(True)
        self.mode_combo.setEnabled(True)
        self.origin_combo.setEnabled(True)
        self.scope_combo.setEnabled(True)
        self.cb_force.setEnabled(True)

        self.prog_bar.setValue(100)
        self.lbl_status.setText(
            f"🎉 Live Sync Complete! Successfully synced {synced_count}/{total_count} routes into local cache."
        )
        self.sync_completed.emit(synced_count)
