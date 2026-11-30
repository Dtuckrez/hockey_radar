# -*- coding: utf-8 -*-
"""Multi-Modal Route Optimizer & Rail-Hack Finder.
Calculates the cheapest and most efficient ways to reach any country or hockey destination:
1. Direct Nonstop Flight (if available from origin).
2. Fly + Train Border Hack (fly to a nearby low-cost mega-hub and take an inter-city train).
3. London Ground Bypass (UK coach/train transfer to London megahub + direct low-cost flight).
4. Traditional Connecting Airline Itinerary.
"""

from datetime import datetime
import webbrowser
from trips_data import AIRPORT_COORDINATES
from train_engine import TRAIN_ROUTES
from core.world_destinations import (
    WORLD_COUNTRY_GATEWAYS,
    ORIGIN_DIRECT_COUNTRIES,
    ORIGIN_HUB_FACTORS,
    get_country_destination_data
)

# Curated Cross-Border Rail & Gateway Hacks
# Each hack defines an adjacent low-cost hub, train connection, typical rail fare, duration, and pro tip.
RAIL_HACKS_CATALOG = [
    {
        "target_country": "Slovakia",
        "target_city": "Bratislava",
        "hub_airport": "VIE",
        "hub_city": "Vienna",
        "hub_country": "Austria",
        "operator": "ÖBB Railjet / ZSSK REX",
        "from_station": "Wien Hbf / Vienna Airport (VIE)",
        "to_station": "Bratislava Hlavná stanica",
        "train_price_gbp": 9.50,
        "train_price_eur": 11.80,
        "train_duration_mins": 55,
        "train_duration_str": "55 mins",
        "frequency": "Every 30–60 mins",
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book Train on ÖBB (€11.80)",
        "hack_tip": "ÖBB Bratislava-Ticket (€18 return) includes all Bratislava public transport (trams & buses) for the day! Alternatively, direct Slovak Lines buses run from Vienna Airport to Bratislava in 45 mins (€7.90)."
    },
    {
        "target_country": "Sweden",
        "target_city": "Malmö",
        "hub_airport": "CPH",
        "hub_city": "Copenhagen",
        "hub_country": "Denmark",
        "operator": "Øresundståg / DSB",
        "from_station": "Copenhagen Airport Kastrup (CPH)",
        "to_station": "Malmö Hyllie (Malmö Arena)",
        "train_price_gbp": 10.60,
        "train_price_eur": 12.50,
        "train_duration_mins": 24,
        "train_duration_str": "24 mins",
        "frequency": "Every 15–20 mins (24/7)",
        "booking_url": "https://www.oresundstag.se",
        "booking_label": "Book Øresundståg (135 SEK)",
        "hack_tip": "Do NOT fly to Stockholm to reach Malmö! Copenhagen Airport is only 24 mins away across the Øresund Bridge. Malmö Hyllie station is directly under Malmö Arena!"
    },
    {
        "target_country": "Austria",
        "target_city": "Salzburg",
        "hub_airport": "MUC",
        "hub_city": "Munich",
        "hub_country": "Germany",
        "operator": "BRB (Bayerische Regiobahn) / DB",
        "from_station": "München Hbf / Ost",
        "to_station": "Salzburg Hbf (Eisarena)",
        "train_price_gbp": 15.20,
        "train_price_eur": 18.00,
        "train_duration_mins": 88,
        "train_duration_str": "1h 28m",
        "frequency": "Hourly direct",
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book Train on DB Bahn",
        "hack_tip": "Groundhopper Pass Hack: The German 'Bayern-Ticket' (€29 for 1 person, plus €10 per additional friend up to 5 people) is 100% valid across the Austrian border into Salzburg Hbf!"
    },
    {
        "target_country": "Austria",
        "target_city": "Innsbruck",
        "hub_airport": "MUC",
        "hub_city": "Munich",
        "hub_country": "Germany",
        "operator": "ÖBB EuroCity / DB",
        "from_station": "München Hbf",
        "to_station": "Innsbruck Hbf (Olympiaworld)",
        "train_price_gbp": 16.50,
        "train_price_eur": 19.50,
        "train_duration_mins": 105,
        "train_duration_str": "1h 45m",
        "frequency": "Every 2 hours direct EuroCity",
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book Train on ÖBB (€19.50)",
        "hack_tip": "Direct flights into Innsbruck are often £250+. Flying to Munich on budget carriers and taking the scenic Alpine EuroCity train saves ~£170!"
    },
    {
        "target_country": "Switzerland",
        "target_city": "Bern",
        "hub_airport": "BSL",
        "hub_city": "Basel",
        "hub_country": "Switzerland",
        "operator": "SBB CFF FFS (Swiss Federal Railways)",
        "from_station": "Basel SBB",
        "to_station": "Bern Bahnhof (PostFinance Arena)",
        "train_price_gbp": 22.00,
        "train_price_eur": 26.00,
        "train_duration_mins": 55,
        "train_duration_str": "55 mins",
        "frequency": "Every 30 mins direct InterCity",
        "booking_url": "https://www.sbb.ch",
        "booking_label": "Book SBB InterCity (26 CHF)",
        "hack_tip": "Basel EuroAirport has direct low-cost flights from across the UK (easyJet). Take the 15-min airport bus to Basel SBB, then high-speed SBB to Bern. Pre-book 'Sparbillette' on sbb.ch for 50% discount!"
    },
    {
        "target_country": "Switzerland",
        "target_city": "Lugano / Ambri",
        "hub_airport": "MXP",
        "hub_city": "Milan",
        "hub_country": "Italy",
        "operator": "TILO / Trenitalia / SBB",
        "from_station": "Milano Centrale / Malpensa",
        "to_station": "Lugano Stazione / Ambrì-Piotta",
        "train_price_gbp": 12.50,
        "train_price_eur": 15.00,
        "train_duration_mins": 65,
        "train_duration_str": "1h 05m",
        "frequency": "Hourly direct TILO cross-border train",
        "booking_url": "https://www.trenitalia.com",
        "booking_label": "Book Trenitalia / TILO",
        "hack_tip": "Flights to Zurich or Geneva are expensive. Fly to Milan (MXP/BGY for £30–£45) and take the fast direct TILO regional train into the Italian-speaking Swiss Ticino hockey valley!"
    },
    {
        "target_country": "Czechia",
        "target_city": "Pardubice",
        "hub_airport": "PRG",
        "hub_city": "Prague",
        "hub_country": "Czechia",
        "operator": "České dráhy (ČD) / RegioJet",
        "from_station": "Praha Hlavní nádraží",
        "to_station": "Pardubice Hlavní nádraží (Enteria Arena)",
        "train_price_gbp": 4.20,
        "train_price_eur": 5.00,
        "train_duration_mins": 54,
        "train_duration_str": "54 mins",
        "frequency": "Every 15–20 mins",
        "booking_url": "https://www.cd.cz",
        "booking_label": "Book Train on cd.cz (120 CZK)",
        "hack_tip": "Czech trunk line trains are plush, swift, and serve cold draft Pilsner Urquell at your seat for ~£1.80!"
    },
    {
        "target_country": "Czechia",
        "target_city": "Brno",
        "hub_airport": "VIE",
        "hub_city": "Vienna",
        "hub_country": "Austria",
        "operator": "ÖBB Railjet / RegioJet",
        "from_station": "Wien Hbf",
        "to_station": "Brno Hlavní nádraží (Winning Group Arena)",
        "train_price_gbp": 12.20,
        "train_price_eur": 14.50,
        "train_duration_mins": 88,
        "train_duration_str": "1h 28m",
        "frequency": "Every 2 hours direct Railjet",
        "booking_url": "https://www.cd.cz",
        "booking_label": "Book on cd.cz (Save 40%)",
        "hack_tip": "Booking Vienna–Brno on cd.cz (Czech Railways) is often 40% cheaper than oebb.at for the exact same physical train!"
    },
    {
        "target_country": "Poland",
        "target_city": "Katowice",
        "hub_airport": "KRK",
        "hub_city": "Krakow",
        "hub_country": "Poland",
        "operator": "Koleje Śląskie / PKP Intercity",
        "from_station": "Kraków Główny",
        "to_station": "Katowice Dworzec (Spodek Arena)",
        "train_price_gbp": 3.40,
        "train_price_eur": 4.00,
        "train_duration_mins": 46,
        "train_duration_str": "46 mins",
        "frequency": "Every 20–30 mins",
        "booking_url": "https://www.intercity.pl",
        "booking_label": "Book PKP Intercity (16 PLN)",
        "hack_tip": "Fly into Krakow (cheap Ryanair/Wizz flights), then take the fast Koleje Śląskie train for only ~£3.40 into the Silesian hockey heartland."
    },
    {
        "target_country": "Italy",
        "target_city": "Bolzano",
        "hub_airport": "INN",
        "hub_city": "Innsbruck",
        "hub_country": "Austria",
        "operator": "ÖBB EuroCity / Trenitalia",
        "from_station": "Innsbruck Hbf",
        "to_station": "Bolzano / Bozen (Sparkasse Arena)",
        "train_price_gbp": 13.20,
        "train_price_eur": 15.50,
        "train_duration_mins": 82,
        "train_duration_str": "1h 22m",
        "frequency": "Hourly direct EuroCity",
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book ÖBB Brenner Express",
        "hack_tip": "Spectacular Alpine Brenner Pass railway winding past snow peaks directly into Bolzano for HC Bozen matches."
    },
    {
        "target_country": "Hungary",
        "target_city": "Székesfehérvár",
        "hub_airport": "BUD",
        "hub_city": "Budapest",
        "hub_country": "Hungary",
        "operator": "MÁV-START (Hungarian State Railways)",
        "from_station": "Budapest-Déli / Kelenföld",
        "to_station": "Székesfehérvár (Alba Aréna)",
        "train_price_gbp": 2.10,
        "train_price_eur": 2.50,
        "train_duration_mins": 42,
        "train_duration_str": "42 mins",
        "frequency": "Every 30 mins fast train",
        "booking_url": "https://jegy.mav.hu",
        "booking_label": "Book MÁV (950 HUF)",
        "hack_tip": "Official 'MÁV' mobile app gives a 10% discount on train tickets. Total cost to Alba Aréna is just £2.10!"
    },
    {
        "target_country": "France",
        "target_city": "Amiens",
        "hub_airport": "CDG",
        "hub_city": "Paris",
        "hub_country": "France",
        "operator": "SNCF TER Hauts-de-France",
        "from_station": "Paris Gare du Nord",
        "to_station": "Amiens Gare (Coliséum Gothiques)",
        "train_price_gbp": 12.80,
        "train_price_eur": 15.00,
        "train_duration_mins": 66,
        "train_duration_str": "1h 06m",
        "frequency": "Hourly direct TER",
        "booking_url": "https://www.sncf-connect.com",
        "booking_label": "Book TER on SNCF",
        "hack_tip": "Combine cheap Paris flights with regional TER train to reach the cult hockey barns of Northern France."
    },
    {
        "target_country": "Belgium",
        "target_city": "Ghent / Bruges",
        "hub_airport": "CRL",
        "hub_city": "Brussels Charleroi",
        "hub_country": "Belgium",
        "operator": "Flibco / SNCB Belgian Rail",
        "from_station": "Brussels Charleroi Airport",
        "to_station": "Gent-Sint-Pieters / Brugge",
        "train_price_gbp": 12.00,
        "train_price_eur": 14.00,
        "train_duration_mins": 65,
        "train_duration_str": "1h 05m",
        "frequency": "Every 30 mins shuttle",
        "booking_url": "https://www.belgiantrain.be",
        "booking_label": "Book SNCB Rail",
        "hack_tip": "Ryanair flies into Brussels Charleroi for as low as £25. Direct Flibco coach or SNCB train gets you into Ghent or Bruges in an hour."
    }
]

# UK Ground Transfer Baselines to London Megahubs (LGW, LHR, STN, LTN)
UK_GROUND_TRANSFERS = {
    "BRS": {
        "operator": "National Express / Megabus / GWR",
        "from_station": "Bristol Bus Station / Temple Meads",
        "to_station": "London Gatwick / Heathrow / Stansted",
        "price_gbp": 18,
        "duration_mins": 135,
        "duration_str": "2h 15m",
        "booking_url": "https://www.nationalexpress.com",
        "label": "National Express Coach (£18)"
    },
    "MAN": {
        "operator": "Avanti West Coast / National Express",
        "from_station": "Manchester Piccadilly",
        "to_station": "London Euston / Airport Transfer",
        "price_gbp": 24,
        "duration_mins": 140,
        "duration_str": "2h 20m",
        "booking_url": "https://www.nationalexpress.com",
        "label": "Train / Coach to London (£24)"
    },
    "BHM": {
        "operator": "London Northwestern Railway / National Express",
        "from_station": "Birmingham New Street",
        "to_station": "London Euston / Airport Transfer",
        "price_gbp": 15,
        "duration_mins": 105,
        "duration_str": "1h 45m",
        "booking_url": "https://www.nationalexpress.com",
        "label": "Train / Coach to London (£15)"
    },
    "EDI": {
        "operator": "LNER / Megabus",
        "from_station": "Edinburgh Waverley",
        "to_station": "London King's Cross",
        "price_gbp": 32,
        "duration_mins": 260,
        "duration_str": "4h 20m",
        "booking_url": "https://www.lner.co.uk",
        "label": "LNER Express / Megabus (£32)"
    },
    "GLA": {
        "operator": "Avanti West Coast / Megabus",
        "from_station": "Glasgow Central",
        "to_station": "London Euston",
        "price_gbp": 32,
        "duration_mins": 270,
        "duration_str": "4h 30m",
        "booking_url": "https://www.nationalexpress.com",
        "label": "Train / Coach to London (£32)"
    },
    "NCL": {
        "operator": "LNER / National Express",
        "from_station": "Newcastle Central",
        "to_station": "London King's Cross",
        "price_gbp": 25,
        "duration_mins": 185,
        "duration_str": "3h 05m",
        "booking_url": "https://www.nationalexpress.com",
        "label": "Train / Coach to London (£25)"
    },
    "LPL": {
        "operator": "National Express / Avanti",
        "from_station": "Liverpool Lime Street",
        "to_station": "London Euston",
        "price_gbp": 20,
        "duration_mins": 145,
        "duration_str": "2h 25m",
        "booking_url": "https://www.nationalexpress.com",
        "label": "Coach / Train to London (£20)"
    },
    "CWL": {
        "operator": "National Express / Great Western Railway",
        "from_station": "Cardiff Central",
        "to_station": "London Heathrow / Paddington",
        "price_gbp": 20,
        "duration_mins": 150,
        "duration_str": "2h 30m",
        "booking_url": "https://www.nationalexpress.com",
        "label": "Coach / Train to London (£20)"
    }
}


class MultiModalRouter:
    """Calculates and ranks multi-modal routes for any target country or hockey destination."""

    def __init__(self, pricing_engine=None):
        self.pricing_engine = pricing_engine

    def get_cheapest_route_options(self, origin, destination_country, travel_dates=None, all_trips=None):
        """Returns candidate routes sorted by total price with transparent leg breakdown."""
        origin = (origin or "BRS").upper().strip()
        country_norm = destination_country.strip()

        # Normalize country names
        if country_norm.lower() in ["czech republic", "czechia"]:
            country_norm = "Czechia"
        elif country_norm.lower() in ["united kingdom", "uk", "uk (eihl)"]:
            country_norm = "United Kingdom"

        if isinstance(travel_dates, dict):
            s_date = travel_dates.get("start_date", "2026-11-20")
            e_date = travel_dates.get("end_date", "2026-11-22")
        elif isinstance(travel_dates, str):
            s_date = travel_dates
            e_date = travel_dates
        else:
            s_date = "2026-11-20"
            e_date = "2026-11-22"

        routes = []

        # -------------------------------------------------------------
        # 1. Direct Nonstop or Standard Flight from Origin
        # -------------------------------------------------------------
        direct_data = get_country_destination_data(
            country_norm,
            origin=origin,
            pricing_engine=self.pricing_engine,
            all_trips=all_trips,
            custom_start_date=s_date,
            custom_end_date=e_date
        )

        gw = direct_data.get("gateway")
        gw_city = direct_data.get("city", country_norm)
        is_direct = direct_data.get("is_direct", True)
        flight_price = direct_data.get("price_gbp")
        if not flight_price and gw:
            base_info = WORLD_COUNTRY_GATEWAYS.get(country_norm) or WORLD_COUNTRY_GATEWAYS.get(direct_data.get("country"))
            if base_info and base_info.get("base_gbp"):
                factor = ORIGIN_HUB_FACTORS.get(origin, 1.0)
                flight_price = int(round(base_info["base_gbp"] * factor))

        if flight_price:
            p_urls = {}
            if self.pricing_engine and gw:
                p_urls = self.pricing_engine.build_flight_portal_urls(origin, gw, gw, s_date, e_date)

            flight_url = p_urls.get("google") or f"https://www.google.com/travel/flights?q=flights+from+{origin}+to+{gw or country_norm}"

            is_lh = direct_data.get("is_long_haul", False)
            dir_dur_mins = 460 if is_lh else 115
            dir_dur_str = "7h 40m" if is_lh else "1h 55m"

            if is_direct:
                routes.append({
                    "id": f"direct-{origin}-{gw or country_norm}",
                    "title": f"Direct Nonstop Flight ({origin} ➔ {gw_city})",
                    "category": "direct_flight",
                    "total_price_gbp": flight_price,
                    "duration_mins": dir_dur_mins,
                    "duration_str": dir_dur_str,
                    "is_direct": True,
                    "is_fastest": True,
                    "legs": [
                        {
                            "mode": "flight",
                            "from_code": origin,
                            "from_name": f"{origin} Airport",
                            "to_code": gw or country_norm,
                            "to_name": f"{gw_city} ({gw})" if gw else country_norm,
                            "carrier": direct_data.get("airlines", "Direct Scheduled Carrier"),
                            "duration_str": dir_dur_str,
                            "price_gbp": flight_price,
                            "booking_url": flight_url,
                            "booking_label": f"Book Direct Flight (£{flight_price})"
                        }
                    ],
                    "hack_tip": f"Direct nonstop scheduled flight departing from {origin} straight to {gw_city}. Fastest route with zero transfers."
                })
            else:
                routes.append({
                    "id": f"connecting-{origin}-{gw or country_norm}",
                    "title": f"1-Stop Connecting Flight ({origin} ➔ {gw_city})",
                    "category": "connecting_flight",
                    "total_price_gbp": flight_price,
                    "duration_mins": 310,
                    "duration_str": "5h 10m",
                    "is_direct": False,
                    "is_fastest": False,
                    "legs": [
                        {
                            "mode": "flight",
                            "from_code": origin,
                            "from_name": f"{origin} Airport",
                            "to_code": gw or country_norm,
                            "to_name": f"{gw_city} ({gw})",
                            "carrier": direct_data.get("airlines", "Connecting Airline"),
                            "duration_str": "5h 10m (1 stop)",
                            "price_gbp": flight_price,
                            "booking_url": flight_url,
                            "booking_label": f"Book Flight Route (£{flight_price})"
                        }
                    ],
                    "hack_tip": f"Connecting itinerary from {origin} with 1 layover (typically via AMS Schiphol or CDG Paris)."
                })

        # -------------------------------------------------------------
        # 2. Fly + Train Border Hacks (Rail Hacks)
        # -------------------------------------------------------------
        matching_hacks = [
            h for h in RAIL_HACKS_CATALOG
            if h["target_country"].lower() == country_norm.lower()
            or country_norm.lower() in h["target_country"].lower()
        ]

        for hack in matching_hacks:
            hub_code = hack["hub_airport"]
            hub_city = hack["hub_city"]

            # Calculate flight to adjacent hub
            hub_flight_data = get_country_destination_data(
                hack["hub_country"],
                origin=origin,
                pricing_engine=self.pricing_engine,
                all_trips=all_trips,
                custom_start_date=s_date,
                custom_end_date=e_date
            )
            hub_price = hub_flight_data.get("price_gbp")
            if not hub_price:
                # Baseline estimate for major budget hubs
                hub_price = 45 if origin == "LON" else 55

            train_price = hack["train_price_gbp"]
            total_hack_price = int(round(hub_price + train_price))
            total_duration_mins = 120 + hack["train_duration_mins"]  # ~2h flight + train
            h_hours = total_duration_mins // 60
            h_mins = total_duration_mins % 60
            dur_str = f"{h_hours}h {h_mins}m"

            p_urls = {}
            if self.pricing_engine:
                p_urls = self.pricing_engine.build_flight_portal_urls(origin, hub_code, hub_code, s_date, e_date)
            hub_flight_url = p_urls.get("google") or f"https://www.google.com/travel/flights?q=flights+from+{origin}+to+{hub_code}"

            routes.append({
                "id": f"railhack-{hub_code}-{hack['target_city']}".lower(),
                "title": f"Fly to {hub_city} + Train to {hack['target_city']}",
                "category": "rail_hack",
                "total_price_gbp": total_hack_price,
                "duration_mins": total_duration_mins,
                "duration_str": dur_str,
                "is_direct": False,
                "is_fastest": False,
                "legs": [
                    {
                        "mode": "flight",
                        "from_code": origin,
                        "from_name": f"{origin} Airport",
                        "to_code": hub_code,
                        "to_name": f"{hub_city} ({hub_code})",
                        "carrier": hub_flight_data.get("airlines", "Budget Airline"),
                        "duration_str": "2h 00m",
                        "price_gbp": hub_price,
                        "booking_url": hub_flight_url,
                        "booking_label": f"1. Fly {origin}➔{hub_code} (£{hub_price})"
                    },
                    {
                        "mode": "train",
                        "from_code": hub_code,
                        "from_name": hack["from_station"],
                        "to_code": hack["target_city"],
                        "to_name": hack["to_station"],
                        "carrier": hack["operator"],
                        "duration_str": hack["train_duration_str"],
                        "price_gbp": train_price,
                        "booking_url": hack["booking_url"],
                        "booking_label": f"2. {hack['booking_label']}"
                    }
                ],
                "hack_tip": hack["hack_tip"]
            })

        # -------------------------------------------------------------
        # 3. London Ground Bypass (UK Regional Departure Hack)
        # -------------------------------------------------------------
        if origin not in ["LON", "LHR", "LGW", "STN", "LTN"] and origin in UK_GROUND_TRANSFERS:
            # Check direct flight price from London
            lon_flight_data = get_country_destination_data(
                country_norm,
                origin="LON",
                pricing_engine=self.pricing_engine,
                all_trips=all_trips,
                custom_start_date=s_date,
                custom_end_date=e_date
            )
            lon_price = lon_flight_data.get("price_gbp") or direct_data.get("direct_hub_price")
            if lon_price and gw:
                transfer_info = UK_GROUND_TRANSFERS[origin]
                transfer_price = transfer_info["price_gbp"]
                total_bypass_price = int(round(transfer_price + lon_price))
                total_duration = transfer_info["duration_mins"] + 120  # transfer + 2h flight
                b_hours = total_duration // 60
                b_mins = total_duration % 60
                b_dur_str = f"{b_hours}h {b_mins}m"

                lon_urls = {}
                if self.pricing_engine:
                    lon_urls = self.pricing_engine.build_flight_portal_urls("LON", gw, gw, s_date, e_date)
                lon_flight_url = lon_urls.get("google") or f"https://www.google.com/travel/flights?q=flights+from+LON+to+{gw}"

                routes.append({
                    "id": f"groundbypass-{origin}-lon-{gw}".lower(),
                    "title": f"London Megahub Bypass ({origin} ➔ London ➔ {gw_city})",
                    "category": "ground_bypass",
                    "total_price_gbp": total_bypass_price,
                    "duration_mins": total_duration,
                    "duration_str": b_dur_str,
                    "is_direct": False,
                    "is_fastest": False,
                    "legs": [
                        {
                            "mode": "coach",
                            "from_code": origin,
                            "from_name": transfer_info["from_station"],
                            "to_code": "LON",
                            "to_name": transfer_info["to_station"],
                            "carrier": transfer_info["operator"],
                            "duration_str": transfer_info["duration_str"],
                            "price_gbp": transfer_price,
                            "booking_url": transfer_info["booking_url"],
                            "booking_label": f"1. {transfer_info['label']}"
                        },
                        {
                            "mode": "flight",
                            "from_code": "LON",
                            "from_name": "London Megahub (LGW/LHR/STN)",
                            "to_code": gw,
                            "to_name": f"{gw_city} ({gw})",
                            "carrier": lon_flight_data.get("airlines", "Direct Nonstop Airline"),
                            "duration_str": "2h 05m",
                            "price_gbp": lon_price,
                            "booking_url": lon_flight_url,
                            "booking_label": f"2. Nonstop LON➔{gw} (£{lon_price})"
                        }
                    ],
                    "hack_tip": (
                        f"Regional Bypass Hack: Instead of paying expensive regional connecting flight fares, take the direct "
                        f"{transfer_info['operator']} ({transfer_info['duration_str']}, £{transfer_price}) straight to London Gatwick/Heathrow "
                        f"and fly nonstop on low-cost carriers to {gw_city}."
                    )
                })

        # -------------------------------------------------------------
        # Rank and Calculate Savings
        # -------------------------------------------------------------
        if not routes:
            return []

        # Sort routes by price ascending
        routes.sort(key=lambda r: r["total_price_gbp"])

        cheapest_route = routes[0]
        cheapest_route["is_cheapest"] = True

        # Calculate max price to determine savings
        max_price = max(r["total_price_gbp"] for r in routes)

        for r in routes:
            if not r.get("is_cheapest"):
                r["is_cheapest"] = False
            r["savings_gbp"] = max(0, max_price - r["total_price_gbp"])

        return routes
