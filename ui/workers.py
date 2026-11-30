# -*- coding: utf-8 -*-
"""Background Worker Threads for Asynchronous Live Flight Scanning.
Ensures non-blocking GUI execution for real-time flight telemetry.
"""

from PyQt6.QtCore import QThread, pyqtSignal

class LiveScanWorker(QThread):
    """Background worker that continuously scans stale flight routes across Europe."""
    trip_updated = pyqtSignal(str, dict)  # trip_id, pricing_data
    scan_progress = pyqtSignal(int, int)  # current, total
    finished_scan = pyqtSignal(int)       # total updated count

    def __init__(self, pricing_engine, items, parent=None, max_workers=3, ttl_hours=24):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.items = items
        self.max_workers = max_workers
        self.ttl_hours = ttl_hours
        self._is_interrupted = False

    def stop(self):
        self._is_interrupted = True

    def run(self):
        try:
            def on_trip_scanned(item, cache_key, entry):
                if self._is_interrupted:
                    return
                trip_id = item.get("id")
                pricing = self.pricing_engine.get_trip_pricing(item)
                self.trip_updated.emit(trip_id, pricing)

            count = self.pricing_engine.scan_all_live(
                self.items,
                max_workers=self.max_workers,
                ttl_hours=self.ttl_hours,
                callback=on_trip_scanned,
                is_interrupted_func=lambda: self._is_interrupted
            )
            if not self._is_interrupted:
                self.finished_scan.emit(count)
        except Exception:
            if not self._is_interrupted:
                self.finished_scan.emit(0)


class SingleTripLiveScanWorker(QThread):
    """Background worker to fetch live fares on demand for a single dossier trip."""
    scan_completed = pyqtSignal(dict)  # refreshed pricing dict
    scan_failed = pyqtSignal(str)      # error message

    def __init__(self, pricing_engine, item, start_date=None, parent=None):
        super().__init__(parent)
        self.pricing_engine = pricing_engine
        self.item = item
        self.start_date = start_date

    def run(self):
        try:
            res = self.pricing_engine.scan_live_trip(
                self.item,
                override_fri_date=self.start_date,
                force=True
            )
            if res:
                pricing = self.pricing_engine.get_trip_pricing(
                    self.item,
                    start_date_override=self.start_date
                )
                self.scan_completed.emit(pricing)
            else:
                self.scan_failed.emit("No live direct weekend seats found.")
        except Exception as e:
            self.scan_failed.emit(str(e))


class WorldFlightQueueWorker(QThread):
    """Background worker that manages a prioritized queue of world countries to scan for flight prices."""
    country_status_changed = pyqtSignal(str, str, object)  # country_name, status ("queued"|"fetching"|"found"|"no_flights"), data
    queue_progress = pyqtSignal(int, int, int, int, str)    # found, fetching, queued, no_flights, current_country
    queue_finished = pyqtSignal()

    PRIORITY_HOCKEY = [
        "Germany", "Switzerland", "Czech Republic", "Czechia", "Austria",
        "Sweden", "Finland", "France", "Poland", "United Kingdom", "UK (EIHL)", "Slovakia"
    ]
    PRIORITY_EUROPE = [
        "Spain", "Italy", "Netherlands", "Ireland", "Portugal", "Belgium",
        "Norway", "Denmark", "Hungary", "Greece", "Croatia", "Iceland",
        "Turkey", "Romania", "Bulgaria", "Cyprus", "Malta", "Luxembourg",
        "Lithuania", "Latvia", "Estonia", "Slovenia", "Albania"
    ]
    PRIORITY_GLOBAL = [
        "United States of America", "Canada", "Japan", "Australia",
        "United Arab Emirates", "Singapore", "Thailand", "Brazil",
        "South Africa", "Mexico", "India", "New Zealand", "Morocco", "Egypt"
    ]

    def __init__(self, pricing_engine, all_countries, trips, origin="BRS", month_filter="SOONEST", custom_start_date=None, custom_end_date=None, parent=None):
        super().__init__(parent)
        import threading
        self.pricing_engine = pricing_engine
        self.all_countries = list(all_countries)
        self.trips = trips
        self.origin = origin
        self.month_filter = month_filter
        self.custom_start_date = custom_start_date
        self.custom_end_date = custom_end_date

        self.statuses = {c: "queued" for c in self.all_countries}
        self.price_data = {}
        self.queue = []

        self._is_interrupted = False
        self._is_paused = False
        self._finished_emitted = False
        self._lock = threading.Lock()

        self._populate_queue()

    def _populate_queue(self):
        p1 = [c for c in self.all_countries if c in self.PRIORITY_HOCKEY]
        p2 = [c for c in self.all_countries if c in self.PRIORITY_EUROPE and c not in p1]
        p3 = [c for c in self.all_countries if c in self.PRIORITY_GLOBAL and c not in p1 and c not in p2]
        p4 = [c for c in self.all_countries if c not in p1 and c not in p2 and c not in p3]
        self.queue = p1 + p2 + p3 + p4

    def drop_and_repopulate(self, new_origin=None, new_month=None, custom_start_date=None, custom_end_date=None):
        with self._lock:
            if new_origin:
                self.origin = new_origin
            if new_month:
                self.month_filter = new_month
            if custom_start_date is not None:
                self.custom_start_date = custom_start_date
            if custom_end_date is not None:
                self.custom_end_date = custom_end_date
            self.statuses = {c: "queued" for c in self.all_countries}
            self.price_data.clear()
            self._populate_queue()
            self._is_paused = False
            self._finished_emitted = False
        for c in self.all_countries:
            self.country_status_changed.emit(c, "queued", None)
        self.emit_progress("")

    def prioritize_country(self, country_name):
        with self._lock:
            if country_name in self.queue:
                self.queue.remove(country_name)
                self.queue.insert(0, country_name)
                self._finished_emitted = False

    def toggle_pause(self):
        with self._lock:
            self._is_paused = not self._is_paused
            return self._is_paused

    def is_paused(self):
        return self._is_paused

    def stop(self):
        self._is_interrupted = True

    def emit_progress(self, current_name=""):
        f_cnt = sum(1 for s in self.statuses.values() if s == "found")
        fe_cnt = sum(1 for s in self.statuses.values() if s == "fetching")
        q_cnt = sum(1 for s in self.statuses.values() if s == "queued")
        n_cnt = sum(1 for s in self.statuses.values() if s == "no_flights")
        self.queue_progress.emit(f_cnt, fe_cnt, q_cnt, n_cnt, current_name)

    def run(self):
        import time
        from core.world_destinations import get_country_destination_data

        while not self._is_interrupted:
            if self._is_paused:
                time.sleep(0.1)
                continue

            country = None
            with self._lock:
                if self.queue:
                    country = self.queue.pop(0)
                    self.statuses[country] = "fetching"
                    self._finished_emitted = False

            if not country:
                if not self._finished_emitted:
                    self.emit_progress("")
                    self.queue_finished.emit()
                    self._finished_emitted = True
                time.sleep(0.4)
                continue

            self.country_status_changed.emit(country, "fetching", None)
            self.emit_progress(country)

            time.sleep(0.045)

            if self._is_interrupted:
                break

            try:
                res = get_country_destination_data(
                    country,
                    origin=self.origin,
                    pricing_engine=self.pricing_engine,
                    all_trips=self.trips,
                    month_filter=self.month_filter,
                    custom_start_date=self.custom_start_date,
                    custom_end_date=self.custom_end_date
                )
            except Exception:
                res = {"status": "no_flights", "price_gbp": None}

            status = res.get("status", "no_flights")
            with self._lock:
                self.statuses[country] = status
                self.price_data[country] = res

            self.country_status_changed.emit(country, status, res)
            self.emit_progress("")


