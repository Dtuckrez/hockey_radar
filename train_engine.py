# -*- coding: utf-8 -*-
"""European Ice Hockey Inter-City Rail Engine.
Provides station-to-station journey times, train frequencies, operators, ticket prices,
regional rail pass hacks, and official booking deep links.
"""

# Master Database of European Hockey City-to-City Train Connections
TRAIN_ROUTES = [
    {
        "id": "vie-bts",
        "city_a": "Vienna",
        "city_b": "Bratislava",
        "country": "Austria / Slovakia",
        "from_station": "Wien Hauptbahnhof (Hbf)",
        "to_station": "Bratislava Hlavná stanica / Petržalka",
        "duration": "55 mins",
        "duration_mins": 55,
        "frequency": "Every 30–60 mins",
        "operator": "ÖBB Railjet / ZSSK REX",
        "price_eur": 11.80,
        "price_gbp": 9.90,
        "pass_hack": "Bratislava-Ticket (ÖBB): €18 return includes all Bratislava public transport (trams & buses) for the day!",
        "booking_url": "https://www.oebb.at",
        "coords": [(48.2435, 16.4258), (48.1590, 17.1350)]
    },
    {
        "id": "bts-brn",
        "city_a": "Bratislava",
        "city_b": "Brno",
        "country": "Slovakia / Czechia",
        "from_station": "Bratislava Hlavná stanica",
        "to_station": "Brno Hlavní nádraží",
        "duration": "1h 24m",
        "duration_mins": 84,
        "frequency": "Hourly direct EuroCity / RegioJet",
        "operator": "České dráhy (ČD EC) / RegioJet",
        "price_eur": 8.00,
        "price_gbp": 6.80,
        "pass_hack": "RegioJet standard ticket includes free Illy coffee, bottled water, and entertainment screen.",
        "booking_url": "https://www.regiojet.com",
        "coords": [(48.1590, 17.1350), (49.1951, 16.6068)]
    },
    {
        "id": "vie-brn",
        "city_a": "Vienna",
        "city_b": "Brno",
        "country": "Austria / Czechia",
        "from_station": "Wien Hbf",
        "to_station": "Brno Hlavní nádraží",
        "duration": "1h 28m",
        "duration_mins": 88,
        "frequency": "Every 2 hours direct Railjet",
        "operator": "ÖBB Railjet / RegioJet",
        "price_eur": 14.50,
        "price_gbp": 12.20,
        "pass_hack": "Booking 3+ days ahead on cd.cz (Czech Railways) is often 40% cheaper than oebb.at for the exact same train!",
        "booking_url": "https://www.cd.cz",
        "coords": [(48.2435, 16.4258), (49.1951, 16.6068)]
    },
    {
        "id": "cgn-dus",
        "city_a": "Cologne",
        "city_b": "Düsseldorf",
        "country": "Germany",
        "from_station": "Köln Hbf / Köln Messe/Deutz (LANXESS Arena)",
        "to_station": "Düsseldorf Hbf (near PSD Bank Dome)",
        "duration": "24 mins",
        "duration_mins": 24,
        "frequency": "Every 10–15 mins (RE1, RE5, S-Bahn, ICE)",
        "operator": "Deutsche Bahn (DB Regio / ICE)",
        "price_eur": 8.80,
        "price_gbp": 7.40,
        "pass_hack": "Deutschland-Ticket (€49/mo) or VRS/VRR Day Ticket covers all RE/RB trains between both cities plus all matchday trams!",
        "booking_url": "https://www.bahn.de",
        "coords": [(50.9383, 6.9829), (51.2725, 6.7725)]
    },
    {
        "id": "cgn-til",
        "city_a": "Cologne",
        "city_b": "Tilburg",
        "country": "Germany / Netherlands",
        "from_station": "Köln Hbf",
        "to_station": "Tilburg Centraal (Trappers)",
        "duration": "1h 55m",
        "duration_mins": 115,
        "frequency": "Hourly with 1 quick change at Venlo or Breda",
        "operator": "DB / NS International",
        "price_eur": 19.50,
        "price_gbp": 16.50,
        "pass_hack": "Book on NS International or bahn.de using 'Super Sparpreis Europa' saver fares.",
        "booking_url": "https://www.nsinternational.com",
        "coords": [(50.9383, 6.9829), (51.5606, 5.0919)]
    },
    {
        "id": "muc-agb",
        "city_a": "Munich",
        "city_b": "Augsburg",
        "country": "Germany",
        "from_station": "München Hbf",
        "to_station": "Augsburg Hbf (Curt-Frenzel-Stadion)",
        "duration": "32 mins",
        "duration_mins": 32,
        "frequency": "Every 15–20 mins (ICE, RE, BRB)",
        "operator": "Deutsche Bahn / Go-Ahead Bayern",
        "price_eur": 13.90,
        "price_gbp": 11.80,
        "pass_hack": "Bayern-Ticket: €29 for 1 person (plus only €10 per additional friend up to 5 people!) gives unlimited rail all day across Bavaria!",
        "booking_url": "https://www.bahn.de",
        "coords": [(48.1742, 11.5516), (48.3740, 10.8870)]
    },
    {
        "id": "muc-nue",
        "city_a": "Munich",
        "city_b": "Nuremberg",
        "country": "Germany",
        "from_station": "München Hbf",
        "to_station": "Nürnberg Hbf (Ice Tigers)",
        "duration": "1h 05m",
        "duration_mins": 65,
        "frequency": "Every 30 mins direct ICE high-speed",
        "operator": "Deutsche Bahn ICE",
        "price_eur": 21.00,
        "price_gbp": 17.80,
        "pass_hack": "München-Nürnberg-Express (RE) takes 1h 45m and is 100% covered by regional tickets and Bayern-Ticket.",
        "booking_url": "https://www.bahn.de",
        "coords": [(48.1742, 11.5516), (49.4456, 11.0829)]
    },
    {
        "id": "muc-szg",
        "city_a": "Munich",
        "city_b": "Salzburg",
        "country": "Germany / Austria",
        "from_station": "München Hbf / Ost",
        "to_station": "Salzburg Hbf (Eisarena)",
        "duration": "1h 28m",
        "duration_mins": 88,
        "frequency": "Hourly direct (BRB regional or DB/ÖBB EuroCity)",
        "operator": "BRB (Bayerische Regiobahn) / ÖBB",
        "price_eur": 18.00,
        "price_gbp": 15.20,
        "pass_hack": "Groundhopper Hack: The German 'Bayern-Ticket' is officially valid all the way into Salzburg Hbf in Austria!",
        "booking_url": "https://www.bahn.de",
        "coords": [(48.1742, 11.5516), (47.8105, 13.0573)]
    },
    {
        "id": "brn-lsn",
        "city_a": "Bern",
        "city_b": "Lausanne",
        "country": "Switzerland",
        "from_station": "Bern Bahnhof (near PostFinance Arena)",
        "to_station": "Lausanne Gare (Vaudoise Aréna)",
        "duration": "1h 08m",
        "duration_mins": 68,
        "frequency": "Every 30 mins direct InterCity (IC1)",
        "operator": "SBB CFF FFS (Swiss Federal Railways)",
        "price_eur": 24.50,
        "price_gbp": 20.80,
        "pass_hack": "Swiss Saver Day Pass (Sparbillette) purchased in advance drops the fare to 29 CHF (~£26) for the whole Swiss network.",
        "booking_url": "https://www.sbb.ch",
        "coords": [(46.9585, 7.4646), (46.5270, 6.5780)]
    },
    {
        "id": "gva-lsn",
        "city_a": "Geneva",
        "city_b": "Lausanne",
        "country": "Switzerland",
        "from_station": "Genève Cornavin (Vernets)",
        "to_station": "Lausanne Gare (Vaudoise)",
        "duration": "36 mins",
        "duration_mins": 36,
        "frequency": "Every 12–15 mins along Lake Geneva",
        "operator": "SBB CFF FFS",
        "price_eur": 18.00,
        "price_gbp": 15.30,
        "pass_hack": "Scenic double-decker train runs directly along the shores of Lake Geneva with views of Mont Blanc.",
        "booking_url": "https://www.sbb.ch",
        "coords": [(46.1950, 6.1265), (46.5270, 6.5780)]
    },
    {
        "id": "gva-frib",
        "city_a": "Geneva",
        "city_b": "Fribourg",
        "country": "Switzerland",
        "from_station": "Genève Cornavin",
        "to_station": "Fribourg / Freiburg (BCF Arena Gottéron)",
        "duration": "1h 18m",
        "duration_mins": 78,
        "frequency": "Every 30 mins direct IC1",
        "operator": "SBB CFF FFS",
        "price_eur": 28.00,
        "price_gbp": 23.80,
        "pass_hack": "Crosses the bilingual German/French 'Röstigraben' cultural divide in under an hour.",
        "booking_url": "https://www.sbb.ch",
        "coords": [(46.1950, 6.1265), (46.8120, 7.1510)]
    },
    {
        "id": "bsl-brn",
        "city_a": "Basel",
        "city_b": "Bern",
        "country": "Switzerland",
        "from_station": "Basel SBB",
        "to_station": "Bern Bahnhof",
        "duration": "55 mins",
        "duration_mins": 55,
        "frequency": "Every 30 mins direct InterCity",
        "operator": "SBB CFF FFS",
        "price_eur": 26.00,
        "price_gbp": 22.00,
        "pass_hack": "Perfect for flying into Basel (BSL) on Friday and taking a fast SBB train to the match in Bern.",
        "booking_url": "https://www.sbb.ch",
        "coords": [(47.5474, 7.5896), (46.9585, 7.4646)]
    },
    {
        "id": "lug-amb",
        "city_a": "Lugano",
        "city_b": "Ambri",
        "country": "Switzerland",
        "from_station": "Lugano Stazione",
        "to_station": "Ambrì-Piotta Stazione (Gottardo Arena)",
        "duration": "42 mins",
        "duration_mins": 42,
        "frequency": "Hourly TILO regional train up the Leventina Valley",
        "operator": "TILO / SBB",
        "price_eur": 15.00,
        "price_gbp": 12.80,
        "pass_hack": "The historic Leventina mountain railway drops you 300 metres from the cult wooden barn of HC Ambri-Piotta.",
        "booking_url": "https://www.sbb.ch",
        "coords": [(46.0125, 8.9632), (46.5160, 8.7060)]
    },
    {
        "id": "prg-kla",
        "city_a": "Prague",
        "city_b": "Kladno",
        "country": "Czechia",
        "from_station": "Praha-Veleslavín / Masarykovo",
        "to_station": "Kladno město (Jágr's ČEZ Stadion)",
        "duration": "32 mins",
        "duration_mins": 32,
        "frequency": "Every 20–30 mins (ČD train & fast bus 300)",
        "operator": "České dráhy (ČD) / PID Prague Transport",
        "price_eur": 1.90,
        "price_gbp": 1.60,
        "pass_hack": "Included in Prague 24h PID transit ticket zone extension for only 40 CZK (~£1.40)!",
        "booking_url": "https://www.cd.cz",
        "coords": [(50.1051, 14.4932), (50.1440, 14.0950)]
    },
    {
        "id": "prg-par",
        "city_a": "Prague",
        "city_b": "Pardubice",
        "country": "Czechia",
        "from_station": "Praha Hlavní nádraží (O2 Arena metro line)",
        "to_station": "Pardubice Hlavní nádraží (Enteria Arena)",
        "duration": "54 mins",
        "duration_mins": 54,
        "frequency": "Every 15–20 mins (ČD Pendolino, RegioJet, Leo Express)",
        "operator": "ČD / RegioJet / Leo Express",
        "price_eur": 5.00,
        "price_gbp": 4.20,
        "pass_hack": "Czech main railway trunk line: trains are plush, rapid, and draft Czech beer is served at your seat for ~£1.80!",
        "booking_url": "https://www.cd.cz",
        "coords": [(50.1051, 14.4932), (50.0343, 15.7812)]
    },
    {
        "id": "cph-mal",
        "city_a": "Copenhagen",
        "city_b": "Malmö",
        "country": "Denmark / Sweden",
        "from_station": "København H / CPH Airport (Kastrup)",
        "to_station": "Malmö Hyllie (Malmö Arena is 50m from station!)",
        "duration": "24 mins from CPH Airport / 35m from Central",
        "duration_mins": 35,
        "frequency": "Every 15–20 mins (24/7 across the Øresund Bridge)",
        "operator": "Øresundståg / DSB / Skånetrafiken",
        "price_eur": 12.50,
        "price_gbp": 10.60,
        "pass_hack": "Crosses the spectacular 8km Øresund Bridge. Malmö Hyllie station is directly underneath Malmö Arena!",
        "booking_url": "https://www.oresundstag.se",
        "coords": [(55.6790, 12.4480), (55.5663, 12.9754)]
    },
    {
        "id": "inn-bol",
        "city_a": "Innsbruck",
        "city_b": "Bolzano",
        "country": "Austria / Italy",
        "from_station": "Innsbruck Hbf",
        "to_station": "Bolzano / Bozen (Sparkasse Arena)",
        "duration": "1h 22m",
        "duration_mins": 82,
        "frequency": "Every hour direct EuroCity / regional",
        "operator": "ÖBB EuroCity / Trenitalia",
        "price_eur": 15.50,
        "price_gbp": 13.20,
        "pass_hack": "Spectacular Alpine Brenner Pass railway winding through snow-capped Tyrolean peaks.",
        "booking_url": "https://www.oebb.at",
        "coords": [(47.2582, 11.4093), (46.4795, 11.3254)]
    },
    {
        "id": "bol-cor",
        "city_a": "Bolzano",
        "city_b": "Cortina",
        "country": "Italy",
        "from_station": "Bolzano / Bozen Stazione",
        "to_station": "Cortina d'Ampezzo (Historic 1956 Olympic Rink)",
        "duration": "1h 50m",
        "duration_mins": 110,
        "frequency": "Regular scenic Dolomiti rail/bus connections",
        "operator": "SAD Dolomiti / Cortina Express",
        "price_eur": 14.00,
        "price_gbp": 11.90,
        "pass_hack": "Winds directly through the heart of the Italian Dolomites past UNESCO World Heritage peaks.",
        "booking_url": "https://www.suedtirolmobil.info",
        "coords": [(46.4795, 11.3254), (46.5440, 12.1330)]
    },
    {
        "id": "par-ami",
        "city_a": "Paris",
        "city_b": "Amiens",
        "country": "France",
        "from_station": "Paris Gare du Nord",
        "to_station": "Amiens Gare (Coliséum Gothiques)",
        "duration": "1h 06m",
        "duration_mins": 66,
        "frequency": "Hourly direct TER Hauts-de-France",
        "operator": "SNCF TER",
        "price_eur": 15.00,
        "price_gbp": 12.80,
        "pass_hack": "TER tickets bought in advance or for youth/groups start from just €10.",
        "booking_url": "https://www.sncf-connect.com",
        "coords": [(49.0345, 2.0673), (49.8940, 2.2950)]
    },
    {
        "id": "gnb-lys",
        "city_a": "Grenoble",
        "city_b": "Lyon",
        "country": "France",
        "from_station": "Grenoble Gare",
        "to_station": "Lyon Part-Dieu / Jean Macé",
        "duration": "1h 14m",
        "duration_mins": 74,
        "frequency": "Every 30 mins direct TER Auvergne-Rhône-Alpes",
        "operator": "SNCF TER",
        "price_eur": 17.50,
        "price_gbp": 14.80,
        "pass_hack": "Allows combining Brûleurs de Loups Grenoble (Friday) with Lyon Lions (Sunday) on a single flight into Lyon/Grenoble.",
        "booking_url": "https://www.sncf-connect.com",
        "coords": [(45.1611, 5.7335), (45.7420, 4.8210)]
    },
    {
        "id": "krk-kat",
        "city_a": "Krakow",
        "city_b": "Katowice",
        "country": "Poland",
        "from_station": "Kraków Główny",
        "to_station": "Katowice Dworzec (Spodek / Satelita)",
        "duration": "46 mins",
        "duration_mins": 46,
        "frequency": "Every 20–30 mins direct",
        "operator": "Koleje Śląskie / PKP Intercity",
        "price_eur": 4.00,
        "price_gbp": 3.40,
        "pass_hack": "Modern high-speed regional train costs only 16 PLN (~£3.40) and connects the Krakow and Upper Silesia hockey hotbeds.",
        "booking_url": "https://www.intercity.pl",
        "coords": [(50.0586, 19.9438), (50.2660, 19.0250)]
    },
    {
        "id": "bud-szk",
        "city_a": "Budapest",
        "city_b": "Székesfehérvár",
        "country": "Hungary",
        "from_station": "Budapest-Déli / Kelenföld",
        "to_station": "Székesfehérvár (Alba Aréna)",
        "duration": "42 mins",
        "duration_mins": 42,
        "frequency": "Every 30 mins direct fast train",
        "operator": "MÁV-START (Hungarian State Railways)",
        "price_eur": 2.50,
        "price_gbp": 2.10,
        "pass_hack": "Tickets in the official 'MÁV' smartphone app receive a 10% discount and cost ~950 HUF (£2.10)!",
        "booking_url": "https://jegy.mav.hu",
        "coords": [(47.4730, 19.0550), (47.1955, 18.4231)]
    },
    {
        "id": "gla-edi",
        "city_a": "Glasgow",
        "city_b": "Edinburgh",
        "country": "UK (Scotland)",
        "from_station": "Glasgow Queen Street",
        "to_station": "Edinburgh Waverley",
        "duration": "48 mins",
        "duration_mins": 48,
        "frequency": "Every 15 mins direct express",
        "operator": "ScotRail",
        "price_eur": 17.50,
        "price_gbp": 14.90,
        "pass_hack": "Off-peak day return tickets are valid anytime on weekends.",
        "booking_url": "https://www.scotrail.co.uk",
        "coords": [(55.8778, -4.3644), (55.9500, -3.3725)]
    },
    {
        "id": "edi-fif",
        "city_a": "Edinburgh",
        "city_b": "Fife (Kirkcaldy)",
        "country": "UK (Scotland)",
        "from_station": "Edinburgh Waverley / Haymarket",
        "to_station": "Kirkcaldy Railway Station (Fife Ice Arena)",
        "duration": "38 mins",
        "duration_mins": 38,
        "frequency": "Every 30 mins direct",
        "operator": "ScotRail",
        "price_eur": 13.00,
        "price_gbp": 11.20,
        "pass_hack": "Crosses the UNESCO World Heritage Forth Rail Bridge directly before arriving in Kirkcaldy.",
        "booking_url": "https://www.scotrail.co.uk",
        "coords": [(55.9500, -3.3725), (56.1270, -3.1550)]
    }
]

class TrainEngine:
    def __init__(self):
        self.routes = TRAIN_ROUTES

    def get_all_routes(self):
        return self.routes

    def get_all_cities(self):
        cities = set()
        for r in self.routes:
            cities.add(r["city_a"])
            cities.add(r["city_b"])
        return sorted(list(cities))

    def get_destinations_for_city(self, city):
        destinations = []
        for r in self.routes:
            if r["city_a"].lower() == city.lower():
                destinations.append(r["city_b"])
            elif r["city_b"].lower() == city.lower():
                destinations.append(r["city_a"])
        return sorted(destinations)

    def find_route(self, city_a, city_b):
        a_low = city_a.lower().strip()
        b_low = city_b.lower().strip()
        for r in self.routes:
            ra = r["city_a"].lower()
            rb = r["city_b"].lower()
            if (ra == a_low and rb == b_low) or (ra == b_low and rb == a_low):
                return r
        return None

    def find_routes_for_trip(self, item):
        """Matches inter-city train connections for double-header or cross-border hockey trips."""
        matched = []
        title_text = (item.get("title", "") + " " + item.get("city", "") + " " + item.get("transit", "")).lower()

        for r in self.routes:
            ca = r["city_a"].lower()
            cb = r["city_b"].lower()
            # If both cities appear in trip details
            if ca in title_text and cb in title_text:
                matched.append(r)
        return matched

    def get_popular_corridors(self):
        """Top popular groundhopper train routes."""
        popular_ids = ["vie-bts", "cgn-dus", "muc-agb", "brn-lsn", "prg-par", "cph-mal", "krk-kat"]
        return [r for r in self.routes if r["id"] in popular_ids]


if __name__ == "__main__":
    te = TrainEngine()
    print("Train Engine loaded! Total routes:", len(te.get_all_routes()))
    print("Available cities:", len(te.get_all_cities()))
    sample = te.find_route("Vienna", "Bratislava")
    print("Sample route (Vienna -> Bratislava):", sample["duration"], sample["operator"], sample["price_gbp"])
