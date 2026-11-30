# -*- coding: utf-8 -*-
"""Official Live Flight Search API Client.
Supports Amadeus Self-Service GDS (2,000 free monthly queries) and SerpApi Google Flights.
Handles OAuth2 token caching, multi-carrier decoding, schedule extraction,
and transparent live flight pricing for European and global hockey groundhopping.
"""

import os
import time
import logging
from datetime import datetime
import requests

logger = logging.getLogger(__name__)

# Standard IATA Airline Code to Human-Readable Name Dictionary
IATA_AIRLINE_NAMES = {
    "CX": "Cathay Pacific",
    "BA": "British Airways",
    "U2": "easyJet",
    "EZY": "easyJet",
    "EZS": "easyJet Switzerland",
    "FR": "Ryanair",
    "RYR": "Ryanair",
    "LH": "Lufthansa",
    "KL": "KLM Royal Dutch Airlines",
    "LX": "Swiss International Air Lines",
    "AY": "Finnair",
    "BT": "airBaltic",
    "DY": "Norwegian Air",
    "SK": "SAS Scandinavian Airlines",
    "W6": "Wizz Air",
    "WZZ": "Wizz Air",
    "SN": "Brussels Airlines",
    "OS": "Austrian Airlines",
    "TP": "TAP Air Portugal",
    "IB": "Iberia",
    "AF": "Air France",
    "VS": "Virgin Atlantic",
    "QR": "Qatar Airways",
    "EK": "Emirates",
    "SQ": "Singapore Airlines",
    "TK": "Turkish Airlines",
    "LO": "LOT Polish Airlines",
    "EW": "Eurowings",
    "LS": "Jet2",
    "EXS": "Jet2",
    "TO": "Transavia",
    "HV": "Transavia",
    "VY": "Vueling",
    "EI": "Aer Lingus",
    "A3": "Aegean Airlines",
    "OU": "Croatia Airlines",
    "RO": "TAROM",
    "JU": "Air Serbia",
    "FI": "Icelandair",
    "DE": "Condor",
    "X3": "TUI fly",
}

class FlightApiClient:
    """Official Flight Search API integration for live GDS & Google Flights inventory."""

    AMADEUS_TEST_URL = "https://test.api.amadeus.com"
    AMADEUS_PROD_URL = "https://api.amadeus.com"

    def __init__(self, config=None):
        self.config = config or {}
        self.amadeus_client_id = (
            self.config.get("amadeus_client_id") or
            os.environ.get("AMADEUS_CLIENT_ID", "")
        ).strip()
        self.amadeus_client_secret = (
            self.config.get("amadeus_client_secret") or
            os.environ.get("AMADEUS_CLIENT_SECRET", "")
        ).strip()
        self.amadeus_env = (
            self.config.get("amadeus_env") or
            os.environ.get("AMADEUS_ENV", "test")
        ).strip().lower()
        self.serpapi_key = (
            self.config.get("serpapi_key") or
            os.environ.get("SERPAPI_API_KEY", "")
        ).strip()
        self.searchapi_key = (
            self.config.get("searchapi_key") or
            os.environ.get("SEARCHAPI_API_KEY", "")
        ).strip()
        self.kiwi_api_key = (
            self.config.get("kiwi_api_key") or
            self.config.get("tequila_api_key") or
            os.environ.get("KIWI_API_KEY", "")
        ).strip()

        # In-memory OAuth2 token cache
        self._amadeus_token = None
        self._amadeus_token_expires_at = 0

    def update_config(self, config):
        """Refreshes credentials from updated configuration."""
        self.config = config or {}
        new_id = (self.config.get("amadeus_client_id") or "").strip()
        new_secret = (self.config.get("amadeus_client_secret") or "").strip()
        if new_id != self.amadeus_client_id or new_secret != self.amadeus_client_secret:
            self._amadeus_token = None
            self._amadeus_token_expires_at = 0
        self.amadeus_client_id = new_id
        self.amadeus_client_secret = new_secret
        self.amadeus_env = (self.config.get("amadeus_env") or "test").strip().lower()
        self.serpapi_key = (self.config.get("serpapi_key") or "").strip()
        self.searchapi_key = (self.config.get("searchapi_key") or "").strip()
        self.kiwi_api_key = (
            self.config.get("kiwi_api_key") or
            self.config.get("tequila_api_key") or
            ""
        ).strip()

    def is_configured(self):
        """Returns True if any real flight API credential is configured."""
        has_amadeus = bool(self.amadeus_client_id and self.amadeus_client_secret)
        has_serpapi = bool(self.serpapi_key)
        has_searchapi = bool(self.searchapi_key)
        has_kiwi = bool(self.kiwi_api_key)
        return has_amadeus or has_serpapi or has_searchapi or has_kiwi

    def get_configured_provider_name(self):
        """Returns the primary configured API service name."""
        if self.amadeus_client_id and self.amadeus_client_secret:
            env_str = "Production" if self.amadeus_env == "production" else "Test GDS"
            return f"Amadeus ({env_str})"
        elif self.kiwi_api_key:
            return "Kiwi.com (Tequila API)"
        elif self.searchapi_key:
            return "SearchApi.io Google Flights"
        elif self.serpapi_key:
            return "SerpApi Google Flights"
        return "None (Baselines Only)"

    def test_connection(self):
        """Tests live API authentication. Returns tuple (success: bool, message: str)."""
        if self.amadeus_client_id and self.amadeus_client_secret:
            token, err = self._get_amadeus_token(force_refresh=True)
            if token:
                env_label = "Production" if self.amadeus_env == "production" else "Test Sandbox"
                return True, f"Connected to Amadeus GDS ({env_label}). 2,000 monthly free live searches active."
            return False, f"Amadeus Connection Failed: {err}"
        elif self.kiwi_api_key:
            try:
                res = requests.get(
                    "https://api.tequila.kiwi.com/locations/query",
                    headers={"apikey": self.kiwi_api_key},
                    params={"term": "LON", "limit": 1},
                    timeout=6
                )
                if res.status_code == 200:
                    return True, "Connected to Kiwi.com (Tequila API). Live low-cost carrier inventory active."
                elif res.status_code in (401, 403):
                    return False, f"Kiwi.com Authentication Failed (HTTP {res.status_code}): Invalid API Key."
                return False, f"Kiwi.com Error (HTTP {res.status_code})"
            except Exception as e:
                return False, f"Kiwi.com Network Error: {e}"
        elif self.searchapi_key:
            try:
                res = requests.get(
                    "https://www.searchapi.io/api/v1/account",
                    params={"api_key": self.searchapi_key},
                    timeout=6
                )
                if res.status_code == 200:
                    data = res.json()
                    searches = data.get("searches_left", "Active")
                    return True, f"Connected to SearchApi.io Google Flights ({searches} searches remaining)."
                return False, f"SearchApi.io Authentication Failed (HTTP {res.status_code})."
            except Exception as e:
                return False, f"SearchApi.io Network Error: {e}"
        elif self.serpapi_key:
            try:
                res = requests.get(
                    "https://serpapi.com/account",
                    params={"api_key": self.serpapi_key},
                    timeout=6
                )
                if res.status_code == 200:
                    data = res.json()
                    searches = data.get("total_searches_left", "Active")
                    return True, f"Connected to SerpApi Google Flights ({searches} searches remaining)."
                return False, f"SerpApi Authentication Failed (HTTP {res.status_code})."
            except Exception as e:
                return False, f"SerpApi Network Error: {e}"
        return False, "No API credentials configured. Enter Amadeus, SearchApi, SerpApi, or Kiwi in Settings."

    # -------------------------------------------------------------------------
    # Amadeus OAuth2 Token Authentication
    # -------------------------------------------------------------------------
    def _get_amadeus_base_url(self):
        return self.AMADEUS_PROD_URL if self.amadeus_env == "production" else self.AMADEUS_TEST_URL

    def _get_amadeus_token(self, force_refresh=False):
        """Acquires or refreshes OAuth2 token with Amadeus Self-Service."""
        now = time.time()
        if not force_refresh and self._amadeus_token and (now < self._amadeus_token_expires_at - 60):
            return self._amadeus_token, None

        if not self.amadeus_client_id or not self.amadeus_client_secret:
            return None, "Missing Amadeus Client ID or Client Secret"

        token_url = f"{self._get_amadeus_base_url()}/v1/security/oauth2/token"
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        data = {
            "grant_type": "client_credentials",
            "client_id": self.amadeus_client_id,
            "client_secret": self.amadeus_client_secret
        }

        try:
            res = requests.post(token_url, headers=headers, data=data, timeout=8)
            if res.status_code == 200:
                payload = res.json()
                token = payload.get("access_token")
                expires_in = payload.get("expires_in", 1799)
                self._amadeus_token = token
                self._amadeus_token_expires_at = now + int(expires_in)
                return token, None
            else:
                err_msg = res.text
                try:
                    err_json = res.json()
                    err_msg = err_json.get("error_description") or err_json.get("error") or res.text
                except Exception:
                    pass
                return None, f"HTTP {res.status_code}: {err_msg}"
        except Exception as e:
            return None, f"Network Error: {e}"

    # -------------------------------------------------------------------------
    # Flight Offers Search (Amadeus)
    # -------------------------------------------------------------------------
    def search_amadeus_offers(self, origin, destination, start_date, end_date=None, currency="GBP", max_results=5):
        """Searches live flight offers using Amadeus Self-Service Flight Offers API."""
        token, err = self._get_amadeus_token()
        if not token:
            logger.warning(f"Amadeus search aborted: {err}")
            return None

        url = f"{self._get_amadeus_base_url()}/v2/shopping/flight-offers"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json"
        }
        params = {
            "originLocationCode": origin.upper(),
            "destinationLocationCode": destination.upper(),
            "departureDate": start_date,
            "adults": 1,
            "currencyCode": currency.upper(),
            "max": max_results,
            "nonStop": "false"
        }
        if end_date:
            params["returnDate"] = end_date

        try:
            res = requests.get(url, headers=headers, params=params, timeout=10)
            if res.status_code == 200:
                data = res.json()
                offers = data.get("data", [])
                dictionaries = data.get("dictionaries", {})
                carriers_dict = dictionaries.get("carriers", {})

                if not offers:
                    return None

                return self._parse_amadeus_offers(offers, carriers_dict, origin, destination, start_date, end_date, currency)
            else:
                logger.error(f"Amadeus Flight Offers HTTP {res.status_code}: {res.text}")
                return None
        except Exception as e:
            logger.error(f"Amadeus Search Failed: {e}", exc_info=True)
            return None

    def _parse_amadeus_offers(self, offers, carriers_dict, origin, destination, start_date, end_date, currency):
        """Parses raw Amadeus flight-offers into standardized groundhopper fare telemetry."""
        parsed_candidates = []

        for offer in offers:
            try:
                price_total = float(offer.get("price", {}).get("total", 0.0))
                if price_total <= 0:
                    continue

                itineraries = offer.get("itineraries", [])
                if not itineraries:
                    continue

                # Outbound leg
                out_itin = itineraries[0]
                out_segs = out_itin.get("segments", [])
                if not out_segs:
                    continue

                out_dep = out_segs[0].get("departure", {}).get("at", "")
                out_arr = out_segs[-1].get("arrival", {}).get("at", "")
                out_carrier_code = out_segs[0].get("carrierCode", "")
                out_stops = len(out_segs) - 1

                # Extract time strings e.g. "09:40–12:15"
                out_time_str = ""
                if "T" in out_dep and "T" in out_arr:
                    t_dep = out_dep.split("T")[1][:5]
                    t_arr = out_arr.split("T")[1][:5]
                    out_time_str = f"{t_dep}–{t_arr}"

                # Return leg (if present)
                ret_time_str = ""
                ret_carrier_code = out_carrier_code
                ret_stops = 0
                if len(itineraries) > 1:
                    ret_itin = itineraries[1]
                    ret_segs = ret_itin.get("segments", [])
                    if ret_segs:
                        ret_dep = ret_segs[0].get("departure", {}).get("at", "")
                        ret_arr = ret_segs[-1].get("arrival", {}).get("at", "")
                        ret_carrier_code = ret_segs[0].get("carrierCode", "")
                        ret_stops = len(ret_segs) - 1
                        if "T" in ret_dep and "T" in ret_arr:
                            t_rdep = ret_dep.split("T")[1][:5]
                            t_rarr = ret_arr.split("T")[1][:5]
                            ret_time_str = f"{t_rdep}–{t_rarr}"

                # Carrier resolution
                carrier_name_1 = carriers_dict.get(out_carrier_code) or IATA_AIRLINE_NAMES.get(out_carrier_code, out_carrier_code)
                carrier_name_2 = carriers_dict.get(ret_carrier_code) or IATA_AIRLINE_NAMES.get(ret_carrier_code, ret_carrier_code)
                if carrier_name_1 == carrier_name_2:
                    airline_display = carrier_name_1
                else:
                    airline_display = f"{carrier_name_1} / {carrier_name_2}"

                # Time display
                if out_time_str and ret_time_str:
                    time_display = f"{out_time_str} ➔ {ret_time_str}"
                elif out_time_str:
                    time_display = out_time_str
                else:
                    time_display = ""

                is_direct = (out_stops == 0 and ret_stops == 0)

                parsed_candidates.append({
                    "price": int(round(price_total)),
                    "carrier": airline_display,
                    "time": time_display,
                    "is_direct": is_direct,
                    "stops": max(out_stops, ret_stops)
                })
            except Exception:
                continue

        if not parsed_candidates:
            return None

        # Sort: prefer direct flights first, then lowest price
        parsed_candidates.sort(key=lambda x: (not x["is_direct"], x["price"]))
        best = parsed_candidates[0]

        total_gbp = best["price"]
        out_price = int(round(total_gbp * 0.48))
        ret_price = total_gbp - out_price

        return {
            "price_gbp": total_gbp,
            "out_price": out_price,
            "ret_price": ret_price,
            "currency": currency,
            "airlines": best["carrier"],
            "flight_time": best["time"],
            "is_direct": best["is_direct"],
            "stops": best["stops"],
            "source": f"Amadeus Live GDS ({best['carrier']})",
            "is_live": True,
            "is_api": True,
            "updated_at": datetime.now().isoformat()
        }

    # -------------------------------------------------------------------------
    # SerpApi Google Flights Engine Integration
    # -------------------------------------------------------------------------
    def search_serpapi_flights(self, origin, destination, start_date, end_date=None, currency="GBP"):
        """Searches live Google Flights inventory via SerpApi."""
        if not self.serpapi_key:
            return None

        url = "https://serpapi.com/search"
        params = {
            "engine": "google_flights",
            "departure_id": origin.upper(),
            "arrival_id": destination.upper(),
            "outbound_date": start_date,
            "currency": currency.upper(),
            "hl": "en",
            "api_key": self.serpapi_key
        }
        if end_date:
            params["return_date"] = end_date

        try:
            res = requests.get(url, params=params, timeout=12)
            if res.status_code == 200:
                data = res.json()
                flights = data.get("best_flights") or data.get("other_flights") or []
                if not flights:
                    return None

                cheapest = min(flights, key=lambda f: f.get("price", 9999))
                p_val = cheapest.get("price")
                if not p_val:
                    return None

                carrier = "Commercial Carrier"
                legs = cheapest.get("flights", [])
                if legs:
                    carrier = legs[0].get("airline", carrier)

                duration_mins = cheapest.get("total_duration", 0)
                dur_str = f"{duration_mins // 60}h {duration_mins % 60}m" if duration_mins else ""

                total_gbp = int(round(float(p_val)))
                out_price = int(round(total_gbp * 0.48))
                ret_price = total_gbp - out_price

                return {
                    "price_gbp": total_gbp,
                    "out_price": out_price,
                    "ret_price": ret_price,
                    "currency": currency,
                    "airlines": carrier,
                    "flight_time": dur_str,
                    "is_direct": len(cheapest.get("layovers", [])) == 0,
                    "stops": len(cheapest.get("layovers", [])),
                    "source": f"SerpApi Google Flights ({carrier})",
                    "is_live": True,
                    "is_api": True,
                    "updated_at": datetime.now().isoformat()
                }
            return None
        except Exception as e:
            logger.error(f"SerpApi search error: {e}", exc_info=True)
            return None

    # -------------------------------------------------------------------------
    # SearchApi.io Google Flights Engine Integration
    # -------------------------------------------------------------------------
    def search_searchapi_flights(self, origin, destination, start_date, end_date=None, currency="GBP"):
        """Searches live Google Flights inventory via SearchApi.io."""
        if not self.searchapi_key:
            return None

        url = "https://www.searchapi.io/api/v1/search"
        params = {
            "engine": "google_flights",
            "departure_id": origin.upper(),
            "arrival_id": destination.upper(),
            "outbound_date": start_date,
            "currency": currency.upper(),
            "hl": "en",
            "api_key": self.searchapi_key
        }
        if end_date:
            params["return_date"] = end_date

        try:
            res = requests.get(url, params=params, timeout=12)
            if res.status_code == 200:
                data = res.json()
                flights = data.get("best_flights") or data.get("other_flights") or []
                if not flights:
                    return None

                cheapest = min(flights, key=lambda f: f.get("price", 9999))
                p_val = cheapest.get("price")
                if not p_val:
                    return None

                carrier = "Commercial Carrier"
                legs = cheapest.get("flights", [])
                if legs:
                    carrier = legs[0].get("airline", carrier)

                duration_mins = cheapest.get("total_duration", 0)
                dur_str = f"{duration_mins // 60}h {duration_mins % 60}m" if duration_mins else ""

                total_gbp = int(round(float(p_val)))
                out_price = int(round(total_gbp * 0.48))
                ret_price = total_gbp - out_price

                return {
                    "price_gbp": total_gbp,
                    "out_price": out_price,
                    "ret_price": ret_price,
                    "currency": currency,
                    "airlines": carrier,
                    "flight_time": dur_str,
                    "is_direct": len(cheapest.get("layovers", [])) == 0,
                    "stops": len(cheapest.get("layovers", [])),
                    "source": f"SearchApi.io Google Flights ({carrier})",
                    "is_live": True,
                    "is_api": True,
                    "updated_at": datetime.now().isoformat()
                }
            return None
        except Exception as e:
            logger.error(f"SearchApi.io search error: {e}", exc_info=True)
            return None

    # -------------------------------------------------------------------------
    # Kiwi.com (Tequila API) Flight Search
    # -------------------------------------------------------------------------
    def search_kiwi_flights(self, origin, destination, start_date, end_date=None, currency="GBP", max_results=5):
        """Searches live flights using Kiwi.com Tequila API (covering 700+ low-cost & legacy airlines)."""
        if not self.kiwi_api_key:
            return None

        def _fmt_date(d_str):
            try:
                dt = datetime.strptime(d_str, "%Y-%m-%d")
                return dt.strftime("%d/%m/%Y")
            except Exception:
                return d_str

        d_from = _fmt_date(start_date)
        url = "https://api.tequila.kiwi.com/v2/search"
        headers = {
            "apikey": self.kiwi_api_key,
            "accept": "application/json"
        }
        params = {
            "fly_from": origin.upper(),
            "fly_to": destination.upper(),
            "date_from": d_from,
            "date_to": d_from,
            "curr": currency.upper(),
            "adults": 1,
            "limit": max_results,
            "sort": "price",
            "max_stopovers": 1
        }
        if end_date:
            ret_d = _fmt_date(end_date)
            params["return_from"] = ret_d
            params["return_to"] = ret_d

        try:
            res = requests.get(url, headers=headers, params=params, timeout=12)
            if res.status_code == 200:
                data = res.json()
                results = data.get("data", [])
                if not results:
                    return None

                cheapest = results[0]
                price_val = float(cheapest.get("price", 0))
                if price_val <= 0:
                    return None

                total_gbp = int(round(price_val))
                out_price = int(round(total_gbp * 0.48)) if end_date else total_gbp
                ret_price = (total_gbp - out_price) if end_date else 0

                al_codes = cheapest.get("airlines", [])
                carrier_names = [IATA_AIRLINE_NAMES.get(code, code) for code in al_codes]
                carrier_str = " / ".join(carrier_names) if carrier_names else "Low-Cost Carrier"

                dur_secs = cheapest.get("duration", {}).get("total", 0)
                dur_mins = dur_secs // 60
                dur_str = f"{dur_mins // 60}h {dur_mins % 60}m" if dur_mins else ""

                deep_link = cheapest.get("deep_link")
                route_legs = cheapest.get("route", [])
                is_direct = (len(route_legs) <= (2 if end_date else 1))
                stops = max(0, len(route_legs) - (2 if end_date else 1))

                return {
                    "price_gbp": total_gbp,
                    "out_price": out_price,
                    "ret_price": ret_price,
                    "currency": currency,
                    "airlines": carrier_str,
                    "flight_time": dur_str,
                    "is_direct": is_direct,
                    "stops": stops,
                    "deep_link": deep_link,
                    "source": f"Kiwi.com Tequila ({carrier_str})",
                    "is_live": True,
                    "is_api": True,
                    "updated_at": datetime.now().isoformat()
                }
            else:
                logger.warning(f"Kiwi search HTTP {res.status_code}: {res.text[:150]}")
            return None
        except Exception as e:
            logger.error(f"Kiwi search error: {e}", exc_info=True)
            return None

    # -------------------------------------------------------------------------
    # Unified Query Entrypoint
    # -------------------------------------------------------------------------
    def fetch_live_flight_price(self, origin, destination, start_date, end_date=None, currency="GBP"):
        """Attempts live queries across configured official APIs in priority order."""
        # 1. Try Amadeus Self-Service GDS
        if self.amadeus_client_id and self.amadeus_client_secret:
            res = self.search_amadeus_offers(origin, destination, start_date, end_date, currency=currency)
            if res and res.get("price_gbp"):
                return res

        # 2. Try Kiwi.com (Tequila API - 700+ low-cost airlines)
        if self.kiwi_api_key:
            res = self.search_kiwi_flights(origin, destination, start_date, end_date, currency=currency)
            if res and res.get("price_gbp"):
                return res

        # 3. Try SearchApi.io Google Flights
        if self.searchapi_key:
            res = self.search_searchapi_flights(origin, destination, start_date, end_date, currency=currency)
            if res and res.get("price_gbp"):
                return res

        # 4. Try SerpApi Google Flights
        if self.serpapi_key:
            res = self.search_serpapi_flights(origin, destination, start_date, end_date, currency=currency)
            if res and res.get("price_gbp"):
                return res

        return None
