# -*- coding: utf-8 -*-
"""World Destinations & Gateway Flight Database.
Provides gateway airport codes, calibrated baseline flight prices from UK,
and flight availability metadata for all 180 countries in world_geo.json.
"""

# Country emoji flags mapping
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
    "Morocco": "🇲🇦",
    "Australia": "🇦🇺",
    "Portugal": "🇵🇹",
    "Greece": "🇬🇷",
    "Croatia": "🇭🇷",
    "Iceland": "🇮🇸",
    "Turkey": "🇹🇷",
    "Egypt": "🇪🇬",
    "United Arab Emirates": "🇦🇪",
}

LONG_HAUL_DESTINATIONS = {
    "United States of America", "United States", "Canada", "Japan", "China", "Australia",
    "New Zealand", "Brazil", "Argentina", "Thailand", "Singapore", "South Africa",
    "India", "South Korea", "Malaysia", "Indonesia", "Vietnam", "Philippines",
    "Mexico", "Chile", "Peru", "Colombia", "United Arab Emirates", "Qatar", "Saudi Arabia"
}

ORIGIN_HUB_FACTORS = {
    "LON": 0.82,
    "LHR": 0.82,
    "LGW": 0.82,
    "STN": 0.85,
    "LTN": 0.85,
    "MAN": 0.92,
    "LPL": 0.90,
    "BHX": 0.96,
    "BHM": 0.96,
    "BRS": 1.00,
    "EMA": 0.98,
    "EDI": 1.02,
    "GLA": 1.04,
    "LBA": 1.04,
    "BFS": 1.05,
    "NCL": 1.08,
    "CWL": 1.12,
}

# Direct flight corridors from primary UK origins
ORIGIN_DIRECT_COUNTRIES = {
    "LON": None,  # London hubs (LHR, LGW, STN, LTN) have direct nonstop scheduled flights to virtually all gateways
    "LHR": None,  # London Heathrow flagship international hub (Direct nonstop to North America, Canada, Asia)
    "LGW": None,  # London Gatwick international hub
    "BRS": {
        "Spain", "Portugal", "France", "Italy", "Ireland", "Netherlands",
        "Switzerland", "Czech Republic", "Czechia", "Germany", "Austria",
        "Poland", "Hungary", "Denmark", "United Kingdom", "UK (EIHL)"
    },
    "MAN": {
        "Spain", "Portugal", "France", "Italy", "Ireland", "Netherlands",
        "Switzerland", "Czech Republic", "Czechia", "Germany", "Austria",
        "Poland", "Hungary", "Denmark", "Norway", "Sweden", "Greece",
        "Turkey", "Iceland", "Cyprus", "Malta", "Morocco", "Egypt",
        "United States of America", "Canada", "United Arab Emirates", "Qatar",
        "United Kingdom", "UK (EIHL)"
    },
    "BHX": {
        "Spain", "Portugal", "France", "Italy", "Ireland", "Netherlands",
        "Switzerland", "Germany", "Austria", "Czech Republic", "Czechia",
        "Poland", "Hungary", "Greece", "Turkey", "Cyprus", "United Arab Emirates",
        "United Kingdom", "UK (EIHL)"
    },
    "BHM": {
        "Spain", "Portugal", "France", "Italy", "Ireland", "Netherlands",
        "Switzerland", "Germany", "Austria", "Czech Republic", "Czechia",
        "Poland", "Hungary", "Greece", "Turkey", "Cyprus", "United Arab Emirates",
        "United Kingdom", "UK (EIHL)"
    },
    "EDI": {
        "Spain", "Portugal", "France", "Italy", "Ireland", "Netherlands",
        "Switzerland", "Germany", "Czech Republic", "Czechia", "Poland",
        "Denmark", "Norway", "Sweden", "Iceland", "United States of America",
        "Canada", "Qatar", "United Kingdom", "UK (EIHL)"
    }
}

# Gateway airports, primary cities, and calibrated weekend return fares (in GBP, Friday–Sunday)
WORLD_COUNTRY_GATEWAYS = {
    # Core European Hockey Nations (also augmented by DATA_WEEKENDS)
    "Germany": {"gateway": "BER", "city": "Berlin", "base_gbp": 115, "has_flights": True, "airlines": "easyJet / Ryanair / Lufthansa"},
    "Switzerland": {"gateway": "ZRH", "city": "Zurich", "base_gbp": 125, "has_flights": True, "airlines": "SWISS / easyJet"},
    "Czech Republic": {"gateway": "PRG", "city": "Prague", "base_gbp": 110, "has_flights": True, "airlines": "easyJet / Ryanair"},
    "Czechia": {"gateway": "PRG", "city": "Prague", "base_gbp": 110, "has_flights": True, "airlines": "easyJet / Ryanair"},
    "Austria": {"gateway": "VIE", "city": "Vienna", "base_gbp": 115, "has_flights": True, "airlines": "Ryanair / Austrian Airlines"},
    "Sweden": {"gateway": "GOT", "city": "Gothenburg", "base_gbp": 125, "has_flights": True, "airlines": "Ryanair / SAS"},
    "Finland": {"gateway": "HEL", "city": "Helsinki", "base_gbp": 145, "has_flights": True, "airlines": "Finnair / Ryanair"},
    "France": {"gateway": "CDG", "city": "Paris", "base_gbp": 85, "has_flights": True, "airlines": "easyJet / Air France"},
    "Poland": {"gateway": "KRK", "city": "Krakow", "base_gbp": 85, "has_flights": True, "airlines": "Ryanair / Wizz Air"},
    "United Kingdom": {"gateway": "EDI", "city": "Edinburgh", "base_gbp": 65, "has_flights": True, "airlines": "easyJet / British Airways"},
    "UK (EIHL)": {"gateway": "EDI", "city": "Edinburgh", "base_gbp": 65, "has_flights": True, "airlines": "easyJet / British Airways"},
    "Slovakia": {"gateway": "BTS", "city": "Bratislava", "base_gbp": 95, "has_flights": True, "airlines": "Ryanair"},

    # Other European Nations
    "Spain": {"gateway": "BCN", "city": "Barcelona", "base_gbp": 85, "has_flights": True, "airlines": "Ryanair / easyJet / Vueling"},
    "Italy": {"gateway": "MXP", "city": "Milan", "base_gbp": 85, "has_flights": True, "airlines": "easyJet / Ryanair / Wizz Air"},
    "Netherlands": {"gateway": "AMS", "city": "Amsterdam", "base_gbp": 115, "has_flights": True, "airlines": "easyJet / KLM"},
    "Ireland": {"gateway": "DUB", "city": "Dublin", "base_gbp": 55, "has_flights": True, "airlines": "Ryanair / Aer Lingus"},
    "Portugal": {"gateway": "LIS", "city": "Lisbon", "base_gbp": 95, "has_flights": True, "airlines": "easyJet / TAP Portugal / Ryanair"},
    "Belgium": {"gateway": "BRU", "city": "Brussels", "base_gbp": 85, "has_flights": True, "airlines": "Brussels Airlines / Ryanair"},
    "Norway": {"gateway": "OSL", "city": "Oslo", "base_gbp": 125, "has_flights": True, "airlines": "Norwegian / SAS / Ryanair"},
    "Denmark": {"gateway": "CPH", "city": "Copenhagen", "base_gbp": 85, "has_flights": True, "airlines": "Ryanair / easyJet / SAS"},
    "Hungary": {"gateway": "BUD", "city": "Budapest", "base_gbp": 95, "has_flights": True, "airlines": "Wizz Air / Ryanair"},
    "Greece": {"gateway": "ATH", "city": "Athens", "base_gbp": 135, "has_flights": True, "airlines": "easyJet / Aegean / Ryanair"},
    "Croatia": {"gateway": "ZAG", "city": "Zagreb", "base_gbp": 115, "has_flights": True, "airlines": "Ryanair / Croatia Airlines"},
    "Iceland": {"gateway": "KEF", "city": "Reykjavik", "base_gbp": 135, "has_flights": True, "airlines": "easyJet / Play / Icelandair"},
    "Turkey": {"gateway": "IST", "city": "Istanbul", "base_gbp": 145, "has_flights": True, "airlines": "Pegasus / Turkish Airlines / Wizz Air"},
    "Romania": {"gateway": "OTP", "city": "Bucharest", "base_gbp": 95, "has_flights": True, "airlines": "Wizz Air / Ryanair"},
    "Bulgaria": {"gateway": "SOF", "city": "Sofia", "base_gbp": 95, "has_flights": True, "airlines": "Ryanair / Wizz Air"},
    "Cyprus": {"gateway": "LCA", "city": "Larnaca", "base_gbp": 135, "has_flights": True, "airlines": "easyJet / Wizz Air"},
    "Malta": {"gateway": "MLA", "city": "Valletta", "base_gbp": 95, "has_flights": True, "airlines": "Ryanair / easyJet"},
    "Luxembourg": {"gateway": "LUX", "city": "Luxembourg", "base_gbp": 110, "has_flights": True, "airlines": "Luxair / Ryanair"},
    "Lithuania": {"gateway": "VNO", "city": "Vilnius", "base_gbp": 95, "has_flights": True, "airlines": "Ryanair / Wizz Air"},
    "Latvia": {"gateway": "RIX", "city": "Riga", "base_gbp": 95, "has_flights": True, "airlines": "airBaltic / Ryanair"},
    "Estonia": {"gateway": "TLL", "city": "Tallinn", "base_gbp": 105, "has_flights": True, "airlines": "airBaltic / Ryanair"},
    "Slovenia": {"gateway": "LJU", "city": "Ljubljana", "base_gbp": 110, "has_flights": True, "airlines": "easyJet / Wizz Air"},
    "Albania": {"gateway": "TIA", "city": "Tirana", "base_gbp": 95, "has_flights": True, "airlines": "Wizz Air / Ryanair"},
    "Bosnia and Herzegovina": {"gateway": "SJJ", "city": "Sarajevo", "base_gbp": 110, "has_flights": True, "airlines": "Wizz Air / Ryanair"},
    "Republic of Serbia": {"gateway": "BEG", "city": "Belgrade", "base_gbp": 110, "has_flights": True, "airlines": "Wizz Air / Air Serbia"},
    "Montenegro": {"gateway": "TGD", "city": "Podgorica", "base_gbp": 110, "has_flights": True, "airlines": "Ryanair / Wizz Air"},
    "Macedonia": {"gateway": "SKP", "city": "Skopje", "base_gbp": 95, "has_flights": True, "airlines": "Wizz Air"},
    "Kosovo": {"gateway": "PRN", "city": "Pristina", "base_gbp": 120, "has_flights": True, "airlines": "easyJet / Wizz Air"},
    "Moldova": {"gateway": "KIV", "city": "Chisinau", "base_gbp": 125, "has_flights": True, "airlines": "Wizz Air / FlyOne"},
    "Ukraine": {"gateway": "IEV", "city": "Kyiv", "base_gbp": None, "has_flights": False, "airlines": "Airspace Closed"},
    "Belarus": {"gateway": "MSQ", "city": "Minsk", "base_gbp": None, "has_flights": False, "airlines": "Sanctioned"},
    "Russia": {"gateway": "SVO", "city": "Moscow", "base_gbp": None, "has_flights": False, "airlines": "Sanctioned"},

    # North & Central America
    "United States of America": {"gateway": "JFK", "city": "New York", "base_gbp": 340, "has_flights": True, "airlines": "Norse Atlantic / JetBlue / British Airways"},
    "Canada": {"gateway": "YYZ", "city": "Toronto", "base_gbp": 370, "has_flights": True, "airlines": "Air Canada / British Airways / WestJet"},
    "Canada (Toronto)": {"gateway": "YYZ", "city": "Toronto", "base_gbp": 370, "has_flights": True, "airlines": "Air Canada / British Airways"},
    "Canada (Montreal)": {"gateway": "YUL", "city": "Montreal", "base_gbp": 365, "has_flights": True, "airlines": "Air Canada / British Airways"},
    "Canada (Vancouver)": {"gateway": "YVR", "city": "Vancouver", "base_gbp": 440, "has_flights": True, "airlines": "British Airways / Air Canada"},
    "Canada (Calgary)": {"gateway": "YYC", "city": "Calgary", "base_gbp": 430, "has_flights": True, "airlines": "WestJet / Air Canada"},
    "Canada (Edmonton)": {"gateway": "YEG", "city": "Edmonton", "base_gbp": 450, "has_flights": True, "airlines": "Air Canada / WestJet"},
    "Canada (Ottawa)": {"gateway": "YOW", "city": "Ottawa", "base_gbp": 390, "has_flights": True, "airlines": "Air Canada / Air Transat"},
    "Mexico": {"gateway": "CUN", "city": "Cancun", "base_gbp": 440, "has_flights": True, "airlines": "TUI / British Airways"},
    "Costa Rica": {"gateway": "SJO", "city": "San Jose", "base_gbp": 440, "has_flights": True, "airlines": "British Airways"},
    "Panama": {"gateway": "PTY", "city": "Panama City", "base_gbp": 480, "has_flights": True, "airlines": "KLM / Air France"},
    "Jamaica": {"gateway": "MBJ", "city": "Montego Bay", "base_gbp": 410, "has_flights": True, "airlines": "Virgin Atlantic / TUI"},
    "Dominican Republic": {"gateway": "PUJ", "city": "Punta Cana", "base_gbp": 390, "has_flights": True, "airlines": "British Airways / TUI"},
    "Cuba": {"gateway": "HAV", "city": "Havana", "base_gbp": 510, "has_flights": True, "airlines": "Air France / Virgin"},
    "The Bahamas": {"gateway": "NAS", "city": "Nassau", "base_gbp": 470, "has_flights": True, "airlines": "British Airways"},
    "Trinidad and Tobago": {"gateway": "POS", "city": "Port of Spain", "base_gbp": 460, "has_flights": True, "airlines": "British Airways"},
    "Bermuda": {"gateway": "BDA", "city": "Hamilton", "base_gbp": 490, "has_flights": True, "airlines": "British Airways"},
    "Puerto Rico": {"gateway": "SJU", "city": "San Juan", "base_gbp": 450, "has_flights": True, "airlines": "Iberia / British Airways"},
    "Belize": {"gateway": "BZE", "city": "Belize City", "base_gbp": 560, "has_flights": True, "airlines": "United / American"},
    "Guatemala": {"gateway": "GUA", "city": "Guatemala City", "base_gbp": 530, "has_flights": True, "airlines": "Iberia"},
    "Honduras": {"gateway": "SAP", "city": "San Pedro Sula", "base_gbp": 550, "has_flights": True, "airlines": "Air Europa"},
    "El Salvador": {"gateway": "SAL", "city": "San Salvador", "base_gbp": 540, "has_flights": True, "airlines": "Iberia"},
    "Nicaragua": {"gateway": "MGA", "city": "Managua", "base_gbp": 570, "has_flights": True, "airlines": "United"},
    "Haiti": {"gateway": "PAP", "city": "Port-au-Prince", "base_gbp": None, "has_flights": False, "airlines": "Flight Advisory"},

    # South America
    "Brazil": {"gateway": "GRU", "city": "Sao Paulo", "base_gbp": 460, "has_flights": True, "airlines": "LATAM / British Airways"},
    "Argentina": {"gateway": "EZE", "city": "Buenos Aires", "base_gbp": 580, "has_flights": True, "airlines": "British Airways / Iberia"},
    "Colombia": {"gateway": "BOG", "city": "Bogota", "base_gbp": 470, "has_flights": True, "airlines": "Avianca"},
    "Chile": {"gateway": "SCL", "city": "Santiago", "base_gbp": 620, "has_flights": True, "airlines": "British Airways / LATAM"},
    "Peru": {"gateway": "LIM", "city": "Lima", "base_gbp": 540, "has_flights": True, "airlines": "LATAM / Air Europa"},
    "Ecuador": {"gateway": "UIO", "city": "Quito", "base_gbp": 560, "has_flights": True, "airlines": "Iberia / KLM"},
    "Uruguay": {"gateway": "MVD", "city": "Montevideo", "base_gbp": 610, "has_flights": True, "airlines": "Iberia"},
    "Paraguay": {"gateway": "ASU", "city": "Asuncion", "base_gbp": 640, "has_flights": True, "airlines": "Air Europa"},
    "Bolivia": {"gateway": "VVI", "city": "Santa Cruz", "base_gbp": 660, "has_flights": True, "airlines": "Air Europa"},
    "Guyana": {"gateway": "GEO", "city": "Georgetown", "base_gbp": 530, "has_flights": True, "airlines": "British Airways"},
    "Suriname": {"gateway": "PBM", "city": "Paramaribo", "base_gbp": 650, "has_flights": True, "airlines": "KLM"},
    "French Guiana": {"gateway": "CAY", "city": "Cayenne", "base_gbp": 690, "has_flights": True, "airlines": "Air France"},
    "Venezuela": {"gateway": "CCS", "city": "Caracas", "base_gbp": None, "has_flights": False, "airlines": "Suspended"},
    "Falkland Islands": {"gateway": "MPN", "city": "Mount Pleasant", "base_gbp": 980, "has_flights": True, "airlines": "RAF / LATAM"},

    # Middle East & Central Asia
    "United Arab Emirates": {"gateway": "DXB", "city": "Dubai", "base_gbp": 240, "has_flights": True, "airlines": "Emirates / Wizz Air Abu Dhabi"},
    "Qatar": {"gateway": "DOH", "city": "Doha", "base_gbp": 290, "has_flights": True, "airlines": "Qatar Airways"},
    "Saudi Arabia": {"gateway": "JED", "city": "Jeddah", "base_gbp": 220, "has_flights": True, "airlines": "Wizz Air / Saudia"},
    "Israel": {"gateway": "TLV", "city": "Tel Aviv", "base_gbp": 160, "has_flights": True, "airlines": "Wizz Air / El Al"},
    "Jordan": {"gateway": "AMM", "city": "Amman", "base_gbp": 140, "has_flights": True, "airlines": "Ryanair / Wizz Air / Royal Jordanian"},
    "Oman": {"gateway": "MCT", "city": "Muscat", "base_gbp": 320, "has_flights": True, "airlines": "Oman Air / SalamAir"},
    "Kuwait": {"gateway": "KWI", "city": "Kuwait City", "base_gbp": 270, "has_flights": True, "airlines": "Kuwait Airways"},
    "Bahrain": {"gateway": "BAH", "city": "Manama", "base_gbp": 280, "has_flights": True, "airlines": "Gulf Air / British Airways"},
    "Georgia": {"gateway": "TBS", "city": "Tbilisi", "base_gbp": 150, "has_flights": True, "airlines": "Wizz Air / Georgian Airways"},
    "Armenia": {"gateway": "EVN", "city": "Yerevan", "base_gbp": 165, "has_flights": True, "airlines": "Wizz Air"},
    "Azerbaijan": {"gateway": "GYD", "city": "Baku", "base_gbp": 210, "has_flights": True, "airlines": "AZAL / Wizz Air"},
    "Kazakhstan": {"gateway": "ALA", "city": "Almaty", "base_gbp": 340, "has_flights": True, "airlines": "Air Astana / Wizz Air"},
    "Uzbekistan": {"gateway": "TAS", "city": "Tashkent", "base_gbp": 320, "has_flights": True, "airlines": "Uzbekistan Airways"},
    "Kyrgyzstan": {"gateway": "FRU", "city": "Bishkek", "base_gbp": 380, "has_flights": True, "airlines": "Turkish Airlines / Pegasus"},
    "Tajikistan": {"gateway": "DYU", "city": "Dushanbe", "base_gbp": 420, "has_flights": True, "airlines": "Somon Air"},
    "Turkmenistan": {"gateway": "ASB", "city": "Ashgabat", "base_gbp": 450, "has_flights": True, "airlines": "Turkmenistan Airlines"},
    "Lebanon": {"gateway": "BEY", "city": "Beirut", "base_gbp": 240, "has_flights": True, "airlines": "MEA"},
    "Iraq": {"gateway": "EBL", "city": "Erbil", "base_gbp": 360, "has_flights": True, "airlines": "Iraqi Airways"},
    "Iran": {"gateway": "IKA", "city": "Tehran", "base_gbp": None, "has_flights": False, "airlines": "Suspended"},
    "Syria": {"gateway": "DAM", "city": "Damascus", "base_gbp": None, "has_flights": False, "airlines": "Suspended"},
    "Yemen": {"gateway": "ADE", "city": "Aden", "base_gbp": None, "has_flights": False, "airlines": "Suspended"},
    "Afghanistan": {"gateway": "KBL", "city": "Kabul", "base_gbp": None, "has_flights": False, "airlines": "Suspended"},

    # Asia & Pacific
    "Japan": {"gateway": "HND", "city": "Tokyo", "base_gbp": 560, "has_flights": True, "airlines": "British Airways / Cathay Pacific / ANA / JAL"},
    "China": {"gateway": "PVG", "city": "Shanghai", "base_gbp": 420, "has_flights": True, "airlines": "British Airways / Virgin Atlantic / Cathay Pacific"},
    "South Korea": {"gateway": "ICN", "city": "Seoul", "base_gbp": 490, "has_flights": True, "airlines": "Korean Air / Asiana / British Airways"},
    "Singapore": {"gateway": "SIN", "city": "Singapore", "base_gbp": 410, "has_flights": True, "airlines": "Singapore Airlines / British Airways / Cathay Pacific"},
    "Thailand": {"gateway": "BKK", "city": "Bangkok", "base_gbp": 430, "has_flights": True, "airlines": "British Airways / Cathay Pacific / Thai Airways"},
    "Malaysia": {"gateway": "KUL", "city": "Kuala Lumpur", "base_gbp": 440, "has_flights": True, "airlines": "Malaysia Airlines / British Airways / Qatar"},
    "Indonesia": {"gateway": "DPS", "city": "Bali", "base_gbp": 480, "has_flights": True, "airlines": "Garuda / Qatar / Singapore Airlines"},
    "Vietnam": {"gateway": "SGN", "city": "Ho Chi Minh City", "base_gbp": 470, "has_flights": True, "airlines": "Vietnam Airlines / British Airways"},
    "Philippines": {"gateway": "MNL", "city": "Manila", "base_gbp": 490, "has_flights": True, "airlines": "Philippine Airlines / Cathay Pacific"},
    "India": {"gateway": "DEL", "city": "New Delhi", "base_gbp": 380, "has_flights": True, "airlines": "British Airways / Virgin Atlantic / Air India"},
    "Pakistan": {"gateway": "ISB", "city": "Islamabad", "base_gbp": 460, "has_flights": True, "airlines": "British Airways / Qatar"},
    "Bangladesh": {"gateway": "DAC", "city": "Dhaka", "base_gbp": 510, "has_flights": True, "airlines": "Biman Bangladesh / Qatar / British Airways"},
    "Sri Lanka": {"gateway": "CMB", "city": "Colombo", "base_gbp": 450, "has_flights": True, "airlines": "SriLankan Airlines / Qatar"},
    "Nepal": {"gateway": "KTM", "city": "Kathmandu", "base_gbp": 540, "has_flights": True, "airlines": "Qatar / Flydubai"},
    "Taiwan": {"gateway": "TPE", "city": "Taipei", "base_gbp": 520, "has_flights": True, "airlines": "Cathay Pacific / EVA Air / British Airways"},
    "Hong Kong": {"gateway": "HKG", "city": "Hong Kong", "base_gbp": 440, "has_flights": True, "airlines": "Cathay Pacific / British Airways / Virgin Atlantic"},
    "Australia": {"gateway": "SYD", "city": "Sydney", "base_gbp": 720, "has_flights": True, "airlines": "British Airways / Qantas / Cathay Pacific / Singapore Airlines"},
    "New Zealand": {"gateway": "AKL", "city": "Auckland", "base_gbp": 790, "has_flights": True, "airlines": "Air New Zealand / British Airways / Singapore Airlines"},
    "Cambodia": {"gateway": "PNH", "city": "Phnom Penh", "base_gbp": 520, "has_flights": True, "airlines": "Singapore Airlines / Thai"},
    "Laos": {"gateway": "VTE", "city": "Vientiane", "base_gbp": 560, "has_flights": True, "airlines": "Thai / Vietnam Airlines"},
    "Myanmar": {"gateway": "RGN", "city": "Yangon", "base_gbp": 580, "has_flights": True, "airlines": "Thai Airways"},
    "Mongolia": {"gateway": "UBN", "city": "Ulaanbaatar", "base_gbp": 620, "has_flights": True, "airlines": "MIAT Mongolian / Turkish"},
    "Bhutan": {"gateway": "PBH", "city": "Paro", "base_gbp": 850, "has_flights": True, "airlines": "Drukair"},
    "Brunei": {"gateway": "BWN", "city": "Bandar Seri Begawan", "base_gbp": 610, "has_flights": True, "airlines": "Royal Brunei"},
    "Fiji": {"gateway": "NAN", "city": "Nadi", "base_gbp": 880, "has_flights": True, "airlines": "Fiji Airways"},
    "Papua New Guinea": {"gateway": "POM", "city": "Port Moresby", "base_gbp": 910, "has_flights": True, "airlines": "Air Niugini"},
    "New Caledonia": {"gateway": "NOU", "city": "Noumea", "base_gbp": 990, "has_flights": True, "airlines": "Aircalin"},
    "Solomon Islands": {"gateway": "HIR", "city": "Honiara", "base_gbp": 1050, "has_flights": True, "airlines": "Solomon Airlines"},
    "Vanuatu": {"gateway": "VLI", "city": "Port Vila", "base_gbp": 1020, "has_flights": True, "airlines": "Air Vanuatu"},
    "North Korea": {"gateway": "FNJ", "city": "Pyongyang", "base_gbp": None, "has_flights": False, "airlines": "Restricted"},
    "East Timor": {"gateway": "DIL", "city": "Dili", "base_gbp": 890, "has_flights": True, "airlines": "Qantas"},

    # Africa
    "South Africa": {"gateway": "CPT", "city": "Cape Town", "base_gbp": 520, "has_flights": True, "airlines": "British Airways / Norse / Virgin"},
    "Morocco": {"gateway": "RAK", "city": "Marrakech", "base_gbp": 65, "has_flights": True, "airlines": "easyJet / Ryanair / KLM"},
    "Egypt": {"gateway": "HRG", "city": "Hurghada", "base_gbp": 98, "has_flights": True, "airlines": "easyJet / Wizz Air"},
    "Kenya": {"gateway": "NBO", "city": "Nairobi", "base_gbp": 410, "has_flights": True, "airlines": "Kenya Airways / British Airways"},
    "Tunisia": {"gateway": "TUN", "city": "Tunis", "base_gbp": 88, "has_flights": True, "airlines": "easyJet / Tunisair"},
    "Algeria": {"gateway": "ALG", "city": "Algiers", "base_gbp": 130, "has_flights": True, "airlines": "Air Algerie / British Airways"},
    "Nigeria": {"gateway": "LOS", "city": "Lagos", "base_gbp": 460, "has_flights": True, "airlines": "British Airways / Virgin / Air Peace"},
    "Ghana": {"gateway": "ACC", "city": "Accra", "base_gbp": 440, "has_flights": True, "airlines": "British Airways"},
    "United Republic of Tanzania": {"gateway": "DAR", "city": "Dar es Salaam", "base_gbp": 480, "has_flights": True, "airlines": "KLM / Qatar"},
    "Ethiopia": {"gateway": "ADD", "city": "Addis Ababa", "base_gbp": 390, "has_flights": True, "airlines": "Ethiopian Airlines"},
    "Mauritius": {"gateway": "MRU", "city": "Port Louis", "base_gbp": 560, "has_flights": True, "airlines": "Air Mauritius / British Airways"},
    "Seychelles": {"gateway": "SEZ", "city": "Mahe", "base_gbp": 590, "has_flights": True, "airlines": "Emirates / Qatar"},
    "Madagascar": {"gateway": "TNR", "city": "Antananarivo", "base_gbp": 670, "has_flights": True, "airlines": "Air France / Ethiopian"},
    "Namibia": {"gateway": "WDH", "city": "Windhoek", "base_gbp": 610, "has_flights": True, "airlines": "Eurowings / Ethiopian"},
    "Botswana": {"gateway": "GBE", "city": "Gaborone", "base_gbp": 630, "has_flights": True, "airlines": "Airlink / Ethiopian"},
    "Zimbabwe": {"gateway": "HRE", "city": "Harare", "base_gbp": 540, "has_flights": True, "airlines": "Ethiopian / Emirates"},
    "Zambia": {"gateway": "LUN", "city": "Lusaka", "base_gbp": 560, "has_flights": True, "airlines": "Ethiopian / Emirates"},
    "Uganda": {"gateway": "EBB", "city": "Entebbe", "base_gbp": 450, "has_flights": True, "airlines": "Brussels / Qatar / Emirates"},
    "Rwanda": {"gateway": "KGL", "city": "Kigali", "base_gbp": 420, "has_flights": True, "airlines": "RwandAir"},
    "Senegal": {"gateway": "DSS", "city": "Dakar", "base_gbp": 380, "has_flights": True, "airlines": "Air France / TAP"},
    "Ivory Coast": {"gateway": "ABJ", "city": "Abidjan", "base_gbp": 450, "has_flights": True, "airlines": "Air France / Corsair"},
    "Cameroon": {"gateway": "DLA", "city": "Douala", "base_gbp": 510, "has_flights": True, "airlines": "Air France"},
    "Angola": {"gateway": "LAD", "city": "Luanda", "base_gbp": 580, "has_flights": True, "airlines": "TAP / Air France"},
    "Mozambique": {"gateway": "MPM", "city": "Maputo", "base_gbp": 620, "has_flights": True, "airlines": "TAP / Qatar"},
    "Gambia": {"gateway": "BJL", "city": "Banjul", "base_gbp": 310, "has_flights": True, "airlines": "TUI / Titan"},
    "Sierra Leone": {"gateway": "FNA", "city": "Freetown", "base_gbp": 520, "has_flights": True, "airlines": "Brussels Airlines"},
    "Liberia": {"gateway": "ROB", "city": "Monrovia", "base_gbp": 540, "has_flights": True, "airlines": "Brussels Airlines"},
    "Guinea": {"gateway": "CKY", "city": "Conakry", "base_gbp": 530, "has_flights": True, "airlines": "Air France / TAP"},
    "Guinea Bissau": {"gateway": "OXB", "city": "Bissau", "base_gbp": 590, "has_flights": True, "airlines": "TAP Portugal"},
    "Mali": {"gateway": "BKO", "city": "Bamako", "base_gbp": 520, "has_flights": True, "airlines": "Air France"},
    "Burkina Faso": {"gateway": "OUA", "city": "Ouagadougou", "base_gbp": 550, "has_flights": True, "airlines": "Air France / Brussels"},
    "Niger": {"gateway": "NIM", "city": "Niamey", "base_gbp": 580, "has_flights": True, "airlines": "Air France"},
    "Chad": {"gateway": "NDJ", "city": "N'Djamena", "base_gbp": 610, "has_flights": True, "airlines": "Air France / Ethiopian"},
    "Sudan": {"gateway": "KRT", "city": "Khartoum", "base_gbp": None, "has_flights": False, "airlines": "Suspended"},
    "South Sudan": {"gateway": "JUB", "city": "Juba", "base_gbp": None, "has_flights": False, "airlines": "Advisory"},
    "Somalia": {"gateway": "MGQ", "city": "Mogadishu", "base_gbp": None, "has_flights": False, "airlines": "Advisory"},
    "Somaliland": {"gateway": "HGA", "city": "Hargeisa", "base_gbp": None, "has_flights": False, "airlines": "Advisory"},
    "Eritrea": {"gateway": "ASM", "city": "Asmara", "base_gbp": 590, "has_flights": True, "airlines": "Flydubai / Ethiopian"},
    "Djibouti": {"gateway": "JIB", "city": "Djibouti", "base_gbp": 580, "has_flights": True, "airlines": "Air France / Turkish"},
    "Central African Republic": {"gateway": "BGF", "city": "Bangui", "base_gbp": None, "has_flights": False, "airlines": "Advisory"},
    "Republic of the Congo": {"gateway": "BZV", "city": "Brazzaville", "base_gbp": 560, "has_flights": True, "airlines": "Air France"},
    "Democratic Republic of the Congo": {"gateway": "FIH", "city": "Kinshasa", "base_gbp": 570, "has_flights": True, "airlines": "Brussels / Air France"},
    "Gabon": {"gateway": "LBV", "city": "Libreville", "base_gbp": 550, "has_flights": True, "airlines": "Air France"},
    "Equatorial Guinea": {"gateway": "SSG", "city": "Malabo", "base_gbp": 620, "has_flights": True, "airlines": "Air France"},
    "Benin": {"gateway": "COO", "city": "Cotonou", "base_gbp": 510, "has_flights": True, "airlines": "Air France / Brussels"},
    "Togo": {"gateway": "LFW", "city": "Lome", "base_gbp": 520, "has_flights": True, "airlines": "Air France / Brussels"},
    "Burundi": {"gateway": "BJM", "city": "Bujumbura", "base_gbp": 580, "has_flights": True, "airlines": "Brussels Airlines"},
    "Malawi": {"gateway": "LLW", "city": "Lilongwe", "base_gbp": 620, "has_flights": True, "airlines": "Ethiopian Airlines"},
    "Mauritania": {"gateway": "NKC", "city": "Nouakchott", "base_gbp": 490, "has_flights": True, "airlines": "Air France"},
    "Western Sahara": {"gateway": "VIL", "city": "Dakhla", "base_gbp": None, "has_flights": False, "airlines": "Restricted"},
    "Swaziland": {"gateway": "SHO", "city": "King Mswati III", "base_gbp": 660, "has_flights": True, "airlines": "Airlink"},
    "Lesotho": {"gateway": "MSU", "city": "Maseru", "base_gbp": 680, "has_flights": True, "airlines": "Airlink"},

    # Uninhabited / Polar / Disputed
    "Antarctica": {"gateway": None, "city": "Antarctica", "base_gbp": None, "has_flights": False, "airlines": "No Commercial Service"},
    "French Southern and Antarctic Lands": {"gateway": None, "city": "Kerguelen", "base_gbp": None, "has_flights": False, "airlines": "No Commercial Service"},
    "Northern Cyprus": {"gateway": "ECN", "city": "Ercan", "base_gbp": 160, "has_flights": True, "airlines": "Pegasus via Turkey"},
    "West Bank": {"gateway": None, "city": "Ramallah", "base_gbp": None, "has_flights": False, "airlines": "No Commercial Airport"}
}

MONTH_TARGET_DATES = {
    "2026-11": {
        "short": ("2026-11-20", "2026-11-22", "20–22 Nov 2026 (Weekend Break)"),
        "long": ("2026-11-20", "2026-11-29", "20–29 Nov 2026 (9-Day Trip)"),
    },
    "2026-12": {
        "short": ("2026-12-11", "2026-12-13", "11–13 Dec 2026 (Weekend Break)"),
        "long": ("2026-12-11", "2026-12-20", "11–20 Dec 2026 (9-Day Trip)"),
    },
    "2027-01": {
        "short": ("2027-01-15", "2027-01-17", "15–17 Jan 2027 (Weekend Break)"),
        "long": ("2027-01-15", "2027-01-24", "15–24 Jan 2027 (9-Day Trip)"),
    },
    "2027-02": {
        "short": ("2027-02-12", "2027-02-14", "12–14 Feb 2027 (Weekend Break)"),
        "long": ("2027-02-12", "2027-02-21", "12–21 Feb 2027 (9-Day Trip)"),
    },
    "2027-03": {
        "short": ("2027-03-12", "2027-03-14", "12–14 Mar 2027 (Weekend Break)"),
        "long": ("2027-03-12", "2027-03-21", "12–21 Mar 2027 (9-Day Trip)"),
    },
}

def get_country_destination_data(country_name, origin="BRS", pricing_engine=None, all_trips=None, month_filter="SOONEST", custom_start_date=None, custom_end_date=None):
    """Retrieves flight destination info, gateway, and pricing status for any country.
    Matches aliases, checks curated hockey trips first according to month_filter or custom dates,
    then global gateway catalog.

    month_filter options:
        'SOONEST': Soonest upcoming fixtures (November 2026)
        'LOWEST' or 'ALL': Lowest verified fare across the entire season
        '2026-11', '2026-12', '2027-01', '2027-02', '2027-03': Specific month
        'CUSTOM': Uses custom_start_date and custom_end_date
    """
    from datetime import datetime
    norm = (country_name or "").strip().lower()
    
    # 1. Alias normalizations
    alias_map = {
        "czech republic": "Czechia",
        "united kingdom": "United Kingdom",
        "uk": "United Kingdom",
        "uk (eihl)": "United Kingdom",
        "united states of america": "United States of America",
        "united states": "United States of America",
        "usa": "United States of America",
        "republic of serbia": "Republic of Serbia",
        "serbia": "Republic of Serbia",
        "macedonia": "Macedonia",
        "north macedonia": "Macedonia",
        "toronto": "Canada (Toronto)",
        "montreal": "Canada (Montreal)",
        "vancouver": "Canada (Vancouver)",
        "calgary": "Canada (Calgary)",
        "edmonton": "Canada (Edmonton)",
        "ottawa": "Canada (Ottawa)",
    }
    target_key = alias_map.get(norm, country_name)

    # 2. Check for curated hockey packages
    if all_trips and pricing_engine:
        matching_trips = [
            t for t in all_trips
            if norm in t.get("country", "").lower()
            or t.get("country", "").lower() in norm
            or (norm in ["czech republic", "czechia"] and "czech" in t.get("country", "").lower())
            or (norm in ["united kingdom", "uk", "uk (eihl)"] and "uk" in t.get("country", "").lower())
            or (norm in ["united states of america", "united states", "usa"] and ("united states" in t.get("country", "").lower() or "usa" in t.get("country", "").lower()))
            or (norm in ["canada"] and "canada" in t.get("country", "").lower())
        ]
        if matching_trips:
            candidates = matching_trips
            if custom_start_date and custom_end_date:
                # Custom date matching: match fixtures in that month or period
                c_month = custom_start_date[:7]
                custom_matched = [t for t in matching_trips if t.get("start_date", "").startswith(c_month)]
                candidates = custom_matched if custom_matched else None
            elif month_filter and month_filter not in ["LOWEST", "ALL"]:
                if month_filter == "SOONEST":
                    # Pick earliest upcoming month that has trips for this country
                    min_date = min(t.get("start_date", "9999-99-99") for t in matching_trips)
                    earliest_month = min_date[:7]
                    candidates = [t for t in matching_trips if t.get("start_date", "").startswith(earliest_month)]
                else:
                    # Specific month prefix (e.g. '2026-11')
                    prefix = str(month_filter).strip()
                    month_matched = [t for t in matching_trips if t.get("start_date", "").startswith(prefix)]
                    candidates = month_matched if month_matched else None

            if candidates:
                # Found hockey packages matching criteria - find lowest verified fare
                lowest_trip = min(
                    candidates,
                    key=lambda t: (
                        pricing_engine.get_trip_pricing(t, origin_override=origin).get("flight_gbp") is None,
                        pricing_engine.get_trip_pricing(t, origin_override=origin).get("flight_gbp") or 9999
                    )
                )
                pricing = pricing_engine.get_trip_pricing(lowest_trip, origin_override=origin)
                s_date = custom_start_date if (custom_start_date and custom_end_date) else (lowest_trip.get("start_date") or "2026-11-20")
                e_date = custom_end_date if (custom_start_date and custom_end_date) else (lowest_trip.get("end_date") or "2026-11-22")
                gw = pricing.get("out_airport") or lowest_trip.get("out_airport", "BER")
                ret_ap = pricing.get("ret_airport") or lowest_trip.get("ret_airport") or gw

                try:
                    d1 = datetime.strptime(s_date, "%Y-%m-%d")
                    d2 = datetime.strptime(e_date, "%Y-%m-%d")
                    nights = max(1, (d2 - d1).days)
                    days = nights + 1
                    if nights <= 3:
                        dates_fmt = f"{d1.day}–{d2.day} {d1.strftime('%b %Y')} ({nights}-Night Weekend Break)"
                    else:
                        dates_fmt = f"{d1.day}–{d2.day} {d1.strftime('%b %Y')} ({days}-Day Trip / {nights} Nights)"
                except Exception:
                    dates_fmt = f"{s_date} to {e_date}"

                is_lh = (country_name in LONG_HAUL_DESTINATIONS) or ("canada" in norm) or ("united states" in norm) or (gw in ["YYZ", "YUL", "YVR", "YYC", "YEG", "JFK", "BOS", "ORD", "HND", "HKG", "SIN"])
                return {
                    "country": country_name,
                    "status": "found",
                    "price_gbp": pricing.get("flight_gbp"),
                    "city": lowest_trip.get("city", "Europe"),
                    "gateway": gw,
                    "ret_gateway": ret_ap,
                    "airlines": lowest_trip.get("flights", "Direct European Flights"),
                    "is_hockey": True,
                    "hockey_count": len(matching_trips),
                    "is_live": pricing.get("is_live", False),
                    "start_date": s_date,
                    "end_date": e_date,
                    "dates_formatted": dates_fmt,
                    "trip_title": lowest_trip.get("title", ""),
                    "is_long_haul": is_lh,
                    "is_direct": True,
                    "direct_hub": None,
                    "direct_hub_price": None
                }

    # 3. Check Global Destination Catalog
    info = WORLD_COUNTRY_GATEWAYS.get(country_name) or WORLD_COUNTRY_GATEWAYS.get(target_key)
    if not info:
        # Search by substring
        for k, v in WORLD_COUNTRY_GATEWAYS.items():
            if k.lower() in norm or norm in k.lower():
                info = v
                break

    if not info or not info.get("has_flights") or not info.get("base_gbp"):
        return {
            "country": country_name,
            "status": "no_flights",
            "price_gbp": None,
            "city": country_name,
            "gateway": None,
            "airlines": "No direct scheduled routes",
            "is_hockey": False,
            "start_date": None,
            "end_date": None,
            "dates_formatted": "No Scheduled Route"
        }

    gw = info.get("gateway")
    # For Switzerland from Bristol, use BSL (Basel) where direct low-cost flights operate
    if country_name in ["Switzerland"] and origin == "BRS":
        gw = "BSL"

    if custom_start_date and custom_end_date:
        s_date = custom_start_date
        e_date = custom_end_date
        try:
            d1 = datetime.strptime(s_date, "%Y-%m-%d")
            d2 = datetime.strptime(e_date, "%Y-%m-%d")
            nights = max(1, (d2 - d1).days)
            days = nights + 1
            is_long_haul = (country_name in LONG_HAUL_DESTINATIONS) or (info.get("base_gbp", 0) > 180) or days > 4
            if nights <= 3:
                dates_fmt = f"{d1.day}–{d2.day} {d1.strftime('%b %Y')} ({nights}-Night Weekend Break)"
            else:
                dates_fmt = f"{d1.day}–{d2.day} {d1.strftime('%b %Y')} ({days}-Day Trip / {nights} Nights)"
        except Exception:
            dates_fmt = f"{s_date} to {e_date}"
            is_long_haul = (country_name in LONG_HAUL_DESTINATIONS) or (info.get("base_gbp", 0) > 180)
    else:
        is_long_haul = (country_name in LONG_HAUL_DESTINATIONS) or (info.get("base_gbp", 0) > 180)
        m_key = month_filter if month_filter in MONTH_TARGET_DATES else ("2026-12" if month_filter in ["LOWEST", "ALL"] else "2026-11")
        target_info = MONTH_TARGET_DATES.get(m_key, MONTH_TARGET_DATES["2026-11"])
        if is_long_haul:
            s_date, e_date, dates_fmt = target_info["long"]
        else:
            s_date, e_date, dates_fmt = target_info["short"]

    direct_set = ORIGIN_DIRECT_COUNTRIES.get(origin)
    is_direct = (direct_set is None) or (country_name in direct_set) or (target_key in direct_set)

    factor = ORIGIN_HUB_FACTORS.get(origin, 1.0)
    base_fare = info["base_gbp"]

    # Calculate London direct benchmark
    direct_hub = "LON"
    direct_hub_price = int(round(base_fare * ORIGIN_HUB_FACTORS.get("LON", 0.82)))

    if is_direct:
        calculated_price = int(round(base_fare * factor))
        airlines = info.get("airlines", "Commercial Airlines")
    else:
        # For regional UK origins without direct scheduled low-cost routes (e.g. Morocco, Baltics, Balkans from BRS),
        # calibrate baseline to connecting flight levels if not departing from London or direct hubs
        if country_name in ["Morocco", "Egypt", "Tunisia"]:
            calculated_price = 480
            airlines = "KLM / Transavia (Connecting via AMS)"
        elif is_long_haul or country_name in LONG_HAUL_DESTINATIONS:
            calculated_price = max(420, int(round(base_fare * 1.35)))
            airlines = "KLM / Air France / Delta (Connecting via AMS)"
        else:
            calculated_price = max(260, int(round(base_fare * 2.2)))
            airlines = "KLM / Air France (Connecting via AMS/CDG)"

    # Check pricing engine cache if available
    is_live = False
    if pricing_engine and hasattr(pricing_engine, "cache") and gw:
        exact_key = f"{origin}_{gw}_{gw}_{s_date}_{e_date}"
        if exact_key in pricing_engine.cache and isinstance(pricing_engine.cache[exact_key], dict):
            entry = pricing_engine.cache[exact_key]
            calculated_price = entry.get("price_gbp", calculated_price)
            if entry.get("airlines"):
                airlines = entry["airlines"]
            if "is_direct" in entry:
                is_direct = entry["is_direct"]
            is_live = True
        else:
            for k, v in pricing_engine.cache.items():
                if k.startswith(f"{origin}_{gw}") and isinstance(v, dict) and "price_gbp" in v:
                    if s_date in k or not is_live:
                        calculated_price = v["price_gbp"]
                        if v.get("airlines"):
                            airlines = v["airlines"]
                        if "is_direct" in v:
                            is_direct = v["is_direct"]
                        is_live = True
                        if s_date in k:
                            break

    return {
        "country": country_name,
        "status": "found",
        "price_gbp": calculated_price,
        "city": info.get("city", country_name),
        "gateway": gw,
        "ret_gateway": gw,
        "airlines": airlines,
        "is_hockey": False,
        "is_live": is_live,
        "start_date": s_date,
        "end_date": e_date,
        "dates_formatted": dates_fmt,
        "is_long_haul": is_long_haul,
        "is_direct": is_direct,
        "direct_hub": direct_hub if not is_direct else None,
        "direct_hub_price": direct_hub_price if not is_direct else None
    }

get_world_flight_price = get_country_destination_data


