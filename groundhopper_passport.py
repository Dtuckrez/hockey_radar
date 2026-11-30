# -*- coding: utf-8 -*-
"""Groundhopper Passport & Arena Logbook Tracker."""

import os
import json
from datetime import datetime

PASSPORT_PATH = os.path.join(os.path.dirname(__file__), "passport.json")

class GroundhopperPassport:
    def __init__(self):
        self.data = self.load()

    def load(self):
        if os.path.exists(PASSPORT_PATH):
            try:
                with open(PASSPORT_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"visits": []}

    def save(self):
        try:
            with open(PASSPORT_PATH, "w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print("Passport save error:", e)

    def is_visited(self, trip_id):
        return any(v.get("trip_id") == trip_id for v in self.data.get("visits", []))

    def log_visit(self, trip_id, matchup, arena, city, country, date_str, rating=5, score="3 - 2", notes=""):
        # Remove any existing entry for this trip_id to allow updates
        self.data["visits"] = [v for v in self.data.get("visits", []) if v.get("trip_id") != trip_id]
        entry = {
            "trip_id": trip_id,
            "matchup": matchup,
            "arena": arena,
            "city": city,
            "country": country,
            "date": date_str,
            "rating": rating,
            "score": score,
            "notes": notes,
            "logged_at": datetime.now().isoformat()
        }
        self.data["visits"].append(entry)
        self.save()
        return entry

    def remove_visit(self, trip_id):
        self.data["visits"] = [v for v in self.data.get("visits", []) if v.get("trip_id") != trip_id]
        self.save()

    def get_stats(self):
        visits = self.data.get("visits", [])
        total_games = len(visits)
        unique_arenas = len(set(v.get("arena", "") for v in visits if v.get("arena")))
        unique_countries = len(set(v.get("country", "") for v in visits if v.get("country")))
        avg_rating = (sum(v.get("rating", 5) for v in visits) / total_games) if total_games > 0 else 0.0
        return {
            "total_games": total_games,
            "unique_arenas": unique_arenas,
            "unique_countries": unique_countries,
            "avg_rating": round(avg_rating, 1),
            "visits": sorted(visits, key=lambda x: x.get("date", ""), reverse=True)
        }

