# -*- coding: utf-8 -*-
"""City Break, Nightlife & Companion Intelligence Engine.
Provides authentic 48-hour city break guides, hidden nightlife & speakeasies,
and curated non-sport companion guides (thermal spas, boutique shopping, arts)
across all European destinations.
"""

CITY_INTEL_DB = {
    "Berlin": {
        "tagline": "Underground club culture, third-wave coffee, cold war history & vibrant indie courtyards.",
        "neighborhoods": [
            {
                "name": "Friedrichshain & Boxhagener Platz",
                "vibe": "Indie bookshops, Sunday flea market, communist boulevards & raw graffiti courtyards.",
                "tip": "Wander Simon-Dach-Straße for casual craft bars, then walk across the iconic double-deck Oberbaumbrücke."
            },
            {
                "name": "Kreuzberg (SO36 & Paul-Lincke-Ufer)",
                "vibe": "Canal-side cafes, street art murals, Turkish bakeries and vibrant alternative record stores.",
                "tip": "Grab a cold drink at a local Späti and sit by the Landwehrkanal as the sun sets."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "The Barn (Neukölln / Mitte)",
                "type": "Specialty Coffee Roaster",
                "highlight": "Strictly single-origin pour-overs, flat whites and Scandinavian minimalist sourdough pastries."
            },
            {
                "name": "Zeit für Brot",
                "type": "Artisan Organic Bakery",
                "highlight": "World-famous warm, gooey swirled cinnamon buns (Zimtschnecken) with white chocolate or apple."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Tempelhofer Feld — an abandoned Cold War airfield runway turned into a massive community park for cycling and beer gardens.",
            "skip_trap": "Checkpoint Charlie — overpriced fake actors posing for paid photos; visit the authentic Berlin Wall Memorial at Bernauer Straße instead."
        },
        "nightlife": [
            {
                "name": "Buck and Breck (Brunnenstraße)",
                "type": "Hidden Speakeasy",
                "vibe": "Discreet buzzer door next to a police station. Custom tailored bourbon and rye cocktails."
            },
            {
                "name": "Klunkerkranich (Neukölln)",
                "type": "Rooftop Community Garden & Bar",
                "vibe": "Perched on top of a multi-storey shopping parking deck with panoramic sunset views over the Berlin skyline."
            }
        ],
        "late_night_food": [
            {
                "name": "Mustafa's Gemüse Kebap (Mehringdamm)",
                "hours": "Open until 3:00 AM",
                "item": "Roasted vegetable chicken döner with fresh mint, lemon squeeze and grated sheep feta."
            },
            {
                "name": "Curry 36 (Mehringdamm)",
                "hours": "Open until 4:00 AM",
                "item": "Traditional steaming currywurst without skin (ohne Darm) drenched in spicy house sauce."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "Vabali Spa Berlin",
                    "type": "Balinese Wellness Sanctuary",
                    "detail": "20,000 sqm oasis of bamboo saunas, heated outdoor plunge pools, and silent relaxation rooms near the main station."
                },
                {
                    "name": "Liquidrom",
                    "type": "Futuristic Saltwater Dome",
                    "detail": "Float weightlessly in a dim thermal saltwater pool with underwater ambient music and mood lighting."
                }
            ],
            "boutique_shopping": "Hackesche Höfe courtyards & Kastanienallee in Prenzlauer Berg (independent fashion, ceramics & vintage).",
            "arts_culture": "Boros Collection (contemporary art gallery housed inside a converted World War II concrete air-raid bunker)."
        }
    },
    "Munich": {
        "tagline": "Bavarian beer gardens, leafy Alpine river canals, high-end design & historic beer cellars.",
        "neighborhoods": [
            {
                "name": "Glockenbachviertel",
                "vibe": "Trendy tree-lined streets, chic fashion boutiques, cozy wine taverns and third-wave cafes.",
                "tip": "Stroll down Hans-Sachs-Straße for dinner, then walk 5 minutes down to the rushing pebble shores of the Isar River."
            },
            {
                "name": "Maxvorstadt (Art & University Quarter)",
                "vibe": "Pecan pie cafes, university energy, world-class modern art pinakotheken, and leafy beer gardens.",
                "tip": "Visit the Eisbachwelle wave at the southern tip of the English Garden to watch surfers on the river."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "Man Versus Machine Coffee Roasters",
                "type": "Third-Wave Coffee Pioneer",
                "highlight": "Incredible flat whites paired with fresh Franzbrötchen (cinnamon caramel pastries)."
            },
            {
                "name": "Café Frischhut (Der Schmalznudel)",
                "type": "Traditional Bavarian Pastry Shop",
                "highlight": "Freshly fried, piping hot Schmalznudeln and Krapfen dusted in fine sugar right next to Viktualienmarkt."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Eisbach River Surfers & English Garden stroll up to the Chinese Tower beer garden.",
            "skip_trap": "Hofbräuhaus main ground-floor tourist hall (chaotic and loud); head to Augustiner Großgaststätte on Neuhauser Str for authentic Bavarian food."
        },
        "nightlife": [
            {
                "name": "Schumann's Bar (Odeonsplatz)",
                "type": "Legendary Cocktail Institution",
                "vibe": "Classic gentleman's cocktail bar serving the best Negronis and dry martinis in southern Germany."
            },
            {
                "name": "Geyerwally (Glockenbach)",
                "type": "Cozy Bohemian Beer Den",
                "vibe": "Eclectic local dive bar with vinyl records, unpasteurized Bavarian draft beers, and candlelit chatter."
            }
        ],
        "late_night_food": [
            {
                "name": "Bergwolf (Fraunhoferstraße)",
                "hours": "Open until 3:00 AM (Fri/Sat)",
                "item": "Cult late-night currywurst with skinless Bratwurst, thick-cut Belgian fries, and Augustiner bottles."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "Müller'sches Volksbad",
                    "type": "Historic Art Nouveau Spa (1901)",
                    "detail": "Europe's most ornate Art Nouveau indoor thermal baths with Roman-Irish steam baths, stucco arches, and barrel-vaulted ceilings."
                },
                {
                    "name": "Therme Erding",
                    "type": "Europe's Largest Thermal Spa",
                    "detail": "Tropical palm-tree paradise with 35 themed saunas, thermal mineral pools, and outdoor swim-up bars."
                }
            ],
            "boutique_shopping": "Viktualienmarkt gourmet market, Gärtnerplatz boutiques, and Maximilianstraße luxury arcades.",
            "arts_culture": "Museum Brandhorst & Pinakothek der Moderne (world-leading modern art, Warhol collection, and industrial design)."
        }
    },
    "Prague": {
        "tagline": "Gothic spires, historic bohemian taverns, Art Nouveau cafes & scenic river islands.",
        "neighborhoods": [
            {
                "name": "Vinohrady & Riegrovy Sady",
                "vibe": "Pastel Art Deco apartments, tree-lined avenues, craft cider houses, and sunset views over Prague Castle.",
                "tip": "Grab a drink at the Riegrovy Sady beer garden hilltop for the most breathtaking sunset panorama over the Old Town."
            },
            {
                "name": "Karlín",
                "vibe": "Former industrial dockland turned hip culinary district with artisan bakeries and microbreweries.",
                "tip": "Wander Křižíkova street for specialty coffee, natural wine bars, and sourdough pizza."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "EMA Espresso Bar (Florentinum)",
                "type": "Specialty Coffee Roaster",
                "highlight": "Prague's benchmark specialty coffee bar. Exceptional batch brew and fresh Czech koláče."
            },
            {
                "name": "Artic Bakehouse (Újezd)",
                "type": "Artisan Sourdough Bakery",
                "highlight": "Warm cardamom braids, flaky croissants, and freshly baked sourdough breads beneath Petřín hill."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Vyšehrad Fortress — ancient castle walls high above the Vltava river with zero crowds, Gothic spires, and peaceful park walks.",
            "skip_trap": "Trdelník 'traditional chimney cake' stalls on Charles Bridge (a modern tourist invention with ice cream markups); eat authentic Czech Koláč instead."
        },
        "nightlife": [
            {
                "name": "Hemingway Bar (Old Town)",
                "type": "Cocktail Temple",
                "vibe": "Upscale speakeasy celebrated for absinthe fountains, infused rums, and theatrical vintage cocktails."
            },
            {
                "name": "Dva Kohouti (Two Roosters, Karlín)",
                "type": "Modern Craft Beer Hall",
                "vibe": "Brewery courtyard where fresh unpasteurized Pilsner and craft IPAs are tapped directly from tank to glass."
            }
        ],
        "late_night_food": [
            {
                "name": "Klobása Kiosk (Václavské Náměstí)",
                "hours": "Open 24/7",
                "item": "Grilled spicy Czech sausage (Klobása) fresh off the iron griddle with dark rye bread and tangy mustard."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "Original Beer Spa Prague (Žitná)",
                    "type": "Private Oak Tub Beer Spa",
                    "detail": "Bathe in private 1,000-liter royal oak whirlpool tubs filled with natural brewer's yeast, hops, and malt, with unlimited draft beer on tap."
                },
                {
                    "name": "Saunia Thermal Resort (Roof of Hotel Thermal)",
                    "type": "Heated Rooftop Pool",
                    "detail": "Thermal pool and panoramic saunas overlooking the terracotta rooftops of the historic valley."
                }
            ],
            "boutique_shopping": "Pařížská luxury avenue, Havelská traditional market, and independent porcelain workshops in Malá Strana.",
            "arts_culture": "Municipal House (Obecní dům) — stunning Art Nouveau landmark with Alphonse Mucha murals and historic tearooms."
        }
    },
    "Cologne": {
        "tagline": "Majestic twin-spire cathedral, Rhine river promenade & convivial Kölsch brewhouses.",
        "neighborhoods": [
            {
                "name": "Belgisches Viertel (Belgian Quarter)",
                "vibe": "Hip independent fashion stores, leafy squares, craft cafes, and outdoor street chatter.",
                "tip": "Sit at Brüsseler Platz with a cold bottle of Kölsch on a Friday or Saturday evening."
            },
            {
                "name": "Ehrenfeld",
                "vibe": "Creative urban quarter with converted brick warehouses, indie clubs, coffee roasters, and bold street art.",
                "tip": "Explore Venloer Straße for third-wave brunch spots and vintage record shops."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "Schamong Kaffee (Ehrenfeld)",
                "type": "Cologne's Oldest Coffee Roaster (1929)",
                "highlight": "Historic drum roasters, exceptional pour-overs and authentic local atmosphere."
            },
            {
                "name": "Café Fleur (Belgisches Viertel)",
                "type": "Boutique French Cafe",
                "highlight": "Freshly baked butter croissants, café au lait, and Parisian street charm."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Walk across the Hohenzollern rail bridge for stunning cathedral views, or take the Rhein-Seilbahn cable car over the river.",
            "skip_trap": "Tourist restaurants directly in the Heumarkt plaza; head into Brauhaus Päffgen or Früh am Dom for proper Kölsch culture."
        },
        "nightlife": [
            {
                "name": "Seiberts Classic Liquid Kitchen",
                "type": "Award-Winning Cocktail Den",
                "vibe": "Hidden antique courtyard buzzer bar rated among the finest bespoke cocktail lounges in Europe."
            },
            {
                "name": "Brauhaus Päffgen (Friesenstraße)",
                "type": "Authentic Traditional Brewery",
                "vibe": "Lively wooden benches where blue-aproned waiters (Köbes) automatically replace your empty 0.2L Kölsch glass until you put a coaster on top."
            }
        ],
        "late_night_food": [
            {
                "name": "Oruc Kebap (Kwartier Latäng)",
                "hours": "Open until 3:00 AM",
                "item": "Legendary fresh flatbread baked directly in stone ovens filled with thinly shaved marinated meat and garlic yogurt."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "Claudius Therme",
                    "type": "Roman-Style Thermal Mineral Baths",
                    "detail": "Healing natural thermal spring baths with indoor and outdoor mineral pools, herbal saunas, and cathedral views situated in the Rhine Park."
                },
                {
                    "name": "Neptunbad (Ehrenfeld)",
                    "type": "Historic 1912 Art Nouveau Bathhouse & Zen Spa",
                    "detail": "Japanese zen garden saunas, underwater music pools, and traditional massage suites."
                }
            ],
            "boutique_shopping": "Belgisches Viertel concept stores, Schildergasse fashion pedestrian zone, and Duftmuseum (Farina 1709 original Eau de Cologne).",
            "arts_culture": "Museum Ludwig (world-class Pop Art and Picasso collection right behind Cologne Cathedral)."
        }
    },
    "Zurich": {
        "tagline": "Crystal-clear lake shores, old town medieval lanes, alpine vistas & world-class luxury.",
        "neighborhoods": [
            {
                "name": "Zurich West (Kreis 5)",
                "vibe": "Former industrial viaducts transformed into design studios, microbreweries, and rooftop bars.",
                "tip": "Walk through 'Im Viadukt' — boutiques, artisan cheese shops, and cafes built directly inside 36 stone railway arches."
            },
            {
                "name": "Niederdorf (Old Town)",
                "vibe": "Car-free cobblestone alleyways, historic guild houses, fondue taverns and bookstalls along the Limmat river.",
                "tip": "Climb up to Lindenhof terrace for an elevated view over the medieval spires and the Alps in the distance."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "Mame (Josefstrasse)",
                "type": "World Champion Barista Roaster",
                "highlight": "Flavor-flavor spectrum coffee brewing (fermented, fruity, rich) that redefines specialty espresso."
            },
            {
                "name": "Confiserie Sprüngli (Paradeplatz)",
                "type": "Heritage Swiss Chocolatier (1836)",
                "highlight": "Freshly made daily Luxemburgerli (light, delicate Swiss macarons in champagne, chocolate, and hazelnut flavors)."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Lake Zurich promenade walk from Bellevue to Bürkliplatz, or ride the Polybahn funicular up to the ETH panorama terrace.",
            "skip_trap": "Overpriced fondue boats on the lake; book a table at Zunfthaus zur Waag or Le Dézaley for authentic Gruyère AOC fondue."
        },
        "nightlife": [
            {
                "name": "Kronenhalle Bar (Rämistrasse)",
                "type": "Iconic Art Bar",
                "vibe": "Sip legendary dry martinis surrounded by original museum paintings by Picasso, Miró, and Chagall hanging on the dark teak walls."
            },
            {
                "name": "Frau Gerolds Garten",
                "type": "Urban Container Garden Bar",
                "vibe": "Shipping container village with open fires, winter fondue tents, craft Swiss beers, and views of the railway tracks."
            }
        ],
        "late_night_food": [
            {
                "name": "Sternen Grill (Bellevue)",
                "hours": "Open until 12:30 AM",
                "item": "Legendary Swiss St. Galler Bratwurst served with fiery house gold mustard and a freshly baked Bürli crusty roll."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "Hürlimannbad & Spa Zurich",
                    "type": "Brewery Vaults & Rooftop Thermal Bath",
                    "detail": "Bathe under centuries-old stone barrel vaults of an old brewery, culminating in an infinity rooftop thermal mineral pool with sweeping views across Zurich."
                },
                {
                    "name": "Thermalbad Zurzach / Stadtbad",
                    "type": "Traditional Hammam & Spa",
                    "detail": "Soothing oriental hammam rituals, heated marble stones, and aromatic steam rooms."
                }
            ],
            "boutique_shopping": "Bahnhofstrasse luxury avenue, Im Viadukt design arches, and Freitag Flagship Store (made of stacked shipping containers).",
            "arts_culture": "Kunsthaus Zurich (Switzerland's largest art museum with Alberto Giacometti and Impressionist masterworks)."
        }
    },
    "Vienna": {
        "tagline": "Imperial palaces, grand coffeehouse culture, Danube canals & classical elegance.",
        "neighborhoods": [
            {
                "name": "Spittelberg & Neubau (7th District)",
                "vibe": "Biedermeier cobblestone alleys, artisan design shops, cozy courtyard wine taverns and hipster cafes.",
                "tip": "Wander Neubaugasse for vintage fashion and record shops, then sit in a hidden courtyard Buxbaum garden."
            },
            {
                "name": "MuseumsQuartier (MQ)",
                "vibe": "Historic imperial stables turned into a vibrant modern art courtyard with iconic geometric outdoor lounge furniture.",
                "tip": "Sit in the courtyard with an Aperol spritz or Melange coffee surrounded by contemporary art pavilions."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "Café Central or Café Sperl",
                "type": "Grand Traditional Coffeehouse",
                "highlight": "Classic Wiener Melange coffee served on a silver tray with a glass of water, alongside warm Apfelstrudel with vanilla bean sauce."
            },
            {
                "name": "Balthasar Kaffee Bar (Praterstraße)",
                "type": "Third-Wave Roastery",
                "highlight": "Exceptional flat whites, iced filter brews, and fresh French pastries in the Leopoldstadt district."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Schönbrunn Palace Gloriette viewpoint overlooking Vienna, or take the tram line 1 around the historic Ringstraße boulevard.",
            "skip_trap": "Horse carriage (Fiaker) rides through traffic; walk the romantic cobblestone passages of the Blutgasse district instead."
        },
        "nightlife": [
            {
                "name": "Loos American Bar (Kärntner Durchgang)",
                "type": "Historic 1908 Architectural Landmark Bar",
                "vibe": "Tiny, intimate masterpiece designed by architect Adolf Loos with backlit onyx marble panels and timeless classic cocktails."
            },
            {
                "name": "Krypt Bar (Wasagasse)",
                "type": "Subterranean Vault Cocktail Den",
                "vibe": "Hidden behind an unmarked door down into a 250-year-old brick vaulted cellar with bespoke cocktails and jazz."
            }
        ],
        "late_night_food": [
            {
                "name": "Bitzinger Würstelstand am Albertinaplatz",
                "hours": "Open until 4:00 AM",
                "item": "Käsekrainer (sausage packed with melted Emmental cheese pockets that burst when grilled), served with sweet mustard and draft Gösser beer."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "Therme Wien (Oberlaa)",
                    "type": "Massive Mineral Thermal Spa",
                    "detail": "Extensive healing thermal sulfur spring pools, grottos, cascading waterfalls, and Finnish panoramic saunas situated at the end of the U1 metro."
                },
                {
                    "name": "Sacher Spa at Hotel Sacher",
                    "type": "Luxury Chocolate Wellness",
                    "detail": "Exclusive signature body treatments featuring cocoa butter and soothing body wraps right across from the State Opera."
                }
            ],
            "boutique_shopping": "Graben & Kohlmarkt luxury walkways, Naschmarkt gourmet flea market on Saturdays, and Mariahilfer Straße shopping corridor.",
            "arts_culture": "Belvedere Palace (Klimt's 'The Kiss' in an imperial Baroque palace) & Albertina Museum."
        }
    },
    "Gothenburg": {
        "tagline": "Maritime canals, wooden cobblestone quarters, world-class seafood & Swedish fika culture.",
        "neighborhoods": [
            {
                "name": "Haga",
                "vibe": "19th-century wooden Governor houses, pedestrian cobblestones, antiques, and cozy candlelit cafes.",
                "tip": "Order a gigantic Hagabullen (dinner-plate sized cinnamon bun) and take a traditional Swedish 'fika' break."
            },
            {
                "name": "Majorna & Långgatorna",
                "vibe": "Bohemian hub of craft breweries, natural wine bars, vinyl shops, and laid-back Nordic indie culture.",
                "tip": "Explore Andra Långgatan for craft beer bars with over 30 taps of Swedish microbrews."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "Da Matteo (Magasinsgatan)",
                "type": "Award-Winning Swedish Roastery",
                "highlight": "Single-origin filter coffee roasted on-site with sourdough cardamom rolls fresh out of the open ovens."
            },
            {
                "name": "Café Husaren (Haga)",
                "type": "Historic Traditional Bakery",
                "highlight": "Famous across Scandinavia for baking the biggest, fluffiest cinnamon buns in Sweden."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Take the city public ferry out to the car-free Southern Archipelago islands (Vrångö or Styrsö) for crisp sea breeze and granite cliffs.",
            "skip_trap": "Overpriced seafood buffets on the main Avenyn boulevard; eat freshly caught prawns and oysters at Feskekörka or Saluhallen instead."
        },
        "nightlife": [
            {
                "name": "Bar Bruno (Kyrkogatan)",
                "type": "Intimate Vinyl Cocktail Bar",
                "vibe": "Cozy, dark velvet bar focused on craft ice, high-end gins, and bespoke cocktails accompanied by jazz on vinyl."
            },
            {
                "name": "Brewers Beer Bar (Tredje Långgatan)",
                "type": "Craft Taproom & Sourdough Pizza",
                "vibe": "Rotating blackboard of 20+ rare Nordic sour ales, imperial stouts, and IPAs paired with artisan sourdough pizza."
            }
        ],
        "late_night_food": [
            {
                "name": "Gourmet Korv (Grönsakstorget)",
                "hours": "Open until 2:00 AM",
                "item": "Swedish gourmet sausage served with warm potato mash and traditional West Coast shrimp salad (Räksallad)."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "Upper House Spa (Gothia Towers)",
                    "type": "Glass-Bottomed Outdoor Sky Pool",
                    "detail": "Suspended on the 19th floor with a transparent glass floor overlooking the city, complete with Hamam and Nordic saunas."
                },
                {
                    "name": "Hagabadet (Haga)",
                    "type": "Historic 1876 Nordic Bathhouse",
                    "detail": "Egg-shaped thermal pools, aromatherapy saunas, and heritage Roman architecture in the heart of old Haga."
                }
            ],
            "boutique_shopping": "Magasinsgatan trendy design quarter (Acne Studios, Swedish interior decor, local pottery), and Saluhallen food market.",
            "arts_culture": "Gothenburg Museum of Art (superb collection of Nordic art including Edvard Munch and Carl Larsson)."
        }
    },
    "Belfast": {
        "tagline": "Titanic maritime heritage, lively traditional fiddle pubs, street murals & warm Ulster hospitality.",
        "neighborhoods": [
            {
                "name": "Cathedral Quarter",
                "vibe": "Cobblestone alleyways, glowing festoon lights, traditional live music pubs, and vibrant street art murals.",
                "tip": "Wander Commercial Court outside Duke of York pub for the most picturesque pub lane in Northern Ireland."
            },
            {
                "name": "Titanic Quarter",
                "vibe": "Grand maritime slipways, historic dry docks, modern science pavilions, and waterfront walking paths.",
                "tip": "Walk down to the slipways where the RMS Titanic was built and launched into Belfast Lough."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "Established Coffee (Cathedral Quarter)",
                "type": "Third-Wave Coffee Pioneer",
                "highlight": "Exceptional espresso, seasonal pour-overs, and artisan brunch using local Northern Irish farm butter."
            },
            {
                "name": "Sawers Deli (College Grounds)",
                "type": "Historic Deli & Bakery (1897)",
                "highlight": "Famous Ulster fry soda breads, potato farls, freshly baked scones, and local artisan farmhouse cheeses."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Titanic Belfast interactive museum experience & the historic Black Cab political mural tour of the Peace Walls.",
            "skip_trap": "Generic chain pubs in Victoria Square; head to The Crown Liquor Saloon (1826 National Trust Victorian pub) with private wooden gas-lit snugs."
        },
        "nightlife": [
            {
                "name": "The Duke of York (Commercial Court)",
                "type": "Iconic Traditional Pub",
                "vibe": "Crammed with antique whiskey mirrors, traditional Guinness taps, live acoustic folk sessions, and banter."
            },
            {
                "name": "The Merchant Cocktail Bar (Cathedral Quarter)",
                "type": "5-Star Victorian Luxury Lounge",
                "vibe": "Stunning domed Victorian banking hall serving award-winning bespoke cocktails by roaring log fireplaces."
            }
        ],
        "late_night_food": [
            {
                "name": "Common Market Belfast",
                "hours": "Open late weekends",
                "item": "Street food stalls serving gourmet smash burgers, loaded wood-fired flatbreads, and local craft stouts."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "The Spa at Culloden Estate",
                    "type": "Luxury Coastal Spa Sanctuary",
                    "detail": "Set in 12 acres of tranquil gardens overlooking Belfast Lough with heated indoor vitality pools, eucalyptus steam rooms, and ESPA treatments."
                },
                {
                    "name": "The Merchant Hotel Rooftop Spa",
                    "type": "Panoramic City Rooftop Hot Tub",
                    "detail": "Hydrotherapy hot tubs on the rooftop terrace overlooking Belfast Cathedral spires and Cave Hill."
                }
            ],
            "boutique_shopping": "St. George's Weekend Market (historic Victorian market with 200+ local crafts, oysters, and antiques), and Victoria Square viewing dome.",
            "arts_culture": "Ulster Museum & Botanic Gardens Palm House (rare tropical flora and Irish history)."
        }
    }
}

# Regional / Default Fallback for destinations not explicitly mapped above
DEFAULT_REGIONAL_INTEL = {
    "German_Alpine": {
        "tagline": "Traditional Bavarian breweries, alpine river views, hearty roast pork & baroque church steeples.",
        "neighborhoods": [
            {
                "name": "Altstadt (Historic Old Town)",
                "vibe": "Cobblestone squares, half-timbered merchant houses, and riverside promenade paths.",
                "tip": "Stroll down the pedestrian main street towards the cathedral and duck into a local brewery courtyard."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "Local Konditorei & Coffeehouse",
                "type": "Traditional German Bakery",
                "highlight": "Freshly made Pflaumenkuchen (plum cake), Apfelstrudel, and strong filter coffee with whipped cream."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Riverbank panoramic walks, castle viewpoints, and local market squares.",
            "skip_trap": "Chain fast food; seek out the historic town brewery (Brauhaus) for roast pork shoulder (Schäufele) with potato dumplings."
        },
        "nightlife": [
            {
                "name": "Local Brauhaus Taproom",
                "type": "Traditional Bavarian Beer Hall",
                "vibe": "Rustic wooden tables, unpasteurized draft lagers poured fresh from wooden barrels, and warm Bavarian hospitality."
            }
        ],
        "late_night_food": [
            {
                "name": "Local Imbiss Kiosk",
                "hours": "Open until 1:00 AM",
                "item": "Grilled Bratwurst in a crusty roll (Brötchen) with spicy German Senf mustard."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "Local Thermal Bad & Saunawelt",
                    "type": "Alpine Thermal Mineral Spa",
                    "detail": "Outdoor heated mineral pools with mountain air, herbal infusion saunas, and soothing steam rooms."
                }
            ],
            "boutique_shopping": "Artisan woodcarving, Bavarian textiles, regional honey, and local mustard specialty shops.",
            "arts_culture": "Regional historical museums and baroque monastery churches."
        }
    },
    "Nordic_Alpine": {
        "tagline": "Crisp mountain air, pristine lakes, wooden chalets, thermal saunas & peaceful nature walks.",
        "neighborhoods": [
            {
                "name": "Lakeside / Mountain Valley Quarter",
                "vibe": "Wooden architectural chalets, scenic walking trails, and cozy fondue taverns.",
                "tip": "Take the scenic cable car or funicular up for panoramic views over the valley and frozen lakes."
            }
        ],
        "coffee_bakeries": [
            {
                "name": "Alpine Bäckerei & Tea Room",
                "type": "Mountain Artisan Bakery",
                "highlight": "Flaky butter pastries, nut tortes (Bündner Nusstorte), and rich hot chocolate."
            }
        ],
        "sights_vs_traps": {
            "must_do": "Scenic mountain railway excursions and lake promenades with snow-dusted peak views.",
            "skip_trap": "Overpriced international tourist restaurants; eat local cheese raclette or rösti in a mountain hut."
        },
        "nightlife": [
            {
                "name": "Chalet Lounge & Fireside Bar",
                "type": "Alpine Fireside Lounge",
                "vibe": "Roaring stone fireplaces, craft gins, mulled wine (Glühwein), and cozy sheepskin rugs."
            }
        ],
        "late_night_food": [
            {
                "name": "Village Alpine Bistro",
                "hours": "Open until midnight",
                "item": "Crispy golden Swiss Rösti topped with melted alpine cheese and a fried egg."
            }
        ],
        "companion_guide": {
            "title": "While You're at the Game (Companion & Relaxation)",
            "spas_baths": [
                {
                    "name": "Mountain Mineral Spa & Wellness",
                    "type": "Panoramic Alpine Spa",
                    "detail": "Outdoor heated infinity pools looking out over snow-capped peaks, pine-needle saunas, and glacial ice rooms."
                }
            ],
            "boutique_shopping": "Swiss watchmakers, handmade chocolates, alpine woolens, and artisan cheese dairies.",
            "arts_culture": "Historic alpine heritage museums and local contemporary mountain galleries."
        }
    }
}

def get_city_intel(item_or_city_name):
    """Retrieves rich 48-hour city break, nightlife, and companion data for any fixture."""
    if isinstance(item_or_city_name, dict):
        raw_city = item_or_city_name.get("city", "")
        country = item_or_city_name.get("country", "")
    else:
        raw_city = str(item_or_city_name or "")
        country = ""

    # Normalize city key
    primary_city = raw_city.split(",")[0].split("&")[0].split("/")[0].split("➔")[0].strip()

    # Direct match in curated database
    for k in CITY_INTEL_DB:
        if k.lower() in primary_city.lower() or primary_city.lower() in k.lower():
            res = dict(CITY_INTEL_DB[k])
            res["city"] = k
            return res

    # Region-based intelligent fallback
    if any(c in country for c in ["Switzerland", "Austria", "Finland", "Sweden"]):
        res = dict(DEFAULT_REGIONAL_INTEL["Nordic_Alpine"])
    else:
        res = dict(DEFAULT_REGIONAL_INTEL["German_Alpine"])

    res["city"] = primary_city or "European City"
    return res

