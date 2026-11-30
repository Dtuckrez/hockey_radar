# -*- coding: utf-8 -*-
"""Official Live Hotel & Accommodation API Client.
Supports Booking.com (via RapidAPI booking-com15) and curated groundhopper hotel baselines.
Provides live room pricing, photos, guest ratings, arena transit distance,
and local disk caching (24h TTL) to conserve API quotas.
"""

import os
import json
import time
import logging
from datetime import datetime, timedelta
import requests

logger = logging.getLogger(__name__)

HOTELS_CACHE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "hotels_cache.json")

class HotelApiClient:
    """Modular accommodation client for live Booking.com inventory and groundhopper stays."""

    RAPIDAPI_HOST = "booking-com15.p.rapidapi.com"

    def __init__(self, config=None):
        self.config = config or {}
        self.rapidapi_key = (
            self.config.get("rapidapi_key") or
            self.config.get("booking_api_key") or
            os.environ.get("RAPIDAPI_KEY", "")
        ).strip()
        self.cache = self._load_cache()

    def update_config(self, config):
        """Refreshes credentials from updated configuration."""
        self.config = config or {}
        self.rapidapi_key = (
            self.config.get("rapidapi_key") or
            self.config.get("booking_api_key") or
            os.environ.get("RAPIDAPI_KEY", "")
        ).strip()

    def is_configured(self):
        """Returns True if a live Booking.com RapidAPI key is configured."""
        return bool(self.rapidapi_key)

    def get_configured_provider_name(self):
        if self.rapidapi_key:
            return "Booking.com (RapidAPI)"
        return "None (Curated Baselines)"

    def _load_cache(self):
        if os.path.exists(HOTELS_CACHE_PATH):
            try:
                with open(HOTELS_CACHE_PATH, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def _save_cache(self):
        try:
            with open(HOTELS_CACHE_PATH, "w", encoding="utf-8") as f:
                json.dump(self.cache, f, indent=2)
        except Exception as e:
            logger.warning(f"Failed to save hotels cache: {e}")

    def test_connection(self):
        """Tests live API authentication. Returns tuple (success: bool, message: str)."""
        if not self.rapidapi_key:
            return False, "No RapidAPI Key configured. Enter RapidAPI Key in Settings."

        url = f"https://{self.RAPIDAPI_HOST}/api/v1/hotels/searchDestination"
        headers = {
            "X-RapidAPI-Key": self.rapidapi_key,
            "X-RapidAPI-Host": self.RAPIDAPI_HOST
        }
        params = {"query": "Berlin"}

        try:
            res = requests.get(url, headers=headers, params=params, timeout=8)
            if res.status_code == 200:
                data = res.json()
                if data.get("status") is True or "data" in data:
                    return True, "Connected to Booking.com API (RapidAPI). Live hotel inventory active."
                return True, "Connected to Booking.com API (RapidAPI)."
            elif res.status_code == 403 or res.status_code == 401:
                return False, f"RapidAPI Authentication Failed (HTTP {res.status_code}): Invalid API Key."
            else:
                return False, f"RapidAPI Error (HTTP {res.status_code}): {res.text[:120]}"
        except Exception as e:
            return False, f"Connection Error: {e}"

    def search_destination(self, city):
        """Finds destination ID for a city via Booking.com."""
        clean_city = city.split(",")[0].split("/")[0].strip()
        url = f"https://{self.RAPIDAPI_HOST}/api/v1/hotels/searchDestination"
        headers = {
            "X-RapidAPI-Key": self.rapidapi_key,
            "X-RapidAPI-Host": self.RAPIDAPI_HOST
        }
        params = {"query": clean_city}

        try:
            res = requests.get(url, headers=headers, params=params, timeout=10)
            if res.status_code == 200:
                data = res.json()
                results = data.get("data", [])
                for item in results:
                    search_type = item.get("search_type")
                    dest_id = item.get("dest_id")
                    if dest_id and search_type in ["city", "district", "landmark"]:
                        return dest_id, search_type
                if results and "dest_id" in results[0]:
                    return results[0]["dest_id"], results[0].get("search_type", "city")
            return None, None
        except Exception as e:
            logger.error(f"searchDestination error: {e}")
            return None, None

    def fetch_live_hotels(self, city, checkin_date, checkout_date, adults=1, currency="GBP", force=False):
        """Fetches live hotel deals from Booking.com with 24h caching."""
        if not self.rapidapi_key or not city or not checkin_date or not checkout_date:
            return None

        clean_city = city.split(",")[0].split("/")[0].strip()
        cache_key = f"{clean_city}_{checkin_date}_{checkout_date}_{currency}".lower()

        # Check Cache
        if not force and cache_key in self.cache:
            entry = self.cache[cache_key]
            updated_at = entry.get("updated_at")
            if updated_at:
                try:
                    dt = datetime.fromisoformat(updated_at)
                    if (datetime.now() - dt) < timedelta(hours=24):
                        return entry
                except Exception:
                    pass

        # 1. Resolve Destination ID
        dest_id, search_type = self.search_destination(clean_city)
        if not dest_id:
            return None

        # 2. Search Hotels
        url = f"https://{self.RAPIDAPI_HOST}/api/v1/hotels/searchHotels"
        headers = {
            "X-RapidAPI-Key": self.rapidapi_key,
            "X-RapidAPI-Host": self.RAPIDAPI_HOST
        }
        params = {
            "dest_id": dest_id,
            "search_type": search_type or "city",
            "arrival_date": checkin_date,
            "departure_date": checkout_date,
            "adults": adults,
            "room_qty": 1,
            "page_number": 1,
            "currency_code": currency.upper(),
            "sort_by": "popularity"
        }

        try:
            res = requests.get(url, headers=headers, params=params, timeout=12)
            if res.status_code == 200:
                data = res.json()
                hotels_data = data.get("data", {}).get("hotels", [])
                if not hotels_data:
                    return None

                parsed_hotels = []
                for h in hotels_data[:6]:
                    prop = h.get("property", {})
                    name = prop.get("name", "European Matchday Hotel")
                    score = prop.get("reviewScore", 8.0)
                    review_word = prop.get("reviewScoreWord", "Good")
                    stars = prop.get("accuratePropertyClass", 3)
                    photo = prop.get("photoUrls", [""])[0] if prop.get("photoUrls") else ""

                    # Price extraction
                    price_breakdown = prop.get("priceBreakdown", {})
                    gross_price = price_breakdown.get("grossPrice", {})
                    total_val = float(gross_price.get("value", 0.0))
                    curr = gross_price.get("currency", currency)

                    # Compute nights
                    try:
                        d1 = datetime.strptime(checkin_date, "%Y-%m-%d")
                        d2 = datetime.strptime(checkout_date, "%Y-%m-%d")
                        nights = max(1, (d2 - d1).days)
                    except Exception:
                        nights = 2

                    nightly_val = int(round(total_val / nights)) if total_val > 0 else 60

                    parsed_hotels.append({
                        "name": name,
                        "star_rating": stars,
                        "review_score": f"{score}/10 {review_word}",
                        "photo_url": photo,
                        "nightly_gbp": nightly_val,
                        "total_stay_gbp": int(round(total_val)),
                        "tier": "Live Booking.com Matchday",
                        "booking_url": f"https://www.booking.com/searchresults.html?ss={clean_city}&checkin={checkin_date}&checkout={checkout_date}",
                        "highlight": f"★ {score}/10 {review_word} • {stars}-Star • Verified live room availability"
                    })

                if not parsed_hotels:
                    return None

                result_entry = {
                    "city": clean_city,
                    "checkin": checkin_date,
                    "checkout": checkout_date,
                    "currency": currency,
                    "hotels": parsed_hotels,
                    "is_live": True,
                    "is_api": True,
                    "source": "Booking.com Live Inventory (RapidAPI)",
                    "updated_at": datetime.now().isoformat()
                }

                self.cache[cache_key] = result_entry
                self._save_cache()
                return result_entry

            return None
        except Exception as e:
            logger.error(f"searchHotels failed: {e}", exc_info=True)
            return None
