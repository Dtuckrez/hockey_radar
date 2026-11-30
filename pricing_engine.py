# -*- coding: utf-8 -*-

"""Pricing Engine for European Hockey Trips.

Handles Multi-Airport comparisons, Live Google Flights Scraping, Currency Conversion,

Total Weekend Cost Estimation (Flights, Tickets, Hotels, Beer & Food), and Watchlist/Price Alerts.

"""



import os

import json

import requests

from urllib.parse import urlencode

from concurrent.futures import ThreadPoolExecutor, as_completed

from datetime import datetime, timedelta
import threading



# Google Flights live scraper with UK/EU consent bypass

try:

    from fast_flights import FlightQuery, Passengers, create_query

    from fast_flights.parser import parse

    from primp import Client

    HAS_FAST_FLIGHTS = True

except Exception:

    HAS_FAST_FLIGHTS = False



CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
CACHE_PATH = os.path.join(os.path.dirname(__file__), "prices_cache.json")
WATCHLIST_PATH = os.path.join(os.path.dirname(__file__), "watchlist.json")
ALERTS_PATH = os.path.join(os.path.dirname(__file__), "price_alerts.json")

# Curated Airline Quality & Priority Registry
# Tier 1 & 2: Preferred premium flagships, UK favorites, and reputable European low-cost
PREFERRED_AIRLINES = [
    "British Airways", "BA",
    "Cathay Pacific", "Cathay",
    "Virgin Atlantic", "Virgin",
    "Lufthansa",
    "KLM", "KLM Royal Dutch Airlines",
    "Swiss", "Swiss International Air Lines",
    "Air France",
    "Finnair",
    "Singapore Airlines",
    "Emirates",
    "Qatar Airways",
    "ANA", "All Nippon Airways",
    "Japan Airlines", "JAL",
    "Qantas",
    "Aer Lingus",
    "Air Canada",
    "WestJet",
    "Air Transat",
    "Porter Airlines",
    "Icelandair",
    "SAS", "Scandinavian Airlines",
    "easyJet",
    "Ryanair",
    "Jet2",
    "Vueling",
    "Norwegian",
    "Iberia",
    "Austrian Airlines",
    "Brussels Airlines",
    "TAP Air Portugal"
]

# Detour carriers with low quality or inconvenient long-haul connections to deprioritize
DISCOURAGED_CARRIERS = [
    "Air China",
    "China Eastern",
    "China Southern",
    "China Airlines",
    "Pegasus",
    "Saudia",
    "Kuwait Airways",
    "EgyptAir"
]

# Rich starter default alerts for flight and rail corridors
DEFAULT_STARTER_ALERTS = [
    {
        "id": "alert_fl_lon_hkg_1",
        "mode": "flight",
        "origin": "LON",
        "origin_name": "London (LHR / LGW / LCY)",
        "destination": "HKG",
        "destination_name": "Hong Kong Intl (HKG)",
        "date": "2027-03-05",
        "return_date": "2027-03-15",
        "target_price": 750,
        "current_price": 713,
        "currency": "GBP",
        "is_triggered": True,
        "operator": "Cathay Pacific (Direct Nonstop)",
        "preferred_airlines": ["Cathay Pacific", "British Airways", "Virgin Atlantic"],
        "discouraged_carriers": ["Air China", "China Eastern", "China Southern"],
        "price_history": [
            {"date": "2027-02-01", "price": 840},
            {"date": "2027-02-10", "price": 795},
            {"date": "2027-02-18", "price": 760},
            {"date": "2027-02-25", "price": 730},
            {"date": "2027-03-01", "price": 713}
        ],
        "created_at": "2026-11-01T10:00:00",
        "last_checked": "2026-11-29T23:15:00",
        "booking_url": "https://www.google.com/travel/flights?tfs=GhoSCjIwMjctMDMtMDVqBRIDTE9OcgUSA0hLRxoaEgoyMDI3LTAzLTE1agUSA0hLR3IFEgNMT05CAQFIAZgBAQ%3D%3D&hl=en-GB&curr=GBP"
    },
    {
        "id": "alert_fl_brs_ber_2",
        "mode": "flight",
        "origin": "BRS",
        "origin_name": "Bristol (BRS)",
        "destination": "BER",
        "destination_name": "Berlin Brandenburg (BER)",
        "date": "2026-12-05",
        "return_date": "2026-12-08",
        "target_price": 180,
        "current_price": 232,
        "currency": "GBP",
        "is_triggered": False,
        "operator": "KLM (Connecting via Amsterdam)",
        "preferred_airlines": ["easyJet", "British Airways", "Lufthansa", "KLM"],
        "discouraged_carriers": ["Pegasus"],
        "price_history": [
            {"date": "2026-11-03", "price": 272},
            {"date": "2026-11-10", "price": 255},
            {"date": "2026-11-17", "price": 240},
            {"date": "2026-11-24", "price": 235},
            {"date": "2026-11-29", "price": 232}
        ],
        "created_at": "2026-11-03T14:15:00",
        "last_checked": "2026-11-29T23:15:00",
        "booking_url": "https://www.google.com/travel/flights?tfs=GhoSCjIwMjYtMTItMDVqBRIDQlJTcgUSA0JFUhoaEgoyMDI2LTEyLTA4agUSA0JFUnIFEgNCUlNCAQFIAZgBAQ%3D%3D&hl=en-GB&curr=GBP"
    },
    {
        "id": "alert_fl_man_prg_3",
        "mode": "flight",
        "origin": "MAN",
        "origin_name": "Manchester (MAN)",
        "destination": "PRG",
        "destination_name": "Prague Václav Havel (PRG)",
        "date": "2026-12-12",
        "return_date": "2026-12-15",
        "target_price": 160,
        "current_price": 149,
        "currency": "GBP",
        "is_triggered": True,
        "operator": "easyJet (Direct Nonstop)",
        "preferred_airlines": ["easyJet", "Jet2", "British Airways"],
        "discouraged_carriers": [],
        "price_history": [
            {"date": "2026-11-05", "price": 185},
            {"date": "2026-11-12", "price": 172},
            {"date": "2026-11-19", "price": 160},
            {"date": "2026-11-26", "price": 155},
            {"date": "2026-11-29", "price": 149}
        ],
        "created_at": "2026-11-05T09:00:00",
        "last_checked": "2026-11-29T23:15:00",
        "booking_url": "https://www.google.com/travel/flights?tfs=GhoSCjIwMjYtMTItMTJqBRIDTUFOcgUSA1BSRxoaEgoyMDI2LTEyLTE1agUSA1BSR3IFEgNNQU5CAQFIAZgBAQ%3D%3D&hl=en-GB&curr=GBP"
    },
    {
        "id": "alert_tr_stp_par_4",
        "mode": "train",
        "origin": "STP",
        "origin_name": "London St Pancras Intl",
        "destination": "PARIS",
        "destination_name": "Paris Gare du Nord",
        "date": "2026-12-11",
        "return_date": "2026-12-14",
        "target_price": 79,
        "current_price": 69,
        "currency": "GBP",
        "is_triggered": True,
        "operator": "Eurostar Premier / Standard",
        "preferred_airlines": [],
        "discouraged_carriers": [],
        "price_history": [
            {"date": "2026-11-02", "price": 118},
            {"date": "2026-11-09", "price": 99},
            {"date": "2026-11-16", "price": 88},
            {"date": "2026-11-23", "price": 76},
            {"date": "2026-11-28", "price": 69}
        ],
        "created_at": "2026-11-02T11:00:00",
        "last_checked": "2026-11-28T09:30:00",
        "booking_url": "https://www.eurostar.com/uk-en/train/london-to-paris"
    },
    {
        "id": "alert_tr_zrh_mil_5",
        "mode": "train",
        "origin": "ZURICH",
        "origin_name": "Zurich HB",
        "destination": "MILAN",
        "destination_name": "Milan Centrale",
        "date": "2026-12-19",
        "return_date": "",
        "target_price": 35,
        "current_price": 38,
        "currency": "GBP",
        "is_triggered": False,
        "operator": "SBB CFF FFS / Trenitalia EuroCity",
        "preferred_airlines": [],
        "discouraged_carriers": [],
        "price_history": [
            {"date": "2026-11-04", "price": 54},
            {"date": "2026-11-11", "price": 48},
            {"date": "2026-11-18", "price": 42},
            {"date": "2026-11-25", "price": 38}
        ],
        "created_at": "2026-11-04T12:00:00",
        "last_checked": "2026-11-28T09:30:00",
        "booking_url": "https://www.sbb.ch/en"
    },
    {
        "id": "alert_fl_lhr_yyz_6",
        "mode": "flight",
        "origin": "LHR",
        "origin_name": "London Heathrow (LHR)",
        "destination": "YYZ",
        "destination_name": "Toronto Pearson (YYZ)",
        "date": "2027-01-14",
        "return_date": "2027-01-18",
        "target_price": 380,
        "current_price": 345,
        "currency": "GBP",
        "is_triggered": True,
        "operator": "Air Canada (Direct Nonstop)",
        "preferred_airlines": ["Air Canada", "British Airways", "WestJet", "Air Transat"],
        "discouraged_carriers": ["Air China", "China Eastern"],
        "price_history": [
            {"date": "2026-11-01", "price": 420},
            {"date": "2026-11-10", "price": 395},
            {"date": "2026-11-18", "price": 370},
            {"date": "2026-11-25", "price": 355},
            {"date": "2026-11-29", "price": 345}
        ],
        "created_at": "2026-11-01T10:00:00",
        "last_checked": "2026-11-29T23:30:00",
        "booking_url": "https://www.google.com/travel/flights?q=flights+from+LHR+to+YYZ+on+2027-01-14+through+2027-01-18&curr=GBP&hl=en-GB"
    }
]




GOOGLE_CONSENT_COOKIES = {

    "SOCS": "CAESHAgBEhJnd3NfMjAyMzA4MTAtMF9SQzIaAmVuIAEaBgiAo_CmBg"

}



DEFAULT_CONFIG = {

    "theme": "dark",

    "live_google_flights_enabled": True,

    "live_ryanair_api_enabled": True,

    "kiwi_api_key": "",

    "amadeus_client_id": "",

    "amadeus_client_secret": "",

    "amadeus_env": "test",

    "serpapi_key": "",

    "searchapi_key": "",

    "rapidapi_key": "",

    "currency": "GBP",

    "origin": "BRS",

    "alt_origins": ["CWL", "BHM", "LON"],

    "direct_only": True,

    "include_cabin_bag": False,

    "cabin_bag_fee_gbp": 45,

    "max_budget_gbp": 450,

    "refresh_interval_minutes": 30,

    "sort_by": "date",

    "show_football_stacker": True,
    "show_basketball_stacker": True,

    "show_gigs_and_events": True,

    "show_jersey_safety": True,

    "show_accommodation": True

}



CURRENCIES = {

    "GBP": {"symbol": "£", "rate": 1.0, "name": "British Pound (GBP)"},

    "EUR": {"symbol": "€", "rate": 1.18, "name": "Euro (EUR)"},

    "CHF": {"symbol": "CHF", "rate": 1.12, "name": "Swiss Franc (CHF)"},

    "CZK": {"symbol": "Kč", "rate": 29.50, "name": "Czech Koruna (CZK)"},

    "SEK": {"symbol": "kr", "rate": 13.60, "name": "Swedish Krona (SEK)"}

}



TICKET_PRICING_GUIDE = {
    "NHL": {
        "standing_gbp": 65,
        "seated_gbp": 145,
        "standing_local": "75 € - 95 €",
        "seated_local": "145 € - 220 €",
        "sale_window": "Opens 4-6 months in advance (NHL Pre-Sale Registration)",
        "ticket_agent": "Live Nation / Ticketmaster Official NHL Global Series Portal"
    },
    "Liiga": {
        "standing_gbp": 16,
        "seated_gbp": 32,
        "standing_local": "18 € - 22 €",
        "seated_local": "32 € - 52 €",
        "sale_window": "Opens 3-4 weeks before face-off",
        "ticket_agent": "Lippu.fi (Official Liiga Ticket Partner)"
    },

    "DEL": {

        "standing_gbp": 16,

        "seated_gbp": 32,

        "standing_local": "18 € - 22 €",

        "seated_local": "32 € - 48 €",

        "sale_window": "Opens 3-4 weeks before face-off",

        "ticket_agent": "Official Club Ticketmaster / Eventim DE"

    },

    "Extraliga": {

        "standing_gbp": 11,

        "seated_gbp": 22,

        "standing_local": "290 CZK - 390 CZK",

        "seated_local": "490 CZK - 750 CZK",

        "sale_window": "Opens 2-3 weeks before face-off",

        "ticket_agent": "Ticketportal.cz / Enigoo"

    },

    "NL": {

        "standing_gbp": 25,

        "seated_gbp": 48,

        "standing_local": "25 CHF - 35 CHF",

        "seated_local": "45 CHF - 75 CHF",

        "sale_window": "Opens 2-3 weeks before face-off",

        "ticket_agent": "Ticketcorner.ch / Club Billetterie"

    },

    "ICEHL": {

        "standing_gbp": 15,

        "seated_gbp": 28,

        "standing_local": "17 € - 22 €",

        "seated_local": "28 € - 38 €",

        "sale_window": "Opens 2-3 weeks before face-off",

        "ticket_agent": "Wien-Ticket / Club Box Office"

    },

    "SHL": {

        "standing_gbp": 14,

        "seated_gbp": 30,

        "standing_local": "175 SEK - 225 SEK",

        "seated_local": "350 SEK - 550 SEK",

        "sale_window": "Opens 3-4 weeks before face-off",

        "ticket_agent": "AXS Sweden / Tickster"

    },

    "Magnus": {

        "standing_gbp": 12,

        "seated_gbp": 20,

        "standing_local": "14 € - 18 €",

        "seated_local": "20 € - 28 €",

        "sale_window": "Opens 2-3 weeks before face-off",

        "ticket_agent": "Club Billetterie / Ticketmaster FR"

    },

    "Polska": {

        "standing_gbp": 8,

        "seated_gbp": 14,

        "standing_local": "35 PLN - 45 PLN",

        "seated_local": "55 PLN - 80 PLN",

        "sale_window": "Opens 1-2 weeks before face-off",

        "ticket_agent": "KupBilet.pl / Bilety24"

    },

    "Mestis": {

        "standing_gbp": 13,

        "seated_gbp": 20,

        "standing_local": "15 € - 18 €",

        "seated_local": "22 € - 28 €",

        "sale_window": "Opens 2-3 weeks before face-off",

        "ticket_agent": "Lippu.fi (RoKi Rovaniemi)"

    },

    "EIHL": {

        "standing_gbp": 18,

        "seated_gbp": 24,

        "standing_local": "£18 - £20",

        "seated_local": "£22 - £26",

        "sale_window": "On Sale Now (Full Season)",

        "ticket_agent": "Ticketmaster UK / Club Box Office"

    },

    "CHL": {

        "standing_gbp": 20,

        "seated_gbp": 38,

        "standing_local": "22 € - 28 €",

        "seated_local": "40 € - 60 €",

        "sale_window": "Opens 3-4 weeks prior",

        "ticket_agent": "Official Club Ticket Portal / Ticketcorner"

    },

    "Cult": {

        "standing_gbp": 8,

        "seated_gbp": 14,

        "standing_local": "10 € - 15 €",

        "seated_local": "15 € - 20 €",

        "sale_window": "Opens 1-2 weeks prior / Arena Gate",

        "ticket_agent": "Club Direct / Arena Box Office"

    }

}







CITY_ACCOMMODATIONS = {

    "Berlin": {

        "district": "Friedrichshain / Warschauer Straße",

        "vibe": "Best groundhopper hub: craft beer bars, easy transit, 5-min walk to Uber Arena.",

        "booking_search_city": "Berlin, Germany",

        "options": [

            {"name": "Generator Berlin Alexanderplatz", "tier": "Budget / Hostel", "est_gbp": 38, "highlight": "Vibrant fan bar, 10m S-Bahn to rink"},

            {"name": "Motel One Berlin-Alexanderplatz", "tier": "Standard City", "est_gbp": 74, "highlight": "Quiet modern rooms, direct airport S9 train"},

            {"name": "Hampton by Hilton City East Side", "tier": "Arena Adjacent", "est_gbp": 115, "highlight": "200m from stadium gates, free hot breakfast"}

        ]

    },

    "Zurich": {

        "district": "Altstetten / Hardbrücke",

        "vibe": "Industrial-chic craft beer quarter, direct 5-min walk to Swiss Life Arena.",

        "booking_search_city": "Zurich, Switzerland",

        "options": [

            {"name": "Green Marmot Capsule Hotel Zurich", "tier": "Budget / Capsule", "est_gbp": 55, "highlight": "High-tech clean pod stay in Old Town"},

            {"name": "ibis budget Zurich City West", "tier": "Standard Value", "est_gbp": 95, "highlight": "Direct tram to rink and Hardbrücke nightlife"},

            {"name": "H+ Hotel Zürich (Altstetten)", "tier": "Arena Adjacent", "est_gbp": 145, "highlight": "Walking distance (700m) to Swiss Life Arena"}

        ]

    },

    "Prague": {

        "district": "Karlín / Vysočany",

        "vibe": "Hip craft beer & foodie neighborhood right on Metro Line B to O2 Arena.",

        "booking_search_city": "Prague, Czechia",

        "options": [

            {"name": "Czech Inn Hostel & Pods (Vinohrady)", "tier": "Budget / Hostel", "est_gbp": 28, "highlight": "Legendary brick-vault basement bar and pod beds"},

            {"name": "Botanique Hotel Prague (Karlín)", "tier": "Standard City", "est_gbp": 62, "highlight": "Eco-friendly modern hotel on Metro Line B"},

            {"name": "Clarion Congress Hotel Prague", "tier": "Arena Adjacent", "est_gbp": 88, "highlight": "Direct indoor corridor to O2 Arena & Metro"}

        ]

    },

    "Munich": {

        "district": "Schwabing / Olympiapark",

        "vibe": "Bavarian beer halls, Englischer Garten, rapid U3 subway direct to SAP Garden.",

        "booking_search_city": "Munich, Germany",

        "options": [

            {"name": "Wombat's City Hostel Munich Hauptbahnhof", "tier": "Budget / Hostel", "est_gbp": 36, "highlight": "Lively groundhopper bar, central train station"},

            {"name": "Motel One München-Olympia Gate", "tier": "Standard City", "est_gbp": 82, "highlight": "Walking distance to Olympiapark and SAP Garden"},

            {"name": "H2 Hotel München Olympiapark", "tier": "Arena Adjacent", "est_gbp": 118, "highlight": "Directly opposite Olympiapark, rapid U-Bahn"}

        ]

    },

    "Cologne": {

        "district": "Deutz / Lanxess Arena Quarter",

        "vibe": "Home to Lanxess Arena, Kölsch breweries, and rapid ICE railway hub.",

        "booking_search_city": "Cologne, Germany",

        "options": [

            {"name": "Station Hostel for Backpackers Cologne", "tier": "Budget / Hostel", "est_gbp": 32, "highlight": "Next to Köln Hbf and Dom, courtyard beer garden"},

            {"name": "Motel One Köln-Messe", "tier": "Standard City", "est_gbp": 78, "highlight": "5-min walk to Lanxess Arena and Deutz station"},

            {"name": "Radisson Blu Hotel Köln", "tier": "Arena Adjacent", "est_gbp": 125, "highlight": "Directly adjacent to Lanxess Arena doors"}

        ]

    },

    "Mannheim": {

        "district": "Mannheim Innenstadt / Wasserturm",

        "vibe": "Scenic grid-city center around the historic water tower, direct Tram 6 to SAP Arena.",

        "booking_search_city": "Mannheim, Germany",

        "options": [

            {"name": "Stay Kooook Mannheim City", "tier": "Modern Budget / Studio", "est_gbp": 48, "highlight": "Chic groundhopper loft right by central station"},

            {"name": "Motel One Mannheim", "tier": "Standard Central", "est_gbp": 76, "highlight": "Overlooks Paradeplatz with direct arena tram"},

            {"name": "Radisson Blu Hotel Mannheim", "tier": "Comfort / City", "est_gbp": 118, "highlight": "Rooftop terrace and direct tram connection"}

        ]

    },

    "Gothenburg": {

        "district": "Korsvägen / Avenyn",

        "vibe": "Gothenburg event district: 2-min walk to arena, tram hubs, and classic Swedish brewpubs.",

        "booking_search_city": "Gothenburg, Sweden",

        "options": [

            {"name": "Slottsskogens Hostel Gothenburg", "tier": "Budget / Hostel", "est_gbp": 34, "highlight": "Friendly backpacker stay near craft beer street"},

            {"name": "Scandic Rubinen (Avenyn)", "tier": "Standard Boutique", "est_gbp": 82, "highlight": "On main boulevard, 8-min stroll to arena"},

            {"name": "Gothia Towers", "tier": "Arena Adjacent", "est_gbp": 128, "highlight": "Direct indoor skybridge into Scandinavium!"}

        ]

    },

    "Vienna": {

        "district": "Leopoldstadt / Prater",

        "vibe": "Between historic Danube canal and Prater park, quick U-Bahn to Albert Schultz Eishalle.",

        "booking_search_city": "Vienna, Austria",

        "options": [

            {"name": "Meininger Hotel Wien Downtown Franz", "tier": "Budget / Value", "est_gbp": 39, "highlight": "Lively bar and clean private/dorm rooms"},

            {"name": "Motel One Wien-Prater", "tier": "Standard City", "est_gbp": 79, "highlight": "Steps from Prater park & U-Bahn Line U1"},

            {"name": "Hilton Vienna Waterfront", "tier": "Comfort / Riverside", "est_gbp": 130, "highlight": "Scenic Danube views, direct U2 train line"}

        ]

    },

    "Bern": {

        "district": "Wankdorf / Bern Old Town",

        "vibe": "UNESCO Old Town bear pits and rapid 8-minute S-Bahn to PostFinance Arena.",

        "booking_search_city": "Bern, Switzerland",

        "options": [

            {"name": "Bern Backpackers Hotel Glocke", "tier": "Budget / Hostel", "est_gbp": 48, "highlight": "Heart of Old Town, 2 mins from Zytglogge"},

            {"name": "ibis Bern Expo", "tier": "Standard Arena", "est_gbp": 115, "highlight": "Directly facing PostFinance Arena, zero transit hassle"},

            {"name": "Hotel Schweizerhof Bern", "tier": "Luxury / Station", "est_gbp": 195, "highlight": "Opposite Bern HB with rooftop sky terrace"}

        ]

    },

    "Geneva": {

        "district": "Paquis / Cornavin",

        "vibe": "Lake Geneva shoreline, great international dining, direct tram to Vernets.",

        "booking_search_city": "Geneva, Switzerland",

        "options": [

            {"name": "Geneva Hostel", "tier": "Budget / Hostel", "est_gbp": 45, "highlight": "Includes free Geneva public transport card"},

            {"name": "Hotel des Tourelles", "tier": "Standard Central", "est_gbp": 105, "highlight": "Rhone riverfront, 5m from train station"},

            {"name": "CitizenM Geneva", "tier": "Modern Boutique", "est_gbp": 140, "highlight": "High-tech smart rooms in historic center"}

        ]

    },

    "Belfast": {

        "district": "Titanic Quarter / Cathedral Quarter",

        "vibe": "Lively traditional Irish pubs, live trad music, 8-min stroll across river to SSE Arena.",

        "booking_search_city": "Belfast, United Kingdom",

        "options": [

            {"name": "Vagabonds Belfast Hostel", "tier": "Budget / Hostel", "est_gbp": 25, "highlight": "Cosy Queens Quarter vibe, craft beer friendly"},

            {"name": "Premier Inn Belfast City Centre (Alfred St)", "tier": "Standard Central", "est_gbp": 68, "highlight": "Reliable city center comfort, easy walk to SSE Arena"},

            {"name": "AC Hotel by Marriott Belfast", "tier": "Arena Adjacent", "est_gbp": 112, "highlight": "Riverside dock views, 6 mins walk across footbridge to SSE Arena"}

        ]

    }
,
    "Tampere": {
        "district": "Kyttälä / Ratina",
        "vibe": "Ice hockey capital of Finland, world-class saunas, walking distance to Nokia Arena.",
        "booking_search_city": "Tampere, Finland",
        "options": [
                {
                        "name": "Dream Hostel & Hotel Tampere",
                        "tier": "Budget / Design Hostel",
                        "est_gbp": 35,
                        "highlight": "Award-winning Finnish design hostel, 8m walk to Nokia Arena"
                },
                {
                        "name": "Holiday Club Tampereen Kehräämö",
                        "tier": "Standard Lakeside",
                        "est_gbp": 82,
                        "highlight": "Lakeside spa, saunas, and 12m tram to rink"
                },
                {
                        "name": "Lapland Hotels Arena",
                        "tier": "Inside Arena",
                        "est_gbp": 145,
                        "highlight": "Built directly inside Nokia Arena! Private in-room saunas & arena views"
                }
        ]
},
    "Helsinki": {
        "district": "Töölö / Kallio",
        "vibe": "Nordis rink neighborhood, legendary rock clubs, waterfront saunas.",
        "booking_search_city": "Helsinki, Finland",
        "options": [
                {
                        "name": "Cheapsleep Hostel Helsinki",
                        "tier": "Budget / Hostel",
                        "est_gbp": 32,
                        "highlight": "Clean modern hostel in bohemian Kallio, direct tram to Nordis"
                },
                {
                        "name": "Scandic Park Helsinki",
                        "tier": "Standard City",
                        "est_gbp": 85,
                        "highlight": "Right by Töölö Bay park, 8m walk to Helsingin Jäähalli"
                },
                {
                        "name": "Crowne Plaza Helsinki Hesperia",
                        "tier": "Premium",
                        "est_gbp": 125,
                        "highlight": "Luxury wellness centre, right opposite the ice arena"
                }
        ]
},
    "Lausanne": {
        "district": "Flon / Malley",
        "vibe": "Swiss lake panoramas, metro directly to Vaudoise Aréna.",
        "booking_search_city": "Lausanne, Switzerland",
        "options": [
                {
                        "name": "Lausanne Guesthouse & Backpacker",
                        "tier": "Budget / Guesthouse",
                        "est_gbp": 45,
                        "highlight": "Cosy rooms near main station, includes free city transit pass"
                },
                {
                        "name": "ibis Lausanne Centre",
                        "tier": "Standard City",
                        "est_gbp": 92,
                        "highlight": "Modern rooms in town centre, 10m metro to Vaudoise Aréna"
                },
                {
                        "name": "Hôtel Beau-Séjour Lausanne",
                        "tier": "Lake View Boutique",
                        "est_gbp": 155,
                        "highlight": "Panoramic views of Lake Geneva and the snow-capped Alps"
                }
        ]
},
    "Davos": {
        "district": "Davos Platz / Davos Dorf",
        "vibe": "Alpine winter wonderland, Spengler Cup atmosphere, ski slopes and fondue chalets.",
        "booking_search_city": "Davos, Switzerland",
        "options": [
                {
                        "name": "Youthpalace Davos",
                        "tier": "Alpine Budget",
                        "est_gbp": 48,
                        "highlight": "Panoramic sun terrace over Davos, 10m bus to Eisstadion"
                },
                {
                        "name": "Hotel Ochsen Davos Platz",
                        "tier": "Traditional Chalet",
                        "est_gbp": 115,
                        "highlight": "Historic Swiss hotel with fondue stübli, 5m from Vaillant Arena"
                },
                {
                        "name": "Hard Rock Hotel Davos",
                        "tier": "Rock & Wellness",
                        "est_gbp": 185,
                        "highlight": "Luxury alpine spa, rock memorabilia, 400m from stadium gates"
                }
        ]
},
    "Dusseldorf": {
        "district": "Altstadt / Rath",
        "vibe": "'Longest bar in the world' in Altstadt, direct tram 701 straight to PSD Bank Dome.",
        "booking_search_city": "Düsseldorf, Germany",
        "options": [
                {
                        "name": "Backpackers Dusseldorf",
                        "tier": "Budget / Hostel",
                        "est_gbp": 32,
                        "highlight": "Friendly social hostel in Friedrichstadt, easy tram access"
                },
                {
                        "name": "me and all hotel düsseldorf",
                        "tier": "Boutique / Little Tokyo",
                        "est_gbp": 78,
                        "highlight": "Craft ramen, rooftop bar, direct transit to rink and Altstadt"
                },
                {
                        "name": "B&B Hotel Düsseldorf-Nord",
                        "tier": "Arena Adjacent",
                        "est_gbp": 65,
                        "highlight": "Short walk to PSD Bank Dome, clean soundproof rooms"
                }
        ]
},
    "Pardubice": {
        "district": "Centrum / Zelené Předměstí",
        "vibe": "Czech hockey capital, Pernštejn Castle, famous gingerbread, 10m walk to Enteria arena.",
        "booking_search_city": "Pardubice, Czech Republic",
        "options": [
                {
                        "name": "Penzion Birdie Pardubice",
                        "tier": "Budget / Guesthouse",
                        "est_gbp": 28,
                        "highlight": "Cosy guesthouse in historic centre, brewery on site"
                },
                {
                        "name": "Hotel Euro Pardubice",
                        "tier": "Standard City",
                        "est_gbp": 52,
                        "highlight": "4-star comfort, excellent Czech restaurant, 800m from rink"
                },
                {
                        "name": "Hotel Arnošt Garni",
                        "tier": "Budget Friendly",
                        "est_gbp": 35,
                        "highlight": "Affordable quiet rooms, walking distance to stadium and train station"
                }
        ]
},
    "Brno": {
        "district": "Staré Brno / Štýřice",
        "vibe": "Young university city, Starobrno brewery, walk across the river to Winning Group Arena.",
        "booking_search_city": "Brno, Czech Republic",
        "options": [
                {
                        "name": "Hostel Mitte",
                        "tier": "Historic Budget",
                        "est_gbp": 26,
                        "highlight": "Charming design hostel in 17th-century townhouse in Old Town"
                },
                {
                        "name": "Grandhotel Brno",
                        "tier": "Standard Heritage",
                        "est_gbp": 62,
                        "highlight": "Opposite Brno main train station, direct tram to hockey rink"
                },
                {
                        "name": "Barceló Brno Palace",
                        "tier": "Luxury Landmark",
                        "est_gbp": 110,
                        "highlight": "Neoclassical 5-star landmark in historical city centre"
                }
        ]
},
    "Klagenfurt": {
        "district": "Innere Stadt / St. Martin",
        "vibe": "Austrian Alps, Wörthersee lake, walking distance to Heidi Horten-Arena.",
        "booking_search_city": "Klagenfurt, Austria",
        "options": [
                {
                        "name": "Jugend- und Familiengästehaus Klagenfurt",
                        "tier": "Budget",
                        "est_gbp": 34,
                        "highlight": "10m walk to rink, clean rooms and hearty Austrian breakfast"
                },
                {
                        "name": "Hotel Sandwirth",
                        "tier": "Standard Heritage",
                        "est_gbp": 85,
                        "highlight": "Historic 4-star in town centre with top-rated café"
                },
                {
                        "name": "Seepark Wörthersee Resort",
                        "tier": "Lakeside Spa",
                        "est_gbp": 130,
                        "highlight": "On the shores of Lake Wörthersee with indoor heated lagoon pool"
                }
        ]
},
    "Ostrava": {
        "district": "Vítkovice / Moravská Ostrava",
        "vibe": "Industrial heritage capital, Bolt Tower, 5m walk to Ostravar Aréna.",
        "booking_search_city": "Ostrava, Czech Republic",
        "options": [
                {
                        "name": "Hostel Moravia Ostrava",
                        "tier": "Budget",
                        "est_gbp": 24,
                        "highlight": "Affordable groundhopper base, 10m tram to arena"
                },
                {
                        "name": "Clarion Congress Hotel Ostrava",
                        "tier": "Arena Adjacent",
                        "est_gbp": 58,
                        "highlight": "Located directly next to Ostravar Aréna! Indoor pool and wellness"
                },
                {
                        "name": "Imperial Hotel Ostrava",
                        "tier": "Historic City",
                        "est_gbp": 72,
                        "highlight": "Prestigious downtown hotel on Stodolní street bar quarter"
                }
        ]
},
    "Rouen": {
        "district": "Rive Droite / Île Lacroix",
        "vibe": "Medieval Norman timber houses, Monet's cathedral, island ice rink in the Seine.",
        "booking_search_city": "Rouen, France",
        "options": [
                {
                        "name": "Shared House Rouen Centre",
                        "tier": "Budget",
                        "est_gbp": 30,
                        "highlight": "Historic Norman house 15m walk across Seine bridge to rink"
                },
                {
                        "name": "ibis Rouen Centre Rive Droite",
                        "tier": "Standard City",
                        "est_gbp": 68,
                        "highlight": "Modern rooms in city centre, easy walk to island ice rink"
                },
                {
                        "name": "Hôtel de Bourgtheroulde",
                        "tier": "5-Star Historic Spa",
                        "est_gbp": 160,
                        "highlight": "15th-century Renaissance palace with subterranean indoor pool"
                }
        ]
}
}







JERSEY_SAFETY_GUIDE = {

    "green": {

        "badge": "🟢 Neutral & Away Friendly",

        "short": "🟢 Wear Any Jersey",

        "color": "#22c55e",

        "bg": "rgba(34, 197, 94, 0.15)",

        "guidance": "Very relaxed and welcoming. Feel free to wear any NHL, UK EIHL, or European club jersey. Family and casual fan friendly concourses."

    },

    "yellow": {

        "badge": "🟡 Passionate Home Terrace",

        "short": "🟡 Home / Neutral Only",

        "color": "#eab308",

        "bg": "rgba(234, 179, 8, 0.15)",

        "guidance": "Loud, bouncing fan curve. Wear home colors or neutral street clothes (black/jeans). Never wear away team colors in home standing blocks. Don't film ultras capos."

    },

    "red": {

        "badge": "🔴 Ultras Curva (Strict)",

        "short": "🔴 Ultras Terrace (Strict)",

        "color": "#ef4444",

        "bg": "rgba(239, 68, 68, 0.15)",

        "guidance": "Intense Ultras presence with strict codes. Away jerseys strictly forbidden on home terraces; away supporters strictly segregated into the caged away block. Wear plain black/neutral clothes only."

    }

}



CITY_GIGS_AND_EVENTS = {

    "Berlin": {

        "venues": [

            {"name": "SO36 (Kreuzberg)", "vibe": "Legendary punk, rock & alternative live club on Oranienstraße."},

            {"name": "Astra Kulturhaus (Friedrichshain)", "vibe": "Indie/rock concert hall right inside RAW-Gelände (5m walk from Uber Arena!)."},

            {"name": "Columbiahalle (Tempelhof)", "vibe": "Iconic former US military concert venue for top touring bands."}

        ],

        "city_event": "Winter Market at RAW-Gelände (Historical artisan food, fire pits & craft beers, 300m from rink).",

        "culture_tag": "Rock & Electronic Nightlife Capital"

    },

    "Prague": {

        "venues": [

            {"name": "Lucerna Music Bar (Wenceslas Sq)", "vibe": "Historic circular underground venue with 80s/90s rock nights and live acts."},

            {"name": "MeetFactory (Smíchov)", "vibe": "Industrial warehouse live music & indie art space founded by David Černý."},

            {"name": "Cross Club (Holešovice)", "vibe": "Steampunk multi-level club with live electronic and alternative sets."}

        ],

        "city_event": "Prague Old Town Winter Wonderland & Staroměstské Náměstí food stalls.",

        "culture_tag": "Bohemian Microbreweries & Underground Bars"

    },

    "Cologne": {

        "venues": [

            {"name": "Live Music Hall (Ehrenfeld)", "vibe": "Major live rock, punk, and indie gig venue in Cologne's creative quarter."},

            {"name": "Sonic Ballroom (Ehrenfeld)", "vibe": "Raw cult punk-rock tavern with live underground touring bands and draft Kölsch."},

            {"name": "Gebäude 9 (Deutz)", "vibe": "Alternative cultural hall right on the Deutz side of the Rhine."}

        ],

        "city_event": "Kölner Karneval Season (Full costume street parties & arena celebrations).",

        "culture_tag": "Kölsch Brewery Halls & Karneval Culture"

    },

    "Munich": {

        "venues": [

            {"name": "Backstage München (Hirschgarten)", "vibe": "Massive 3-hall rock/metal concert hub with sprawling year-round beer garden."},

            {"name": "Muffathalle (Haidhausen)", "vibe": "Converted historic hydro plant hosting top indie/electronic gigs beside the Isar."},

            {"name": "Zenith (Freimann)", "vibe": "Industrial steel-framed concert hall for arena-scale tours."}

        ],

        "city_event": "Munich Starkbierzeit / Winter Brewery Taprooms (Strong beer tasting in historic cellars).",

        "culture_tag": "Bavarian Beer Hall Heritage"

    },

    "Mannheim": {

        "venues": [

            {"name": "Capitol Mannheim", "vibe": "Stunning 1920s Art Deco cinema converted into an intimate concert venue."},

            {"name": "Alte Feuerwache", "vibe": "Historic fire station hosting indie, jazz, and underground European tours."},

            {"name": "7er Club Mannheim", "vibe": "Open-air and indoor heavy rock/metal live bar."}

        ],

        "city_event": "Kurpfalz Winter Biergarten & Wasserturm Christmas Market.",

        "culture_tag": "Rhine-Neckar Music Scene"

    },

    "Zurich": {

        "venues": [

            {"name": "Plaza Klub (Kreis 4)", "vibe": "Hip live club & indie venue on Badenerstrasse."},

            {"name": "Rote Fabrik (Wollishofen)", "vibe": "Historic lakefront alternative cultural factory with live international bands."},

            {"name": "Dynamo Zurich", "vibe": "Riverfront youth and cultural center hosting punk/indie/electronic tours."}

        ],

        "city_event": "Frau Gerolds Garten Winter Domes (Fondue tents & craft bars at Hardbrücke).",

        "culture_tag": "Alpine Lake & Swiss Urban Culture"

    },

    "Gothenburg": {

        "venues": [

            {"name": "Pustervik (Järntorget)", "vibe": "Gothenburg's undisputed home of live rock, indie, and Americana music."},

            {"name": "Valand (Avenyn)", "vibe": "Historic nightclub and concert hall on the main boulevard."},

            {"name": "The Abyss (Andra Långgatan)", "vibe": "Authentic heavy metal & craft beer bar on Gothenburg's famous bar street."}

        ],

        "city_event": "Liseberg Winter Illuminations (Scandinavia's biggest theme park winter lights, directly opposite arena!).",

        "culture_tag": "Nordic Craft Beer & Rock Scene"

    },

    "Vienna": {

        "venues": [

            {"name": "Arena Wien (Erdberg)", "vibe": "Legendary squatted slaughterhouse turned into Austria's top alternative gig hub."},

            {"name": "Flex (Donaukanal)", "vibe": "World-famous sound system underground club right on the Danube canal."},

            {"name": "WUK (Alsergrund)", "vibe": "Sprawling brick-factory arts & concert space."}

        ],

        "city_event": "Vienna Rathausplatz Winter Ice Dream & Coffee House Culture.",

        "culture_tag": "Classic Coffeehouses & Underground Venues"

    },

    "Belfast": {

        "venues": [

            {"name": "The Limelight (Ormeau Ave)", "vibe": "Historic live music venue where Oasis played famously; top rock/indie tours."},

            {"name": "The Empire Music Hall (Botanic)", "vibe": "Converted Victorian church with live music and stand-up comedy."},

            {"name": "The Duke of York (Cathedral Quarter)", "vibe": "Legendary cobbled alleyway pub with live trad music and Irish whiskey."}

        ],

        "city_event": "Cathedral Quarter Trad Sessions & St George's Weekend Market.",

        "culture_tag": "Traditional Irish Pubs & Live Music"

    }
,
    "Tampere": {
        "venues": [
                {
                        "name": "Tullikamari / Pakkahuone",
                        "vibe": "Iconic former customs hall right by the station hosting rock & metal."
                },
                {
                        "name": "Tavara-asema",
                        "vibe": "Award-winning refurbished 1907 freight station live music palace."
                },
                {
                        "name": "Yo-talo",
                        "vibe": "Legendary Finnish indie, punk and student rock club since 1968."
                }
        ],
        "city_event": "Sauna & Ice Swimming at Saunaravintola Kuuma or Rajaportti (Finland's oldest working public sauna, 1906).",
        "culture_tag": "World Sauna Capital & Finnish Hockey Heartland"
},
    "Helsinki": {
        "venues": [
                {
                        "name": "Tavastia Club",
                        "vibe": "The CBGB of Nordic rock — the most legendary rock club in Northern Europe."
                },
                {
                        "name": "Kuudes Linja",
                        "vibe": "Kallio district underground indie, electronic and alternative bunker."
                },
                {
                        "name": "Kaapelitehdas (Cable Factory)",
                        "vibe": "Massive cultural powerhouse hosting arena-scale international tours."
                }
        ],
        "city_event": "Allas Sea Pool heated outdoor swimming next to Market Square & Löyly design smoke sauna.",
        "culture_tag": "Heavy Metal & Nordic Waterfront"
},
    "Lausanne": {
        "venues": [
                {
                        "name": "Les Docks",
                        "vibe": "Premier Swiss live music hall hosting international rock and indie tours."
                },
                {
                        "name": "Le Romandie",
                        "vibe": "Cult underground rock club built into the stone arches of Grand-Pont."
                }
        ],
        "city_event": "Bô Noël Lausanne Christmas Market with heated fondue igloos & panoramic alpine views.",
        "culture_tag": "Swiss Alpine Elegance & Lake Panoramas"
},
    "Davos": {
        "venues": [
                {
                        "name": "Pinte Club Davos",
                        "vibe": "Late-night après-hockey rock cellar with beer on tap and rock DJs."
                },
                {
                        "name": "Bolgen Plaza",
                        "vibe": "World-famous outdoor snow-side après-ski stage at the foot of Jakobshorn."
                }
        ],
        "city_event": "Spengler Cup Fan Village (open-air giant fondue pots, brass bands & outdoor winter ice bars).",
        "culture_tag": "Spengler Cup Magic & Alpine Winter Wonderland"
},
    "Dusseldorf": {
        "venues": [
                {
                        "name": "Zakk",
                        "vibe": "Socio-cultural indie institution hosting rock, punk and alternative gigs."
                },
                {
                        "name": "Pitcher",
                        "vibe": "The undisputed Rock'n'Roll headquarters of North Rhine-Westphalia with craft beer."
                },
                {
                        "name": "Tube Club (Altstadt)",
                        "vibe": "Subterranean punk and rock bar in the heart of the Old Town."
                }
        ],
        "city_event": "Traditional Altbier brewery crawl (Uerige, Brauerei Schumacher, Füchschen) & Carnival street parties.",
        "culture_tag": "The Longest Bar in the World & Altbier Culture"
},
    "Pardubice": {
        "venues": [
                {
                        "name": "Žlutý Pes (Yellow Dog)",
                        "vibe": "Cult Czech rock temple since 1990 — legendary stage for top Czech bands."
                },
                {
                        "name": "Divadlo 29",
                        "vibe": "Alternative club for acoustic music, jazz and independent arts."
                }
        ],
        "city_event": "Pardubice Gingerbread (Perník) artisan workshops & Pivovar Pernštejn brewery cellars.",
        "culture_tag": "The Beating Heart of Czech Hockey & Breweries"
},
    "Brno": {
        "venues": [
                {
                        "name": "Fléda Club",
                        "vibe": "Czech Republic's premier club for international indie, post-punk and electronic."
                },
                {
                        "name": "Melodka",
                        "vibe": "Raw rock and metal basement with affordable Moravian craft beer."
                }
        ],
        "city_event": "Brno Underground Labyrinth tours & Petrov Cathedral fortress panoramas.",
        "culture_tag": "Moravian Beer Capital & Youthful Nightlife"
},
    "Klagenfurt": {
        "venues": [
                {
                        "name": "Stereo Club",
                        "vibe": "Underground live venue for indie rock and Austrian alternative bands."
                },
                {
                        "name": "Volxhaus",
                        "vibe": "Historic community live concert hall for rock and punk tours."
                }
        ],
        "city_event": "Traditional Carinthian Kasnudeln tasting & Lake Wörthersee winter boat tours.",
        "culture_tag": "Austrian Alpine Derbies & Carinthian Lakes"
},
    "Ostrava": {
        "venues": [
                {
                        "name": "Barrák Music Club",
                        "vibe": "Hard-hitting rock and metal club right in the heart of industrial Ostrava."
                },
                {
                        "name": "Gong Auditorium (Dolní Vítkovice)",
                        "vibe": "World-famous converted industrial gas holder concert hall."
                }
        ],
        "city_event": "Dolní Vítkovice industrial blast furnace skywalk & Bolt Tower panoramic café.",
        "culture_tag": "Industrial Heavy Metal Heritage & Blast Furnaces"
},
    "Rouen": {
        "venues": [
                {
                        "name": "Le 106",
                        "vibe": "Iconic riverside warehouse concert hall on the Seine hosting top French & UK indie rock."
                },
                {
                        "name": "L'Abri-Cotier",
                        "vibe": "Historic timbered pub with regular acoustic folk and rock sessions."
                }
        ],
        "city_event": "Joan of Arc historic walking tour, Rouen Cathedral light illuminations & Norman cider tastings.",
        "culture_tag": "Medieval Norman History & Island Rinks"
}
}





class PricingEngine:

    def __init__(self):

        self.config = self.load_config()

        self.cache = self.load_cache()

        self.watchlist = self.load_watchlist()

        self.alerts = self.load_alerts()

        try:
            from core.flight_api_client import FlightApiClient
            self.flight_api_client = FlightApiClient(self.config)
        except Exception:
            self.flight_api_client = None

        try:
            from core.hotel_api_client import HotelApiClient
            self.hotel_api_client = HotelApiClient(self.config)
        except Exception:
            self.hotel_api_client = None



    def load_config(self):

        if not os.path.exists(CONFIG_PATH):

            with open(CONFIG_PATH, "w", encoding="utf-8") as f:

                json.dump(DEFAULT_CONFIG, f, indent=2)

            return dict(DEFAULT_CONFIG)

        try:

            with open(CONFIG_PATH, "r", encoding="utf-8") as f:

                data = json.load(f)

                merged = dict(DEFAULT_CONFIG)

                merged.update(data)

                return merged

        except Exception:

            return dict(DEFAULT_CONFIG)



    def save_config(self):

        try:

            with open(CONFIG_PATH, "w", encoding="utf-8") as f:

                json.dump(self.config, f, indent=2)

            if hasattr(self, "flight_api_client") and self.flight_api_client:
                self.flight_api_client.update_config(self.config)
            if hasattr(self, "hotel_api_client") and self.hotel_api_client:
                self.hotel_api_client.update_config(self.config)

        except Exception as e:

            print("Error saving config:", e)

    def test_flight_api_connection(self):
        """Tests live flight API connection (Amadeus / SearchApi / SerpApi)."""
        if hasattr(self, "flight_api_client") and self.flight_api_client:
            return self.flight_api_client.test_connection()
        return False, "Flight API client not initialized"

    def get_flight_api_provider_name(self):
        """Returns the active configured flight API service name."""
        if hasattr(self, "flight_api_client") and self.flight_api_client:
            return self.flight_api_client.get_configured_provider_name()
        return "None (Baselines Only)"

    def test_hotel_api_connection(self):
        """Tests live accommodation API connection (Booking.com RapidAPI)."""
        if hasattr(self, "hotel_api_client") and self.hotel_api_client:
            return self.hotel_api_client.test_connection()
        return False, "Hotel API client not initialized"

    def get_hotel_api_provider_name(self):
        """Returns the active configured accommodation service name."""
        if hasattr(self, "hotel_api_client") and self.hotel_api_client:
            return self.hotel_api_client.get_configured_provider_name()
        return "None (Curated Baselines)"



    def load_cache(self):

        if os.path.exists(CACHE_PATH):

            try:

                with open(CACHE_PATH, "r", encoding="utf-8") as f:

                    return json.load(f)

            except Exception:

                return {}

        return {}



    def save_cache(self):
        if not hasattr(self, "_cache_lock"):
            self._cache_lock = threading.Lock()
        with self._cache_lock:
            try:
                temp_path = CACHE_PATH + ".tmp"
                with open(temp_path, "w", encoding="utf-8") as f:
                    json.dump(self.cache, f, indent=2)
                os.replace(temp_path, CACHE_PATH)
            except Exception as e:
                try:
                    with open(CACHE_PATH, "w", encoding="utf-8") as f:
                        json.dump(self.cache, f, indent=2)
                except Exception:
                    pass



    def is_cache_entry_fresh(self, entry, ttl_hours=24):
        """Checks if a cache entry exists, has valid price data, and is younger than ttl_hours."""
        if not isinstance(entry, dict) or "price_gbp" not in entry:
            return False
        updated_str = entry.get("updated_at")
        if not updated_str:
            return False
        try:
            from datetime import datetime, timedelta
            updated_dt = datetime.fromisoformat(updated_str)
            if updated_dt.tzinfo is not None:
                updated_dt = updated_dt.replace(tzinfo=None)
            return (datetime.now() - updated_dt) < timedelta(hours=ttl_hours)
        except Exception:
            return False

    def load_watchlist(self):

        if os.path.exists(WATCHLIST_PATH):

            try:

                with open(WATCHLIST_PATH, "r", encoding="utf-8") as f:

                    return json.load(f)

            except Exception:

                return {"watched_ids": [], "target_prices": {}}

        return {"watched_ids": [], "target_prices": {}}



    def save_watchlist(self):

        try:

            with open(WATCHLIST_PATH, "w", encoding="utf-8") as f:

                json.dump(self.watchlist, f, indent=2)

        except Exception as e:

            print("Watchlist save error:", e)

    # -------------------------------------------------------------
    # Price Alert Planner Core Methods
    # -------------------------------------------------------------
    def load_alerts(self):
        """Loads user price alerts from price_alerts.json or initialises rich defaults."""
        if os.path.exists(ALERTS_PATH):
            try:
                with open(ALERTS_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list) and len(data) > 0:
                        return data
            except Exception:
                pass
        starter = [dict(a) for a in DEFAULT_STARTER_ALERTS]
        self.alerts = starter
        self.save_alerts()
        return starter

    def save_alerts(self):
        """Persists current alerts to price_alerts.json."""
        try:
            with open(ALERTS_PATH, "w", encoding="utf-8") as f:
                json.dump(self.alerts, f, indent=2)
        except Exception as e:
            print("Alerts save error:", e)

    def add_alert(self, alert_data):
        """Adds a new price alert and persists to storage."""
        import uuid
        if "id" not in alert_data or not alert_data["id"]:
            mode_prefix = "fl" if alert_data.get("mode") == "flight" else "tr"
            orig = str(alert_data.get("origin", "hub")).lower()[:3]
            dest = str(alert_data.get("destination", "dst")).lower()[:3]
            alert_data["id"] = f"alert_{mode_prefix}_{orig}_{dest}_{uuid.uuid4().hex[:6]}"
        if "created_at" not in alert_data:
            alert_data["created_at"] = datetime.now().isoformat()
        if "last_checked" not in alert_data:
            alert_data["last_checked"] = datetime.now().isoformat()
        if "price_history" not in alert_data or not alert_data["price_history"]:
            curr = alert_data.get("current_price", 100)
            today_str = datetime.now().strftime("%Y-%m-%d")
            alert_data["price_history"] = [{"date": today_str, "price": curr}]
        alert_data["is_triggered"] = alert_data.get("current_price", 999) <= alert_data.get("target_price", 0)
        self.alerts.append(alert_data)
        self.save_alerts()
        return alert_data

    def update_alert(self, alert_id, updates):
        """Updates fields of an existing alert."""
        for alt in self.alerts:
            if alt.get("id") == alert_id:
                alt.update(updates)
                alt["is_triggered"] = alt.get("current_price", 999) <= alt.get("target_price", 0)
                self.save_alerts()
                return alt
        return None

    def delete_alert(self, alert_id):
        """Deletes an alert by ID."""
        self.alerts = [alt for alt in self.alerts if alt.get("id") != alert_id]
        self.save_alerts()
        return True

    def get_alert_by_id(self, alert_id):
        """Returns single alert dict matching ID."""
        for alt in self.alerts:
            if alt.get("id") == alert_id:
                return alt
        return None

    def record_price_point(self, alert_id, price, update_fields=None):
        """Records a user-verified live price point for an alert, updates telemetry & cache."""
        alt = self.get_alert_by_id(alert_id)
        if not alt:
            return None

        p_val = int(price)
        alt["current_price"] = p_val
        alt["is_triggered"] = (p_val <= alt.get("target_price", 0))
        alt["is_live"] = True
        alt["last_checked"] = datetime.now().isoformat()
        alt["updated_at"] = datetime.now().isoformat()
        alt["source"] = f"User Sync @ {datetime.now().strftime('%H:%M')}"

        if update_fields and isinstance(update_fields, dict):
            alt.update(update_fields)

        today_str = datetime.now().strftime("%Y-%m-%d")
        history = alt.get("price_history", [])
        if not history or history[-1].get("date") != today_str:
            history.append({"date": today_str, "price": p_val, "timestamp": datetime.now().isoformat()})
        else:
            history[-1]["price"] = p_val
            history[-1]["timestamp"] = datetime.now().isoformat()
        alt["price_history"] = history
        self.save_alerts()

        # Also update route in prices_cache.json if origin and destination match
        orig = alt.get("origin")
        dest = alt.get("destination")
        s_date = alt.get("date")
        r_date = alt.get("return_date")
        if orig and dest and s_date and r_date:
            cache_key = f"{orig}_{dest}_{dest}_{s_date}_{r_date}"
            entry = self.cache.get(cache_key, {})
            entry["price_gbp"] = p_val
            entry["out_price"] = int(round(p_val * 0.48))
            entry["ret_price"] = p_val - entry["out_price"]
            entry["is_live"] = True
            entry["source"] = f"User Verified Live Fare ({orig} ➔ {dest} @ £{p_val})"
            entry["updated_at"] = datetime.now().isoformat()
            self.cache[cache_key] = entry
            self.save_cache()

        return alt

    def check_alert_price(self, alert_id, force=True):
        """Refreshes live price for alert, appends to price history, and updates trigger state."""
        alt = self.get_alert_by_id(alert_id)
        if not alt:
            return None
        today_str = datetime.now().strftime("%Y-%m-%d")
        new_price = alt.get("current_price", 100)

        if alt.get("mode") == "flight":
            orig = alt.get("origin")
            dest = alt.get("destination")
            s_date = alt.get("date")
            r_date = alt.get("return_date")
            try:
                # 1. Primary Priority: Official Live Flight API (Amadeus GDS / SerpApi)
                api_matched = False
                if hasattr(self, "flight_api_client") and self.flight_api_client and self.flight_api_client.is_configured():
                    curr_code = self.config.get("currency", "GBP")
                    api_res = self.flight_api_client.fetch_live_flight_price(orig, dest, s_date, r_date, currency=curr_code)
                    if api_res and api_res.get("price_gbp"):
                        new_price = int(api_res["price_gbp"])
                        if "airlines" in api_res:
                            alt["operator"] = api_res["airlines"]
                        alt["is_api"] = True
                        alt["is_live"] = True
                        alt["source"] = api_res.get("source", "Live Flight API")
                        api_matched = True

                # 2. Fallback: Cached route telemetry or scraper
                if not api_matched:
                    if r_date:
                        live = self.fetch_live_route_price(orig, dest, s_date, r_date, force=force, allow_api=True)
                        if live and "price_gbp" in live:
                            new_price = int(live["price_gbp"])
                            if "airlines" in live:
                                alt["operator"] = live["airlines"]
                            alt["is_api"] = live.get("is_api", False)
                            alt["is_live"] = live.get("is_live", True)
                            if "source" in live:
                                alt["source"] = live["source"]
                    else:
                        live_leg = self.fetch_live_leg_google_flights(orig, dest, s_date)
                        if live_leg and "price" in live_leg:
                            new_price = int(live_leg["price"])
                            if "airline" in live_leg:
                                alt["operator"] = live_leg["airline"]
                            alt["is_api"] = False
                            alt["is_live"] = True
                            alt["source"] = "Google Flights Scraped"

                # Update protobuf exact booking URL if available
                if r_date:
                    urls = self.build_flight_portal_urls(orig, dest, dest, s_date, r_date)
                    if urls.get("google"):
                        alt["booking_url"] = urls["google"]
            except Exception:
                pass

        alt["current_price"] = new_price
        alt["is_triggered"] = (new_price <= alt.get("target_price", 0))
        alt["last_checked"] = datetime.now().isoformat()

        history = alt.get("price_history", [])
        if not history or history[-1].get("date") != today_str:
            history.append({"date": today_str, "price": new_price})
        else:
            history[-1]["price"] = new_price
        alt["price_history"] = history
        self.save_alerts()
        return alt

    def simulate_price_drop(self, alert_id, drop_amount=None):
        """Simulates a fare drop to trigger the alert and test alerts/booking flow."""
        alt = self.get_alert_by_id(alert_id)
        if not alt:
            return None
        target = alt.get("target_price", 50)
        if drop_amount is not None:
            new_price = max(15, alt.get("current_price", 100) - drop_amount)
        else:
            new_price = int(round(target * 0.88))
            if new_price >= target:
                new_price = max(15, target - 10)

        alt["current_price"] = new_price
        alt["is_triggered"] = True
        today_str = datetime.now().strftime("%Y-%m-%d")
        alt["last_checked"] = datetime.now().isoformat()
        history = alt.get("price_history", [])
        history.append({"date": today_str, "price": new_price})
        alt["price_history"] = history
        self.save_alerts()
        return alt

    def get_active_alerts_count(self):
        return len(self.alerts)

    def get_triggered_alerts_count(self):
        return sum(1 for a in self.alerts if a.get("is_triggered"))




    def is_football_stacker_enabled(self):
        return bool(self.config.get("show_football_stacker", True))

    def is_basketball_stacker_enabled(self):

        return bool(self.config.get("show_football_stacker", True))



    def is_gigs_enabled(self):

        return bool(self.config.get("show_gigs_and_events", True))



    def is_jersey_safety_enabled(self):

        return bool(self.config.get("show_jersey_safety", True))



    def is_accommodation_enabled(self):

        return bool(self.config.get("show_accommodation", True))



    def is_watched(self, trip_id):

        return trip_id in self.watchlist.get("watched_ids", [])



    def toggle_watchlist(self, trip_id):

        ids = self.watchlist.setdefault("watched_ids", [])

        if trip_id in ids:

            ids.remove(trip_id)

            status = False

        else:

            ids.append(trip_id)

            status = True

        self.save_watchlist()

        return status



    def convert_currency(self, amount_gbp, target_curr=None):
        if amount_gbp is None:
            return None, "£"

        target = target_curr or self.config.get("currency", "GBP")

        info = CURRENCIES.get(target, CURRENCIES["GBP"])

        converted = amount_gbp * info["rate"]

        return converted, info["symbol"]



    def format_money(self, amount_gbp, target_curr=None):
        if amount_gbp is None:
            return "Unquoted"

        val, sym = self.convert_currency(amount_gbp, target_curr)
        if val is None:
            return "Unquoted"

        if sym in ["£", "$", "€"]:

            return f"{sym}{val:.0f}"

        return f"{val:.0f} {sym}"



    def build_exact_google_flights_url(self, frm, to, date_str):
        """Builds an exact GBP Google Flights protobuf URL (`tfs=`). Prioritizes non-stop if operating."""
        curr = self.config.get("currency", "GBP")
        if HAS_FAST_FLIGHTS:
            try:
                q = create_query(
                    flights=[FlightQuery(date=date_str, from_airport=frm, to_airport=to)],
                    trip="one-way",
                    currency=curr,
                    passengers=Passengers(adults=1)
                )
                params = q.params()
                params["hl"] = "en-GB"
                return "https://www.google.com/travel/flights?" + urlencode(params)
            except Exception:
                pass
        return f"https://www.google.com/travel/flights?q=flights%20from%20{frm}%20to%20{to}%20on%20{date_str}%20{curr}"





    def build_hotel_portal_urls(self, city, start_date, end_date):

        """Generates pre-filled search URLs for major accommodation portals (Booking.com, Google Hotels, Kayak Hotels)."""

        clean_city = str(city).split(",")[0].split("/")[0].strip()

        encoded_city = requests.utils.quote(clean_city)

        booking_url = f"https://www.booking.com/searchresults.html?ss={encoded_city}&checkin={start_date}&checkout={end_date}&group_adults=1&no_rooms=1"

        google_hotels_url = f"https://www.google.com/travel/hotels/{encoded_city}?dates={start_date}%2C{end_date}"

        kayak_hotels_url = f"https://www.kayak.co.uk/hotels/{encoded_city}/{start_date}/{end_date}/1adults"

        return {

            "booking": booking_url,

            "google_hotels": google_hotels_url,

            "kayak_hotels": kayak_hotels_url,

            "city": clean_city,

            "checkin": start_date,

            "checkout": end_date

        }



    def get_accommodation_data(self, item, checkin_date=None, checkout_date=None):
        """Returns groundhopper accommodation intel for a trip.
        If RapidAPI Booking.com key is configured, queries live hotel room rates.
        """
        city = item.get("city", "Europe")
        clean_city = city.split(",")[0].split("/")[0].strip()
        c_in = checkin_date or item.get("start_date") or item.get("active_start_date", "2026-11-20")
        c_out = checkout_date or item.get("end_date") or item.get("active_end_date", "2026-11-22")

        if hasattr(self, "hotel_api_client") and self.hotel_api_client and self.hotel_api_client.is_configured():
            try:
                curr_code = self.config.get("currency", "GBP")
                live_res = self.hotel_api_client.fetch_live_hotels(clean_city, c_in, c_out, currency=curr_code)
                if live_res and live_res.get("hotels"):
                    options = []
                    for h in live_res["hotels"]:
                        options.append({
                            "name": h["name"],
                            "tier": h.get("tier", "Live Booking.com Matchday"),
                            "est_gbp": h["nightly_gbp"],
                            "total_stay_gbp": h.get("total_stay_gbp"),
                            "highlight": h["highlight"],
                            "booking_url": h["booking_url"],
                            "is_live": True,
                            "review_score": h.get("review_score"),
                            "star_rating": h.get("star_rating")
                        })
                    return {
                        "district": f"Central {clean_city} & Arena Transit Corridor",
                        "vibe": f"Live verified Booking.com inventory for matchday stay.",
                        "booking_search_city": clean_city,
                        "is_live": True,
                        "source": live_res.get("source", "Live Booking.com RapidAPI"),
                        "options": options
                    }
            except Exception:
                pass

        if "accommodation" in item and isinstance(item["accommodation"], dict):
            return item["accommodation"]

        for key, val in CITY_ACCOMMODATIONS.items():
            if key.lower() in city.lower():
                return val

        nightly = int(item.get("hotel_est_gbp", 120) / 2) or 60
        return {
            "district": f"Central {clean_city} / Transit Corridor",
            "vibe": f"Convenient public transit to {item.get('arena', 'the rink')} and lively fan pubs.",
            "booking_search_city": clean_city,
            "is_live": False,
            "source": "Calibrated City Baseline",
            "options": [
                {"name": f"Central {clean_city} Backpacker Hostel", "tier": "Budget / Hostel", "est_gbp": max(26, int(nightly * 0.6)), "highlight": "Vibrant fan atmosphere, budget pod/shared rooms"},
                {"name": f"Motel One / Ibis {clean_city}", "tier": "Standard City", "est_gbp": nightly, "highlight": "Clean, modern, direct transit to rink"},
                {"name": f"{clean_city} Arena Hotel / Comfort", "tier": "Arena Adjacent", "est_gbp": int(nightly * 1.5), "highlight": f"Walking distance or rapid train to {item.get('arena', 'arena')}"}
            ]
        }



    def get_flight_extension_options(self, item):

        """Calculates 4 groundhopper flight schedule extension options:

        1. Standard (base dates, e.g. Fri–Sun • 2N)

        2. Early Flight (departure -1 day, e.g. Thu–Sun • 3N)

        3. Late Return (return +1 day, e.g. Fri–Mon • 3N)

        4. Extended 4-Day Tour (departure -1 day, return +1 day, e.g. Thu–Mon • 4N)

        """

        base_start = item.get("start_date", "2026-11-20")

        base_end = item.get("end_date", "2026-11-22")

        try:

            dt_start = datetime.strptime(base_start, "%Y-%m-%d")

            dt_end = datetime.strptime(base_end, "%Y-%m-%d")

        except Exception:

            dt_start = datetime(2026, 11, 20)

            dt_end = datetime(2026, 11, 22)



        base_nights = max(1, (dt_end - dt_start).days)

        start_day = dt_start.strftime("%a")

        end_day = dt_end.strftime("%a")



        # 1. Standard

        opt_standard = {

            "key": "standard",

            "label": f"Standard ({start_day}–{end_day} • {base_nights}N)",

            "short_label": f"{start_day}–{end_day} ({base_nights}N)",

            "start_date": base_start,

            "end_date": base_end,

            "nights": base_nights,

            "dates_display": f"{dt_start.strftime('%b %d')} – {dt_end.strftime('%b %d, %Y')}",

            "description": "Standard matchday getaway without missing work.",

            "unlocked_game": None,

            "flight_offset_gbp": 0

        }



        # 2. Early Flight (-1 day)

        early_dt_start = dt_start - timedelta(days=1)

        early_nights = base_nights + 1

        early_start_day = early_dt_start.strftime("%a")

        bonus = item.get("weekday_bonus_game") or f"{early_start_day} Night Pre-Game Fan Culture & Craft Breweries"

        opt_early = {

            "key": "early_flight",

            "label": f"Early Flight ({early_start_day}–{end_day} • {early_nights}N)",

            "short_label": f"{early_start_day}–{end_day} ({early_nights}N)",

            "start_date": early_dt_start.strftime("%Y-%m-%d"),

            "end_date": base_end,

            "nights": early_nights,

            "dates_display": f"{early_dt_start.strftime('%b %d')} – {dt_end.strftime('%b %d, %Y')}",

            "description": f"Fly {early_start_day}. Enjoy pre-game atmosphere & catch {early_start_day} hockey.",

            "unlocked_game": bonus,

            "flight_offset_gbp": 0

        }



        # 3. Late Return (+1 day)

        late_dt_end = dt_end + timedelta(days=1)

        late_nights = base_nights + 1

        late_end_day = late_dt_end.strftime("%a")

        opt_late = {

            "key": "late_return",

            "label": f"Late Return ({start_day}–{late_end_day} • {late_nights}N)",

            "short_label": f"{start_day}–{late_end_day} ({late_nights}N)",

            "start_date": base_start,

            "end_date": late_dt_end.strftime("%Y-%m-%d"),

            "nights": late_nights,

            "dates_display": f"{dt_start.strftime('%b %d')} – {late_dt_end.strftime('%b %d, %Y')}",

            "description": f"Fly home {late_end_day}. Avoids Sunday airport rush with cheaper return fares.",

            "unlocked_game": "Sunday Post-Game Celebration & Leisurely Return Flight",

            "flight_offset_gbp": -15

        }



        # 4. Long Weekend / 4-Day Tour

        long_nights = base_nights + 2

        opt_long = {

            "key": "long_weekend",

            "label": f"Extended Tour ({early_start_day}–{late_end_day} • {long_nights}N)",

            "short_label": f"{early_start_day}–{late_end_day} ({long_nights}N)",

            "start_date": early_dt_start.strftime("%Y-%m-%d"),

            "end_date": late_dt_end.strftime("%Y-%m-%d"),

            "nights": long_nights,

            "dates_display": f"{early_dt_start.strftime('%b %d')} – {late_dt_end.strftime('%b %d, %Y')}",

            "description": "Full multi-day groundhopper road trip. Catch both weekend and weekday games!",

            "unlocked_game": bonus,

            "flight_offset_gbp": -10

        }



        return [opt_standard, opt_early, opt_late, opt_long]



    def build_flight_portal_urls(self, origin, out_airport, ret_airport, start_date, end_date, return_dest=None):
        """Generates pre-filled round-trip search URLs for major flight portals (Google Flights, Skyscanner, Kayak, Ryanair, easyJet)."""
        def to_yymmdd(iso_date):
            parts = str(iso_date).split("-")
            if len(parts) == 3:
                return f"{parts[0][2:]}{parts[1]}{parts[2]}"
            return "261201"

        sky_dep = to_yymmdd(start_date)
        sky_ret = to_yymmdd(end_date)
        curr = self.config.get("currency", "GBP")
        ret_ap = ret_airport or out_airport
        ret_dest = return_dest or origin

        # 1. Exact Round-Trip Google Flights Deep Link
        google_url = None
        if HAS_FAST_FLIGHTS:
            try:
                q = create_query(
                    flights=[
                        FlightQuery(date=start_date, from_airport=origin, to_airport=out_airport),
                        FlightQuery(date=end_date, from_airport=ret_ap, to_airport=ret_dest)
                    ],
                    trip="round-trip",
                    currency=curr,
                    passengers=Passengers(adults=1)
                )
                params = q.params()
                params["hl"] = "en-GB"
                google_url = "https://www.google.com/travel/flights?" + urlencode(params)
            except Exception:
                pass

        if not google_url:
            import urllib.parse
            if ret_dest and ret_dest != origin:
                q_text = f"flights from {origin} to {out_airport} on {start_date} and {ret_ap} to {ret_dest} on {end_date}"
            else:
                q_text = f"flights from {origin} to {out_airport} on {start_date} through {end_date}"
            google_url = f"https://www.google.com/travel/flights?q={urllib.parse.quote(q_text)}&curr={curr}&hl=en-GB"

        # 2. Reliable Skyscanner Round-Trip URL with fallback to connecting routes
        skyscanner_url = f"https://www.skyscanner.net/transport/flights/{origin.lower()}/{out_airport.lower()}/{sky_dep}/{sky_ret}/?adultsv2=1&cabinclass=economy&rtn=1&preferdirects=false"

        # 3. Kayak & Momondo URLs
        kayak_url = f"https://www.kayak.co.uk/flights/{origin}-{out_airport}/{start_date}/{end_date}?sort=bestflight_a"
        momondo_url = f"https://www.momondo.co.uk/flight-search/{origin}-{out_airport}/{start_date}/{end_date}?sort=bestflight_a"

        # 4. Airline Directs
        ryanair_url = f"https://www.ryanair.com/gb/en/trip/flights/select?originIata={origin}&destinationIata={out_airport}&tpAdults=1&tpStartDate={start_date}&tpEndDate={end_date}"
        easyjet_url = f"https://www.easyjet.com/en/cheap-flights/{origin.lower()}/{out_airport.lower()}"
        ba_url = f"https://www.britishairways.com/travel/fx/public/en_gb?eId=111011&from={origin}&to={out_airport}&depDate={start_date}&retDate={end_date}"
        klm_url = f"https://www.klm.co.uk/search/offers?origin={origin}&destination={out_airport}&departureDate={start_date}&returnDate={end_date}"
        lh_url = f"https://www.lufthansa.com/gb/en/flight-search?origin={origin}&destination={out_airport}&departureDate={start_date}&returnDate={end_date}"
        cathay_url = f"https://www.cathaypacific.com/cx/en_GB/book-a-trip/flights.html?origin={origin}&dest={out_airport}&depDate={start_date}&retDate={end_date}"
        virgin_url = f"https://www.virginatlantic.com/flight-search/results?origin={origin}&dest={out_airport}&departureDate={start_date}&returnDate={end_date}"
        aircanada_url = f"https://www.aircanada.com/en-gb/flights-from-{origin.lower()}-to-{out_airport.lower()}"
        westjet_url = f"https://www.westjet.com/en-gb/flights"

        return {
            "google": google_url,
            "skyscanner": skyscanner_url,
            "kayak": kayak_url,
            "momondo": momondo_url,
            "ryanair": ryanair_url,
            "easyjet": easyjet_url,
            "ba": ba_url,
            "klm": klm_url,
            "lufthansa": lh_url,
            "cathay": cathay_url,
            "virgin": virgin_url,
            "aircanada": aircanada_url,
            "westjet": westjet_url
        }



    def get_trip_pricing(self, item, origin_override=None, start_date_override=None, end_date_override=None):

        origin = origin_override or self.config.get("origin", "BRS")

        league = item.get("league", "DEL")

        out_airport = item.get("out_airport") or self.extract_airport_code(item.get("flights", ""))

        ret_airport = item.get("ret_airport") or out_airport

        start_date = start_date_override or item.get("active_start_date") or item.get("start_date", "2026-11-20")

        end_date = end_date_override or item.get("active_end_date") or item.get("end_date", "2026-11-22")

        try:

            dt_s = datetime.strptime(start_date, "%Y-%m-%d")

            dt_e = datetime.strptime(end_date, "%Y-%m-%d")

            nights = max(1, (dt_e - dt_s).days)

        except Exception:

            nights = 2



        ticket_info = TICKET_PRICING_GUIDE.get(league, TICKET_PRICING_GUIDE["DEL"])



        cache_key = f"{origin}_{out_airport}_{ret_airport}_{start_date}_{end_date}"
        cached = self.cache.get(cache_key)
        if not cached and origin in ["LHR", "LGW", "STN", "LTN"]:
            cached = self.cache.get(f"LON_{out_airport}_{ret_airport}_{start_date}_{end_date}")



        is_price_drop = False

        price_drop_diff = 0

        historical_low = None



        ORIGIN_HUB_FACTORS = {
            "LON": 0.85,
            "LHR": 0.85,
            "LGW": 0.85,
            "STN": 0.88,
            "LTN": 0.88,
            "MAN": 0.98,
            "LPL": 0.98,
            "BHM": 1.02,
            "BRS": 1.12,
            "EMA": 1.05,
            "EDI": 1.15,
            "GLA": 1.15,
            "LBA": 1.12,
            "BFS": 1.18,
            "NCL": 1.18,
            "CWL": 1.22,
        }

        if isinstance(cached, dict) and "price_gbp" in cached:
            raw_cached_price = cached["price_gbp"]
            flight_price_gbp = raw_cached_price
            source_label = cached.get("source", f"Live Google Flights ({origin} Same-Weekend)")
            live_times = cached.get("flight_time") or item.get("flight_time", "")
            out_url = cached.get("out_url") or self.build_exact_google_flights_url(origin, out_airport, start_date)
            ret_url = cached.get("ret_url") or self.build_exact_google_flights_url(ret_airport, origin, cached.get("actual_ret_date", end_date))
            out_price = cached.get("out_price")
            ret_price = cached.get("ret_price")
            is_live = True
            is_api = cached.get("is_api", False)
            is_fresh = self.is_cache_entry_fresh(cached, ttl_hours=24)

            history = cached.get("price_history", [])
            if len(history) >= 2:
                prev_price = history[-2].get("price", flight_price_gbp)
                if flight_price_gbp < prev_price:
                    is_price_drop = True
                    price_drop_diff = prev_price - flight_price_gbp
            if history:
                historical_low = min(h.get("price", 9999) for h in history)
        else:
            # STRICT ZERO-GUESS MODE: If no live API or webscrape quote exists, do NOT display a guessed baseline price
            flight_price_gbp = None
            total_flight_gbp = None
            source_label = "Unquoted (Live Scan Required)"
            live_times = item.get("flight_time", "")
            out_url = self.build_exact_google_flights_url(origin, out_airport, start_date)
            ret_url = self.build_exact_google_flights_url(ret_airport, origin, end_date)
            out_price = None
            ret_price = None
            is_live = False
            is_api = False
            is_fresh = False

        if flight_price_gbp is not None:
            if out_price is None or ret_price is None or (out_price + ret_price) != flight_price_gbp:
                out_price = int(round(flight_price_gbp * 0.48))
                ret_price = flight_price_gbp - out_price

            # Cabin bag calculation
            include_cabin = self.config.get("include_cabin_bag", False)
            cabin_bag_gbp = self.config.get("cabin_bag_fee_gbp", 45) if include_cabin else 0
            total_flight_gbp = flight_price_gbp + cabin_bag_gbp
            flight_str = f"£{flight_price_gbp} rtn" + (f" (+£{cabin_bag_gbp} Bag)" if cabin_bag_gbp else "")
        else:
            cabin_bag_gbp = 0
            total_flight_gbp = None
            flight_str = "Unquoted"

        # Groundhopper package elements
        nightly_hotel = int(item.get("hotel_est_gbp", 120) / 2)
        if nightly_hotel < 30:
            nightly_hotel = 55
        hotel_est_gbp = nights * nightly_hotel
        transit_est_gbp = item.get("transit_est_gbp", 18)
        food_beer_est_gbp = int(round(item.get("pint_index_gbp", 4.5) * 4 + item.get("food_index_gbp", 5.0) * 3))

        ground_standing_gbp = ticket_info["standing_gbp"] + hotel_est_gbp + transit_est_gbp + food_beer_est_gbp
        ground_seated_gbp = ticket_info["seated_gbp"] + hotel_est_gbp + transit_est_gbp + food_beer_est_gbp

        if flight_price_gbp is not None:
            total_standing_package = total_flight_gbp + ground_standing_gbp
            total_seated_package = total_flight_gbp + ground_seated_gbp
            standing_total_brief = total_flight_gbp + ticket_info["standing_gbp"]
            seated_total_brief = total_flight_gbp + ticket_info["seated_gbp"]
        else:
            total_standing_package = None
            total_seated_package = None
            standing_total_brief = None
            seated_total_brief = None



        portal_urls = self.build_flight_portal_urls(origin, out_airport, ret_airport, start_date, end_date)

        hotel_urls = self.build_hotel_portal_urls(item.get("city", "Europe"), start_date, end_date)



        return {

            "origin": origin,

            "flight_gbp": flight_price_gbp,

            "cabin_bag_gbp": cabin_bag_gbp,

            "total_flight_gbp": total_flight_gbp,

            "flight_str": flight_str,

            "flight_time": live_times,

            "out_url": out_url,

            "ret_url": ret_url,

            "portal_urls": portal_urls,

            "out_price": out_price,

            "ret_price": ret_price,

            "out_airport": out_airport,

            "ret_airport": ret_airport,

            "start_date": start_date,

            "end_date": end_date,

            "is_live": is_live,
            "is_api": is_api,
            "is_live_api": is_live,
            "source": source_label,
            "source_label": source_label,
            "is_fresh": is_fresh,
            "is_stale": not is_fresh,
            "updated_at": cached.get("updated_at") if isinstance(cached, dict) else None,

            "is_price_drop": is_price_drop,

            "price_drop_diff": price_drop_diff,

            "historical_low": historical_low,

            # Match tickets

            "standing_gbp": ticket_info["standing_gbp"],

            "seated_gbp": ticket_info["seated_gbp"],

            "standing_local": ticket_info["standing_local"],

            "seated_local": ticket_info["seated_local"],

            "ticket_window": ticket_info["sale_window"],

            "ticket_agent": ticket_info["ticket_agent"],

            "nights": nights,

            "hotel_urls": hotel_urls,

            "accommodation": self.get_accommodation_data(item),

            "jersey_safety": self.get_jersey_safety_info(item),

            "gig_and_event": self.get_gig_and_event_info(item),

            "football_double_header": item.get("football_double_header"),

            # Package components

            "hotel_est_gbp": hotel_est_gbp,

            "transit_est_gbp": transit_est_gbp,

            "food_beer_est_gbp": food_beer_est_gbp,

            "ground_standing_gbp": ground_standing_gbp,

            "ground_seated_gbp": ground_seated_gbp,

            # Brief sums (Flight + Ticket)

            "total_standing_gbp": standing_total_brief,

            "total_seated_gbp": seated_total_brief,

            # Comprehensive all-in packages

            "all_in_standing_gbp": total_standing_package,

            "all_in_seated_gbp": total_seated_package

        }





    def build_event_portal_urls(self, city, start_date, end_date):

        """Generates pre-filled search URLs for live gigs, concerts, and festivals."""

        clean_city = str(city).split(",")[0].split("/")[0].strip()

        encoded = requests.utils.quote(clean_city)

        return {

            "bandsintown": f"https://www.bandsintown.com/c/{encoded}?date={start_date}T00:00:00,{end_date}T23:59:59",

            "songkick": f"https://www.songkick.com/search?query={encoded}",

            "eventim": f"https://www.eventim.de/city/{encoded}/"

        }



    def get_jersey_safety_info(self, item):

        """Returns section safety and jersey etiquette guidance (green, yellow, red)."""

        safety_level = item.get("jersey_safety")

        if not safety_level:

            country = item.get("country", "")

            if country in ["Poland", "Hungary"] or "derby" in str(item.get("id", "")).lower():

                safety_level = "red"

            elif country in ["Switzerland", "Sweden", "Finland", "UK (EIHL)"]:

                safety_level = "green"

            else:

                safety_level = "yellow"



        cfg = JERSEY_SAFETY_GUIDE.get(safety_level, JERSEY_SAFETY_GUIDE["yellow"])

        custom_guidance = item.get("jersey_guidance") or cfg["guidance"]

        return {

            "level": safety_level,

            "badge": cfg["badge"],

            "short": cfg["short"],

            "color": cfg["color"],

            "bg": cfg["bg"],

            "guidance": custom_guidance

        }



    def get_gig_and_event_info(self, item):

        """Returns iconic live music venues, local festivals, and gig search links."""

        city = item.get("city", "Europe")

        data = None

        for k, v in CITY_GIGS_AND_EVENTS.items():

            if k.lower() in city.lower():

                data = dict(v)

                break



        if not data:

            clean_c = city.split(",")[0].split("/")[0].strip()

            data = {

                "venues": [

                    {"name": f"{clean_c} Central Live Music Hall", "vibe": "Popular gig venue for touring indie, rock, and local bands."},

                    {"name": f"{clean_c} Old Town Taverns", "vibe": "Lively pub district with local acoustic sessions and craft beer."}

                ],

                "city_event": f"Weekend Cultural & Food Markets in central {clean_c}.",

                "culture_tag": "Live Music & Local Pubs"

            }



        start_d = item.get("active_start_date") or item.get("start_date", "2026-11-20")

        end_d = item.get("active_end_date") or item.get("end_date", "2026-11-22")

        data["portal_urls"] = self.build_event_portal_urls(city, start_d, end_d)

        return data



    def get_roulette_pick(self, origin=None, max_budget=None, month=None):

        """Puck Drop Roulette: finds and reveals an optimal spontaneous groundhopper trip package."""

        import random

        from trips_data import DATA_WEEKENDS

        origin = origin or self.config.get("origin", "BRS")

        budget = max_budget or self.config.get("max_budget_gbp", 250)



        candidates = []

        for item in DATA_WEEKENDS:

            if item.get("status") == "break":

                continue



            if month and month != "ALL":

                start_iso = item.get("start_date", "")

                month_map = {"NOV": "-11-", "DEC": "-12-", "JAN": "-01-", "FEB": "-02-", "MAR": "-03-"}

                if month in month_map and month_map[month] not in start_iso:

                    continue



            p = self.get_trip_pricing(item, origin_override=origin)

            total = p.get("all_in_standing_gbp")

            if total is not None and total <= budget:

                candidates.append((item, p, total))



        if not candidates:

            valid = [item for item in DATA_WEEKENDS if item.get("status") != "break"]

            if not valid:

                valid = DATA_WEEKENDS

            sorted_items = sorted(
                valid,
                key=lambda it: (
                    self.get_trip_pricing(it, origin_override=origin).get("all_in_standing_gbp") is None,
                    self.get_trip_pricing(it, origin_override=origin).get("all_in_standing_gbp") or 99999
                )
            )

            best = sorted_items[0]

            p = self.get_trip_pricing(best, origin_override=origin)

            tot_val = p.get("all_in_standing_gbp")

            savings_val = (budget - tot_val) if tot_val is not None else 0

            return {

                "item": best,

                "pricing": p,

                "total": tot_val,

                "savings": savings_val,

                "gem_reason": "Lowest Cost Continental Masterpiece"

            }



        chosen_item, chosen_p, total = random.choice(candidates)



        if chosen_item.get("is_double_header"):

            reason = "🔥 Multi-Game Double Header Blitz"

        elif chosen_item.get("football_double_header"):

            reason = "⚽ Rare Football + Ice Hockey Same-Day Stacker"

        elif "CZK" in str(chosen_item.get("beer_price", "")) or chosen_item.get("pint_index_gbp", 5) < 2.5:

            reason = "🍻 Ultra-Low Pint Index & Electric Standing Curve"

        elif chosen_p["flight_gbp"] < 65:

            reason = "✈️ Dirt-Cheap Airfare Steal"

        elif chosen_item.get("atmosphere_stars", 4) == 5:

            reason = "5-Star European Atmosphere Holy Grail"

        else:

            reason = "Prime Matchday Weekend Away"



        return {

            "item": chosen_item,

            "pricing": chosen_p,

            "total": total,

            "savings": budget - total,

            "gem_reason": reason

        }



    def get_origin_comparisons(self, item):

        """Returns pricing for current origin and configured alternative comparison origins."""

        curr_origin = self.config.get("origin", "BRS")

        alt_origins = self.config.get("alt_origins", ["CWL", "BHM", "LON"])

        all_origins = [curr_origin] + [o for o in alt_origins if o != curr_origin]

        

        comparisons = {}

        for o in all_origins:

            comparisons[o] = self.get_trip_pricing(item, origin_override=o)

        return comparisons



    def parse_fallback_price(self, fallback_str):

        try:

            digits = "".join(ch for ch in str(fallback_str) if ch.isdigit())

            if digits:

                return int(digits)

        except Exception:

            pass

        return 85



    def extract_airport_code(self, flight_str):

        codes = [

            "BER", "MUC", "CGN", "PRG", "GVA", "BSL", "ZRH", "INN", "SZG", "VIE",

            "CPH", "RVN", "GNB", "LYS", "BOD", "TLS", "CDG", "KRK", "WRO", "POZ",

            "GDN", "BZG", "RZE", "WMI", "BUD", "OTP", "SOF", "KUN", "BGY", "MXP",

            "VCE", "TRN", "AMS", "BFS", "DUB", "GLA", "EDI", "BCN", "MAD",
            "TMP", "HEL", "GOT", "ARN", "KLU", "LNZ", "FRA", "DUS", "STR", "NUE"

        ]

        for code in codes:

            if code in flight_str:

                return code

        return "GVA"



    def _parse_all_google_flights_html(self, html_text):
        """Parses BOTH payload[2][0] ('Best Flights') and payload[3][0] ('Other Flights')
        from Google Flights' script.ds:1 JSON payload so top/direct flights are never skipped.
        """
        try:
            from selectolax.lexbor import LexborHTMLParser
            parser = LexborHTMLParser(html_text)
            script = parser.css_first(r"script.ds\:1")
            if not script:
                return []
            js = script.text()
            data = js.split("data:", 1)[1].rsplit(",", 1)[0]
            if data.endswith("errorHasStatus: true"):
                return []
            payload = json.loads(data)
            p2 = (payload[2][0] if (len(payload) > 2 and payload[2]) else None) or []
            p3 = (payload[3][0] if (len(payload) > 3 and payload[3]) else None) or []

            def _fmt_time(val):
                padded = [*(val or []), None, None]
                return f"{(padded[0] or 0):02d}:{(padded[1] or 0):02d}"

            results = []
            for is_best_bucket, bucket in ((True, p2), (False, p3)):
                for k in bucket:
                    if not k or len(k) < 2 or not k[0] or not k[1] or not k[1][0]:
                        continue
                    flight = k[0]
                    price_val = k[1][0][1]
                    if price_val is None:
                        continue
                    airlines = flight[1] or []
                    segments = flight[2] or []
                    if not segments:
                        continue
                    s_first = segments[0]
                    s_last = segments[-1]
                    dep_t = _fmt_time(s_first[8])
                    arr_t = _fmt_time(s_last[10])
                    results.append({
                        "price": int(round(price_val)),
                        "airlines": airlines,
                        "airline": ", ".join(airlines),
                        "time": f"{dep_t}–{arr_t}",
                        "stops": max(0, len(segments) - 1),
                        "is_direct": len(segments) == 1,
                        "is_best": is_best_bucket,
                    })
            return results
        except Exception:
            return []

    def fetch_live_leg_google_flights(self, frm, to, date_str, allow_connecting=True):
        """Fetches live flight price & time from Google Flights via SOCS bypass.
        Reads both 'Best Flights' (payload[2][0]) and 'Other Flights' (payload[3][0]) from the exact
        same Google Flights URL that opens in the browser.
        """
        if not HAS_FAST_FLIGHTS:
            return None

        try:
            client = Client(
                impersonate="chrome_145",
                impersonate_os="macos",
                referer=True,
                cookie_store=True,
            )
            q = create_query(
                flights=[FlightQuery(date=date_str, from_airport=frm, to_airport=to)],
                trip="one-way",
                currency="GBP",
                passengers=Passengers(adults=1)
            )
            params = q.params()
            params["hl"] = "en-GB"
            res = client.get(
                "https://www.google.com/travel/flights",
                params=params,
                cookies=GOOGLE_CONSENT_COOKIES,
                timeout=8
            )
            parsed_items = []
            if res.status_code == 200:
                parsed_items = self._parse_all_google_flights_html(res.text)

            # If query with no max_stops didn't return direct flights, also check max_stops=0
            direct_items = [it for it in parsed_items if it["is_direct"]]
            if not direct_items:
                q_dir = create_query(
                    flights=[FlightQuery(date=date_str, from_airport=frm, to_airport=to, max_stops=0)],
                    trip="one-way",
                    currency="GBP",
                    passengers=Passengers(adults=1)
                )
                p_dir = q_dir.params()
                p_dir["hl"] = "en-GB"
                res_dir = client.get(
                    "https://www.google.com/travel/flights",
                    params=p_dir,
                    cookies=GOOGLE_CONSENT_COOKIES,
                    timeout=7
                )
                if res_dir.status_code == 200:
                    dir_parsed = self._parse_all_google_flights_html(res_dir.text)
                    if dir_parsed:
                        direct_items = [it for it in dir_parsed if it["is_direct"]] or dir_parsed
                        parsed_items.extend(dir_parsed)

            if parsed_items:
                # Score each parsed candidate: lower score is preferred
                # Grants bonuses to direct flights and flagship/preferred carriers (BA, Cathay, Virgin, easyJet)
                # Severely penalises long-haul detour carriers (Air China, China Eastern, Pegasus, etc.)
                def _score_item(it):
                    score = float(it.get("price", 999))
                    al = (it.get("airline") or "").lower()
                    for disc in DISCOURAGED_CARRIERS:
                        if disc.lower() in al:
                            score += 400.0
                            break
                    for pref in PREFERRED_AIRLINES:
                        if pref.lower() in al:
                            score -= 30.0
                            break
                    if it.get("is_direct", False):
                        score -= 25.0
                    return score

                if direct_items:
                    best_direct = min(direct_items, key=_score_item)
                    best_any = min(parsed_items, key=_score_item)
                    # Use direct flight unless connecting is dramatically cheaper/higher scoring and allowed
                    best = best_direct if (not allow_connecting or _score_item(best_direct) <= _score_item(best_any) * 1.35) else best_any
                elif allow_connecting:
                    best = min(parsed_items, key=_score_item)
                else:
                    return None

                return {
                    "price": int(best["price"]),
                    "time": best["time"],
                    "airline": best["airline"],
                    "is_direct": best["is_direct"],
                    "date": date_str,
                    "url": self.build_exact_google_flights_url(frm, to, date_str)
                }
        except Exception:
            pass

        return None

    def fetch_live_route_price(self, origin, gateway, start_date, end_date, ret_gateway=None, force=False, allow_api=False):
        """Scans live roundtrip flight pricing between origin and gateway for exact dates.
        External live flight APIs (Amadeus / SearchApi / SerpApi) are reserved exclusively
        for the Route Alerts page (allow_api=True) to protect user monthly quotas.
        """
        if not gateway or not start_date or not end_date:
            return None

        ret_gw = ret_gateway or gateway
        cache_key = f"{origin}_{gateway}_{ret_gw}_{start_date}_{end_date}"

        if not force and cache_key in self.cache:
            entry = self.cache[cache_key]
            if isinstance(entry, dict) and "price_gbp" in entry:
                if self.is_cache_entry_fresh(entry, ttl_hours=24):
                    entry.setdefault("is_live", True)
                    entry.setdefault("is_api", entry.get("is_api", False))
                    return entry

        # 1. Official Live Flight API (Reserved exclusively for alerts when allow_api=True)
        if allow_api and hasattr(self, "flight_api_client") and self.flight_api_client and self.flight_api_client.is_configured():
            try:
                curr_code = self.config.get("currency", "GBP")
                api_res = self.flight_api_client.fetch_live_flight_price(origin, gateway, start_date, end_date, currency=curr_code)
                if api_res and api_res.get("price_gbp"):
                    p_val = int(api_res["price_gbp"])
                    out_p = api_res.get("out_price") or int(round(p_val * 0.48))
                    ret_p = api_res.get("ret_price") or (p_val - out_p)
                    out_url = self.build_exact_google_flights_url(origin, gateway, start_date)
                    ret_url = self.build_exact_google_flights_url(ret_gw, origin, end_date)
                    entry = {
                        "price_gbp": p_val,
                        "out_price": out_p,
                        "ret_price": ret_p,
                        "actual_ret_date": end_date,
                        "out_url": out_url,
                        "ret_url": ret_url,
                        "flight_time": api_res.get("flight_time", ""),
                        "airlines": api_res.get("airlines", "Commercial Carrier"),
                        "is_direct": api_res.get("is_direct", True),
                        "stops": api_res.get("stops", 0),
                        "source": api_res.get("source", "Amadeus Live GDS"),
                        "is_live": True,
                        "is_api": True,
                        "updated_at": datetime.now().isoformat()
                    }
                    history = self.cache.get(cache_key, {}).get("price_history", [])
                    history.append({"timestamp": datetime.now().isoformat(), "price": p_val})
                    entry["price_history"] = history
                    self.cache[cache_key] = entry
                    self.save_cache()
                    return entry
            except Exception:
                pass

        if not HAS_FAST_FLIGHTS:
            return self.cache.get(cache_key)

        client = None
        try:
            client = Client(
                impersonate="chrome_145",
                impersonate_os="macos",
                referer=True,
                cookie_store=True,
            )
        except Exception:
            pass

        # 1. Try True Bundled Round-Trip Query
        flights = None
        is_direct = False
        if client:
            # 1a. Nonstop direct round-trip first
            try:
                q_dir = create_query(
                    flights=[
                        FlightQuery(date=start_date, from_airport=origin, to_airport=gateway, max_stops=0),
                        FlightQuery(date=end_date, from_airport=ret_gw, to_airport=origin, max_stops=0)
                    ],
                    trip="round-trip",
                    currency="GBP",
                    passengers=Passengers(adults=1)
                )
                res_dir = client.get(
                    "https://www.google.com/travel/flights",
                    params=q_dir.params(),
                    cookies=GOOGLE_CONSENT_COOKIES,
                    timeout=8
                )
                if res_dir.status_code == 200:
                    flights = parse(res_dir.text)
                    if flights:
                        is_direct = True
            except Exception:
                flights = None

            # 1b. Connecting round-trip if no direct routes exist
            if not flights:
                try:
                    q_conn = create_query(
                        flights=[
                            FlightQuery(date=start_date, from_airport=origin, to_airport=gateway),
                            FlightQuery(date=end_date, from_airport=ret_gw, to_airport=origin)
                        ],
                        trip="round-trip",
                        currency="GBP",
                        passengers=Passengers(adults=1)
                    )
                    res_conn = client.get(
                        "https://www.google.com/travel/flights",
                        params=q_conn.params(),
                        cookies=GOOGLE_CONSENT_COOKIES,
                        timeout=10
                    )
                    if res_conn.status_code == 200:
                        flights = parse(res_conn.text)
                        is_direct = False
                except Exception:
                    flights = None

        if flights:
            def _score_rt(f_obj):
                score = float(f_obj.price)
                al_list = getattr(f_obj, "airlines", []) or []
                al_str = " ".join(al_list).lower()
                for disc in DISCOURAGED_CARRIERS:
                    if disc.lower() in al_str:
                        score += 400.0
                        break
                for pref in PREFERRED_AIRLINES:
                    if pref.lower() in al_str:
                        score -= 30.0
                        break
                if is_direct:
                    score -= 25.0
                return score

            best = min(flights, key=_score_rt)
            total_gbp = int(round(best.price))
            airlines_list = getattr(best, "airlines", []) or []
            airlines_str = " / ".join(airlines_list) if airlines_list else "Commercial Carriers"

            time_str = ""
            if hasattr(best, "flights") and best.flights:
                first_leg = best.flights[0]
                dep_t = f"{first_leg.departure.time[0]:02d}:{first_leg.departure.time[1]:02d}"
                last_leg = best.flights[-1]
                arr_t = f"{last_leg.arrival.time[0]:02d}:{last_leg.arrival.time[1]:02d}"
                time_str = f"{dep_t}–{arr_t}"

            direct_desc = "Direct Nonstop" if is_direct else "Connecting Flights"
            entry = {
                "price_gbp": total_gbp,
                "airlines": airlines_str,
                "is_live": True,
                "is_direct": is_direct,
                "flight_time": f"{start_date} to {end_date} ({time_str}, {airlines_str}, {direct_desc})",
                "source": f"Live Google Flights ({direct_desc} {airlines_str}) @ {datetime.now().strftime('%H:%M')}",
                "updated_at": datetime.now().isoformat()
            }
            self.cache[cache_key] = entry
            self.save_cache()
            return entry

        # 2. Fall back to separate leg queries if round-trip parser was blocked
        out_leg = self.fetch_live_leg_google_flights(origin, gateway, start_date, allow_connecting=True)
        ret_leg = self.fetch_live_leg_google_flights(ret_gw, origin, end_date, allow_connecting=True)

        if out_leg and ret_leg:
            total_gbp = int(round(out_leg["price"] + ret_leg["price"]))
            airlines_set = list(dict.fromkeys(out_leg.get("airline", "").split(",") + ret_leg.get("airline", "").split(",")))
            airlines_str = " / ".join(filter(None, airlines_set)) or "Commercial Carriers"

            entry = {
                "price_gbp": total_gbp,
                "out_price": out_leg["price"],
                "ret_price": ret_leg["price"],
                "out_airline": out_leg["airline"],
                "ret_airline": ret_leg["airline"],
                "airlines": airlines_str,
                "is_live": True,
                "is_direct": False,
                "flight_time": f"Out ({start_date}): {out_leg['airline']} ({out_leg['time']}) £{out_leg['price']} ➔ Ret ({end_date}): {ret_leg['airline']} ({ret_leg['time']}) £{ret_leg['price']}",
                "source": f"Live Google Flights ({airlines_str}) @ {datetime.now().strftime('%H:%M')}",
                "updated_at": datetime.now().isoformat()
            }
            self.cache[cache_key] = entry
            self.save_cache()
            return entry

        return None



    def scan_live_trip(self, item, override_fri_date=None, origin_override=None, force=False, ttl_hours=24):
        """Scans the EXACT same weekend (Fri -> Sun, falling back to Mon if no Sun flight).
        If force is False and cache entry is still fresh (< ttl_hours), returns cached entry immediately.
        """
        if item.get("status") == "break":
            return None

        origin = origin_override or self.config.get("origin", "BRS")
        out_airport = item.get("out_airport") or self.extract_airport_code(item.get("flights", ""))
        ret_airport = item.get("ret_airport") or out_airport

        if override_fri_date:
            start_date = override_fri_date
            dt_start = datetime.strptime(start_date, "%Y-%m-%d")
            days_add = 3 if "Mon" in item.get("pattern", "") else 2
            end_date = (dt_start + timedelta(days=days_add)).strftime("%Y-%m-%d")
        else:
            start_date = item.get("start_date")
            end_date = item.get("end_date")

        if not start_date or not end_date:
            return None

        cache_key = f"{origin}_{out_airport}_{ret_airport}_{start_date}_{end_date}"

        if not force and cache_key in self.cache:
            entry = self.cache[cache_key]
            if self.is_cache_entry_fresh(entry, ttl_hours=ttl_hours):
                return cache_key, entry

        out_leg = self.fetch_live_leg_google_flights(origin, out_airport, start_date)
        ret_leg = self.fetch_live_leg_google_flights(ret_airport, origin, end_date)
        actual_ret_date = end_date

        if out_leg and not ret_leg:
            dt_end = datetime.strptime(end_date, "%Y-%m-%d")
            mon_date = (dt_end + timedelta(days=1)).strftime("%Y-%m-%d")
            ret_leg = self.fetch_live_leg_google_flights(ret_airport, origin, mon_date)
            if ret_leg:
                actual_ret_date = mon_date

        if out_leg and ret_leg:
            total_gbp = out_leg["price"] + ret_leg["price"]

            ret_day_label = "Mon" if actual_ret_date != end_date else "Sun"
            prev_entry = self.cache.get(cache_key, {})
            history = prev_entry.get("price_history", []) if isinstance(prev_entry, dict) else []
            history.append({
                "timestamp": datetime.now().isoformat(),
                "price": total_gbp
            })
            history = history[-15:]

            entry = {
                "price_gbp": total_gbp,
                "out_price": out_leg["price"],
                "ret_price": ret_leg["price"],
                "actual_ret_date": actual_ret_date,
                "out_url": out_leg["url"],
                "ret_url": ret_leg["url"],
                "flight_time": f"Out ({start_date}) {out_leg['airline']} {out_leg['time']} (£{out_leg['price']}) ➔ Ret ({actual_ret_date} {ret_day_label}) {ret_leg['airline']} {ret_leg['time']} (£{ret_leg['price']})",
                "source": f"Live Exact-Weekend ({out_leg['airline']} £{out_leg['price']} + {ret_leg['airline']} £{ret_leg['price']}) @ {datetime.now().strftime('%H:%M')}",
                "updated_at": datetime.now().isoformat(),
                "price_history": history
            }

            self.cache[cache_key] = entry
            self.save_cache()

            if override_fri_date:
                item["active_start_date"] = start_date
                item["active_end_date"] = end_date

            return cache_key, entry

        return None

    def scan_all_live(self, items, override_fri_date=None, max_workers=4, force=False, ttl_hours=24, callback=None, is_interrupted_func=None):
        """Scans trips in parallel against live Google Flights.
        Only queries trips that are stale or missing from cache unless force=True.
        """
        updated = 0
        origin = self.config.get("origin", "BRS")
        candidate_items = [item for item in items if item.get("status") != "break"]

        if not force:
            needed = []
            for item in candidate_items:
                out_ap = item.get("out_airport") or self.extract_airport_code(item.get("flights", ""))
                ret_ap = item.get("ret_airport") or out_ap
                s_date = override_fri_date or item.get("start_date")
                e_date = item.get("end_date")
                if s_date and e_date:
                    k = f"{origin}_{out_ap}_{ret_ap}_{s_date}_{e_date}"
                    if not self.is_cache_entry_fresh(self.cache.get(k), ttl_hours=ttl_hours):
                        needed.append(item)
            candidate_items = needed

        if not candidate_items:
            return 0

        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            futs = {
                ex.submit(self.scan_live_trip, item, override_fri_date, origin, force, ttl_hours): item
                for item in candidate_items
            }
            for f in as_completed(futs):
                if is_interrupted_func and is_interrupted_func():
                    break
                item = futs[f]
                try:
                    res = f.result()
                    if res:
                        updated += 1
                        cache_key, entry = res
                        if callback:
                            callback(item, cache_key, entry)
                except Exception:
                    pass

        self.save_cache()
        return updated



if __name__ == "__main__":

    engine = PricingEngine()

    print("Pricing Engine Loaded. Currencies:", list(CURRENCIES.keys()))

    print("Default Origin:", engine.config.get("origin"))

    print("Watchlist:", engine.watchlist)

