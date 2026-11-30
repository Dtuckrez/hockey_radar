# -*- coding: utf-8 -*-
"""European Country & City/Airport Hub Hopper Engine & Multi-Leg Tour Builder.
Enables groundhoppers and travellers to construct multi-city, multi-country European tours:
Starting at any UK or European airport/rail hub (e.g. Bristol BRS, London LON/St Pancras, Barcelona BCN, Milan MXP),
hopping city-to-city and country-to-country via high-speed international rail and low-cost airlines,
with real-world calibrated dynamic pricing, live Google Flights cache integration, and exact deep links.
"""

from datetime import datetime, date, timedelta
import math
import urllib.parse
import webbrowser

# Country Flag Emojis for Visual Badges
COUNTRY_FLAGS = {
    "United Kingdom": "🇬🇧",
    "England": "🏴󠁧󠁢󠁥󠁮󠁧󠁿",
    "Scotland": "🏴󠁧󠁢󠁳󠁣󠁴󠁿",
    "Germany": "🇩🇪",
    "France": "🇫🇷",
    "Czechia": "🇨🇿",
    "Czech Republic": "🇨🇿",
    "Austria": "🇦🇹",
    "Switzerland": "🇨🇭",
    "Sweden": "🇸🇪",
    "Finland": "🇫🇮",
    "Poland": "🇵🇱",
    "Slovakia": "🇸🇰",
    "Netherlands": "🇳🇱",
    "Belgium": "🇧🇪",
    "Denmark": "🇩🇰",
    "Norway": "🇳🇴",
    "Italy": "🇮🇹",
    "Spain": "🇪🇸",
    "Hungary": "🇭🇺",
    "Ireland": "🇮🇪",
    "Portugal": "🇵🇹",
}

# Master Catalog of European & UK City / Airport / High-Speed Rail Hubs
EUROPEAN_HUBS = {
    # --- UNITED KINGDOM ---
    "LON": {
        "hub_id": "LON",
        "city": "London",
        "country": "United Kingdom",
        "iata": "LON",
        "alt_iata": "STN/LTN/LGW/LHR",
        "rail_station": "London St Pancras Int'l",
        "short_label": "London (LON / St Pancras)",
        "lat": 51.5074,
        "lon": -0.1278,
        "uk_fare_factor": 0.90,
    },
    "BRS": {
        "hub_id": "BRS",
        "city": "Bristol",
        "country": "United Kingdom",
        "iata": "BRS",
        "alt_iata": "BRS",
        "rail_station": "Bristol Temple Meads",
        "short_label": "Bristol (BRS)",
        "lat": 51.3827,
        "lon": -2.7191,
        "uk_fare_factor": 1.00,
    },
    "MAN": {
        "hub_id": "MAN",
        "city": "Manchester",
        "country": "United Kingdom",
        "iata": "MAN",
        "alt_iata": "LPL",
        "rail_station": "Manchester Piccadilly",
        "short_label": "Manchester (MAN)",
        "lat": 53.3537,
        "lon": -2.2750,
        "uk_fare_factor": 0.95,
    },
    "EDI": {
        "hub_id": "EDI",
        "city": "Edinburgh",
        "country": "United Kingdom",
        "iata": "EDI",
        "alt_iata": "GLA",
        "rail_station": "Edinburgh Waverley",
        "short_label": "Edinburgh (EDI)",
        "lat": 55.9508,
        "lon": -3.3615,
        "uk_fare_factor": 1.02,
    },
    "BHM": {
        "hub_id": "BHM",
        "city": "Birmingham",
        "country": "United Kingdom",
        "iata": "BHX",
        "alt_iata": "EMA",
        "rail_station": "Birmingham New Street",
        "short_label": "Birmingham (BHX)",
        "lat": 52.4539,
        "lon": -1.7480,
        "uk_fare_factor": 0.98,
    },
    "CWL": {
        "hub_id": "CWL",
        "city": "Cardiff",
        "country": "United Kingdom",
        "iata": "CWL",
        "alt_iata": "BRS",
        "rail_station": "Cardiff Central",
        "short_label": "Cardiff (CWL)",
        "lat": 51.3967,
        "lon": -3.3433,
        "uk_fare_factor": 1.12,
    },
    "NCL": {
        "hub_id": "NCL",
        "city": "Newcastle",
        "country": "United Kingdom",
        "iata": "NCL",
        "alt_iata": "LBA",
        "rail_station": "Newcastle Central",
        "short_label": "Newcastle (NCL)",
        "lat": 55.0375,
        "lon": -1.6917,
        "uk_fare_factor": 1.06,
    },

    # --- SPAIN ---
    "BCN": {
        "hub_id": "BCN",
        "city": "Barcelona",
        "country": "Spain",
        "iata": "BCN",
        "alt_iata": "GRO/REU",
        "rail_station": "Barcelona Sants",
        "short_label": "Barcelona (BCN / Sants)",
        "lat": 41.3874,
        "lon": 2.1686,
    },
    "MAD": {
        "hub_id": "MAD",
        "city": "Madrid",
        "country": "Spain",
        "iata": "MAD",
        "alt_iata": "MAD",
        "rail_station": "Madrid Puerta de Atocha",
        "short_label": "Madrid (MAD / Atocha)",
        "lat": 40.4168,
        "lon": -3.7038,
    },

    # --- ITALY ---
    "MXP": {
        "hub_id": "MXP",
        "city": "Milan",
        "country": "Italy",
        "iata": "MXP",
        "alt_iata": "BGY/LIN",
        "rail_station": "Milano Centrale",
        "short_label": "Milan (MXP / BGY / Centrale)",
        "lat": 45.4642,
        "lon": 9.1900,
    },
    "VCE": {
        "hub_id": "VCE",
        "city": "Venice",
        "country": "Italy",
        "iata": "VCE",
        "alt_iata": "TSF",
        "rail_station": "Venezia Santa Lucia / Mestre",
        "short_label": "Venice (VCE / Santa Lucia)",
        "lat": 45.4408,
        "lon": 12.3155,
    },
    "FCO": {
        "hub_id": "FCO",
        "city": "Rome",
        "country": "Italy",
        "iata": "FCO",
        "alt_iata": "CIA",
        "rail_station": "Roma Termini",
        "short_label": "Rome (FCO / Termini)",
        "lat": 41.9028,
        "lon": 12.4964,
    },
    "BZO": {
        "hub_id": "BZO",
        "city": "Bolzano",
        "country": "Italy",
        "iata": "VRN",
        "alt_iata": "INN",
        "rail_station": "Bolzano / Bozen Station",
        "short_label": "Bolzano / South Tyrol (Rail / VRN)",
        "lat": 46.4983,
        "lon": 11.3548,
    },

    # --- GERMANY ---
    "BER": {
        "hub_id": "BER",
        "city": "Berlin",
        "country": "Germany",
        "iata": "BER",
        "alt_iata": "BER",
        "rail_station": "Berlin Hbf",
        "short_label": "Berlin (BER / Hbf)",
        "lat": 52.5200,
        "lon": 13.4050,
    },
    "MUC": {
        "hub_id": "MUC",
        "city": "Munich",
        "country": "Germany",
        "iata": "MUC",
        "alt_iata": "FMM",
        "rail_station": "München Hbf",
        "short_label": "Munich (MUC / Hbf)",
        "lat": 48.1351,
        "lon": 11.5820,
    },
    "CGN": {
        "hub_id": "CGN",
        "city": "Cologne",
        "country": "Germany",
        "iata": "CGN",
        "alt_iata": "DUS",
        "rail_station": "Köln Hbf / Düsseldorf Hbf",
        "short_label": "Cologne / Düsseldorf (CGN / DUS)",
        "lat": 50.9375,
        "lon": 6.9603,
    },
    "FRA": {
        "hub_id": "FRA",
        "city": "Frankfurt",
        "country": "Germany",
        "iata": "FRA",
        "alt_iata": "HHN",
        "rail_station": "Frankfurt (Main) Hbf",
        "short_label": "Frankfurt (FRA / Hbf)",
        "lat": 50.1109,
        "lon": 8.6821,
    },
    "HAM": {
        "hub_id": "HAM",
        "city": "Hamburg",
        "country": "Germany",
        "iata": "HAM",
        "alt_iata": "HAM",
        "rail_station": "Hamburg Hbf",
        "short_label": "Hamburg (HAM / Hbf)",
        "lat": 53.5511,
        "lon": 9.9937,
    },

    # --- FRANCE ---
    "CDG": {
        "hub_id": "CDG",
        "city": "Paris",
        "country": "France",
        "iata": "CDG",
        "alt_iata": "ORY/BVA",
        "rail_station": "Paris Gare du Nord / Gare de Lyon",
        "short_label": "Paris (CDG / ORY / Gare du Nord)",
        "lat": 48.8566,
        "lon": 2.3522,
    },
    "LYS": {
        "hub_id": "LYS",
        "city": "Lyon",
        "country": "France",
        "iata": "LYS",
        "alt_iata": "GVA",
        "rail_station": "Lyon Part-Dieu",
        "short_label": "Lyon (LYS / Part-Dieu)",
        "lat": 45.7640,
        "lon": 4.8357,
    },
    "NCE": {
        "hub_id": "NCE",
        "city": "Nice",
        "country": "France",
        "iata": "NCE",
        "alt_iata": "NCE",
        "rail_station": "Nice-Ville",
        "short_label": "Nice (NCE / Nice-Ville)",
        "lat": 43.7102,
        "lon": 7.2620,
    },

    # --- SWITZERLAND ---
    "ZRH": {
        "hub_id": "ZRH",
        "city": "Zurich",
        "country": "Switzerland",
        "iata": "ZRH",
        "alt_iata": "BSL",
        "rail_station": "Zürich HB",
        "short_label": "Zurich (ZRH / HB)",
        "lat": 47.3769,
        "lon": 8.5417,
    },
    "BSL": {
        "hub_id": "BSL",
        "city": "Basel",
        "country": "Switzerland",
        "iata": "BSL",
        "alt_iata": "ZRH",
        "rail_station": "Basel SBB",
        "short_label": "Basel (BSL / SBB)",
        "lat": 47.5596,
        "lon": 7.5886,
    },
    "GVA": {
        "hub_id": "GVA",
        "city": "Geneva",
        "country": "Switzerland",
        "iata": "GVA",
        "alt_iata": "LYS",
        "rail_station": "Genève Cornavin",
        "short_label": "Geneva (GVA / Cornavin)",
        "lat": 46.2044,
        "lon": 6.1432,
    },

    # --- AUSTRIA ---
    "VIE": {
        "hub_id": "VIE",
        "city": "Vienna",
        "country": "Austria",
        "iata": "VIE",
        "alt_iata": "BTS",
        "rail_station": "Wien Hbf",
        "short_label": "Vienna (VIE / Wien Hbf)",
        "lat": 48.2082,
        "lon": 16.3738,
    },
    "SZG": {
        "hub_id": "SZG",
        "city": "Salzburg",
        "country": "Austria",
        "iata": "SZG",
        "alt_iata": "MUC",
        "rail_station": "Salzburg Hbf",
        "short_label": "Salzburg (SZG / Hbf)",
        "lat": 47.8095,
        "lon": 13.0550,
    },
    "INN": {
        "hub_id": "INN",
        "city": "Innsbruck",
        "country": "Austria",
        "iata": "INN",
        "alt_iata": "MUC",
        "rail_station": "Innsbruck Hbf",
        "short_label": "Innsbruck (INN / Hbf)",
        "lat": 47.2692,
        "lon": 11.4041,
    },

    # --- CZECHIA ---
    "PRG": {
        "hub_id": "PRG",
        "city": "Prague",
        "country": "Czechia",
        "iata": "PRG",
        "alt_iata": "PRG",
        "rail_station": "Praha hl.n.",
        "short_label": "Prague (PRG / hl.n.)",
        "lat": 50.0755,
        "lon": 14.4378,
    },
    "BRQ": {
        "hub_id": "BRQ",
        "city": "Brno",
        "country": "Czechia",
        "iata": "BRQ",
        "alt_iata": "VIE",
        "rail_station": "Brno hl.n.",
        "short_label": "Brno (BRQ / hl.n.)",
        "lat": 49.1951,
        "lon": 16.6068,
    },

    # --- NETHERLANDS & BELGIUM ---
    "AMS": {
        "hub_id": "AMS",
        "city": "Amsterdam",
        "country": "Netherlands",
        "iata": "AMS",
        "alt_iata": "EIN/RTM",
        "rail_station": "Amsterdam Centraal",
        "short_label": "Amsterdam (AMS / Centraal)",
        "lat": 52.3676,
        "lon": 4.9041,
    },
    "BRU": {
        "hub_id": "BRU",
        "city": "Brussels",
        "country": "Belgium",
        "iata": "BRU",
        "alt_iata": "CRL",
        "rail_station": "Brussels Midi / Zuid",
        "short_label": "Brussels (BRU / CRL / Midi)",
        "lat": 50.8503,
        "lon": 4.3517,
    },

    # --- POLAND, SLOVAKIA & HUNGARY ---
    "KRK": {
        "hub_id": "KRK",
        "city": "Krakow",
        "country": "Poland",
        "iata": "KRK",
        "alt_iata": "KTW",
        "rail_station": "Kraków Główny / Katowice",
        "short_label": "Krakow / Katowice (KRK / KTW)",
        "lat": 50.0647,
        "lon": 19.9450,
    },
    "WAW": {
        "hub_id": "WAW",
        "city": "Warsaw",
        "country": "Poland",
        "iata": "WAW",
        "alt_iata": "WMI",
        "rail_station": "Warszawa Centralna",
        "short_label": "Warsaw (WAW / Centralna)",
        "lat": 52.2297,
        "lon": 21.0122,
    },
    "BTS": {
        "hub_id": "BTS",
        "city": "Bratislava",
        "country": "Slovakia",
        "iata": "BTS",
        "alt_iata": "VIE",
        "rail_station": "Bratislava Hlavná stanica",
        "short_label": "Bratislava (BTS / Hlavná)",
        "lat": 48.1486,
        "lon": 17.1077,
    },
    "BUD": {
        "hub_id": "BUD",
        "city": "Budapest",
        "country": "Hungary",
        "iata": "BUD",
        "alt_iata": "BUD",
        "rail_station": "Budapest Keleti / Nyugati",
        "short_label": "Budapest (BUD / Keleti)",
        "lat": 47.4979,
        "lon": 19.0402,
    },

    # --- NORDICS ---
    "CPH": {
        "hub_id": "CPH",
        "city": "Copenhagen",
        "country": "Denmark",
        "iata": "CPH",
        "alt_iata": "CPH",
        "rail_station": "København H / CPH Airport Rail",
        "short_label": "Copenhagen (CPH / Central)",
        "lat": 55.6761,
        "lon": 12.5683,
    },
    "MMX": {
        "hub_id": "MMX",
        "city": "Malmö",
        "country": "Sweden",
        "iata": "CPH",
        "alt_iata": "MMX",
        "rail_station": "Malmö Hyllie / Central",
        "short_label": "Malmö (Hyllie / via CPH)",
        "lat": 55.6050,
        "lon": 13.0038,
    },
    "ARN": {
        "hub_id": "ARN",
        "city": "Stockholm",
        "country": "Sweden",
        "iata": "ARN",
        "alt_iata": "NYO",
        "rail_station": "Stockholm Central",
        "short_label": "Stockholm (ARN / Central)",
        "lat": 59.3293,
        "lon": 18.0686,
    },
    "GOT": {
        "hub_id": "GOT",
        "city": "Gothenburg",
        "country": "Sweden",
        "iata": "GOT",
        "alt_iata": "GOT",
        "rail_station": "Göteborg Central",
        "short_label": "Gothenburg (GOT / Central)",
        "lat": 57.7089,
        "lon": 11.9746,
    },
    "HEL": {
        "hub_id": "HEL",
        "city": "Helsinki",
        "country": "Finland",
        "iata": "HEL",
        "alt_iata": "TMP",
        "rail_station": "Helsinki Central / Tampere",
        "short_label": "Helsinki / Tampere (HEL / TMP)",
        "lat": 60.1699,
        "lon": 24.9384,
    },
    "OSL": {
        "hub_id": "OSL",
        "city": "Oslo",
        "country": "Norway",
        "iata": "OSL",
        "alt_iata": "TRF",
        "rail_station": "Oslo Sentralstasjon",
        "short_label": "Oslo (OSL / Sentral)",
        "lat": 59.9139,
        "lon": 10.7522,
    },
}

# Primary default hub per country when only a country name is specified
DEFAULT_COUNTRY_HUB = {
    "United Kingdom": "LON",
    "Spain": "BCN",
    "Italy": "MXP",
    "Germany": "BER",
    "France": "CDG",
    "Switzerland": "ZRH",
    "Austria": "VIE",
    "Czechia": "PRG",
    "Netherlands": "AMS",
    "Belgium": "BRU",
    "Poland": "KRK",
    "Slovakia": "BTS",
    "Hungary": "BUD",
    "Denmark": "CPH",
    "Sweden": "ARN",
    "Finland": "HEL",
    "Norway": "OSL",
}

# Operators with fixed commuter/regional cross-border tariffs (do not surge on weekends)
FIXED_TARIFF_OPERATORS = (
    "Øresundståg",
    "ZSSK",
    "TILO",
    "Koleje Śląskie",
    "BRB (Bayerische Regiobahn)",
)

# Comprehensive Master Catalog of City-to-City & Country-to-Country Travel Corridors
# Every entry includes exact city, IATA/station, base calibrated GBP & EUR prices, and carrier tips.
HOPPER_ROUTES = [
    # =========================================================================
    # 1. FROM UNITED KINGDOM (London St Pancras / LON / BRS / MAN / EDI / BHX)
    # =========================================================================
    {
        "from_country": "United Kingdom",
        "to_country": "France",
        "from_hub": "LON",
        "to_hub": "CDG",
        "from_city": "London St Pancras",
        "to_city": "Paris (Gare du Nord)",
        "from_iata": "LON",
        "to_iata": "CDG",
        "mode": "train",
        "operator": "Eurostar",
        "duration_mins": 136,
        "duration_str": "2h 16m",
        "price_gbp": 39,
        "price_eur": 46,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Eurostar High-Speed Rail (£39)",
        "tip": "City-centre to city-centre via the Channel Tunnel in 2h 16m. Generous 2-bag allowance with zero liquid fees."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Belgium",
        "from_hub": "LON",
        "to_hub": "BRU",
        "from_city": "London St Pancras",
        "to_city": "Brussels (Midi / Zuid)",
        "from_iata": "LON",
        "to_iata": "BRU",
        "mode": "train",
        "operator": "Eurostar",
        "duration_mins": 112,
        "duration_str": "1h 52m",
        "price_gbp": 39,
        "price_eur": 46,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Eurostar Rail (£39)",
        "tip": "Direct Eurostar to Brussels Midi in under 2 hours, connecting immediately to German ICE trains to Cologne."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Netherlands",
        "from_hub": "LON",
        "to_hub": "AMS",
        "from_city": "London St Pancras",
        "to_city": "Amsterdam (Centraal)",
        "from_iata": "LON",
        "to_iata": "AMS",
        "mode": "train",
        "operator": "Eurostar",
        "duration_mins": 232,
        "duration_str": "3h 52m",
        "price_gbp": 44,
        "price_eur": 52,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Eurostar Rail (£44)",
        "tip": "Direct high-speed rail straight into Amsterdam Centraal, or fly easyJet/KLM from BRS/MAN/LON in 1h 15m (£32)."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Spain",
        "from_hub": "LON",
        "to_hub": "BCN",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Barcelona (BCN)",
        "from_iata": "LON",
        "to_iata": "BCN",
        "mode": "flight",
        "operator": "Ryanair / easyJet / Vueling",
        "duration_mins": 125,
        "duration_str": "2h 05m",
        "price_gbp": 24,
        "price_eur": 28,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to BCN (£24)",
        "tip": "High-frequency direct flights from Bristol (BRS), London (STN/LGW/LTN), and Manchester (MAN) into Barcelona El Prat (BCN)."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Spain",
        "from_hub": "LON",
        "to_hub": "MAD",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Madrid (MAD)",
        "from_iata": "LON",
        "to_iata": "MAD",
        "mode": "flight",
        "operator": "Ryanair / easyJet / Iberia Express",
        "duration_mins": 135,
        "duration_str": "2h 15m",
        "price_gbp": 26,
        "price_eur": 31,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to MAD (£26)",
        "tip": "Direct low-cost flights into Madrid Barajas (MAD), linked by 25-min Cercanías C1/C10 train (€2.60) to Atocha high-speed rail hub."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Italy",
        "from_hub": "LON",
        "to_hub": "MXP",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Milan (MXP / BGY)",
        "from_iata": "LON",
        "to_iata": "MXP",
        "mode": "flight",
        "operator": "Ryanair / easyJet / British Airways",
        "duration_mins": 115,
        "duration_str": "1h 55m",
        "price_gbp": 22,
        "price_eur": 26,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to Milan (£22)",
        "tip": "easyJet flies direct from Bristol (BRS), Gatwick & Luton into Milan Malpensa (MXP); Ryanair serves Milan Bergamo (BGY) and Malpensa."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Italy",
        "from_hub": "LON",
        "to_hub": "VCE",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Venice (VCE)",
        "from_iata": "LON",
        "to_iata": "VCE",
        "mode": "flight",
        "operator": "easyJet / Ryanair / British Airways",
        "duration_mins": 130,
        "duration_str": "2h 10m",
        "price_gbp": 25,
        "price_eur": 30,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to Venice (£25)",
        "tip": "Direct flights into Venice Marco Polo (VCE) or Treviso (TSF) — ideal gateway to northern Italy and the Brenner rail corridor."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Italy",
        "from_hub": "LON",
        "to_hub": "FCO",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Rome (FCO / CIA)",
        "from_iata": "LON",
        "to_iata": "FCO",
        "mode": "flight",
        "operator": "Ryanair / easyJet / Wizz Air",
        "duration_mins": 155,
        "duration_str": "2h 35m",
        "price_gbp": 27,
        "price_eur": 32,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to Rome (£27)",
        "tip": "Direct flights into Rome Fiumicino (FCO) or Ciampino (CIA), connecting to Frecciarossa 300km/h trains to Florence and Milan."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Germany",
        "from_hub": "LON",
        "to_hub": "BER",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Berlin (BER)",
        "from_iata": "LON",
        "to_iata": "BER",
        "mode": "flight",
        "operator": "easyJet / Ryanair / British Airways",
        "duration_mins": 105,
        "duration_str": "1h 45m",
        "price_gbp": 26,
        "price_eur": 31,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to BER (£26)",
        "tip": "Frequent direct flights from Bristol (BRS), London (STN/LGW/LTN), and Manchester (MAN) into Berlin Brandenburg (BER)."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Germany",
        "from_hub": "LON",
        "to_hub": "CGN",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Cologne / Düsseldorf (CGN / DUS)",
        "from_iata": "LON",
        "to_iata": "CGN",
        "mode": "flight",
        "operator": "Ryanair / Eurowings / British Airways",
        "duration_mins": 80,
        "duration_str": "1h 20m",
        "price_gbp": 20,
        "price_eur": 24,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to CGN (£20)",
        "tip": "Ultra-cheap Ryanair flights from Bristol (BRS), Stansted (STN), and Manchester (MAN) directly into Cologne/Bonn (CGN, 15m S-Bahn to LANXESS Arena)."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Germany",
        "from_hub": "LON",
        "to_hub": "MUC",
        "from_city": "London / Manchester / Edinburgh",
        "to_city": "Munich (MUC)",
        "from_iata": "LON",
        "to_iata": "MUC",
        "mode": "flight",
        "operator": "easyJet / Lufthansa / British Airways",
        "duration_mins": 115,
        "duration_str": "1h 55m",
        "price_gbp": 32,
        "price_eur": 38,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to MUC (£32)",
        "tip": "Direct gateway to Bavaria and the Alps — 88 mins by train from Munich to Salzburg or 1h 44m to Innsbruck."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Germany",
        "from_hub": "LON",
        "to_hub": "FRA",
        "from_city": "London / Manchester / Birmingham",
        "to_city": "Frankfurt (FRA)",
        "from_iata": "LON",
        "to_iata": "FRA",
        "mode": "flight",
        "operator": "Ryanair / Lufthansa / British Airways",
        "duration_mins": 95,
        "duration_str": "1h 35m",
        "price_gbp": 28,
        "price_eur": 33,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to FRA (£28)",
        "tip": "Frankfurt Airport has its own long-distance DB ICE high-speed rail station directly beneath Terminal 1."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Czechia",
        "from_hub": "LON",
        "to_hub": "PRG",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Prague (PRG)",
        "from_iata": "LON",
        "to_iata": "PRG",
        "mode": "flight",
        "operator": "Ryanair / easyJet / Wizz Air",
        "duration_mins": 115,
        "duration_str": "1h 55m",
        "price_gbp": 28,
        "price_eur": 33,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to PRG (£28)",
        "tip": "Direct flights from Bristol (BRS), London (STN/LTN/LGW), and Manchester into Prague (PRG). Central Europe's premier rail & hockey hub."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Austria",
        "from_hub": "LON",
        "to_hub": "VIE",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Vienna (VIE)",
        "from_iata": "LON",
        "to_iata": "VIE",
        "mode": "flight",
        "operator": "Ryanair / Wizz Air / British Airways",
        "duration_mins": 130,
        "duration_str": "2h 10m",
        "price_gbp": 26,
        "price_eur": 31,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to VIE (£26)",
        "tip": "Vienna (VIE) is a low-cost mega-hub with direct 55-min €11.80 trains to Bratislava and 2h 40m Railjets to Budapest."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Austria",
        "from_hub": "LON",
        "to_hub": "INN",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Innsbruck / Salzburg (INN / SZG)",
        "from_iata": "LON",
        "to_iata": "INN",
        "mode": "flight",
        "operator": "easyJet / Ryanair / Jet2",
        "duration_mins": 120,
        "duration_str": "2h 00m",
        "price_gbp": 31,
        "price_eur": 37,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to Alps (£31)",
        "tip": "Direct flights from BRS, LGW, STN, and MAN into Innsbruck (INN) and Salzburg (SZG) in the heart of the Alps."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Switzerland",
        "from_hub": "LON",
        "to_hub": "BSL",
        "from_city": "London / Bristol / Manchester",
        "to_city": "Basel (BSL)",
        "from_iata": "LON",
        "to_iata": "BSL",
        "mode": "flight",
        "operator": "easyJet / British Airways",
        "duration_mins": 95,
        "duration_str": "1h 35m",
        "price_gbp": 26,
        "price_eur": 31,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to BSL (£26)",
        "tip": "Basel EuroAirport (BSL) sits on the Swiss-French-German tri-border with cheap easyJet flights from Bristol, Gatwick, Luton & Manchester."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Switzerland",
        "from_hub": "LON",
        "to_hub": "GVA",
        "from_city": "London / Bristol / Manchester / Edinburgh",
        "to_city": "Geneva (GVA)",
        "from_iata": "LON",
        "to_iata": "GVA",
        "mode": "flight",
        "operator": "easyJet / Swiss / British Airways",
        "duration_mins": 95,
        "duration_str": "1h 35m",
        "price_gbp": 25,
        "price_eur": 30,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to GVA (£25)",
        "tip": "Geneva Airport has a direct 7-minute SBB rail link into Genève Cornavin, connecting to Lausanne, Bern, and Milan."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Switzerland",
        "from_hub": "LON",
        "to_hub": "ZRH",
        "from_city": "London / Manchester / Bristol",
        "to_city": "Zurich (ZRH)",
        "from_iata": "LON",
        "to_iata": "ZRH",
        "mode": "flight",
        "operator": "Swiss / easyJet / British Airways",
        "duration_mins": 105,
        "duration_str": "1h 45m",
        "price_gbp": 35,
        "price_eur": 41,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to ZRH (£35)",
        "tip": "Zurich Airport (ZRH) has a 10-minute underground rail link to Zürich HB with direct EuroCity trains through the Gotthard Tunnel to Milan."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Poland",
        "from_hub": "LON",
        "to_hub": "KRK",
        "from_city": "London / Bristol / Manchester / Birmingham",
        "to_city": "Krakow / Katowice (KRK / KTW)",
        "from_iata": "LON",
        "to_iata": "KRK",
        "mode": "flight",
        "operator": "Ryanair / Wizz Air / easyJet",
        "duration_mins": 140,
        "duration_str": "2h 20m",
        "price_gbp": 23,
        "price_eur": 27,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to KRK (£23)",
        "tip": "Ultra-frequent budget flights to Krakow (KRK) and Katowice (KTW) from almost every regional UK airport."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Denmark",
        "from_hub": "LON",
        "to_hub": "CPH",
        "from_city": "London / Bristol / Manchester / Edinburgh",
        "to_city": "Copenhagen (CPH)",
        "from_iata": "LON",
        "to_iata": "CPH",
        "mode": "flight",
        "operator": "Ryanair / easyJet / SAS / Norwegian",
        "duration_mins": 105,
        "duration_str": "1h 45m",
        "price_gbp": 22,
        "price_eur": 26,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to CPH (£22)",
        "tip": "Copenhagen Airport (CPH) has direct 24-minute Øresundståg trains across the bridge into Malmö, Sweden."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Sweden",
        "from_hub": "LON",
        "to_hub": "ARN",
        "from_city": "London / Manchester / Edinburgh",
        "to_city": "Stockholm (ARN) / Gothenburg (GOT)",
        "from_iata": "LON",
        "to_iata": "ARN",
        "mode": "flight",
        "operator": "Ryanair / SAS / Norwegian",
        "duration_mins": 135,
        "duration_str": "2h 15m",
        "price_gbp": 27,
        "price_eur": 32,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to ARN (£27)",
        "tip": "Ryanair & Norwegian connect London Stansted/Gatwick to Stockholm Arlanda (ARN) and Gothenburg (GOT)."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Finland",
        "from_hub": "LON",
        "to_hub": "HEL",
        "from_city": "London / Manchester",
        "to_city": "Helsinki (HEL) / Tampere (TMP)",
        "from_iata": "LON",
        "to_iata": "HEL",
        "mode": "flight",
        "operator": "Ryanair / Finnair / Norwegian",
        "duration_mins": 165,
        "duration_str": "2h 45m",
        "price_gbp": 39,
        "price_eur": 46,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to HEL (£39)",
        "tip": "Direct flights to Helsinki (HEL), connected by 1h 30m VR Pendolino rail to Tampere's Nokia Arena."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Slovakia",
        "from_hub": "LON",
        "to_hub": "BTS",
        "from_city": "London / Manchester",
        "to_city": "Bratislava (BTS)",
        "from_iata": "LON",
        "to_iata": "BTS",
        "mode": "flight",
        "operator": "Ryanair / Wizz Air",
        "duration_mins": 135,
        "duration_str": "2h 15m",
        "price_gbp": 25,
        "price_eur": 30,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to BTS (£25)",
        "tip": "Fly Ryanair/Wizz direct to Bratislava (BTS) or into Vienna (VIE) + 45-min bus/train into central Bratislava."
    },
    {
        "from_country": "United Kingdom",
        "to_country": "Hungary",
        "from_hub": "LON",
        "to_hub": "BUD",
        "from_city": "London / Bristol / Manchester / Edinburgh",
        "to_city": "Budapest (BUD)",
        "from_iata": "LON",
        "to_iata": "BUD",
        "mode": "flight",
        "operator": "Ryanair / Wizz Air / easyJet",
        "duration_mins": 145,
        "duration_str": "2h 25m",
        "price_gbp": 25,
        "price_eur": 30,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to BUD (£25)",
        "tip": "Direct budget flights from Bristol, Stansted, Luton, Gatwick, and Manchester into Budapest (BUD)."
    },

    # =========================================================================
    # 2. FROM SPAIN — BARCELONA (BCN / Sants) & MADRID (MAD / Atocha)
    # =========================================================================
    {
        "from_country": "Spain",
        "to_country": "Italy",
        "from_hub": "BCN",
        "to_hub": "MXP",
        "from_city": "Barcelona (BCN)",
        "to_city": "Milan (MXP / BGY)",
        "from_iata": "BCN",
        "to_iata": "MXP",
        "mode": "flight",
        "operator": "Vueling / Ryanair / easyJet",
        "duration_mins": 100,
        "duration_str": "1h 40m",
        "price_gbp": 19,
        "price_eur": 22,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Milan (£19)",
        "tip": "8+ daily direct flights! Vueling & easyJet fly Barcelona (BCN) to Milan Malpensa (MXP); Ryanair flies BCN to Milan Bergamo (BGY) & MXP."
    },
    {
        "from_country": "Spain",
        "to_country": "Italy",
        "from_hub": "BCN",
        "to_hub": "FCO",
        "from_city": "Barcelona (BCN)",
        "to_city": "Rome (FCO / CIA)",
        "from_iata": "BCN",
        "to_iata": "FCO",
        "mode": "flight",
        "operator": "Ryanair / Vueling / Wizz Air",
        "duration_mins": 110,
        "duration_str": "1h 50m",
        "price_gbp": 20,
        "price_eur": 24,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Rome (£20)",
        "tip": "High-frequency shuttle corridor between Barcelona El Prat (BCN) and Rome Fiumicino (FCO), with easy onward Frecciarossa rail."
    },
    {
        "from_country": "Spain",
        "to_country": "Italy",
        "from_hub": "BCN",
        "to_hub": "VCE",
        "from_city": "Barcelona (BCN)",
        "to_city": "Venice (VCE)",
        "from_iata": "BCN",
        "to_iata": "VCE",
        "mode": "flight",
        "operator": "Ryanair / Vueling",
        "duration_mins": 115,
        "duration_str": "1h 55m",
        "price_gbp": 21,
        "price_eur": 25,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Venice (£21)",
        "tip": "Direct Vueling & Ryanair flights from Barcelona (BCN) into Venice Marco Polo (VCE)."
    },
    {
        "from_country": "Spain",
        "to_country": "France",
        "from_hub": "BCN",
        "to_hub": "LYS",
        "from_city": "Barcelona Sants",
        "to_city": "Lyon (Part-Dieu)",
        "from_iata": "BCN",
        "to_iata": "LYS",
        "mode": "train",
        "operator": "Renfe AVE / SNCF TGV INOUI",
        "duration_mins": 298,
        "duration_str": "4h 58m",
        "price_gbp": 29,
        "price_eur": 34,
        "booking_url": "https://www.renfe.com",
        "booking_label": "Book Renfe AVE / TGV (€34)",
        "tip": "Direct cross-border high-speed AVE/TGV from Barcelona Sants through Girona, Montpellier, and Nîmes into Lyon Part-Dieu."
    },
    {
        "from_country": "Spain",
        "to_country": "France",
        "from_hub": "BCN",
        "to_hub": "CDG",
        "from_city": "Barcelona Sants",
        "to_city": "Paris (Gare de Lyon)",
        "from_iata": "BCN",
        "to_iata": "CDG",
        "mode": "train",
        "operator": "SNCF TGV INOUI",
        "duration_mins": 395,
        "duration_str": "6h 35m",
        "price_gbp": 39,
        "price_eur": 46,
        "booking_url": "https://www.sncf-connect.com",
        "booking_label": "Book Direct TGV (€46)",
        "tip": "Scenic double-decker TGV Duplex from Barcelona Sants along the Mediterranean coast and straight up to Paris Gare de Lyon!"
    },
    {
        "from_country": "Spain",
        "to_country": "France",
        "from_hub": "BCN",
        "to_hub": "CDG",
        "from_city": "Barcelona (BCN)",
        "to_city": "Paris (ORY / CDG)",
        "from_iata": "BCN",
        "to_iata": "CDG",
        "mode": "flight",
        "operator": "Vueling / easyJet / Transavia",
        "duration_mins": 115,
        "duration_str": "1h 55m",
        "price_gbp": 23,
        "price_eur": 27,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Paris (£23)",
        "tip": "Over 12 daily flights from Barcelona (BCN) into Paris Orly (ORY) and Charles de Gaulle (CDG)."
    },
    {
        "from_country": "Spain",
        "to_country": "France",
        "from_hub": "BCN",
        "to_hub": "NCE",
        "from_city": "Barcelona (BCN)",
        "to_city": "Nice (NCE)",
        "from_iata": "BCN",
        "to_iata": "NCE",
        "mode": "flight",
        "operator": "Vueling / easyJet",
        "duration_mins": 85,
        "duration_str": "1h 25m",
        "price_gbp": 22,
        "price_eur": 26,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Nice (£22)",
        "tip": "Quick 85-minute Riviera hop from Barcelona (BCN) to Nice Côte d'Azur (NCE) with Ligue Magnus hockey in Nice."
    },
    {
        "from_country": "Spain",
        "to_country": "Switzerland",
        "from_hub": "BCN",
        "to_hub": "GVA",
        "from_city": "Barcelona (BCN)",
        "to_city": "Geneva (GVA) / Basel (BSL)",
        "from_iata": "BCN",
        "to_iata": "GVA",
        "mode": "flight",
        "operator": "easyJet / Vueling",
        "duration_mins": 95,
        "duration_str": "1h 35m",
        "price_gbp": 22,
        "price_eur": 26,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Geneva (£22)",
        "tip": "Direct 95-minute hop from Barcelona (BCN) into Geneva (GVA) or Basel (BSL) for Swiss National League hockey."
    },
    {
        "from_country": "Spain",
        "to_country": "Switzerland",
        "from_hub": "BCN",
        "to_hub": "ZRH",
        "from_city": "Barcelona (BCN)",
        "to_city": "Zurich (ZRH)",
        "from_iata": "BCN",
        "to_iata": "ZRH",
        "mode": "flight",
        "operator": "Vueling / Swiss",
        "duration_mins": 110,
        "duration_str": "1h 50m",
        "price_gbp": 29,
        "price_eur": 34,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Zurich (£29)",
        "tip": "Direct flights from Barcelona (BCN) to Zurich (ZRH), connecting straight onto SBB Alpine rail."
    },
    {
        "from_country": "Spain",
        "to_country": "Germany",
        "from_hub": "BCN",
        "to_hub": "MUC",
        "from_city": "Barcelona (BCN)",
        "to_city": "Munich (MUC)",
        "from_iata": "BCN",
        "to_iata": "MUC",
        "mode": "flight",
        "operator": "Vueling / Lufthansa",
        "duration_mins": 125,
        "duration_str": "2h 05m",
        "price_gbp": 31,
        "price_eur": 37,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Munich (£31)",
        "tip": "Direct flights from Barcelona (BCN) into Munich (MUC) for Red Bull München DEL games and onward rail to Austria."
    },
    {
        "from_country": "Spain",
        "to_country": "Germany",
        "from_hub": "BCN",
        "to_hub": "BER",
        "from_city": "Barcelona (BCN)",
        "to_city": "Berlin (BER)",
        "from_iata": "BCN",
        "to_iata": "BER",
        "mode": "flight",
        "operator": "Ryanair / easyJet / Vueling",
        "duration_mins": 155,
        "duration_str": "2h 35m",
        "price_gbp": 26,
        "price_eur": 31,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Berlin (£26)",
        "tip": "Direct low-cost flights from Barcelona (BCN) into Berlin Brandenburg (BER)."
    },
    {
        "from_country": "Spain",
        "to_country": "Germany",
        "from_hub": "BCN",
        "to_hub": "CGN",
        "from_city": "Barcelona (BCN)",
        "to_city": "Cologne / Düsseldorf (CGN / DUS)",
        "from_iata": "BCN",
        "to_iata": "CGN",
        "mode": "flight",
        "operator": "Ryanair / Eurowings / Vueling",
        "duration_mins": 135,
        "duration_str": "2h 15m",
        "price_gbp": 24,
        "price_eur": 28,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Cologne (£24)",
        "tip": "Direct Ryanair & Eurowings flights from Barcelona (BCN) into Cologne (CGN) and Düsseldorf (DUS)."
    },
    {
        "from_country": "Spain",
        "to_country": "Austria",
        "from_hub": "BCN",
        "to_hub": "VIE",
        "from_city": "Barcelona (BCN)",
        "to_city": "Vienna (VIE)",
        "from_iata": "BCN",
        "to_iata": "VIE",
        "mode": "flight",
        "operator": "Ryanair / Wizz Air / Vueling",
        "duration_mins": 145,
        "duration_str": "2h 25m",
        "price_gbp": 24,
        "price_eur": 28,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Vienna (£24)",
        "tip": "Direct low-cost flights from Barcelona (BCN) to Vienna (VIE), unlocking easy rail hops to Bratislava, Brno, and Budapest."
    },
    {
        "from_country": "Spain",
        "to_country": "Czechia",
        "from_hub": "BCN",
        "to_hub": "PRG",
        "from_city": "Barcelona (BCN)",
        "to_city": "Prague (PRG)",
        "from_iata": "BCN",
        "to_iata": "PRG",
        "mode": "flight",
        "operator": "Vueling / Ryanair / Eurowings",
        "duration_mins": 145,
        "duration_str": "2h 25m",
        "price_gbp": 26,
        "price_eur": 31,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Prague (£26)",
        "tip": "Direct daily flights from Barcelona (BCN) into Prague (PRG)."
    },
    {
        "from_country": "Spain",
        "to_country": "Netherlands",
        "from_hub": "BCN",
        "to_hub": "AMS",
        "from_city": "Barcelona (BCN)",
        "to_city": "Amsterdam (AMS)",
        "from_iata": "BCN",
        "to_iata": "AMS",
        "mode": "flight",
        "operator": "Vueling / Transavia / KLM",
        "duration_mins": 145,
        "duration_str": "2h 25m",
        "price_gbp": 31,
        "price_eur": 37,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Amsterdam (£31)",
        "tip": "Frequent direct flights from Barcelona (BCN) to Amsterdam Schiphol (AMS) or Ryanair to Eindhoven (EIN)."
    },
    {
        "from_country": "Spain",
        "to_country": "Belgium",
        "from_hub": "BCN",
        "to_hub": "BRU",
        "from_city": "Barcelona (BCN)",
        "to_city": "Brussels (BRU / CRL)",
        "from_iata": "BCN",
        "to_iata": "BRU",
        "mode": "flight",
        "operator": "Ryanair / Vueling / Brussels Airlines",
        "duration_mins": 130,
        "duration_str": "2h 10m",
        "price_gbp": 21,
        "price_eur": 25,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ Brussels (£21)",
        "tip": "Direct Vueling flights into Brussels Zaventem (BRU) or Ryanair into Charleroi (CRL)."
    },
    {
        "from_country": "Spain",
        "to_country": "Spain",
        "from_hub": "BCN",
        "to_hub": "MAD",
        "from_city": "Barcelona Sants",
        "to_city": "Madrid (Puerta de Atocha)",
        "from_iata": "BCN",
        "to_iata": "MAD",
        "mode": "train",
        "operator": "Iryo / Ouigo / Renfe AVE",
        "duration_mins": 150,
        "duration_str": "2h 30m",
        "price_gbp": 16,
        "price_eur": 19,
        "booking_url": "https://iryo.eu",
        "booking_label": "Book High-Speed Rail (€19)",
        "tip": "300 km/h high-speed rail competition between Iryo, Ouigo, and Renfe AVE means non-stop Barcelona–Madrid tickets from €15–€19!"
    },
    {
        "from_country": "Spain",
        "to_country": "Italy",
        "from_hub": "MAD",
        "to_hub": "MXP",
        "from_city": "Madrid (MAD)",
        "to_city": "Milan (MXP / BGY)",
        "from_iata": "MAD",
        "to_iata": "MXP",
        "mode": "flight",
        "operator": "Ryanair / Iberia / Air Europa",
        "duration_mins": 135,
        "duration_str": "2h 15m",
        "price_gbp": 23,
        "price_eur": 27,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct MAD ➔ Milan (£23)",
        "tip": "Direct flights from Madrid Barajas (MAD) into Milan Malpensa (MXP) and Bergamo (BGY)."
    },
    {
        "from_country": "Spain",
        "to_country": "United Kingdom",
        "from_hub": "BCN",
        "to_hub": "LON",
        "from_city": "Barcelona (BCN)",
        "to_city": "London / Bristol / Manchester",
        "from_iata": "BCN",
        "to_iata": "LON",
        "mode": "flight",
        "operator": "Ryanair / easyJet / Vueling",
        "duration_mins": 130,
        "duration_str": "2h 10m",
        "price_gbp": 23,
        "price_eur": 27,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BCN ➔ UK (£23)",
        "tip": "Direct flights from Barcelona (BCN) back to Bristol (BRS), London (STN/LGW/LTN), Manchester (MAN), and Edinburgh (EDI)."
    },

    # =========================================================================
    # 3. FROM ITALY — MILAN (MXP / BGY / Centrale), VENICE (VCE), ROME (FCO), BOLZANO
    # =========================================================================
    {
        "from_country": "Italy",
        "to_country": "Switzerland",
        "from_hub": "MXP",
        "to_hub": "ZRH",
        "from_city": "Milano Centrale",
        "to_city": "Zurich (Zürich HB)",
        "from_iata": "MXP",
        "to_iata": "ZRH",
        "mode": "train",
        "operator": "SBB / Trenitalia EuroCity",
        "duration_mins": 197,
        "duration_str": "3h 17m",
        "price_gbp": 25,
        "price_eur": 29,
        "booking_url": "https://www.sbb.ch",
        "booking_label": "Book Gotthard EuroCity (€29)",
        "tip": "High-speed EuroCity train blasting straight through the 57km Gotthard Base Tunnel from Milano Centrale to Zürich HB in 3h 17m!"
    },
    {
        "from_country": "Italy",
        "to_country": "Switzerland",
        "from_hub": "MXP",
        "to_hub": "GVA",
        "from_city": "Milano Centrale",
        "to_city": "Geneva (Cornavin) / Lausanne",
        "from_iata": "MXP",
        "to_iata": "GVA",
        "mode": "train",
        "operator": "SBB / Trenitalia EuroCity",
        "duration_mins": 238,
        "duration_str": "3h 58m",
        "price_gbp": 25,
        "price_eur": 29,
        "booking_url": "https://www.sbb.ch",
        "booking_label": "Book Simplon EuroCity (€29)",
        "tip": "Direct EuroCity from Milano Centrale along Lake Maggiore, the Simplon Pass, and Lake Geneva into Lausanne and Geneva."
    },
    {
        "from_country": "Italy",
        "to_country": "Switzerland",
        "from_hub": "MXP",
        "to_hub": "BSL",
        "from_city": "Milano Centrale",
        "to_city": "Basel (Basel SBB) / Bern",
        "from_iata": "MXP",
        "to_iata": "BSL",
        "mode": "train",
        "operator": "SBB / Trenitalia EuroCity",
        "duration_mins": 245,
        "duration_str": "4h 05m",
        "price_gbp": 28,
        "price_eur": 33,
        "booking_url": "https://www.sbb.ch",
        "booking_label": "Book EuroCity to Basel (€33)",
        "tip": "Direct EuroCity linking Milano Centrale with Bern (home of SC Bern's 17,000-capacity PostFinance Arena) and Basel SBB."
    },
    {
        "from_country": "Italy",
        "to_country": "Austria",
        "from_hub": "MXP",
        "to_hub": "INN",
        "from_city": "Milano Centrale / Bolzano",
        "to_city": "Innsbruck (Innsbruck Hbf)",
        "from_iata": "MXP",
        "to_iata": "INN",
        "mode": "train",
        "operator": "ÖBB Brenner EuroCity / Frecciarossa",
        "duration_mins": 235,
        "duration_str": "3h 55m",
        "price_gbp": 22,
        "price_eur": 26,
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book Brenner EuroCity (€26)",
        "tip": "Spectacular Alpine rail journey via Verona and Bolzano over the Brenner Pass into Innsbruck Hbf (1h 22m from Bolzano for €15.50)."
    },
    {
        "from_country": "Italy",
        "to_country": "Austria",
        "from_hub": "MXP",
        "to_hub": "VIE",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "Vienna (VIE)",
        "from_iata": "MXP",
        "to_iata": "VIE",
        "mode": "flight",
        "operator": "Ryanair / Wizz Air / Austrian",
        "duration_mins": 85,
        "duration_str": "1h 25m",
        "price_gbp": 19,
        "price_eur": 22,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ Vienna (£19)",
        "tip": "Quick 85-minute budget hop from Milan Malpensa (MXP) or Bergamo (BGY) into Vienna International (VIE)."
    },
    {
        "from_country": "Italy",
        "to_country": "Germany",
        "from_hub": "MXP",
        "to_hub": "MUC",
        "from_city": "Milano Centrale / Bolzano",
        "to_city": "Munich (München Hbf)",
        "from_iata": "MXP",
        "to_iata": "MUC",
        "mode": "train",
        "operator": "ÖBB / DB Brenner EuroCity",
        "duration_mins": 345,
        "duration_str": "5h 45m",
        "price_gbp": 28,
        "price_eur": 33,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book Brenner EuroCity (€33)",
        "tip": "Classic daytime EuroCity over the Alps via Verona, Bolzano, and Innsbruck straight into München Hbf!"
    },
    {
        "from_country": "Italy",
        "to_country": "Germany",
        "from_hub": "MXP",
        "to_hub": "BER",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "Berlin (BER)",
        "from_iata": "MXP",
        "to_iata": "BER",
        "mode": "flight",
        "operator": "easyJet / Ryanair",
        "duration_mins": 105,
        "duration_str": "1h 45m",
        "price_gbp": 21,
        "price_eur": 25,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ Berlin (£21)",
        "tip": "Direct easyJet flights from Milan Malpensa (MXP) and Ryanair from Bergamo (BGY) into Berlin Brandenburg (BER)."
    },
    {
        "from_country": "Italy",
        "to_country": "Germany",
        "from_hub": "MXP",
        "to_hub": "CGN",
        "from_city": "Milan (BGY / MXP)",
        "to_city": "Cologne / Düsseldorf (CGN / DUS)",
        "from_iata": "MXP",
        "to_iata": "CGN",
        "mode": "flight",
        "operator": "Ryanair / Eurowings",
        "duration_mins": 85,
        "duration_str": "1h 25m",
        "price_gbp": 18,
        "price_eur": 21,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ Cologne (£18)",
        "tip": "Dirt-cheap 85-minute Ryanair & Eurowings flights from Milan (BGY/MXP) into Cologne/Bonn (CGN) and Düsseldorf (DUS)."
    },
    {
        "from_country": "Italy",
        "to_country": "France",
        "from_hub": "MXP",
        "to_hub": "CDG",
        "from_city": "Milano Centrale",
        "to_city": "Paris (Gare de Lyon) / Lyon",
        "from_iata": "MXP",
        "to_iata": "CDG",
        "mode": "train",
        "operator": "Trenitalia Frecciarossa / SNCF TGV",
        "duration_mins": 395,
        "duration_str": "6h 35m",
        "price_gbp": 33,
        "price_eur": 39,
        "booking_url": "https://www.trenitalia.com",
        "booking_label": "Book Frecciarossa / TGV (€39)",
        "tip": "High-speed rail from Milano Centrale via Turin and Lyon Part-Dieu (4h 35m to Lyon) into Paris Gare de Lyon."
    },
    {
        "from_country": "Italy",
        "to_country": "France",
        "from_hub": "MXP",
        "to_hub": "CDG",
        "from_city": "Milan (MXP / BGY / LIN)",
        "to_city": "Paris (ORY / CDG / BVA)",
        "from_iata": "MXP",
        "to_iata": "CDG",
        "mode": "flight",
        "operator": "easyJet / Ryanair / Vueling",
        "duration_mins": 90,
        "duration_str": "1h 30m",
        "price_gbp": 21,
        "price_eur": 25,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ Paris (£21)",
        "tip": "Direct easyJet flights from Milan Malpensa/Linate to Paris Orly/CDG, plus Ryanair from Bergamo to Beauvais."
    },
    {
        "from_country": "Italy",
        "to_country": "Spain",
        "from_hub": "MXP",
        "to_hub": "BCN",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "Barcelona (BCN)",
        "from_iata": "MXP",
        "to_iata": "BCN",
        "mode": "flight",
        "operator": "Ryanair / Vueling / easyJet",
        "duration_mins": 100,
        "duration_str": "1h 40m",
        "price_gbp": 19,
        "price_eur": 22,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ BCN (£19)",
        "tip": "Multiple daily low-cost flights connecting Milan Malpensa (MXP) and Bergamo (BGY) directly to Barcelona (BCN)."
    },
    {
        "from_country": "Italy",
        "to_country": "Spain",
        "from_hub": "MXP",
        "to_hub": "MAD",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "Madrid (MAD)",
        "from_iata": "MXP",
        "to_iata": "MAD",
        "mode": "flight",
        "operator": "Ryanair / Iberia / Wizz Air",
        "duration_mins": 135,
        "duration_str": "2h 15m",
        "price_gbp": 23,
        "price_eur": 27,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ Madrid (£23)",
        "tip": "Direct flights from Milan (MXP/BGY) into Madrid Barajas (MAD)."
    },
    {
        "from_country": "Italy",
        "to_country": "Czechia",
        "from_hub": "MXP",
        "to_hub": "PRG",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "Prague (PRG)",
        "from_iata": "MXP",
        "to_iata": "PRG",
        "mode": "flight",
        "operator": "Ryanair / easyJet / Wizz Air",
        "duration_mins": 90,
        "duration_str": "1h 30m",
        "price_gbp": 20,
        "price_eur": 24,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ Prague (£20)",
        "tip": "Direct 90-minute flights from Milan Malpensa (easyJet/Wizz) and Bergamo (Ryanair) into Prague (PRG)."
    },
    {
        "from_country": "Italy",
        "to_country": "Poland",
        "from_hub": "MXP",
        "to_hub": "KRK",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "Krakow / Katowice (KRK / KTW)",
        "from_iata": "MXP",
        "to_iata": "KRK",
        "mode": "flight",
        "operator": "Ryanair / Wizz Air",
        "duration_mins": 105,
        "duration_str": "1h 45m",
        "price_gbp": 18,
        "price_eur": 21,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ Krakow (£18)",
        "tip": "Ultra-cheap Ryanair & Wizz Air flights from Milan (BGY/MXP) into Krakow (KRK) and Katowice (KTW)."
    },
    {
        "from_country": "Italy",
        "to_country": "Hungary",
        "from_hub": "MXP",
        "to_hub": "BUD",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "Budapest (BUD)",
        "from_iata": "MXP",
        "to_iata": "BUD",
        "mode": "flight",
        "operator": "Ryanair / Wizz Air",
        "duration_mins": 95,
        "duration_str": "1h 35m",
        "price_gbp": 18,
        "price_eur": 21,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ Budapest (£18)",
        "tip": "Multiple daily Wizz Air (MXP) and Ryanair (BGY/MXP) flights to Budapest (BUD) from under £20."
    },
    {
        "from_country": "Italy",
        "to_country": "Belgium",
        "from_hub": "MXP",
        "to_hub": "BRU",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "Brussels (BRU / CRL)",
        "from_iata": "MXP",
        "to_iata": "BRU",
        "mode": "flight",
        "operator": "Ryanair / easyJet / Brussels Airlines",
        "duration_mins": 90,
        "duration_str": "1h 30m",
        "price_gbp": 19,
        "price_eur": 22,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ Brussels (£19)",
        "tip": "Direct 90-minute hop from Milan into Brussels Zaventem (BRU) or Charleroi (CRL)."
    },
    {
        "from_country": "Italy",
        "to_country": "Netherlands",
        "from_hub": "MXP",
        "to_hub": "AMS",
        "from_city": "Milan (MXP / BGY / LIN)",
        "to_city": "Amsterdam (AMS)",
        "from_iata": "MXP",
        "to_iata": "AMS",
        "mode": "flight",
        "operator": "easyJet / Ryanair / KLM",
        "duration_mins": 110,
        "duration_str": "1h 50m",
        "price_gbp": 26,
        "price_eur": 31,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ AMS (£26)",
        "tip": "easyJet flies direct from Milan Malpensa/Linate to Amsterdam Schiphol (AMS); Ryanair flies Bergamo to Eindhoven (EIN)."
    },
    {
        "from_country": "Italy",
        "to_country": "Denmark",
        "from_hub": "MXP",
        "to_hub": "CPH",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "Copenhagen (CPH)",
        "from_iata": "MXP",
        "to_iata": "CPH",
        "mode": "flight",
        "operator": "Ryanair / easyJet / SAS",
        "duration_mins": 125,
        "duration_str": "2h 05m",
        "price_gbp": 22,
        "price_eur": 26,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ CPH (£22)",
        "tip": "Direct low-cost flights from Milan (MXP/BGY) to Copenhagen (CPH), 24 mins by train from Malmö."
    },
    {
        "from_country": "Italy",
        "to_country": "Italy",
        "from_hub": "MXP",
        "to_hub": "VCE",
        "from_city": "Milano Centrale",
        "to_city": "Venice (Venezia Santa Lucia)",
        "from_iata": "MXP",
        "to_iata": "VCE",
        "mode": "train",
        "operator": "Trenitalia Frecciarossa / Italo",
        "duration_mins": 147,
        "duration_str": "2h 27m",
        "price_gbp": 16,
        "price_eur": 19,
        "booking_url": "https://www.trenitalia.com",
        "booking_label": "Book Frecciarossa (€19)",
        "tip": "Half-hourly Frecciarossa & Italo high-speed trains linking Milano Centrale via Verona and Padua to Venice Santa Lucia."
    },
    {
        "from_country": "Italy",
        "to_country": "Italy",
        "from_hub": "MXP",
        "to_hub": "FCO",
        "from_city": "Milano Centrale",
        "to_city": "Rome (Roma Termini)",
        "from_iata": "MXP",
        "to_iata": "FCO",
        "mode": "train",
        "operator": "Trenitalia Frecciarossa 1000 / Italo",
        "duration_mins": 179,
        "duration_str": "2h 59m",
        "price_gbp": 24,
        "price_eur": 29,
        "booking_url": "https://www.trenitalia.com",
        "booking_label": "Book Frecciarossa 1000 (€29)",
        "tip": "Non-stop 300 km/h bullet train from Milano Centrale to Roma Termini in under 3 hours."
    },
    {
        "from_country": "Italy",
        "to_country": "Italy",
        "from_hub": "MXP",
        "to_hub": "BZO",
        "from_city": "Milano Centrale",
        "to_city": "Bolzano / South Tyrol",
        "from_iata": "MXP",
        "to_iata": "VRN",
        "mode": "train",
        "operator": "Trenitalia Frecciarossa",
        "duration_mins": 175,
        "duration_str": "2h 55m",
        "price_gbp": 19,
        "price_eur": 22,
        "booking_url": "https://www.trenitalia.com",
        "booking_label": "Book Train to Bolzano (€22)",
        "tip": "High-speed rail from Milan to Bolzano for HC Bolzano Foxes (ICEHL) games and onward Brenner Pass rail to Austria."
    },
    {
        "from_country": "Italy",
        "to_country": "United Kingdom",
        "from_hub": "MXP",
        "to_hub": "LON",
        "from_city": "Milan (MXP / BGY)",
        "to_city": "London / Bristol / Manchester",
        "from_iata": "MXP",
        "to_iata": "LON",
        "mode": "flight",
        "operator": "Ryanair / easyJet / British Airways",
        "duration_mins": 115,
        "duration_str": "1h 55m",
        "price_gbp": 22,
        "price_eur": 26,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Milan ➔ UK (£22)",
        "tip": "Frequent direct flights from Milan Malpensa (MXP) and Bergamo (BGY) back to Bristol (BRS), London, Manchester, and Edinburgh."
    },

    # =========================================================================
    # 4. FROM GERMANY — BERLIN (BER), MUNICH (MUC), COLOGNE (CGN), FRANKFURT (FRA)
    # =========================================================================
    {
        "from_country": "Germany",
        "to_country": "Czechia",
        "from_hub": "BER",
        "to_hub": "PRG",
        "from_city": "Berlin Hbf / Dresden",
        "to_city": "Prague (Praha hl.n.)",
        "from_iata": "BER",
        "to_iata": "PRG",
        "mode": "train",
        "operator": "České dráhy (ČD) / DB EuroCity",
        "duration_mins": 255,
        "duration_str": "4h 15m",
        "price_gbp": 16,
        "price_eur": 19,
        "booking_url": "https://www.cd.cz",
        "booking_label": "Book EuroCity on cd.cz (€19)",
        "tip": "Scenic EuroCity along the Elbe River canyon with full Czech dining car serving draft Pilsner Urquell at your seat!"
    },
    {
        "from_country": "Germany",
        "to_country": "Austria",
        "from_hub": "MUC",
        "to_hub": "SZG",
        "from_city": "Munich (München Hbf)",
        "to_city": "Salzburg / Innsbruck / Vienna",
        "from_iata": "MUC",
        "to_iata": "SZG",
        "mode": "train",
        "operator": "BRB (Bayerische Regiobahn) / ÖBB Railjet",
        "duration_mins": 88,
        "duration_str": "1h 28m",
        "price_gbp": 15,
        "price_eur": 18,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book Bayern-Ticket / DB (€18)",
        "tip": "Salzburg is 1h 28m, Innsbruck is 1h 44m, and Vienna is 4h 00m non-stop by ÖBB Railjet from München Hbf!"
    },
    {
        "from_country": "Germany",
        "to_country": "Switzerland",
        "from_hub": "FRA",
        "to_hub": "BSL",
        "from_city": "Frankfurt / Freiburg / Munich",
        "to_city": "Basel SBB / Zurich HB",
        "from_iata": "FRA",
        "to_iata": "BSL",
        "mode": "train",
        "operator": "Deutsche Bahn (DB ICE) / SBB ECE",
        "duration_mins": 120,
        "duration_str": "2h 00m",
        "price_gbp": 20,
        "price_eur": 24,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book DB ICE (€24)",
        "tip": "Direct 250 km/h ICE trains from Frankfurt/Freiburg into Basel & Zurich, or SBB EuroCity Express from Munich to Zurich in 3h 30m."
    },
    {
        "from_country": "Germany",
        "to_country": "Netherlands",
        "from_hub": "CGN",
        "to_hub": "AMS",
        "from_city": "Cologne Hbf / Düsseldorf",
        "to_city": "Amsterdam (Centraal) / Utrecht",
        "from_iata": "CGN",
        "to_iata": "AMS",
        "mode": "train",
        "operator": "Deutsche Bahn (DB ICE)",
        "duration_mins": 158,
        "duration_str": "2h 38m",
        "price_gbp": 17,
        "price_eur": 20,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book DB ICE (€20)",
        "tip": "High-speed ICE international line runs direct every 2 hours from Cologne and Düsseldorf into Amsterdam Centraal."
    },
    {
        "from_country": "Germany",
        "to_country": "Belgium",
        "from_hub": "CGN",
        "to_hub": "BRU",
        "from_city": "Cologne Hbf / Aachen",
        "to_city": "Brussels (Midi / Liège)",
        "from_iata": "CGN",
        "to_iata": "BRU",
        "mode": "train",
        "operator": "DB ICE / Eurostar",
        "duration_mins": 110,
        "duration_str": "1h 50m",
        "price_gbp": 17,
        "price_eur": 20,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book ICE Rail (€20)",
        "tip": "Quick high-speed sprint from Cologne through Aachen into Brussels Midi in 1 hour 50 minutes."
    },
    {
        "from_country": "Germany",
        "to_country": "France",
        "from_hub": "FRA",
        "to_hub": "CDG",
        "from_city": "Frankfurt / Cologne / Stuttgart",
        "to_city": "Paris (Gare de l'Est / Gare du Nord)",
        "from_iata": "FRA",
        "to_iata": "CDG",
        "mode": "train",
        "operator": "SNCF TGV INOUI / DB ICE / Eurostar",
        "duration_mins": 195,
        "duration_str": "3h 15m",
        "price_gbp": 33,
        "price_eur": 39,
        "booking_url": "https://www.sncf-connect.com",
        "booking_label": "Book TGV / ICE (€39)",
        "tip": "320 km/h high-speed rail directly into central Paris (3h 15m from Stuttgart/Cologne, 3h 38m from Frankfurt)."
    },
    {
        "from_country": "Germany",
        "to_country": "Poland",
        "from_hub": "BER",
        "to_hub": "WAW",
        "from_city": "Berlin Hbf",
        "to_city": "Poznań / Warsaw / Krakow",
        "from_iata": "BER",
        "to_iata": "WAW",
        "mode": "train",
        "operator": "PKP Intercity / DB EuroCity",
        "duration_mins": 165,
        "duration_str": "2h 45m",
        "price_gbp": 16,
        "price_eur": 19,
        "booking_url": "https://www.intercity.pl",
        "booking_label": "Book PKP EuroCity (€19)",
        "tip": "Berlin–Warszawa Express (BWE) runs 6x daily from Berlin Hbf to Poznań (2h 45m) and Warsaw (5h 15m), plus direct EC to Katowice/Krakow."
    },
    {
        "from_country": "Germany",
        "to_country": "Denmark",
        "from_hub": "HAM",
        "to_hub": "CPH",
        "from_city": "Hamburg Hbf",
        "to_city": "Copenhagen (København H)",
        "from_iata": "HAM",
        "to_iata": "CPH",
        "mode": "train",
        "operator": "DSB / DB EuroCity",
        "duration_mins": 280,
        "duration_str": "4h 40m",
        "price_gbp": 29,
        "price_eur": 34,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book DB EuroCity (€34)",
        "tip": "Direct EuroCity train from Hamburg north through Jutland and across the Great Belt Bridge into Copenhagen."
    },
    {
        "from_country": "Germany",
        "to_country": "Italy",
        "from_hub": "MUC",
        "to_hub": "BZO",
        "from_city": "Munich (München Hbf)",
        "to_city": "Bolzano / Verona / Milan",
        "from_iata": "MUC",
        "to_iata": "MXP",
        "mode": "train",
        "operator": "DB / ÖBB Brenner EuroCity",
        "duration_mins": 231,
        "duration_str": "3h 51m",
        "price_gbp": 24,
        "price_eur": 29,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book Brenner EuroCity (€29)",
        "tip": "Direct EuroCity train from Munich over the Brenner Pass to Bolzano (3h 51m) and Verona/Milan."
    },
    {
        "from_country": "Germany",
        "to_country": "Italy",
        "from_hub": "BER",
        "to_hub": "MXP",
        "from_city": "Berlin (BER) / Cologne (CGN)",
        "to_city": "Milan (MXP / BGY)",
        "from_iata": "BER",
        "to_iata": "MXP",
        "mode": "flight",
        "operator": "easyJet / Ryanair / Eurowings",
        "duration_mins": 100,
        "duration_str": "1h 40m",
        "price_gbp": 20,
        "price_eur": 24,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to Milan (£20)",
        "tip": "Direct low-cost flights from Berlin (BER) and Cologne (CGN) into Milan Malpensa (MXP) and Bergamo (BGY)."
    },
    {
        "from_country": "Germany",
        "to_country": "Spain",
        "from_hub": "BER",
        "to_hub": "BCN",
        "from_city": "Berlin (BER) / Munich (MUC) / Cologne (CGN)",
        "to_city": "Barcelona (BCN)",
        "from_iata": "BER",
        "to_iata": "BCN",
        "mode": "flight",
        "operator": "Ryanair / Vueling / easyJet / Eurowings",
        "duration_mins": 135,
        "duration_str": "2h 15m",
        "price_gbp": 25,
        "price_eur": 30,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to BCN (£25)",
        "tip": "Frequent direct flights from Munich, Berlin, Cologne, and Frankfurt into Barcelona El Prat (BCN)."
    },
    {
        "from_country": "Germany",
        "to_country": "Sweden",
        "from_hub": "BER",
        "to_hub": "ARN",
        "from_city": "Berlin (BER) / Munich (MUC)",
        "to_city": "Stockholm (ARN) / Gothenburg (GOT)",
        "from_iata": "BER",
        "to_iata": "ARN",
        "mode": "flight",
        "operator": "easyJet / SAS / Eurowings / Ryanair",
        "duration_mins": 95,
        "duration_str": "1h 35m",
        "price_gbp": 28,
        "price_eur": 33,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to Sweden (£28)",
        "tip": "Quick 95-minute hop from Berlin (BER) to Stockholm Arlanda (ARN) or overnight Snälltåget sleeper train."
    },
    {
        "from_country": "Germany",
        "to_country": "United Kingdom",
        "from_hub": "BER",
        "to_hub": "LON",
        "from_city": "Berlin (BER) / Cologne (CGN) / Munich (MUC)",
        "to_city": "London / Bristol / Manchester",
        "from_iata": "BER",
        "to_iata": "LON",
        "mode": "flight",
        "operator": "Ryanair / easyJet / British Airways",
        "duration_mins": 100,
        "duration_str": "1h 40m",
        "price_gbp": 22,
        "price_eur": 26,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to UK (£22)",
        "tip": "Direct flights from Cologne (CGN), Berlin (BER), Munich (MUC), and Frankfurt (FRA) back to UK airports."
    },

    # =========================================================================
    # 5. FROM CZECHIA — PRAGUE (PRG / hl.n.) & BRNO
    # =========================================================================
    {
        "from_country": "Czechia",
        "to_country": "Austria",
        "from_hub": "PRG",
        "to_hub": "VIE",
        "from_city": "Prague hl.n. / Brno",
        "to_city": "Vienna (Wien Hbf)",
        "from_iata": "PRG",
        "to_iata": "VIE",
        "mode": "train",
        "operator": "České dráhy (ČD) / ÖBB Railjet",
        "duration_mins": 240,
        "duration_str": "4h 00m",
        "price_gbp": 12,
        "price_eur": 14,
        "booking_url": "https://www.cd.cz",
        "booking_label": "Book Railjet on cd.cz (€14)",
        "tip": "Booking Prague–Vienna on cd.cz (Czech Railways) is typically 40% cheaper than ÖBB for the exact same physical train!"
    },
    {
        "from_country": "Czechia",
        "to_country": "Slovakia",
        "from_hub": "PRG",
        "to_hub": "BTS",
        "from_city": "Prague hl.n. / Brno",
        "to_city": "Bratislava (Hlavná stanica)",
        "from_iata": "PRG",
        "to_iata": "BTS",
        "mode": "train",
        "operator": "České dráhy (ČD) / RegioJet",
        "duration_mins": 238,
        "duration_str": "3h 58m",
        "price_gbp": 10,
        "price_eur": 12,
        "booking_url": "https://www.regiojet.com",
        "booking_label": "Book RegioJet / ČD (€12)",
        "tip": "From Brno, Bratislava is only 1h 24m away for €8 on modern air-conditioned express trains."
    },
    {
        "from_country": "Czechia",
        "to_country": "Poland",
        "from_hub": "PRG",
        "to_hub": "KRK",
        "from_city": "Prague / Ostrava",
        "to_city": "Katowice / Krakow (Główny)",
        "from_iata": "PRG",
        "to_iata": "KRK",
        "mode": "train",
        "operator": "PKP Intercity / České dráhy / RegioJet",
        "duration_mins": 315,
        "duration_str": "5h 15m",
        "price_gbp": 14,
        "price_eur": 16,
        "booking_url": "https://www.cd.cz",
        "booking_label": "Book EuroCity on cd.cz (€16)",
        "tip": "From Ostrava (Czech Extraliga), Katowice in the Polish Silesian hockey heartland is only 1h 40m away (€6)!"
    },
    {
        "from_country": "Czechia",
        "to_country": "Germany",
        "from_hub": "PRG",
        "to_hub": "BER",
        "from_city": "Prague (Praha hl.n.)",
        "to_city": "Dresden / Berlin Hbf",
        "from_iata": "PRG",
        "to_iata": "BER",
        "mode": "train",
        "operator": "České dráhy / DB EuroCity",
        "duration_mins": 255,
        "duration_str": "4h 15m",
        "price_gbp": 16,
        "price_eur": 19,
        "booking_url": "https://www.cd.cz",
        "booking_label": "Book EuroCity on cd.cz (€19)",
        "tip": "Direct EuroCity from Prague through the Saxon Switzerland canyon straight into Berlin Central Station."
    },
    {
        "from_country": "Czechia",
        "to_country": "Hungary",
        "from_hub": "PRG",
        "to_hub": "BUD",
        "from_city": "Prague / Brno",
        "to_city": "Budapest (Keleti / Nyugati)",
        "from_iata": "PRG",
        "to_iata": "BUD",
        "mode": "train",
        "operator": "České dráhy / MÁV EuroCity / RegioJet",
        "duration_mins": 410,
        "duration_str": "6h 50m",
        "price_gbp": 18,
        "price_eur": 21,
        "booking_url": "https://www.cd.cz",
        "booking_label": "Book EuroCity (€21)",
        "tip": "Direct Metropolitan EuroCity & RegioJet trains linking Prague and Brno directly to Budapest."
    },
    {
        "from_country": "Czechia",
        "to_country": "Italy",
        "from_hub": "PRG",
        "to_hub": "MXP",
        "from_city": "Prague (PRG)",
        "to_city": "Milan (MXP / BGY)",
        "from_iata": "PRG",
        "to_iata": "MXP",
        "mode": "flight",
        "operator": "Ryanair / easyJet / Wizz Air",
        "duration_mins": 90,
        "duration_str": "1h 30m",
        "price_gbp": 20,
        "price_eur": 24,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct PRG ➔ Milan (£20)",
        "tip": "Direct 90-minute low-cost flight from Prague (PRG) to Milan Malpensa (MXP) or Bergamo (BGY)."
    },
    {
        "from_country": "Czechia",
        "to_country": "Spain",
        "from_hub": "PRG",
        "to_hub": "BCN",
        "from_city": "Prague (PRG)",
        "to_city": "Barcelona (BCN)",
        "from_iata": "PRG",
        "to_iata": "BCN",
        "mode": "flight",
        "operator": "Vueling / Ryanair / Eurowings",
        "duration_mins": 145,
        "duration_str": "2h 25m",
        "price_gbp": 26,
        "price_eur": 31,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct PRG ➔ BCN (£26)",
        "tip": "Direct flights from Prague (PRG) to Barcelona El Prat (BCN)."
    },

    # =========================================================================
    # 6. FROM AUSTRIA — VIENNA (VIE / Hbf), SALZBURG (SZG), INNSBRUCK (INN)
    # =========================================================================
    {
        "from_country": "Austria",
        "to_country": "Slovakia",
        "from_hub": "VIE",
        "to_hub": "BTS",
        "from_city": "Wien Hbf / Vienna Airport (VIE)",
        "to_city": "Bratislava (Hlavná stanica)",
        "from_iata": "VIE",
        "to_iata": "BTS",
        "mode": "train",
        "operator": "ÖBB Railjet / ZSSK REX",
        "duration_mins": 55,
        "duration_str": "55 mins",
        "price_gbp": 10,
        "price_eur": 11.80,
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book ÖBB (€11.80)",
        "tip": "Bratislava-Ticket (€18 return) includes all Bratislava public transit (trams and buses) for the day!"
    },
    {
        "from_country": "Austria",
        "to_country": "Hungary",
        "from_hub": "VIE",
        "to_hub": "BUD",
        "from_city": "Vienna (Wien Hbf)",
        "to_city": "Budapest (Keleti)",
        "from_iata": "VIE",
        "to_iata": "BUD",
        "mode": "train",
        "operator": "ÖBB Railjet / MÁV / RegioJet",
        "duration_mins": 160,
        "duration_str": "2h 40m",
        "price_gbp": 12,
        "price_eur": 14,
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book Railjet (€14)",
        "tip": "Hourly high-speed Railjet & RegioJet services from Vienna Central Station directly to Budapest."
    },
    {
        "from_country": "Austria",
        "to_country": "Germany",
        "from_hub": "SZG",
        "to_hub": "MUC",
        "from_city": "Salzburg / Innsbruck / Vienna",
        "to_city": "Munich (München Hbf)",
        "from_iata": "VIE",
        "to_iata": "MUC",
        "mode": "train",
        "operator": "BRB / ÖBB Railjet / DB",
        "duration_mins": 88,
        "duration_str": "1h 28m",
        "price_gbp": 15,
        "price_eur": 18,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book Train to Munich (€18)",
        "tip": "Hourly direct regional and EuroCity trains linking Salzburg (1h 28m) and Innsbruck (1h 44m) to Munich."
    },
    {
        "from_country": "Austria",
        "to_country": "Switzerland",
        "from_hub": "INN",
        "to_hub": "ZRH",
        "from_city": "Innsbruck Hbf / Vienna",
        "to_city": "Zurich (Zürich HB)",
        "from_iata": "INN",
        "to_iata": "ZRH",
        "mode": "train",
        "operator": "ÖBB Railjet",
        "duration_mins": 210,
        "duration_str": "3h 30m",
        "price_gbp": 25,
        "price_eur": 29,
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book Railjet to Zurich (€29)",
        "tip": "Scenic Alpine Railjet route cutting across the Arlberg pass directly into Zurich Hauptbahnhof."
    },
    {
        "from_country": "Austria",
        "to_country": "Italy",
        "from_hub": "INN",
        "to_hub": "BZO",
        "from_city": "Innsbruck Hbf",
        "to_city": "Bolzano / Verona / Milan",
        "from_iata": "INN",
        "to_iata": "MXP",
        "mode": "train",
        "operator": "ÖBB Brenner EuroCity / Trenitalia",
        "duration_mins": 82,
        "duration_str": "1h 22m",
        "price_gbp": 13,
        "price_eur": 15.50,
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book Brenner EuroCity (€15.50)",
        "tip": "Spectacular Brenner Pass route connecting Austrian Tyrol with Bolzano (1h 22m) and continuing to Verona and Milan."
    },
    {
        "from_country": "Austria",
        "to_country": "Italy",
        "from_hub": "VIE",
        "to_hub": "MXP",
        "from_city": "Vienna (VIE)",
        "to_city": "Milan (MXP / BGY) / Venice (VCE)",
        "from_iata": "VIE",
        "to_iata": "MXP",
        "mode": "flight",
        "operator": "Ryanair / Wizz Air",
        "duration_mins": 85,
        "duration_str": "1h 25m",
        "price_gbp": 19,
        "price_eur": 22,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct VIE ➔ Milan (£19)",
        "tip": "Fast 85-minute low-cost hop from Vienna (VIE) to Milan (MXP/BGY) or Venice (VCE)."
    },
    {
        "from_country": "Austria",
        "to_country": "Czechia",
        "from_hub": "VIE",
        "to_hub": "PRG",
        "from_city": "Vienna (Wien Hbf)",
        "to_city": "Brno / Prague (Praha hl.n.)",
        "from_iata": "VIE",
        "to_iata": "PRG",
        "mode": "train",
        "operator": "České dráhy / ÖBB Railjet / RegioJet",
        "duration_mins": 240,
        "duration_str": "4h 00m",
        "price_gbp": 12,
        "price_eur": 14,
        "booking_url": "https://www.cd.cz",
        "booking_label": "Book Railjet on cd.cz (€14)",
        "tip": "Brno is just 1h 27m from Vienna (€9), and Prague is 4h 00m non-stop."
    },

    # =========================================================================
    # 7. FROM SWITZERLAND — ZURICH (ZRH), BASEL (BSL), GENEVA (GVA)
    # =========================================================================
    {
        "from_country": "Switzerland",
        "to_country": "Italy",
        "from_hub": "ZRH",
        "to_hub": "MXP",
        "from_city": "Zurich HB / Lugano",
        "to_city": "Milan (Milano Centrale)",
        "from_iata": "ZRH",
        "to_iata": "MXP",
        "mode": "train",
        "operator": "SBB / Trenitalia EuroCity / TILO",
        "duration_mins": 197,
        "duration_str": "3h 17m (65m from Lugano)",
        "price_gbp": 13,
        "price_eur": 15,
        "booking_url": "https://www.trenitalia.com",
        "booking_label": "Book EuroCity / TILO (from €15)",
        "tip": "Direct EuroCity from Zurich HB through the Gotthard Base Tunnel to Milano Centrale (3h 17m, €29), or 65m from Lugano (€15)!"
    },
    {
        "from_country": "Switzerland",
        "to_country": "France",
        "from_hub": "GVA",
        "to_hub": "CDG",
        "from_city": "Geneva Cornavin / Basel SBB",
        "to_city": "Paris (Gare de Lyon)",
        "from_iata": "GVA",
        "to_iata": "CDG",
        "mode": "train",
        "operator": "TGV Lyria",
        "duration_mins": 190,
        "duration_str": "3h 10m",
        "price_gbp": 30,
        "price_eur": 35,
        "booking_url": "https://www.tgv-lyria.com",
        "booking_label": "Book TGV Lyria (€35)",
        "tip": "High-speed TGV Lyria linking Geneva (3h 10m) and Basel (3h 04m) directly with Paris Gare de Lyon."
    },
    {
        "from_country": "Switzerland",
        "to_country": "Germany",
        "from_hub": "BSL",
        "to_hub": "FRA",
        "from_city": "Basel SBB / Zurich HB",
        "to_city": "Freiburg / Frankfurt / Munich",
        "from_iata": "BSL",
        "to_iata": "FRA",
        "mode": "train",
        "operator": "DB ICE / SBB ECE",
        "duration_mins": 120,
        "duration_str": "2h 00m",
        "price_gbp": 20,
        "price_eur": 24,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book DB ICE (€24)",
        "tip": "Fast ICE north through the Black Forest to Frankfurt, or 3h 30m SBB EuroCity Express from Zurich HB to Munich Hbf."
    },
    {
        "from_country": "Switzerland",
        "to_country": "Austria",
        "from_hub": "ZRH",
        "to_hub": "INN",
        "from_city": "Zurich (Zürich HB)",
        "to_city": "Innsbruck Hbf / Salzburg / Vienna",
        "from_iata": "ZRH",
        "to_iata": "INN",
        "mode": "train",
        "operator": "ÖBB Railjet",
        "duration_mins": 210,
        "duration_str": "3h 30m",
        "price_gbp": 25,
        "price_eur": 29,
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book Railjet to Austria (€29)",
        "tip": "Direct ÖBB Railjet over the Arlberg Pass from Zürich HB into Innsbruck (3h 30m) and Salzburg/Vienna."
    },
    {
        "from_country": "Switzerland",
        "to_country": "Spain",
        "from_hub": "GVA",
        "to_hub": "BCN",
        "from_city": "Geneva (GVA) / Basel (BSL) / Zurich (ZRH)",
        "to_city": "Barcelona (BCN)",
        "from_iata": "GVA",
        "to_iata": "BCN",
        "mode": "flight",
        "operator": "easyJet / Vueling / Swiss",
        "duration_mins": 95,
        "duration_str": "1h 35m",
        "price_gbp": 23,
        "price_eur": 27,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Flight to BCN (£23)",
        "tip": "Direct 95-minute flights from Geneva (GVA), Basel (BSL), and Zurich (ZRH) into Barcelona (BCN)."
    },

    # =========================================================================
    # 8. FROM FRANCE, BELGIUM & NETHERLANDS
    # =========================================================================
    {
        "from_country": "France",
        "to_country": "Belgium",
        "from_hub": "CDG",
        "to_hub": "BRU",
        "from_city": "Paris Gare du Nord / Lille",
        "to_city": "Brussels (Midi / Zuid)",
        "from_iata": "CDG",
        "to_iata": "BRU",
        "mode": "train",
        "operator": "Eurostar / Ouigo Train Classique",
        "duration_mins": 82,
        "duration_str": "1h 22m",
        "price_gbp": 25,
        "price_eur": 29,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Book Eurostar Rail (€29)",
        "tip": "1h 22m on high-speed Eurostar between Paris and Brussels (or €10 on Ouigo slow train)."
    },
    {
        "from_country": "France",
        "to_country": "Netherlands",
        "from_hub": "CDG",
        "to_hub": "AMS",
        "from_city": "Paris Gare du Nord",
        "to_city": "Amsterdam (Centraal)",
        "from_iata": "CDG",
        "to_iata": "AMS",
        "mode": "train",
        "operator": "Eurostar",
        "duration_mins": 200,
        "duration_str": "3h 20m",
        "price_gbp": 30,
        "price_eur": 35,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Book Eurostar (€35)",
        "tip": "Nonstop high-speed Eurostar linking Paris, Brussels, Antwerp, Rotterdam, and Amsterdam Centraal."
    },
    {
        "from_country": "France",
        "to_country": "Germany",
        "from_hub": "CDG",
        "to_hub": "FRA",
        "from_city": "Paris Est / Gare du Nord",
        "to_city": "Frankfurt / Stuttgart / Cologne",
        "from_iata": "CDG",
        "to_iata": "FRA",
        "mode": "train",
        "operator": "SNCF TGV INOUI / DB ICE / Eurostar",
        "duration_mins": 195,
        "duration_str": "3h 15m",
        "price_gbp": 33,
        "price_eur": 39,
        "booking_url": "https://www.sncf-connect.com",
        "booking_label": "Book TGV / ICE (€39)",
        "tip": "Direct 320 km/h high-speed rail from Paris into Cologne (3h 20m), Stuttgart (3h 09m), and Frankfurt (3h 38m)."
    },
    {
        "from_country": "France",
        "to_country": "Switzerland",
        "from_hub": "CDG",
        "to_hub": "GVA",
        "from_city": "Paris Gare de Lyon / Lyon",
        "to_city": "Geneva Cornavin / Basel SBB",
        "from_iata": "CDG",
        "to_iata": "GVA",
        "mode": "train",
        "operator": "TGV Lyria / SNCF TER",
        "duration_mins": 190,
        "duration_str": "3h 10m",
        "price_gbp": 30,
        "price_eur": 35,
        "booking_url": "https://www.tgv-lyria.com",
        "booking_label": "Book TGV Lyria (€35)",
        "tip": "Direct TGV Lyria from Paris Gare de Lyon to Geneva (3h 10m) or Basel (3h 04m); from Lyon Part-Dieu, Geneva is just 1h 52m by TER."
    },
    {
        "from_country": "France",
        "to_country": "Italy",
        "from_hub": "CDG",
        "to_hub": "MXP",
        "from_city": "Paris Gare de Lyon / Lyon Part-Dieu",
        "to_city": "Milan (Milano Centrale)",
        "from_iata": "CDG",
        "to_iata": "MXP",
        "mode": "train",
        "operator": "Trenitalia Frecciarossa / SNCF TGV",
        "duration_mins": 395,
        "duration_str": "6h 35m (4h 35m from Lyon)",
        "price_gbp": 33,
        "price_eur": 39,
        "booking_url": "https://www.trenitalia.com",
        "booking_label": "Book Frecciarossa (€39)",
        "tip": "Direct high-speed Frecciarossa train from Paris & Lyon through the Alps via Turin into Milano Centrale."
    },
    {
        "from_country": "France",
        "to_country": "Italy",
        "from_hub": "CDG",
        "to_hub": "MXP",
        "from_city": "Paris (ORY / CDG / BVA)",
        "to_city": "Milan (MXP / BGY / LIN)",
        "from_iata": "CDG",
        "to_iata": "MXP",
        "mode": "flight",
        "operator": "easyJet / Vueling / Ryanair",
        "duration_mins": 90,
        "duration_str": "1h 30m",
        "price_gbp": 21,
        "price_eur": 25,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Paris ➔ Milan (£21)",
        "tip": "Fast 90-minute flights from Paris Orly/CDG into Milan Malpensa or Linate."
    },
    {
        "from_country": "France",
        "to_country": "Spain",
        "from_hub": "CDG",
        "to_hub": "BCN",
        "from_city": "Paris Gare de Lyon / Lyon Part-Dieu",
        "to_city": "Barcelona (Barcelona Sants)",
        "from_iata": "CDG",
        "to_iata": "BCN",
        "mode": "train",
        "operator": "SNCF TGV INOUI / Renfe AVE",
        "duration_mins": 395,
        "duration_str": "6h 35m (4h 58m from Lyon)",
        "price_gbp": 34,
        "price_eur": 39,
        "booking_url": "https://www.sncf-connect.com",
        "booking_label": "Book Direct TGV / AVE (€39)",
        "tip": "Direct high-speed TGV INOUI from Paris or Renfe AVE from Lyon straight into Barcelona Sants."
    },
    {
        "from_country": "France",
        "to_country": "Spain",
        "from_hub": "CDG",
        "to_hub": "BCN",
        "from_city": "Paris (ORY / CDG)",
        "to_city": "Barcelona (BCN)",
        "from_iata": "CDG",
        "to_iata": "BCN",
        "mode": "flight",
        "operator": "Vueling / easyJet / Transavia",
        "duration_mins": 110,
        "duration_str": "1h 50m",
        "price_gbp": 23,
        "price_eur": 27,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct Paris ➔ BCN (£23)",
        "tip": "Frequent low-cost flights from Paris Orly (ORY) and CDG into Barcelona El Prat (BCN)."
    },
    {
        "from_country": "France",
        "to_country": "United Kingdom",
        "from_hub": "CDG",
        "to_hub": "LON",
        "from_city": "Paris Gare du Nord",
        "to_city": "London St Pancras",
        "from_iata": "CDG",
        "to_iata": "LON",
        "mode": "train",
        "operator": "Eurostar",
        "duration_mins": 136,
        "duration_str": "2h 16m",
        "price_gbp": 39,
        "price_eur": 46,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Book Eurostar Return (£39)",
        "tip": "Fast return route into central London via the Channel Tunnel."
    },
    {
        "from_country": "Belgium",
        "to_country": "Netherlands",
        "from_hub": "BRU",
        "to_hub": "AMS",
        "from_city": "Brussels Midi / Antwerp",
        "to_city": "Rotterdam / Amsterdam Centraal",
        "from_iata": "BRU",
        "to_iata": "AMS",
        "mode": "train",
        "operator": "NS International Eurocity Direct / Eurostar",
        "duration_mins": 110,
        "duration_str": "1h 50m",
        "price_gbp": 15,
        "price_eur": 18,
        "booking_url": "https://www.nsinternational.com",
        "booking_label": "Book Eurocity Direct (€18)",
        "tip": "Hourly Eurocity Direct trains connecting Brussels and Antwerp directly to Rotterdam and Amsterdam."
    },
    {
        "from_country": "Belgium",
        "to_country": "Germany",
        "from_hub": "BRU",
        "to_hub": "CGN",
        "from_city": "Brussels Midi / Liège",
        "to_city": "Aachen / Cologne Hbf",
        "from_iata": "BRU",
        "to_iata": "CGN",
        "mode": "train",
        "operator": "DB ICE / Eurostar",
        "duration_mins": 110,
        "duration_str": "1h 50m",
        "price_gbp": 17,
        "price_eur": 20,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book DB ICE (€20)",
        "tip": "High-speed ICE connection into the North Rhine hockey hubs (Cologne LANXESS Arena and Düsseldorf)."
    },
    {
        "from_country": "Belgium",
        "to_country": "France",
        "from_hub": "BRU",
        "to_hub": "CDG",
        "from_city": "Brussels Midi",
        "to_city": "Paris (Gare du Nord) / Lille",
        "from_iata": "BRU",
        "to_iata": "CDG",
        "mode": "train",
        "operator": "Eurostar / TGV INOUI",
        "duration_mins": 82,
        "duration_str": "1h 22m",
        "price_gbp": 25,
        "price_eur": 29,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Book Eurostar (€29)",
        "tip": "Direct high-speed link from Brussels Midi to Lille (35 mins) or Paris Gare du Nord (1h 22m)."
    },
    {
        "from_country": "Belgium",
        "to_country": "United Kingdom",
        "from_hub": "BRU",
        "to_hub": "LON",
        "from_city": "Brussels Midi",
        "to_city": "London St Pancras",
        "from_iata": "BRU",
        "to_iata": "LON",
        "mode": "train",
        "operator": "Eurostar",
        "duration_mins": 112,
        "duration_str": "1h 52m",
        "price_gbp": 39,
        "price_eur": 46,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Book Eurostar (£39)",
        "tip": "Under 2 hours non-stop from Brussels Midi to London St Pancras."
    },
    {
        "from_country": "Netherlands",
        "to_country": "Germany",
        "from_hub": "AMS",
        "to_hub": "CGN",
        "from_city": "Amsterdam Centraal / Utrecht",
        "to_city": "Düsseldorf / Cologne Hbf",
        "from_iata": "AMS",
        "to_iata": "CGN",
        "mode": "train",
        "operator": "DB ICE",
        "duration_mins": 158,
        "duration_str": "2h 38m",
        "price_gbp": 17,
        "price_eur": 20,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book DB ICE (€20)",
        "tip": "Direct ICE international train linking Amsterdam to Düsseldorf, Cologne, and Frankfurt (or IC Berlin to Berlin Hbf in 5h 50m)."
    },
    {
        "from_country": "Netherlands",
        "to_country": "Belgium",
        "from_hub": "AMS",
        "to_hub": "BRU",
        "from_city": "Amsterdam Centraal / Rotterdam",
        "to_city": "Antwerp / Brussels Midi",
        "from_iata": "AMS",
        "to_iata": "BRU",
        "mode": "train",
        "operator": "NS International / Eurostar",
        "duration_mins": 110,
        "duration_str": "1h 50m",
        "price_gbp": 15,
        "price_eur": 18,
        "booking_url": "https://www.nsinternational.com",
        "booking_label": "Book NS InterCity (€18)",
        "tip": "Hourly direct trains from Amsterdam and Rotterdam into Antwerp and Brussels Midi."
    },
    {
        "from_country": "Netherlands",
        "to_country": "France",
        "from_hub": "AMS",
        "to_hub": "CDG",
        "from_city": "Amsterdam Centraal",
        "to_city": "Paris (Gare du Nord)",
        "from_iata": "AMS",
        "to_iata": "CDG",
        "mode": "train",
        "operator": "Eurostar",
        "duration_mins": 200,
        "duration_str": "3h 20m",
        "price_gbp": 30,
        "price_eur": 35,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Book Eurostar (€35)",
        "tip": "Direct 3h 20m high-speed Eurostar from Amsterdam Centraal to Paris Gare du Nord."
    },
    {
        "from_country": "Netherlands",
        "to_country": "United Kingdom",
        "from_hub": "AMS",
        "to_hub": "LON",
        "from_city": "Amsterdam Centraal",
        "to_city": "London St Pancras",
        "from_iata": "AMS",
        "to_iata": "LON",
        "mode": "train",
        "operator": "Eurostar",
        "duration_mins": 232,
        "duration_str": "3h 52m",
        "price_gbp": 44,
        "price_eur": 52,
        "booking_url": "https://www.eurostar.com",
        "booking_label": "Book Eurostar Return (£44)",
        "tip": "Direct return from Amsterdam Centraal straight to London St Pancras."
    },

    # =========================================================================
    # 9. FROM NORDICS, POLAND, SLOVAKIA & HUNGARY
    # =========================================================================
    {
        "from_country": "Sweden",
        "to_country": "Denmark",
        "from_hub": "MMX",
        "to_hub": "CPH",
        "from_city": "Malmö Central / Hyllie",
        "to_city": "Copenhagen (Airport / Central)",
        "from_iata": "MMX",
        "to_iata": "CPH",
        "mode": "train",
        "operator": "Øresundståg / DSB",
        "duration_mins": 24,
        "duration_str": "24 mins",
        "price_gbp": 11,
        "price_eur": 12.50,
        "booking_url": "https://www.oresundstag.se",
        "booking_label": "Book Øresundståg (135 SEK)",
        "tip": "Trains depart every 15–20 mins across the Øresund Bridge 24/7. Malmö Hyllie station is right underneath Malmö Arena!"
    },
    {
        "from_country": "Sweden",
        "to_country": "Finland",
        "from_hub": "ARN",
        "to_hub": "HEL",
        "from_city": "Stockholm Harbour / ARN",
        "to_city": "Helsinki / Turku",
        "from_iata": "ARN",
        "to_iata": "HEL",
        "mode": "ferry",
        "operator": "Viking Line / Silja Line",
        "duration_mins": 960,
        "duration_str": "16h (Overnight Cruise)",
        "price_gbp": 30,
        "price_eur": 35,
        "booking_url": "https://www.vikingline.com",
        "booking_label": "Book Baltic Cruise Ferry (€35)",
        "tip": "Legendary groundhopper overnight ferry through the Stockholm archipelago with private cabin and tax-free bars for ~€35!"
    },
    {
        "from_country": "Sweden",
        "to_country": "Norway",
        "from_hub": "GOT",
        "to_hub": "OSL",
        "from_city": "Gothenburg / Stockholm",
        "to_city": "Oslo (Sentralstasjon)",
        "from_iata": "GOT",
        "to_iata": "OSL",
        "mode": "train",
        "operator": "Vy / SJ High-Speed",
        "duration_mins": 220,
        "duration_str": "3h 40m",
        "price_gbp": 24,
        "price_eur": 28,
        "booking_url": "https://www.vy.no",
        "booking_label": "Book Train to Oslo (€28)",
        "tip": "Direct train between Gothenburg and Oslo Sentralstasjon in 3h 40m (or SJ X2000 from Stockholm in 5h 10m)."
    },
    {
        "from_country": "Denmark",
        "to_country": "Sweden",
        "from_hub": "CPH",
        "to_hub": "MMX",
        "from_city": "Copenhagen Airport (CPH)",
        "to_city": "Malmö Hyllie (Malmö Arena)",
        "from_iata": "CPH",
        "to_iata": "MMX",
        "mode": "train",
        "operator": "Øresundståg / DSB",
        "duration_mins": 24,
        "duration_str": "24 mins",
        "price_gbp": 11,
        "price_eur": 12.50,
        "booking_url": "https://www.oresundstag.se",
        "booking_label": "Book Øresundståg (135 SEK)",
        "tip": "Hop right onto the train from Copenhagen Airport baggage claim and arrive at Malmö Arena in 24 minutes!"
    },
    {
        "from_country": "Denmark",
        "to_country": "Germany",
        "from_hub": "CPH",
        "to_hub": "HAM",
        "from_city": "Copenhagen Central",
        "to_city": "Hamburg Hbf",
        "from_iata": "CPH",
        "to_iata": "HAM",
        "mode": "train",
        "operator": "DB EuroCity / DSB",
        "duration_mins": 280,
        "duration_str": "4h 40m",
        "price_gbp": 29,
        "price_eur": 34,
        "booking_url": "https://www.bahn.de",
        "booking_label": "Book DB EuroCity (€34)",
        "tip": "Direct EuroCity train linking Copenhagen south through Denmark into Hamburg."
    },
    {
        "from_country": "Poland",
        "to_country": "Czechia",
        "from_hub": "KRK",
        "to_hub": "PRG",
        "from_city": "Katowice / Krakow",
        "to_city": "Ostrava / Prague (hl.n.)",
        "from_iata": "KRK",
        "to_iata": "PRG",
        "mode": "train",
        "operator": "Koleje Śląskie / PKP Intercity / RegioJet",
        "duration_mins": 100,
        "duration_str": "1h 40m (to Ostrava)",
        "price_gbp": 6,
        "price_eur": 7,
        "booking_url": "https://www.intercity.pl",
        "booking_label": "Book PKP / ČD Train (€7)",
        "tip": "From Katowice to Ostrava is only 1h 40m for ~€7, and direct EuroCity/RegioJet trains continue straight to Prague (€16)."
    },
    {
        "from_country": "Poland",
        "to_country": "Germany",
        "from_hub": "WAW",
        "to_hub": "BER",
        "from_city": "Poznań / Warsaw / Krakow",
        "to_city": "Berlin Hbf",
        "from_iata": "WAW",
        "to_iata": "BER",
        "mode": "train",
        "operator": "PKP Intercity / DB EuroCity",
        "duration_mins": 165,
        "duration_str": "2h 45m",
        "price_gbp": 16,
        "price_eur": 19,
        "booking_url": "https://www.intercity.pl",
        "booking_label": "Book EuroCity to Berlin (€19)",
        "tip": "Fast direct EuroCity line linking western and central Poland with Berlin Hbf."
    },
    {
        "from_country": "Poland",
        "to_country": "Slovakia",
        "from_hub": "KRK",
        "to_hub": "BTS",
        "from_city": "Krakow / Katowice",
        "to_city": "Poprad-Tatry / Bratislava",
        "from_iata": "KRK",
        "to_iata": "BTS",
        "mode": "train",
        "operator": "PKP EuroCity / Leo Express",
        "duration_mins": 210,
        "duration_str": "3h 30m",
        "price_gbp": 12,
        "price_eur": 14,
        "booking_url": "https://www.leoexpress.com",
        "booking_label": "Book Leo Express / EC (€14)",
        "tip": "Scenic connection through the High Tatra mountains or direct Sobieski EuroCity from Katowice to Bratislava."
    },
    {
        "from_country": "Poland",
        "to_country": "Austria",
        "from_hub": "KRK",
        "to_hub": "VIE",
        "from_city": "Krakow / Katowice",
        "to_city": "Vienna (Wien Hbf)",
        "from_iata": "KRK",
        "to_iata": "VIE",
        "mode": "train",
        "operator": "PKP / ÖBB EuroCity (Chopin / Sobieski)",
        "duration_mins": 255,
        "duration_str": "4h 15m",
        "price_gbp": 17,
        "price_eur": 20,
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book EuroCity to Vienna (€20)",
        "tip": "Direct EuroCity trains from Krakow and Katowice through Ostrava straight into Vienna Hbf."
    },
    {
        "from_country": "Slovakia",
        "to_country": "Austria",
        "from_hub": "BTS",
        "to_hub": "VIE",
        "from_city": "Bratislava Hlavná",
        "to_city": "Wien Hbf / Vienna Airport (VIE)",
        "from_iata": "BTS",
        "to_iata": "VIE",
        "mode": "train",
        "operator": "ZSSK REX / ÖBB Railjet",
        "duration_mins": 55,
        "duration_str": "55 mins",
        "price_gbp": 10,
        "price_eur": 11.80,
        "booking_url": "https://www.zssk.sk",
        "booking_label": "Book Train on ZSSK (€11.80)",
        "tip": "Bratislava to Vienna Hbf is 55 mins by hourly train, and Vienna Airport (VIE) is only 45 mins by Slovak Lines coach (€8)!"
    },
    {
        "from_country": "Slovakia",
        "to_country": "Czechia",
        "from_hub": "BTS",
        "to_hub": "PRG",
        "from_city": "Bratislava Hlavná",
        "to_city": "Brno / Prague (hl.n.)",
        "from_iata": "BTS",
        "to_iata": "PRG",
        "mode": "train",
        "operator": "České dráhy / RegioJet",
        "duration_mins": 84,
        "duration_str": "1h 24m (to Brno)",
        "price_gbp": 7,
        "price_eur": 8,
        "booking_url": "https://www.regiojet.com",
        "booking_label": "Book RegioJet (€8)",
        "tip": "Brno is just 1h 24m away (€8), with continuing EuroCity & RegioJet trains straight to Prague (3h 58m, €12)."
    },
    {
        "from_country": "Slovakia",
        "to_country": "Hungary",
        "from_hub": "BTS",
        "to_hub": "BUD",
        "from_city": "Bratislava Hlavná",
        "to_city": "Budapest (Nyugati / Keleti)",
        "from_iata": "BTS",
        "to_iata": "BUD",
        "mode": "train",
        "operator": "ZSSK / MÁV EuroCity",
        "duration_mins": 145,
        "duration_str": "2h 25m",
        "price_gbp": 11,
        "price_eur": 13,
        "booking_url": "https://www.zssk.sk",
        "booking_label": "Book EuroCity to Budapest (€13)",
        "tip": "Hourly direct EuroCity train along the Danube Bend straight into central Budapest."
    },
    {
        "from_country": "Hungary",
        "to_country": "Austria",
        "from_hub": "BUD",
        "to_hub": "VIE",
        "from_city": "Budapest Keleti",
        "to_city": "Vienna (Wien Hbf)",
        "from_iata": "BUD",
        "to_iata": "VIE",
        "mode": "train",
        "operator": "ÖBB Railjet / MÁV / RegioJet",
        "duration_mins": 160,
        "duration_str": "2h 40m",
        "price_gbp": 12,
        "price_eur": 14,
        "booking_url": "https://www.oebb.at",
        "booking_label": "Book Railjet to Vienna (€14)",
        "tip": "Hourly high-speed Railjet & RegioJet trains from Budapest directly to Vienna Hbf."
    },
    {
        "from_country": "Hungary",
        "to_country": "Slovakia",
        "from_hub": "BUD",
        "to_hub": "BTS",
        "from_city": "Budapest Nyugati",
        "to_city": "Bratislava (Hlavná)",
        "from_iata": "BUD",
        "to_iata": "BTS",
        "mode": "train",
        "operator": "MÁV / ZSSK EuroCity",
        "duration_mins": 145,
        "duration_str": "2h 25m",
        "price_gbp": 11,
        "price_eur": 13,
        "booking_url": "https://jegy.mav.hu",
        "booking_label": "Book EuroCity (€13)",
        "tip": "Direct EuroCity train from Budapest Nyugati to Bratislava in 2 hours 25 minutes."
    },
    {
        "from_country": "Hungary",
        "to_country": "Italy",
        "from_hub": "BUD",
        "to_hub": "MXP",
        "from_city": "Budapest (BUD)",
        "to_city": "Milan (MXP / BGY) / Rome (FCO)",
        "from_iata": "BUD",
        "to_iata": "MXP",
        "mode": "flight",
        "operator": "Wizz Air / Ryanair",
        "duration_mins": 95,
        "duration_str": "1h 35m",
        "price_gbp": 18,
        "price_eur": 21,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct BUD ➔ Milan (£18)",
        "tip": "Wizz Air's home mega-hub at Budapest (BUD) offers ultra-low fares to Milan (MXP), Rome (FCO), and Barcelona (BCN)."
    },
    {
        "from_country": "Finland",
        "to_country": "Sweden",
        "from_hub": "HEL",
        "to_hub": "ARN",
        "from_city": "Helsinki / Turku",
        "to_city": "Stockholm (ARN / Harbour)",
        "from_iata": "HEL",
        "to_iata": "ARN",
        "mode": "flight",
        "operator": "Norwegian / Finnair / SAS (or Viking Ferry)",
        "duration_mins": 60,
        "duration_str": "1h 00m (or Overnight Ferry)",
        "price_gbp": 28,
        "price_eur": 33,
        "booking_url": "https://www.google.com/travel/flights",
        "booking_label": "Direct HEL ➔ ARN (£28)",
        "tip": "60-minute flight across the Gulf of Bothnia or €35 overnight cruise ferry into Stockholm."
    },
    {
        "from_country": "Norway",
        "to_country": "Sweden",
        "from_hub": "OSL",
        "to_hub": "GOT",
        "from_city": "Oslo Sentralstasjon",
        "to_city": "Gothenburg / Stockholm",
        "from_iata": "OSL",
        "to_iata": "GOT",
        "mode": "train",
        "operator": "Vy / SJ High-Speed",
        "duration_mins": 220,
        "duration_str": "3h 40m",
        "price_gbp": 24,
        "price_eur": 28,
        "booking_url": "https://www.vy.no",
        "booking_label": "Book Train to Sweden (€28)",
        "tip": "Direct scenic train from Oslo Sentralstasjon south to Gothenburg (3h 40m) or east to Stockholm (5h 10m)."
    },
]


def _haversine_km(lat1, lon1, lat2, lon2):
    """Calculates great-circle distance in km between two coordinates."""
    r = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


class CountryHopperEngine:
    """Core domain logic for finding city/airport & cross-border routes, accurate date-calibrated pricing, and hockey fixtures."""

    def __init__(self, pricing_engine=None, all_trips=None):
        self.pricing_engine = pricing_engine
        self.all_trips = all_trips or []

    def normalize_country(self, name):
        c = (name or "").strip()
        if not c:
            return "United Kingdom"
        # Check if name is actually a hub_id (e.g. "BCN", "MXP", "BRS")
        if c.upper() in EUROPEAN_HUBS:
            return EUROPEAN_HUBS[c.upper()]["country"]
        # Check if formatted like "Spain — Barcelona (BCN)"
        if "—" in c:
            left = c.split("—")[0].strip()
            for flag in COUNTRY_FLAGS.values():
                left = left.replace(flag, "").strip()
            if left:
                c = left
        c_low = c.lower()
        if c_low in ["uk", "united kingdom", "england", "scotland", "wales", "great britain", "uk (eihl)"]:
            return "United Kingdom"
        if c_low in ["czech republic", "czechia"]:
            return "Czechia"
        # Check if city name was passed
        for hub in EUROPEAN_HUBS.values():
            if hub["city"].lower() == c_low:
                return hub["country"]
        return c

    def resolve_hub(self, identifier, fallback_country=None):
        """Resolves a hub_id, IATA code, city string, or country name into a EUROPEAN_HUBS dict."""
        ident = (identifier or "").strip()
        if not ident and fallback_country:
            ident = fallback_country

        # 1. Exact hub_id match
        up = ident.upper()
        if up in EUROPEAN_HUBS:
            return EUROPEAN_HUBS[up]
        if up == "BHX" and "BHM" in EUROPEAN_HUBS:
            return EUROPEAN_HUBS["BHM"]

        # 2. Check if IATA code appears in parentheses e.g. "Barcelona (BCN)" or "Milan (MXP / BGY)"
        for code, hub in EUROPEAN_HUBS.items():
            if f"({code}" in ident.upper() or f" {code} " in f" {ident.upper()} ":
                return hub

        # 3. Match by city substring
        ident_low = ident.lower()
        for code, hub in EUROPEAN_HUBS.items():
            if hub["city"].lower() in ident_low:
                return hub

        # 4. Match by normalized country default hub
        norm_c = self.normalize_country(ident)
        if norm_c == "United Kingdom" and self.pricing_engine:
            user_orig = self.pricing_engine.config.get("origin", "LON")
            if user_orig in EUROPEAN_HUBS:
                return EUROPEAN_HUBS[user_orig]
        default_code = DEFAULT_COUNTRY_HUB.get(norm_c, "LON")
        return EUROPEAN_HUBS.get(default_code, EUROPEAN_HUBS["LON"])

    def get_hubs_for_country(self, country_name):
        """Returns all defined city/airport hubs inside a given country."""
        norm_c = self.normalize_country(country_name)
        return [h for h in EUROPEAN_HUBS.values() if self.normalize_country(h["country"]) == norm_c]

    def get_all_hubs(self):
        """Returns list of all European & UK hubs ordered logically for UI selectors."""
        return list(EUROPEAN_HUBS.values())

    def build_carrier_direct_url(self, operator, from_iata, to_iata, depart_date_str, from_city=None, to_city=None):
        """Generates carrier-direct pre-filled booking URLs for low-cost airlines and high-speed rail operators.
        Avoids sending the user to Google Flights when a direct carrier booking portal is available.
        """
        if not operator:
            return None
        op_low = str(operator).lower()
        f_code = (from_iata or "LON").split("/")[0].strip()
        t_code = (to_iata or "BER").split("/")[0].strip()

        # Airline Direct Links
        if "ryanair" in op_low:
            return f"https://www.ryanair.com/gb/en/trip/flights/select?originIata={f_code}&destinationIata={t_code}&tpAdults=1&tpStartDate={depart_date_str}"
        if "easyjet" in op_low:
            return f"https://www.easyjet.com/en/cheap-flights/{f_code.lower()}/{t_code.lower()}"
        if "vueling" in op_low:
            return f"https://tickets.vueling.com/booking?o={f_code}&d={t_code}&dd={depart_date_str}&adt=1"
        if "wizz" in op_low:
            return f"https://wizzair.com/en-gb/flights/{f_code.lower()}/{t_code.lower()}"
        if "jet2" in op_low:
            return f"https://www.jet2.com/en/cheap-flights/{f_code.lower()}/{t_code.lower()}"
        if "british airways" in op_low or " ba " in f" {op_low} ":
            return f"https://www.britishairways.com/travel/fx/public/en_gb?eId=111011&from={f_code}&to={t_code}&depDate={depart_date_str}&oneWay=true"
        if "eurowings" in op_low:
            return f"https://www.eurowings.com/en/booking/flights/flight-search.html?origin={f_code}&destination={t_code}&outboundDate={depart_date_str}"
        if "transavia" in op_low:
            return f"https://www.transavia.com/en-EU/book-a-flight/flights/search/?origin={f_code}&destination={t_code}&outboundDate={depart_date_str}"
        if "norwegian" in op_low:
            return f"https://www.norwegian.com/en/booking/flight-tickets/farecalendar/?D_City={f_code}&A_City={t_code}&TripType=1"
        if "lufthansa" in op_low:
            return f"https://www.lufthansa.com/gb/en/flights/{f_code.lower()}-{t_code.lower()}"

        # Rail & Ferry Direct Links
        if "eurostar" in op_low:
            return "https://www.eurostar.com"
        if "deutsche bahn" in op_low or "db " in op_low or op_low.startswith("db"):
            return "https://int.bahn.de/en/"
        if "trenitalia" in op_low or "frecciarossa" in op_low:
            return "https://www.trenitalia.com/en.html"
        if "italo" in op_low:
            return "https://www.italotreno.it/en"
        if "renfe" in op_low or "ave" in op_low:
            return "https://www.renfe.com/es/en"
        if "iryo" in op_low:
            return "https://iryo.eu/en/home"
        if "sncf" in op_low or "tgv" in op_low:
            return "https://www.sncf-connect.com/en-en/"
        if "öbb" in op_low or "oebb" in op_low or "nightjet" in op_low or "railjet" in op_low:
            return "https://www.oebb.at/en/"
        if "sbb" in op_low:
            return "https://www.sbb.ch/en"
        if "regiojet" in op_low:
            return "https://regiojet.com/"
        if "české dráhy" in op_low or "čd" in op_low or "cd " in op_low:
            return "https://www.cd.cz/en/"
        if "pkp" in op_low:
            return "https://www.intercity.pl/en/"
        if "flixtrain" in op_low or "flixbus" in op_low:
            return "https://www.flixbus.co.uk/"
        if "viking" in op_low:
            return "https://www.vikingline.com/"
        if "silja" in op_low:
            return "https://en.tallink.com/"

        return None

    def build_booking_url(self, route, depart_date_str, from_iata=None, to_iata=None, prefer_direct=True):
        """Generates an accurate, date-stamped booking deep link for flights or trains.
        Prioritizes direct carrier links (easyJet, Ryanair, Eurostar, DB) over generic Google Flights when available.
        """
        mode = route.get("mode", "flight")
        f_code = (from_iata or route.get("from_iata") or "LON").split("/")[0].strip()
        t_code = (to_iata or route.get("to_iata") or "BER").split("/")[0].strip()
        op = route.get("carrier") or route.get("operator") or route.get("airline") or ""

        if prefer_direct and op:
            direct = self.build_carrier_direct_url(op, f_code, t_code, depart_date_str)
            if direct:
                return direct

        if mode == "flight":
            if self.pricing_engine and hasattr(self.pricing_engine, "build_exact_google_flights_url"):
                try:
                    return self.pricing_engine.build_exact_google_flights_url(f_code, t_code, depart_date_str)
                except Exception:
                    pass
            curr = self.pricing_engine.config.get("currency", "GBP") if self.pricing_engine else "GBP"
            q_str = urllib.parse.quote(f"flights from {f_code} to {t_code} on {depart_date_str}")
            return f"https://www.google.com/travel/flights?q={q_str}&curr={curr}&hl=en-GB"

        # Rail / Ferry URLs
        base_url = route.get("booking_url") or "https://www.thetrainline.com"
        return base_url

    def _lookup_live_cached_fare(self, from_iata, to_iata, depart_date_str):
        """Checks PricingEngine cache for a live-scraped one-way or round-trip leg fare."""
        if not self.pricing_engine or not getattr(self.pricing_engine, "cache", None):
            return None

        cache = self.pricing_engine.cache
        f_code = (from_iata or "").split("/")[0].strip()
        t_code = (to_iata or "").split("/")[0].strip()
        if not f_code or not t_code:
            return None

        # 1. Direct one-way hop cache key
        hop_key = f"HOP_{f_code}_{t_code}_{depart_date_str}"
        if hop_key in cache and isinstance(cache[hop_key], dict):
            entry = cache[hop_key]
            if "price_gbp" in entry:
                return {
                    "price_gbp": int(round(entry["price_gbp"])),
                    "airline": entry.get("airline", ""),
                    "time": entry.get("time", ""),
                    "url": entry.get("url"),
                    "source": "live_google",
                }

        # 2. Check existing round-trip cache keys matching outbound or return date
        prefix_out = f"{f_code}_{t_code}_"
        for k, entry in cache.items():
            if not isinstance(entry, dict):
                continue
            if k.startswith(prefix_out) and f"_{depart_date_str}_" in k:
                if entry.get("out_price"):
                    return {
                        "price_gbp": int(round(entry["out_price"])),
                        "airline": entry.get("out_airline") or entry.get("airlines", ""),
                        "url": entry.get("out_url"),
                        "source": "live_google",
                    }
                elif entry.get("price_gbp"):
                    return {
                        "price_gbp": int(round(entry["price_gbp"] * 0.48)),
                        "airline": entry.get("airlines", ""),
                        "source": "live_google",
                    }
            # Return leg match: {t_code}_{*}_f_code_*_{depart_date_str}
            if k.endswith(f"_{depart_date_str}") and f"_{f_code}_" in k and k.startswith(f"{t_code}_"):
                if entry.get("ret_price"):
                    return {
                        "price_gbp": int(round(entry["ret_price"])),
                        "airline": entry.get("ret_airline") or entry.get("airlines", ""),
                        "url": entry.get("ret_url"),
                        "source": "live_google",
                    }

        return None

    def scan_live_hop_price(self, from_iata, to_iata, depart_date_str):
        """Queries live Google Flights for a single one-way hop and stores it in PricingEngine.cache."""
        if not self.pricing_engine or not hasattr(self.pricing_engine, "fetch_live_leg_google_flights"):
            return None

        f_code = (from_iata or "").split("/")[0].strip()
        t_code = (to_iata or "").split("/")[0].strip()
        if not f_code or not t_code or f_code == t_code:
            return None

        res = self.pricing_engine.fetch_live_leg_google_flights(f_code, t_code, depart_date_str, allow_connecting=True)
        if res and "price" in res:
            hop_key = f"HOP_{f_code}_{t_code}_{depart_date_str}"
            entry = {
                "price_gbp": int(res["price"]),
                "airline": res.get("airline", ""),
                "time": res.get("time", ""),
                "url": res.get("url"),
                "updated_at": datetime.now().isoformat(),
            }
            self.pricing_engine.cache[hop_key] = entry
            self.pricing_engine.save_cache()
            return entry
        return None

    def calculate_accurate_hop_price(self, route, depart_date_str, origin_iata=None):
        """Calculates an accurate, date-aware, carrier-calibrated fare for a route leg.
        Accounts for:
        1. Live Google Flights cache if available
        2. Fixed-tariff regional rail vs dynamic yield-managed high-speed rail vs low-cost airlines
        3. Day-of-week demand curves (Tue/Wed saver vs Fri/Sun weekend peak)
        4. Seasonal travel demand (Dec Christmas markets / Summer peak vs Nov/Jan low season)
        5. UK regional airport differentials (BRS, MAN, EDI, BHX vs LON)
        """
        mode = route.get("mode", "flight")
        operator = route.get("operator", "")
        base_gbp = float(route.get("base_price_gbp") or route.get("price_gbp", 28))

        from_iata = route.get("from_iata") or self.resolve_hub(route.get("from_city"), route.get("from_country"))["iata"]
        to_iata = route.get("to_iata") or self.resolve_hub(route.get("to_city"), route.get("to_country"))["iata"]

        if origin_iata and self.normalize_country(route.get("from_country")) == "United Kingdom" and mode == "flight":
            from_iata = origin_iata

        # 1. Check live Google Flights cache for flight legs
        if mode == "flight":
            live_hit = self._lookup_live_cached_fare(from_iata, to_iata, depart_date_str)
            if live_hit:
                p_gbp = live_hit["price_gbp"]
                if self.pricing_engine and self.pricing_engine.config.get("include_cabin_bag", False):
                    p_gbp += 22
                p_eur = int(round(p_gbp * 1.18))
                live_airline = live_hit.get("airline", "")
                live_time = live_hit.get("time", "")
                carrier = live_airline or operator or "Flight"
                badge_txt = f"🔵 Live Cache • {carrier}" if carrier else "🔵 Live Cache"
                if live_time:
                    badge_txt += f" ({live_time})"
                direct_url = self.build_carrier_direct_url(carrier, from_iata, to_iata, depart_date_str)
                b_url = direct_url or live_hit.get("url") or self.build_booking_url(route, depart_date_str, from_iata, to_iata, prefer_direct=False)
                c_short = carrier.split("/")[0].strip()
                return {
                    "price_gbp": p_gbp,
                    "price_eur": p_eur,
                    "price_badge": badge_txt,
                    "is_live": True,
                    "source": "live_cache",
                    "carrier": carrier,
                    "provider_name": carrier,
                    "live_airline": live_airline,
                    "live_time": live_time,
                    "direct_url": direct_url,
                    "booking_url": b_url,
                    "booking_label": f"Book {c_short} (£{p_gbp})",
                    "from_iata": from_iata,
                    "to_iata": to_iata,
                }

        # Parse departure date for day-of-week & seasonal calibration
        dow = 3  # Default Thursday (neutral)
        month = 11
        day = 20
        try:
            dt = datetime.strptime(depart_date_str, "%Y-%m-%d").date()
            dow = dt.weekday()  # 0=Mon, 1=Tue, 2=Wed, 3=Thu, 4=Fri, 5=Sat, 6=Sun
            month = dt.month
            day = dt.day
        except Exception:
            pass

        # 2. Fixed-tariff regional/commuter rail (does not surge on weekends)
        if mode == "train" and any(op.lower() in operator.lower() for op in FIXED_TARIFF_OPERATORS):
            p_gbp = int(round(base_gbp))
            p_eur = route.get("price_eur", round(base_gbp * 1.18, 2))
            carrier = operator.split("/")[0].strip() or "Regional Rail"
            direct_url = self.build_carrier_direct_url(carrier, from_iata, to_iata, depart_date_str)
            b_url = direct_url or self.build_booking_url(route, depart_date_str, from_iata, to_iata, prefer_direct=False)
            return {
                "price_gbp": p_gbp,
                "price_eur": p_eur,
                "price_badge": f"🎫 Fixed Regional Tariff ({carrier})",
                "is_live": False,
                "source": "fixed_tariff",
                "carrier": carrier,
                "provider_name": carrier,
                "direct_url": direct_url,
                "booking_url": b_url,
                "booking_label": f"Book {carrier} (£{p_gbp})",
                "from_iata": from_iata,
                "to_iata": to_iata,
            }

        # 3. Seasonal Demand Multiplier
        season_mult = 1.00
        if (month == 12 and day >= 12) or (month == 1 and day <= 4):
            season_mult = 1.22  # Christmas Markets & New Year peak
        elif month in (7, 8):
            season_mult = 1.20  # Peak European summer
        elif month == 2 and 12 <= day <= 22:
            season_mult = 1.12  # February Alpine ski / half-term
        elif (month == 11 and day <= 25) or (month == 1 and day >= 10):
            season_mult = 0.96  # Low shoulder season bargains

        # 4. Mode-specific Day-of-Week & Origin Calibration
        if mode in ("train", "ferry"):
            if dow in (1, 2):  # Tue / Wed
                dow_mult = 0.90
                badge = "🚄 Midweek Saver"
            elif dow in (4, 6):  # Fri / Sun
                dow_mult = 1.16
                badge = "🚄 Weekend Peak"
            else:
                dow_mult = 1.00
                badge = "🚄 Advance Sparpreis"

            final_gbp = max(6, int(round(base_gbp * dow_mult * season_mult)))
            final_eur = int(round(final_gbp * 1.18))
        else:
            # Flight pricing
            uk_factor = 1.00
            if self.normalize_country(route.get("from_country")) == "United Kingdom":
                orig_hub = EUROPEAN_HUBS.get(from_iata) or EUROPEAN_HUBS.get("LON")
                uk_factor = orig_hub.get("uk_fare_factor", 1.00) / 0.94  # Normalized to route baseline
            elif self.normalize_country(route.get("to_country")) == "United Kingdom":
                dest_hub = EUROPEAN_HUBS.get(to_iata) or EUROPEAN_HUBS.get("LON")
                uk_factor = dest_hub.get("uk_fare_factor", 1.00) / 0.94

            if dow in (1, 2):  # Tue / Wed cheapest flying days
                dow_mult = 0.85
                badge = "✈️ Midweek Saver"
            elif dow in (3, 5):  # Thu / Sat
                dow_mult = 0.96
                badge = "✈️ Calibrated Fare"
            elif dow == 0:  # Mon
                dow_mult = 1.04
                badge = "✈️ Calibrated Fare"
            else:  # Fri / Sun weekend surge
                dow_mult = 1.22
                badge = "✈️ Weekend Peak"

            bag_fee = 22 if (self.pricing_engine and self.pricing_engine.config.get("include_cabin_bag", False)) else 0
            final_gbp = max(14, int(round(base_gbp * uk_factor * dow_mult * season_mult)) + bag_fee)
            final_eur = int(round(final_gbp * 1.18))

        carrier = operator.split("/")[0].strip() if operator else ("Flight" if mode == "flight" else "Rail")
        direct_url = self.build_carrier_direct_url(carrier, from_iata, to_iata, depart_date_str)
        b_url = direct_url or self.build_booking_url(route, depart_date_str, from_iata, to_iata, prefer_direct=False)
        badge_txt = f"🟡 Baseline • {carrier}" if carrier else f"🟡 {badge}"
        return {
            "price_gbp": final_gbp,
            "price_eur": final_eur,
            "price_badge": badge_txt,
            "is_live": False,
            "source": "baseline",
            "carrier": carrier,
            "provider_name": carrier,
            "direct_url": direct_url,
            "booking_url": b_url,
            "booking_label": f"Book {carrier} (£{final_gbp})",
            "from_iata": from_iata,
            "to_iata": to_iata,
        }

    def _enrich_route_for_date(self, route, depart_date_str, origin_iata=None, from_hub_override=None):
        """Clones a route dict and enriches it with hub metadata and accurate date-calibrated pricing."""
        r = dict(route)
        r["base_price_gbp"] = route.get("base_price_gbp", route.get("price_gbp", 28))
        if from_hub_override and self.normalize_country(r.get("from_country")) == "United Kingdom" and r.get("mode") == "flight":
            r["from_hub"] = from_hub_override["hub_id"]
            r["from_city"] = f"{from_hub_override['city']} ({from_hub_override['iata']})"
            r["from_iata"] = from_hub_override["iata"]

        price_info = self.calculate_accurate_hop_price(r, depart_date_str, origin_iata=origin_iata)
        r["price_gbp"] = price_info["price_gbp"]
        r["price_eur"] = price_info["price_eur"]
        r["price_badge"] = price_info["price_badge"]
        r["is_live"] = price_info["is_live"]
        r["booking_url"] = price_info["booking_url"]
        r["from_iata"] = price_info["from_iata"]
        r["to_iata"] = price_info["to_iata"]

        # Update booking_label with calibrated price
        if r.get("mode") == "train":
            r["booking_label"] = f"Book Rail (£{r['price_gbp']} / €{r['price_eur']})"
        elif r.get("mode") == "ferry":
            r["booking_label"] = f"Book Ferry (£{r['price_gbp']} / €{r['price_eur']})"
        else:
            r["booking_label"] = f"Direct {r['from_iata']}➔{r['to_iata']} (£{r['price_gbp']})"

        return r

    def _synthesize_hub_to_hub_flight(self, from_hub, to_hub):
        """Synthesizes an accurate direct flight corridor between two European hubs using distance & carrier hubs."""
        dist_km = _haversine_km(from_hub["lat"], from_hub["lon"], to_hub["lat"], to_hub["lon"])
        duration_mins = max(65, int(round(40 + (dist_km / 740.0) * 60)))
        h = duration_mins // 60
        m = duration_mins % 60
        duration_str = f"{h}h {m:02d}m"

        # Distance-calibrated low-cost base fare (£18 short-haul up to £44 long intra-Europe)
        base_gbp = max(19, min(46, int(round(15 + dist_km * 0.016))))

        # Determine realistic operators serving these hubs
        c_pair = {from_hub["country"], to_hub["country"]}
        if "Spain" in c_pair:
            op = "Vueling / Ryanair / easyJet"
        elif "Hungary" in c_pair or "Poland" in c_pair:
            op = "Wizz Air / Ryanair"
        elif "Switzerland" in c_pair:
            op = "easyJet / Swiss"
        elif "Sweden" in c_pair or "Denmark" in c_pair or "Norway" in c_pair:
            op = "Norwegian / SAS / Ryanair"
        elif "Finland" in c_pair:
            op = "Finnair / Norwegian / Ryanair"
        else:
            op = "Ryanair / easyJet / Eurowings"

        return {
            "from_country": from_hub["country"],
            "to_country": to_hub["country"],
            "from_hub": from_hub["hub_id"],
            "to_hub": to_hub["hub_id"],
            "from_city": f"{from_hub['city']} ({from_hub['iata']})",
            "to_city": f"{to_hub['city']} ({to_hub['iata']})",
            "from_iata": from_hub["iata"],
            "to_iata": to_hub["iata"],
            "mode": "flight",
            "operator": op,
            "duration_mins": duration_mins,
            "duration_str": duration_str,
            "price_gbp": base_gbp,
            "price_eur": int(round(base_gbp * 1.18)),
            "booking_url": "https://www.google.com/travel/flights",
            "booking_label": f"Direct Flight (£{base_gbp})",
            "tip": f"Direct flight corridor connecting {from_hub['city']} ({from_hub['iata']}) to {to_hub['city']} ({to_hub['iata']})."
        }

    def get_onward_routes(self, from_country, from_city=None):
        """Finds all cross-border and city-hub routes out of the specified country or specific city hub."""
        norm_from = self.normalize_country(from_country)
        specific_hub = None
        if from_city:
            specific_hub = self.resolve_hub(from_city, norm_from)
        elif from_country and from_country.upper() in EUROPEAN_HUBS:
            specific_hub = EUROPEAN_HUBS[from_country.upper()]

        matches = []
        seen_keys = set()

        # 1. Collect explicit routes from HOPPER_ROUTES matching country (prioritizing specific_hub if given)
        exact_hub_matches = []
        country_level_matches = []

        for r in HOPPER_ROUTES:
            if self.normalize_country(r["from_country"]) == norm_from:
                r_copy = dict(r)
                if specific_hub and r.get("from_hub") == specific_hub["hub_id"]:
                    exact_hub_matches.append(r_copy)
                else:
                    country_level_matches.append(r_copy)

        for r in exact_hub_matches + country_level_matches:
            key = (r["to_country"], r.get("to_hub") or r["to_city"], r["mode"])
            if key not in seen_keys:
                seen_keys.add(key)
                matches.append(r)

        return matches

    def get_matching_fixtures(self, country_name, start_date_str, end_date_str, city_name=None):
        """Discovers any hockey fixtures happening in the country (and optionally city) during the given date range."""
        if not self.all_trips:
            return []

        norm_target = self.normalize_country(country_name).lower()
        try:
            d_start = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            d_end = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        except Exception:
            return []

        matching = []
        for trip in self.all_trips:
            trip_country = self.normalize_country(trip.get("country", "")).lower()
            if norm_target not in trip_country and trip_country not in norm_target:
                continue

            t_s = trip.get("start_date")
            t_e = trip.get("end_date")
            if not t_s:
                continue

            try:
                trip_date_s = datetime.strptime(t_s, "%Y-%m-%d").date()
                trip_date_e = datetime.strptime(t_e, "%Y-%m-%d").date() if t_e else trip_date_s

                latest_start = max(d_start, trip_date_s)
                earliest_end = min(d_end, trip_date_e)
                if latest_start <= earliest_end:
                    matching.append(trip)
            except Exception:
                continue

        # If city_name is provided, sort fixtures in that specific city to the top!
        if city_name and matching:
            clean_city = city_name.split("(")[0].split("/")[0].strip().lower()
            matching.sort(key=lambda t: (0 if clean_city in str(t.get("city", "")).lower() else 1))

        return matching

    def get_available_onward_hops(self, current_country, current_date_str, match_sync=False, current_city=None, origin_iata=None):
        """Returns candidate onward city/airport & country destinations from current position with accurate date pricing.
        Supports both country-level queries and specific city/airport hub queries (e.g. Barcelona BCN -> Milan MXP).
        """
        norm_cur = self.normalize_country(current_country)
        cur_hub = self.resolve_hub(current_city or current_country, norm_cur)

        if not origin_iata and self.pricing_engine:
            origin_iata = self.pricing_engine.config.get("origin", "LON")
        if norm_cur == "United Kingdom" and cur_hub["country"] == "United Kingdom":
            origin_iata = cur_hub["iata"]

        routes = self.get_onward_routes(norm_cur, from_city=current_city)

        # Ensure key European city hubs (Barcelona, Milan, Zurich, Munich, Berlin, Prague, Vienna, Paris, Amsterdam, Krakow, Copenhagen, Stockholm)
        # are always reachable via direct flight if not already covered by explicit rail/air routes
        covered_hubs = {r.get("to_hub") for r in routes if r.get("to_hub")}
        key_target_hubs = ["BCN", "MXP", "ZRH", "MUC", "BER", "CGN", "PRG", "VIE", "CDG", "AMS", "BRU", "KRK", "BUD", "CPH", "ARN", "HEL"]
        for target_code in key_target_hubs:
            if target_code not in covered_hubs and target_code != cur_hub["hub_id"]:
                target_hub = EUROPEAN_HUBS[target_code]
                if self.normalize_country(target_hub["country"]) == norm_cur:
                    continue
                synth = self._synthesize_hub_to_hub_flight(cur_hub, target_hub)
                routes.append(synth)
                covered_hubs.add(target_code)

        # Enrich each candidate route with date-accurate pricing & matching fixtures
        candidate_hops = []
        try:
            d_curr = datetime.strptime(current_date_str, "%Y-%m-%d").date()
            d_next_window = (d_curr + timedelta(days=3)).strftime("%Y-%m-%d")
        except Exception:
            d_next_window = current_date_str

        uk_hub_override = cur_hub if (norm_cur == "United Kingdom" and current_city) else None

        for r in routes:
            enriched = self._enrich_route_for_date(
                r,
                current_date_str,
                origin_iata=origin_iata,
                from_hub_override=uk_hub_override
            )
            # If user is at a specific non-UK city hub and route is a generic country route from another city,
            # label the departure city accurately when it's a flight from their current hub
            if current_city and enriched.get("mode") == "flight" and enriched.get("from_hub") != cur_hub["hub_id"] and norm_cur != "United Kingdom":
                dest_hub = self.resolve_hub(enriched.get("to_hub") or enriched.get("to_city"), enriched.get("to_country"))
                synth = self._synthesize_hub_to_hub_flight(cur_hub, dest_hub)
                enriched = self._enrich_route_for_date(synth, current_date_str, origin_iata=origin_iata)

            dest_country = enriched["to_country"]
            dest_city = enriched.get("to_city")
            fixtures = self.get_matching_fixtures(dest_country, current_date_str, d_next_window, city_name=dest_city)
            enriched["hockey_fixtures"] = fixtures
            enriched["hockey_count"] = len(fixtures)
            candidate_hops.append(enriched)

        if match_sync:
            # Matchday Focus Mode: Destinations with live hockey fixtures first, then by lowest price
            candidate_hops.sort(key=lambda x: (-x["hockey_count"], x.get("price_gbp", 999), x.get("duration_mins", 999)))
        else:
            # Pure Travel Mode: Sort strictly by lowest price, then fastest duration
            candidate_hops.sort(key=lambda x: (x.get("price_gbp", 999), x.get("duration_mins", 999)))

        return candidate_hops

    def build_return_leg(self, from_country, from_city, depart_date_str, home_country="United Kingdom", home_airport="LON"):
        """Calculates accurate transit leg from the final tour destination back to the starting hub."""
        norm_from = self.normalize_country(from_country)
        norm_home = self.normalize_country(home_country)

        from_hub = self.resolve_hub(from_city or from_country, norm_from)
        home_hub = self.resolve_hub(home_airport if norm_home == "United Kingdom" else home_country, norm_home)

        if norm_from == norm_home and from_hub["hub_id"] == home_hub["hub_id"]:
            return None

        # Direct Eurostar return if returning to London from Paris / Brussels / Amsterdam
        if norm_home == "United Kingdom" and home_hub["hub_id"] == "LON" and from_hub["hub_id"] in ("CDG", "BRU", "AMS"):
            dur_mins = 136 if from_hub["hub_id"] == "CDG" else (112 if from_hub["hub_id"] == "BRU" else 232)
            dur_str = "2h 16m" if from_hub["hub_id"] == "CDG" else ("1h 52m" if from_hub["hub_id"] == "BRU" else "3h 52m")
            base_gbp = 39 if from_hub["hub_id"] in ("CDG", "BRU") else 44
            base_route = {
                "from_country": from_country,
                "to_country": home_country,
                "from_hub": from_hub["hub_id"],
                "to_hub": "LON",
                "from_city": from_hub["rail_station"],
                "to_city": f"London St Pancras ({home_airport})",
                "from_iata": from_hub["iata"],
                "to_iata": home_airport,
                "depart_date": depart_date_str,
                "mode": "train",
                "operator": "Eurostar",
                "duration_mins": dur_mins,
                "duration_str": dur_str,
                "price_gbp": base_gbp,
                "price_eur": int(round(base_gbp * 1.18)),
                "booking_url": "https://www.eurostar.com",
                "booking_label": f"Book Eurostar Return (£{base_gbp})",
                "tip": f"Direct Eurostar high-speed rail return from {from_hub['city']} into London St Pancras."
            }
            return self._enrich_route_for_date(base_route, depart_date_str, origin_iata=home_airport)

        # Check if there is an explicit route in HOPPER_ROUTES from from_hub to home_hub
        explicit = next(
            (
                r for r in HOPPER_ROUTES
                if self.normalize_country(r["from_country"]) == norm_from
                and self.normalize_country(r["to_country"]) == norm_home
                and (r.get("from_hub") == from_hub["hub_id"] or not r.get("from_hub"))
            ),
            None
        )
        if explicit:
            ret_route = dict(explicit)
            ret_route["from_city"] = f"{from_hub['city']} ({from_hub['iata']})"
            if norm_home == "United Kingdom":
                ret_route["to_city"] = f"{home_hub['city']} ({home_airport})"
                ret_route["to_iata"] = home_airport
            else:
                ret_route["to_city"] = f"{home_hub['city']} ({home_hub['iata']})"
                ret_route["to_iata"] = home_hub["iata"]
            ret_route["depart_date"] = depart_date_str
            return self._enrich_route_for_date(ret_route, depart_date_str, origin_iata=home_airport)

        # Synthesize hub-to-hub return flight
        synth = self._synthesize_hub_to_hub_flight(from_hub, home_hub)
        if norm_home == "United Kingdom":
            synth["to_city"] = f"{home_hub['city']} ({home_airport})"
            synth["to_iata"] = home_airport
        synth["depart_date"] = depart_date_str
        synth["tip"] = f"Direct return flight from {from_hub['city']} ({from_hub['iata']}) back to {home_hub['city']} ({synth['to_iata']})."
        return self._enrich_route_for_date(synth, depart_date_str, origin_iata=home_airport)

    def build_leg_booking_portals(self, leg):
        """Builds pre-filled one-way booking portal deep links (Google Flights, Skyscanner, Kayak, Airline Direct, or Rail Operators/Trainline/Omio) for a leg."""
        mode = leg.get("mode", "flight")
        depart_date = leg.get("depart_date", "2026-11-20")
        f_iata = (leg.get("from_iata") or "LON").split("/")[0].strip()
        t_iata = (leg.get("to_iata") or "BER").split("/")[0].strip()
        op = str(leg.get("operator", ""))

        parts = str(depart_date).split("-")
        sky_dep = f"{parts[0][2:]}{parts[1]}{parts[2]}" if len(parts) == 3 else "261120"

        if mode == "flight":
            google_url = self.build_booking_url(leg, depart_date, f_iata, t_iata)
            sky_url = f"https://www.skyscanner.net/transport/flights/{f_iata.lower()}/{t_iata.lower()}/{sky_dep}/?adultsv2=1&cabinclass=economy&rtn=0&preferdirects=true"
            kayak_url = f"https://www.kayak.co.uk/flights/{f_iata}-{t_iata}/{depart_date}?sort=bestflight_a"

            portals = [
                {"id": "google", "label": f"✈️ Google Flights ({f_iata}➔{t_iata})", "url": google_url, "primary": True},
                {"id": "skyscanner", "label": "🔍 Skyscanner", "url": sky_url, "primary": False},
                {"id": "kayak", "label": "🧡 Kayak", "url": kayak_url, "primary": False},
            ]

            op_low = op.lower()
            if "ryanair" in op_low:
                portals.append({
                    "id": "ryanair",
                    "label": "🔵 Ryanair Direct",
                    "url": f"https://www.ryanair.com/gb/en/trip/flights/select?originIata={f_iata}&destinationIata={t_iata}&tpAdults=1&tpStartDate={depart_date}",
                    "primary": False
                })
            if "easyjet" in op_low:
                portals.append({
                    "id": "easyjet",
                    "label": "🟠 easyJet Direct",
                    "url": f"https://www.easyjet.com/en/cheap-flights/{f_iata.lower()}/{t_iata.lower()}",
                    "primary": False
                })
            if "vueling" in op_low:
                portals.append({
                    "id": "vueling",
                    "label": "🟡 Vueling Direct",
                    "url": f"https://tickets.vueling.com/booking?o={f_iata}&d={t_iata}&dd={depart_date}&adt=1",
                    "primary": False
                })
            if "wizz" in op_low:
                portals.append({
                    "id": "wizz",
                    "label": "🟣 Wizz Air Direct",
                    "url": f"https://wizzair.com/en-gb/flights/{f_iata.lower()}/{t_iata.lower()}",
                    "primary": False
                })
            if "british airways" in op_low:
                portals.append({
                    "id": "ba",
                    "label": "🇬🇧 BA Direct",
                    "url": f"https://www.britishairways.com/travel/fx/public/en_gb?eId=111011&from={f_iata}&to={t_iata}&depDate={depart_date}&oneWay=true",
                    "primary": False
                })
            return portals

        # Rail or Ferry portals
        op_url = leg.get("booking_url") or "https://www.thetrainline.com"
        short_op = op.split("/")[0].split("(")[0].strip() or "Rail Operator"
        clean_from = str(leg.get("from_city") or leg.get("from_country") or "London").split("(")[0].split("/")[0].strip()
        clean_to = str(leg.get("to_city") or leg.get("to_country") or "Paris").split("(")[0].split("/")[0].strip()

        enc_from = urllib.parse.quote(clean_from)
        enc_to = urllib.parse.quote(clean_to)
        trainline_url = f"https://www.thetrainline.com/en/train-times/{urllib.parse.quote(clean_from.lower().replace(' ', '-'))}-to-{urllib.parse.quote(clean_to.lower().replace(' ', '-'))}"
        omio_url = f"https://www.omio.co.uk/search-frontend/results/{enc_from}/{enc_to}/train?departure_date={depart_date}"

        return [
            {"id": "operator", "label": f"🚆 {short_op} Direct", "url": op_url, "primary": True},
            {"id": "trainline", "label": "🎫 Trainline Europe", "url": trainline_url, "primary": False},
            {"id": "omio", "label": "🌍 Omio Rail/Bus", "url": omio_url, "primary": False},
        ]

    def build_stay_hotel_portals(self, leg, hotel_tier="standard"):
        """Builds pre-filled accommodation search links and estimated stay costs for a stop in the tour."""
        raw_city = str(leg.get("to_city") or leg.get("to_country") or "Europe")
        clean_city = raw_city.split("(")[0].split("/")[0].strip()
        country = self.normalize_country(leg.get("to_country", ""))
        checkin = leg.get("depart_date", "2026-11-20")
        checkout = leg.get("leave_date", "2026-11-22")

        try:
            d1 = datetime.strptime(checkin, "%Y-%m-%d").date()
            d2 = datetime.strptime(checkout, "%Y-%m-%d").date()
            nights = max(1, (d2 - d1).days)
        except Exception:
            nights = 2

        # Realistic nightly base rate by European region
        if country in ("Switzerland", "Denmark", "Norway", "Sweden", "Finland", "United Kingdom", "Netherlands"):
            std_nightly = 84
        elif country in ("Czechia", "Poland", "Slovakia", "Hungary"):
            std_nightly = 54
        else:  # Spain, Italy, Germany, France, Austria, Belgium
            std_nightly = 72

        if hotel_tier == "budget":
            nightly_gbp = max(26, int(round(std_nightly * 0.52)))
            tier_label = "Hostel / Budget"
        elif hotel_tier == "premium":
            nightly_gbp = int(round(std_nightly * 1.55))
            tier_label = "4★ City / Arena Hotel"
        else:
            nightly_gbp = std_nightly
            tier_label = "3★ Standard Hotel"

        total_stay_gbp = nights * nightly_gbp

        district_vibe = f"Central {clean_city} (near main station & old town transit)"
        if self.pricing_engine and hasattr(self.pricing_engine, "get_accommodation_data"):
            try:
                acc = self.pricing_engine.get_accommodation_data({"city": clean_city, "country": country})
                if acc and acc.get("district"):
                    district_vibe = f"{acc['district']} — {acc.get('vibe', '')}"
            except Exception:
                pass

        # Check for live Booking.com cache or data
        featured_hotel = None
        source_badge = "🟡 Booking.com Curated"
        is_live_hotel = False
        if self.pricing_engine and getattr(self.pricing_engine, "hotel_api_client", None):
            h_client = self.pricing_engine.hotel_api_client
            cache_key = f"{clean_city}_{checkin}_{checkout}_gbp".lower()
            if cache_key in h_client.cache:
                entry = h_client.cache[cache_key]
                hotels = entry.get("hotels", [])
                if hotels:
                    top_h = hotels[0]
                    featured_hotel = {
                        "name": top_h.get("name", ""),
                        "stars": top_h.get("star_rating", 3),
                        "score": top_h.get("review_score", "8.0/10"),
                        "photo": top_h.get("photo_url", ""),
                        "nightly_rate": top_h.get("nightly_rate", nightly_gbp)
                    }
                    if hotel_tier == "standard":
                        nightly_gbp = top_h.get("nightly_rate", nightly_gbp)
                        total_stay_gbp = nights * nightly_gbp
                    source_badge = "🔵 Booking.com Verified"
                    is_live_hotel = True

        enc_search = urllib.parse.quote(f"{clean_city}, {country}")
        booking_url = f"https://www.booking.com/searchresults.html?ss={enc_search}&checkin={checkin}&checkout={checkout}&group_adults=1&no_rooms=1"
        google_hotels_url = f"https://www.google.com/travel/hotels/{urllib.parse.quote(clean_city)}?dates={checkin}%2C{checkout}"
        kayak_hotels_url = f"https://www.kayak.co.uk/hotels/{urllib.parse.quote(clean_city)}/{checkin}/{checkout}/1adults"
        hostel_url = f"https://www.hostelworld.com/st/hostels/europe/{urllib.parse.quote(country.lower())}/{urllib.parse.quote(clean_city.lower())}/"

        return {
            "city": clean_city,
            "country": country,
            "checkin": checkin,
            "checkout": checkout,
            "nights": nights,
            "tier_label": tier_label,
            "nightly_gbp": nightly_gbp,
            "total_stay_gbp": total_stay_gbp,
            "district_vibe": district_vibe,
            "featured_hotel": featured_hotel,
            "source_badge": source_badge,
            "is_live_hotel": is_live_hotel,
            "portals": [
                {"id": "booking", "label": f"🏨 Booking.com ({nights}N)", "url": booking_url, "primary": True},
                {"id": "google_hotels", "label": "🛏️ Google Hotels", "url": google_hotels_url, "primary": False},
                {"id": "kayak_hotels", "label": "🧡 Kayak Stays", "url": kayak_hotels_url, "primary": False},
                {"id": "hostelworld", "label": "🎒 Hostelworld", "url": hostel_url, "primary": False},
            ]
        }

    def get_preset_tours(self):
        """Returns ready-made multi-city & multi-country hop blueprints for inspiration."""
        return [
            {
                "id": "med_alpine_express",
                "title": "Barcelona, Milan & Alpine Express",
                "subtitle": "UK ➔ Barcelona (BCN) ➔ Milan (MXP/Centrale) ➔ Zurich (HB) ➔ Munich (Hbf) ➔ UK",
                "description": "Fly into sunny Barcelona, hop across the Med to Milan, ride the Gotthard Base Tunnel EuroCity to Zurich, and take the Alpine ECE to Munich!",
                "badge": "☀️ Med & Alps",
                "start_country": "United Kingdom",
                "start_date": "2026-11-20",
                "steps": [
                    {"to_country": "Spain", "to_hub": "BCN", "to_city": "Barcelona (BCN)", "leave_date": "2026-11-22"},
                    {"to_country": "Italy", "to_hub": "MXP", "to_city": "Milan (MXP / Centrale)", "leave_date": "2026-11-24"},
                    {"to_country": "Switzerland", "to_hub": "ZRH", "to_city": "Zurich (Zürich HB)", "leave_date": "2026-11-26"},
                    {"to_country": "Germany", "to_hub": "MUC", "to_city": "Munich (München Hbf)", "leave_date": "2026-11-28"},
                ]
            },
            {
                "id": "golden_triangle",
                "title": "Central European Golden Triangle",
                "subtitle": "UK ➔ Germany (Berlin) ➔ Czechia (Prague) ➔ Austria (Vienna) ➔ UK",
                "description": "The quintessential groundhopper pilgrimage: DEL powerhouse Eisbären Berlin, classic Czech Extraliga hockey in Prague with Pilsner Urquell, and Austrian ICE into Vienna.",
                "badge": "⭐ Most Popular",
                "start_country": "United Kingdom",
                "start_date": "2026-11-20",
                "steps": [
                    {"to_country": "Germany", "to_hub": "BER", "to_city": "Berlin (BER)", "leave_date": "2026-11-22"},
                    {"to_country": "Czechia", "to_hub": "PRG", "to_city": "Prague (Praha hl.n.)", "leave_date": "2026-11-24"},
                    {"to_country": "Austria", "to_hub": "VIE", "to_city": "Vienna (Wien Hbf)", "leave_date": "2026-11-26"}
                ]
            },
            {
                "id": "rhine_lowlands",
                "title": "The Lowlands & Rhine Rail Corridor",
                "subtitle": "UK ➔ Netherlands (Amsterdam) ➔ Germany (Cologne) ➔ Belgium (Brussels) ➔ UK",
                "description": "Zero flights on the continent! 100% high-speed Eurostar & DB ICE trains connecting LANXESS Arena (Cologne) with Belgian and Dutch hockey culture.",
                "badge": "🚆 100% High-Speed Rail",
                "start_country": "United Kingdom",
                "start_date": "2026-11-20",
                "steps": [
                    {"to_country": "Netherlands", "to_hub": "AMS", "to_city": "Amsterdam (Centraal)", "leave_date": "2026-11-22"},
                    {"to_country": "Germany", "to_hub": "CGN", "to_city": "Cologne (Köln Hbf)", "leave_date": "2026-11-24"},
                    {"to_country": "Belgium", "to_hub": "BRU", "to_city": "Brussels (Midi)", "leave_date": "2026-11-25"}
                ]
            },
            {
                "id": "brenner_dolomites",
                "title": "Brenner Pass, Tyrol & Northern Italy",
                "subtitle": "UK ➔ Munich (MUC) ➔ Innsbruck (Hbf) ➔ Bolzano ➔ Milan (Centrale) ➔ UK",
                "description": "Cross the Alps by train! Fly into Munich, ride the Brenner EuroCity through Austrian Tyrol and Italian South Tyrol (HC Bolzano), and finish in Milan.",
                "badge": "🏔️ Alpine Rail",
                "start_country": "United Kingdom",
                "start_date": "2026-11-20",
                "steps": [
                    {"to_country": "Germany", "to_hub": "MUC", "to_city": "Munich (MUC / Hbf)", "leave_date": "2026-11-22"},
                    {"to_country": "Austria", "to_hub": "INN", "to_city": "Innsbruck (Hbf)", "leave_date": "2026-11-24"},
                    {"to_country": "Italy", "to_hub": "MXP", "to_city": "Milan (Milano Centrale)", "leave_date": "2026-11-26"}
                ]
            },
            {
                "id": "nordic_hop",
                "title": "The Great Nordic Ice Hop",
                "subtitle": "UK ➔ Denmark (Copenhagen) ➔ Sweden (Malmö) ➔ Finland (Helsinki) ➔ UK",
                "description": "The ultimate Scandinavia trek: Øresund Bridge train straight into Malmö Arena (SHL), Baltic luxury cruise ferry to Helsinki, and world-class Liiga hockey.",
                "badge": "❄️ Nordic Classic",
                "start_country": "United Kingdom",
                "start_date": "2026-11-20",
                "steps": [
                    {"to_country": "Denmark", "to_hub": "CPH", "to_city": "Copenhagen (CPH)", "leave_date": "2026-11-21"},
                    {"to_country": "Sweden", "to_hub": "MMX", "to_city": "Malmö (Hyllie)", "leave_date": "2026-11-23"},
                    {"to_country": "Finland", "to_hub": "HEL", "to_city": "Helsinki (HEL)", "leave_date": "2026-11-25"}
                ]
            }
        ]


class CountryHopperTour:
    """Represents an active multi-leg city/airport & country itinerary built by the user."""

    def __init__(self, start_country="United Kingdom", start_date="2026-11-20", engine=None, match_sync=False, start_hub=None):
        self.engine = engine or CountryHopperEngine()
        self.start_country = self.engine.normalize_country(start_country)
        self.start_date = start_date
        self.home_airport = "LON"
        if self.engine.pricing_engine:
            self.home_airport = self.engine.pricing_engine.config.get("origin", "LON")

        resolved = self.engine.resolve_hub(start_hub or start_country, self.start_country)
        self.start_hub = resolved["hub_id"]
        self.start_city = resolved["short_label"]

        self.match_sync = match_sync
        self.legs = []          # List of hop dicts
        self.return_leg = None  # Return leg back to start_country
        self.is_loop_closed = False

    def set_match_sync(self, enabled):
        """Toggles between Matchday Sync mode and Pure Travel mode."""
        self.match_sync = enabled
        for leg in self.legs:
            if enabled:
                leg["hockey_fixtures"] = self.engine.get_matching_fixtures(
                    leg["to_country"], leg["depart_date"], leg["leave_date"], city_name=leg.get("to_city")
                )
            else:
                leg["hockey_fixtures"] = []

    def _recalculate_leg_pricing(self, leg):
        """Recomputes accurate date-aware fare and booking deep link for a leg when its date or hub changes."""
        price_info = self.engine.calculate_accurate_hop_price(
            leg,
            leg["depart_date"],
            origin_iata=self.home_airport if self.engine.normalize_country(leg.get("from_country")) == "United Kingdom" else None
        )
        leg["price_gbp"] = price_info["price_gbp"]
        leg["price_eur"] = price_info["price_eur"]
        leg["price_badge"] = price_info["price_badge"]
        leg["is_live"] = price_info["is_live"]
        leg["source"] = price_info.get("source", "baseline")
        leg["carrier"] = price_info.get("carrier", leg.get("operator", ""))
        leg["provider_name"] = price_info.get("provider_name", leg.get("operator", ""))
        leg["direct_url"] = price_info.get("direct_url")
        leg["booking_url"] = price_info["booking_url"]
        leg["booking_label"] = price_info.get("booking_label", leg.get("booking_label"))
        leg["from_iata"] = price_info["from_iata"]
        leg["to_iata"] = price_info["to_iata"]
        if price_info.get("live_airline"):
            leg["live_airline"] = price_info["live_airline"]
        if price_info.get("live_time"):
            leg["live_time"] = price_info["live_time"]
        if not leg.get("booking_label"):
            if leg.get("mode") == "train":
                leg["booking_label"] = f"Book Rail (£{leg['price_gbp']} / €{leg['price_eur']})"
            elif leg.get("mode") == "ferry":
                leg["booking_label"] = f"Book Ferry (£{leg['price_gbp']})"
            else:
                leg["booking_label"] = f"Direct {leg['from_iata']}➔{leg['to_iata']} (£{leg['price_gbp']})"

    def add_leg(self, route_info, leave_date_str=None):
        """Appends a new city/country hop to the tour with accurate date-calibrated pricing."""
        from_country = self.legs[-1]["to_country"] if self.legs else self.start_country
        from_city = self.legs[-1]["to_city"] if self.legs else (route_info.get("from_city") or self.start_city)
        from_hub = self.legs[-1].get("to_hub") if self.legs else (route_info.get("from_hub") or self.start_hub)
        depart_date = self.legs[-1]["leave_date"] if self.legs else self.start_date

        if not leave_date_str:
            try:
                d = datetime.strptime(depart_date, "%Y-%m-%d").date()
                leave_date_str = (d + timedelta(days=2)).strftime("%Y-%m-%d")
            except Exception:
                leave_date_str = depart_date

        to_country = route_info.get("to_country")
        to_city = route_info.get("to_city", to_country)
        to_hub = route_info.get("to_hub") or self.engine.resolve_hub(to_city, to_country)["hub_id"]

        fixtures = self.engine.get_matching_fixtures(to_country, depart_date, leave_date_str, city_name=to_city) if self.match_sync else []

        leg_dict = {
            "from_country": from_country,
            "to_country": to_country,
            "from_hub": from_hub,
            "to_hub": to_hub,
            "from_city": from_city,
            "to_city": to_city,
            "from_iata": route_info.get("from_iata") or self.engine.resolve_hub(from_city, from_country)["iata"],
            "to_iata": route_info.get("to_iata") or self.engine.resolve_hub(to_city, to_country)["iata"],
            "depart_date": depart_date,
            "leave_date": leave_date_str,
            "mode": route_info.get("mode", "train"),
            "operator": route_info.get("operator", "Euro Rail / Airlines"),
            "duration_str": route_info.get("duration_str", "2h 00m"),
            "duration_mins": route_info.get("duration_mins", 120),
            "base_price_gbp": route_info.get("base_price_gbp", route_info.get("price_gbp", 28)),
            "price_gbp": route_info.get("price_gbp", 28),
            "price_eur": route_info.get("price_eur", 33),
            "price_badge": route_info.get("price_badge", "Calibrated Fare"),
            "is_live": route_info.get("is_live", False),
            "booking_url": route_info.get("booking_url", "https://www.google.com/travel/flights"),
            "booking_label": route_info.get("booking_label", "Book Ticket"),
            "tip": route_info.get("tip", ""),
            "hockey_fixtures": fixtures
        }

        self._recalculate_leg_pricing(leg_dict)
        self.legs.append(leg_dict)
        if self.is_loop_closed:
            self.close_loop()

    def change_leg_destination_hub(self, leg_index, new_hub_id):
        """Changes the specific city/airport hub within a leg (e.g. switching Germany stop from Berlin to Munich)
        and updates both the inbound leg into that hub and the outbound leg departing from it.
        """
        if not (0 <= leg_index < len(self.legs)) or new_hub_id not in EUROPEAN_HUBS:
            return
        new_hub = EUROPEAN_HUBS[new_hub_id]
        leg = self.legs[leg_index]
        prev_country = self.legs[leg_index - 1]["to_country"] if leg_index > 0 else self.start_country
        prev_hub_id = self.legs[leg_index - 1].get("to_hub") if leg_index > 0 else self.start_hub
        prev_hub = EUROPEAN_HUBS.get(prev_hub_id) or self.engine.resolve_hub(prev_country)

        # Find best route from prev_hub to new_hub
        explicit = next(
            (
                r for r in HOPPER_ROUTES
                if self.engine.normalize_country(r["from_country"]) == self.engine.normalize_country(prev_country)
                and r.get("to_hub") == new_hub_id
            ),
            None
        )
        if explicit:
            leg["mode"] = explicit["mode"]
            leg["operator"] = explicit["operator"]
            leg["duration_mins"] = explicit["duration_mins"]
            leg["duration_str"] = explicit["duration_str"]
            leg["price_gbp"] = explicit["price_gbp"]
            leg["tip"] = explicit.get("tip", "")
        else:
            synth = self.engine._synthesize_hub_to_hub_flight(prev_hub, new_hub)
            leg["mode"] = synth["mode"]
            leg["operator"] = synth["operator"]
            leg["duration_mins"] = synth["duration_mins"]
            leg["duration_str"] = synth["duration_str"]
            leg["price_gbp"] = synth["price_gbp"]
            leg["tip"] = synth["tip"]

        leg["to_country"] = new_hub["country"]
        leg["to_hub"] = new_hub_id
        leg["to_city"] = f"{new_hub['city']} ({new_hub['iata']})"
        leg["to_iata"] = new_hub["iata"]
        self._recalculate_leg_pricing(leg)
        leg["hockey_fixtures"] = self.engine.get_matching_fixtures(
            leg["to_country"], leg["depart_date"], leg["leave_date"], city_name=new_hub["city"]
        ) if self.match_sync else []

        # Update subsequent leg's departure city/hub if one exists
        if leg_index + 1 < len(self.legs):
            next_leg = self.legs[leg_index + 1]
            next_leg["from_country"] = new_hub["country"]
            next_leg["from_hub"] = new_hub_id
            next_leg["from_city"] = f"{new_hub['city']} ({new_hub['iata']})"
            next_leg["from_iata"] = new_hub["iata"]
            self._recalculate_leg_pricing(next_leg)

        if self.is_loop_closed:
            self.close_loop()

    def remove_leg(self, index):
        """Removes a leg by index and updates subsequent departure dates and prices."""
        if 0 <= index < len(self.legs):
            self.legs.pop(index)
            prev_leave = self.start_date
            prev_country = self.start_country
            prev_city = self.start_city
            prev_hub = self.start_hub

            for leg in self.legs:
                try:
                    d_cur_dep = datetime.strptime(leg["depart_date"], "%Y-%m-%d").date()
                    d_cur_leave = datetime.strptime(leg["leave_date"], "%Y-%m-%d").date()
                    stay_nights = max(1, (d_cur_leave - d_cur_dep).days)
                except Exception:
                    stay_nights = 2

                leg["from_country"] = prev_country
                leg["from_city"] = prev_city
                leg["from_hub"] = prev_hub
                leg["depart_date"] = prev_leave
                try:
                    d_dep = datetime.strptime(prev_leave, "%Y-%m-%d").date()
                    leg["leave_date"] = (d_dep + timedelta(days=stay_nights)).strftime("%Y-%m-%d")
                except Exception:
                    pass
                self._recalculate_leg_pricing(leg)
                leg["hockey_fixtures"] = self.engine.get_matching_fixtures(
                    leg["to_country"], leg["depart_date"], leg["leave_date"], city_name=leg.get("to_city")
                ) if self.match_sync else []

                prev_leave = leg["leave_date"]
                prev_country = leg["to_country"]
                prev_city = leg["to_city"]
                prev_hub = leg.get("to_hub")

            if self.is_loop_closed:
                self.close_loop()

    def update_start_date(self, new_start_date):
        """Updates tour start date and adjusts dates and dynamic prices throughout the chain."""
        self.start_date = new_start_date
        prev_date = new_start_date
        for leg in self.legs:
            try:
                d_cur_dep = datetime.strptime(leg["depart_date"], "%Y-%m-%d").date()
                d_cur_leave = datetime.strptime(leg["leave_date"], "%Y-%m-%d").date()
                stay_nights = max(1, (d_cur_leave - d_cur_dep).days)
            except Exception:
                stay_nights = 2

            leg["depart_date"] = prev_date
            try:
                d_dep = datetime.strptime(prev_date, "%Y-%m-%d").date()
                leg["leave_date"] = (d_dep + timedelta(days=stay_nights)).strftime("%Y-%m-%d")
            except Exception:
                pass
            self._recalculate_leg_pricing(leg)
            leg["hockey_fixtures"] = self.engine.get_matching_fixtures(
                leg["to_country"], leg["depart_date"], leg["leave_date"], city_name=leg.get("to_city")
            ) if self.match_sync else []
            prev_date = leg["leave_date"]

        if self.is_loop_closed:
            self.close_loop()

    def update_leg_leave_date(self, leg_index, new_leave_date):
        """Updates the leave date for a specific leg and cascades downstream preserving durations and updating prices."""
        if 0 <= leg_index < len(self.legs):
            self.legs[leg_index]["leave_date"] = new_leave_date
            self.legs[leg_index]["hockey_fixtures"] = self.engine.get_matching_fixtures(
                self.legs[leg_index]["to_country"],
                self.legs[leg_index]["depart_date"],
                new_leave_date,
                city_name=self.legs[leg_index].get("to_city")
            ) if self.match_sync else []

            prev_leave = new_leave_date
            for i in range(leg_index + 1, len(self.legs)):
                try:
                    d_cur_dep = datetime.strptime(self.legs[i]["depart_date"], "%Y-%m-%d").date()
                    d_cur_leave = datetime.strptime(self.legs[i]["leave_date"], "%Y-%m-%d").date()
                    stay_nights = max(1, (d_cur_leave - d_cur_dep).days)
                except Exception:
                    stay_nights = 2

                self.legs[i]["depart_date"] = prev_leave
                try:
                    d_dep = datetime.strptime(prev_leave, "%Y-%m-%d").date()
                    self.legs[i]["leave_date"] = (d_dep + timedelta(days=stay_nights)).strftime("%Y-%m-%d")
                except Exception:
                    pass
                self._recalculate_leg_pricing(self.legs[i])
                self.legs[i]["hockey_fixtures"] = self.engine.get_matching_fixtures(
                    self.legs[i]["to_country"], self.legs[i]["depart_date"], self.legs[i]["leave_date"],
                    city_name=self.legs[i].get("to_city")
                ) if self.match_sync else []
                prev_leave = self.legs[i]["leave_date"]

            if self.is_loop_closed:
                self.close_loop()

    def set_leg_duration_nights(self, leg_index, nights):
        """Sets stay duration in nights for a leg without requiring manual calendar date math."""
        if 0 <= leg_index < len(self.legs):
            nights = max(1, int(nights))
            try:
                d_dep = datetime.strptime(self.legs[leg_index]["depart_date"], "%Y-%m-%d").date()
                new_leave = (d_dep + timedelta(days=nights)).strftime("%Y-%m-%d")
                self.update_leg_leave_date(leg_index, new_leave)
            except Exception:
                pass

    def get_leg_duration_nights(self, leg_index):
        """Returns the number of nights in the given leg stay."""
        if 0 <= leg_index < len(self.legs):
            try:
                d1 = datetime.strptime(self.legs[leg_index]["depart_date"], "%Y-%m-%d").date()
                d2 = datetime.strptime(self.legs[leg_index]["leave_date"], "%Y-%m-%d").date()
                return max(1, (d2 - d1).days)
            except Exception:
                return 2
        return 2

    def shift_start_date(self, delta_days):
        """Shifts start date by delta_days (e.g. +1, -1, +7)."""
        try:
            d = datetime.strptime(self.start_date, "%Y-%m-%d").date()
            new_date = (d + timedelta(days=delta_days)).strftime("%Y-%m-%d")
            self.update_start_date(new_date)
        except Exception:
            pass

    def set_start_country(self, new_start_identifier):
        """Changes the starting origin hub or country and refreshes first leg if applicable."""
        hub = self.engine.resolve_hub(new_start_identifier)
        new_country = hub["country"]
        new_hub_id = hub["hub_id"]

        if new_country != self.start_country or new_hub_id != self.start_hub:
            self.start_country = new_country
            self.start_hub = new_hub_id
            self.start_city = hub["short_label"]
            if new_country == "United Kingdom":
                self.home_airport = hub["iata"]

            if self.legs:
                if self.legs[0].get("to_hub") == new_hub_id:
                    self.clear()
                else:
                    self.legs[0]["from_country"] = new_country
                    self.legs[0]["from_hub"] = new_hub_id
                    self.legs[0]["from_city"] = hub["short_label"]
                    self.legs[0]["from_iata"] = hub["iata"]
                    self._recalculate_leg_pricing(self.legs[0])
            if self.is_loop_closed:
                self.close_loop()

    def close_loop(self):
        """Adds or refreshes the return leg back to the starting country/hub."""
        if not self.legs:
            self.return_leg = None
            self.is_loop_closed = False
            return

        last_leg = self.legs[-1]
        self.return_leg = self.engine.build_return_leg(
            last_leg["to_country"],
            last_leg["to_city"],
            last_leg["leave_date"],
            home_country=self.start_country,
            home_airport=self.home_airport if self.start_country == "United Kingdom" else self.start_hub
        )
        self.is_loop_closed = (self.return_leg is not None)

    def open_loop(self):
        """Removes the return leg to leave the tour open-ended."""
        self.return_leg = None
        self.is_loop_closed = False

    def clear(self):
        """Clears all legs to start over."""
        self.legs.clear()
        self.return_leg = None
        self.is_loop_closed = False

    def total_cost_gbp(self):
        cost = sum((l.get("price_gbp") or 0) for l in self.legs)
        if self.return_leg:
            cost += (self.return_leg.get("price_gbp") or 0)
        return cost

    def has_unquoted_legs(self):
        """Returns True if any leg (or return leg) is an unquoted flight."""
        for l in self.legs:
            if l.get("mode") == "flight" and (not l.get("is_live") or l.get("price_gbp") is None):
                return True
        if self.return_leg and self.return_leg.get("mode") == "flight" and (not self.return_leg.get("is_live") or self.return_leg.get("price_gbp") is None):
            return True
        return False

    def total_hotels_cost_gbp(self, hotel_tier="standard"):
        total = 0
        for leg in self.legs:
            stay = self.engine.build_stay_hotel_portals(leg, hotel_tier=hotel_tier)
            total += stay["total_stay_gbp"]
        return total

    def all_in_tour_cost_gbp(self, hotel_tier="standard"):
        return self.total_cost_gbp() + self.total_hotels_cost_gbp(hotel_tier=hotel_tier)

    def total_countries_count(self):
        countries = {self.start_country}
        for l in self.legs:
            countries.add(l["to_country"])
        return len(countries)

    def total_matches_count(self):
        return sum(len(l.get("hockey_fixtures", [])) for l in self.legs)

    def total_nights(self):
        if not self.legs:
            return 0
        try:
            d_start = datetime.strptime(self.start_date, "%Y-%m-%d").date()
            final_date_str = self.return_leg["depart_date"] if self.return_leg and "depart_date" in self.return_leg else self.legs[-1]["leave_date"]
            d_end = datetime.strptime(final_date_str, "%Y-%m-%d").date()
            return max(1, (d_end - d_start).days)
        except Exception:
            return len(self.legs) * 2

    def export_itinerary_markdown(self):
        """Generates a clean, copyable markdown travel itinerary with airport/station codes and calibrated fares."""
        lines = []
        lines.append("# 🧳 European Country Hopper Tour Itinerary")
        lines.append(f"**Origin Hub:** {COUNTRY_FLAGS.get(self.start_country, '🌍')} {self.start_country} — {self.start_city} • **Start Date:** {self.start_date}")
        lines.append(f"**Total Calibrated Transit Cost:** £{self.total_cost_gbp()} • **Nights on Tour:** {self.total_nights()} Nights")
        lines.append(f"**Total Countries:** {self.total_countries_count()} • **Hockey Matches:** {self.total_matches_count()} Games\n")
        lines.append("## 🗺️ Tour Legs & Travel Schedule")

        for idx, leg in enumerate(self.legs, 1):
            f_flag = COUNTRY_FLAGS.get(leg['from_country'], '🌍')
            t_flag = COUNTRY_FLAGS.get(leg['to_country'], '🌍')
            mode_icon = "🚆" if leg.get("mode") == "train" else ("⛴️" if leg.get("mode") == "ferry" else "✈️")
            lines.append(f"### Leg {idx}: {f_flag} {leg['from_country']} ({leg['from_city']}) ➔ {t_flag} {leg['to_country']} ({leg['to_city']})")
            lines.append(f"- **Transit:** {mode_icon} {leg['operator']} ({leg['duration_str']}) • **Fare:** £{leg['price_gbp']} (€{leg.get('price_eur', int(leg['price_gbp']*1.18))}) [{leg.get('price_badge', 'Calibrated')}]")
            lines.append(f"- **Travel Date:** {leg['depart_date']} • **Stay in {leg['to_city']} Until:** {leg['leave_date']}")
            if leg.get("tip"):
                lines.append(f"- **Route Intel:** *{leg['tip']}*")

            portals = self.engine.build_leg_booking_portals(leg)
            if portals:
                p_links = " | ".join(f"[{p['label']}]({p['url']})" for p in portals)
                lines.append(f"- **Book Transit:** {p_links}")

            stay = self.engine.build_stay_hotel_portals(leg)
            h_links = " | ".join(f"[{hp['label']}]({hp['url']})" for hp in stay["portals"][:3])
            lines.append(f"- **Book Stay ({stay['nights']}N in {stay['city']}, ~£{stay['total_stay_gbp']}):** {h_links}")

            fixtures = leg.get("hockey_fixtures", [])
            if fixtures:
                lines.append(f"- **🏒 Live Hockey Matches to Attend ({len(fixtures)}):**")
                for fix in fixtures:
                    lines.append(f"  * **{fix.get('matchup', fix.get('title'))}** — {fix.get('league')} @ {fix.get('arena', fix.get('city'))} ({fix.get('dates')})")
            lines.append("")

        if self.return_leg:
            r = self.return_leg
            f_flag = COUNTRY_FLAGS.get(r['from_country'], '🌍')
            t_flag = COUNTRY_FLAGS.get(r['to_country'], '🌍')
            mode_icon = "🚆" if r.get("mode") == "train" else "✈️"
            lines.append(f"### Return Home: {f_flag} {r['from_city']} ➔ {t_flag} {r['to_city']}")
            lines.append(f"- **Transit:** {mode_icon} {r['operator']} ({r['duration_str']}) • **Fare:** £{r['price_gbp']} [{r.get('price_badge', 'Calibrated')}]")
            lines.append(f"- **Booking Link:** [{r['booking_label']}]({r['booking_url']})")
            lines.append("")

        return "\n".join(lines)
