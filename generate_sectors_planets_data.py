import json
import os
import random

THEMES = {
    "Fire & Earth (Magma / Forge)": {
        "sector_names": [
            "Molten Rim", "Cinder Reach", "Pyre Belt", "Forge Maw", "Ashen Hollow",
            "Magma Drift", "Obsidian Expanse", "Caldera Ridge", "Smolder Core", "Vulcan Trench",
            "Ignis Sector", "Slag Basin", "Firecrag Void", "Crucible Rim", "Hearth Reach"
        ],
        "planet_names": [
            "Golem", "Volcano Prime", "Basalt", "Obsidian Deep", "Cinderfang", "Ignis Secundus",
            "Pyroth VII", "Magma Major", "Brimstone VI", "Ashen Rest", "Crucible", "Lavaborne",
            "Smolderstone", "Ferrum Ignis", "Slag Prime", "Embercrag", "Terre Ignis", "Hearthstone",
            "Magmite", "Tectonic Pyre", "Scoria Major", "Fireforge", "Char VII", "Lavafall",
            "Infernus IV", "Mantle Core", "Pumice Deep", "Cinderstone", "Kiln", "Forge Haven"
        ]
    },
    "Ice & Frost (Cryo / Glacial)": {
        "sector_roots": [],
        "sector_names": [
            "Frost Veil", "Glacial Drift", "Rime Hollow", "Boreas Reach", "Permafrost Maw",
            "Cryo Expanse", "Icefall Belt", "Blizzard Rim", "Sleet Trench", "Hail Ridge",
            "Winter Hollow", "Polar Expanse", "Thawless Void", "Isberg Drift", "Zero Reach"
        ],
        "planet_names": [
            "Ymir", "Frostbite", "Glacier Prime", "Nivalis Reach", "Avalanche IV", "Cryos",
            "Blizzard Haven", "Sleet Hollow", "Permafrost IX", "Frostfang", "Boreas Major", "Isberg",
            "Winterhold", "Thawless", "Iceward", "Hiemal", "Hoarfrost", "Cryoshard", "Hailstone",
            "Zero Kelvin", "Chillrock", "Whiteout", "Siberia Prime", "Frigid Core", "Glaciate",
            "Snowspire", "Cryoclast", "Subzero", "Floe", "Wintercrest"
        ]
    },
    "Earth & Ore (Stone / Quarry / Tectonic)": {
        "sector_names": [
            "Bedrock Deep", "Quarry Expanse", "Iron Ridge", "Crag Cluster", "Mantle Rim",
            "Stone Drift", "Granite Reach", "Ore Maw", "Tectonic Belt", "Basalt Hollow",
            "Strata Void", "Monolith Rim", "Shale Trench", "Cobalt Reach", "Bedrock Veil"
        ],
        "planet_names": [
            "Lithos", "Ferrum Major", "Granite Core", "Tectonic", "Boulderon", "Dwarfstone",
            "Slag Prime", "Oresund", "Bedrock IX", "Monolith", "Shale", "Geode Prime",
            "Cobblestone", "Strata", "Adamant", "Megalith", "Terraclad", "Flintfall",
            "Malachite", "Earthshaker", "Basalton", "Sediment", "Ironvein", "Gravel Prime",
            "Cragstone", "Pebble Haven", "Mineralis", "Lithosphere", "Fossil Peak", "Petrafall"
        ]
    },
    "Water & Abyss (Oceanic / Pelagic / Trench)": {
        "sector_names": [
            "Abyssal Drift", "Siren Deep", "Pelagic Void", "Tide Expanse", "Trench Rim",
            "Oceanic Reach", "Maelstrom Basin", "Neptune Maw", "Reef Belt", "Nautilus Hollow",
            "Pelagos Trench", "Brine Expanse", "Torrent Veil", "Aqua Drift", "Mariana Reach"
        ],
        "planet_names": [
            "Leviathan", "Nautilus", "Neptunia", "Undertow", "Mariana Prime", "Pelagos",
            "Triton Minor", "Coralia", "Thalassa", "Depthcharge", "Manta", "Kraken Deep",
            "Atoll", "Brine Haven", "Sunken Hope", "Pelagia IX", "Torrent", "Trenchfall",
            "Abyssos", "Tidebreaker", "Aquanaut", "Poseidon Core", "Charybdis", "Hydro Major",
            "Seafloor", "Whalefall", "Submerge", "Nereid", "Gillrock", "Blue Trench"
        ]
    },
    "Storm & Lightning (Tempest / Vortex / Arc)": {
        "sector_names": [
            "Tempest Rift", "Thunder Expanse", "Static Maw", "Maelstrom Drift", "Arc Veil",
            "Vortex Reach", "Volt Belt", "Galestorm Rim", "Fulgar Ridge", "Cyclone Hollow",
            "Surge Sector", "Dynamo Expanse", "Anvil Trench", "Ion Drift", "Nimbus Reach"
        ],
        "planet_names": [
            "Fulgar", "Stormfront", "Zeus Prime", "Voltaria", "Anvil Cloud", "Thunderhead",
            "Galestorm IX", "Ion Reach", "Sparkfall", "Static Void", "Tempestas", "Overcharge",
            "Skyburst", "Gale Major", "Electra", "Watt Prime", "Surge", "Dynamo",
            "Nimbus", "Fulgurite", "Thunderclap", "Voltage", "Arcspire", "Tesla Haven",
            "Downburst", "Squall", "Highcharge", "Microburst", "Capacitor", "Current Prime"
        ]
    },
    "Toxic & Acid (Biohazard / Miasma / Decay)": {
        "sector_names": [
            "Blight Maw", "Venom Drift", "Miasma Expanse", "Sludge Reach", "Acid Veil",
            "Rot Belt", "Caustic Hollow", "Plague Trench", "Corrosive Rim", "Noxious Rift",
            "Pestilence Deep", "Septic Void", "Bile Expanse", "Festering Reach", "Contagion Belt"
        ],
        "planet_names": [
            "Viperis", "Necrosis", "Putrid Prime", "Corrosia", "Contagion", "Spores",
            "Vermin Reach", "Blightwood", "Acid Hollow", "Pestilence IX", "Bile Deep", "Gangrene",
            "Toxicus", "Venomfang", "Septic Haven", "Slagburn", "Carrion", "Virulent",
            "Leech", "Decay Major", "Corrosive Core", "Miasma IV", "Slime Haven", "Anthrax",
            "Vile Prime", "Noxious", "Sepsis", "Festerrock", "Scumfall", "Carcinoma"
        ]
    },
    "Flora & Jungle (Verdant / Canopy / Overgrowth)": {
        "sector_names": [
            "Verdant Expanse", "Canopy Rim", "Bramble Drift", "Feral Reach", "Wild Hollow",
            "Sylvan Belt", "Thorn Ridge", "Jungle Maw", "Bloom Rift", "Arbor Deep",
            "Vineyard Expanse", "Rainforest Veil", "Rootbound Void", "Foliage Drift", "Ivy Reach"
        ],
        "planet_names": [
            "Overgrowth", "Chloros Prime", "Arboris", "Kudzu", "Feralis", "Bramblefang",
            "Sporeling Haven", "Ivy Fall", "Evergreen", "Rootbound", "Tangleroot", "Canopy IX",
            "Thornspire", "Silvanus", "Wildvine", "Flora Major", "Lotus", "Briar",
            "Mossrock", "Barkfall", "Lichen Prime", "Sprout", "Floraphile", "Timber",
            "Photos Prime", "Sequoia", "Deepwood", "Mangrove Major", "Burl", "Greenhell"
        ]
    },
    "Void & Shadow (Umbral / Eclipse / Nether)": {
        "sector_names": [
            "Umbral Reach", "Void Drift", "Shadow Expanse", "Eclipse Rift", "Null Maw",
            "Blackstone Belt", "Eventide Hollow", "Nether Rim", "Darkfall Trench", "Obscura Deep",
            "Penumbra Void", "Nocturne Expanse", "Stygian Drift", "Vesper Reach", "Null Belt"
        ],
        "planet_names": [
            "Nyx", "Nocturne", "Event Horizon", "Shade Prime", "Nullpoint", "Blackstone",
            "Abyssus", "Darkfall", "Penumbra", "Blackout", "Hollow Void", "Umbra IX",
            "Dreadrock", "Vesper", "Eclipse Major", "Crepuscle", "Silence", "Stygian",
            "Gloom", "Nightveil", "Shadowfall", "Pitch", "Dark Star", "Obscuria",
            "Blackhole Minor", "Null Haven", "Cimmeria", "Dimrock", "Tenebris", "Voidheart"
        ]
    },
    "Desert & Glass (Dune / Arid / Wasteland)": {
        "sector_names": [
            "Dune Expanse", "Sirocco Reach", "Mirage Drift", "Arid Belt", "Sandstorm Rim",
            "Glass Hollow", "Dust Maw", "Wasteland Rift", "Solitude Trench", "Sunbaked Ridge",
            "Erg Expanse", "Barren Void", "Silica Reach", "Bleached Belt", "Scorched Rim"
        ],
        "planet_names": [
            "Dune Prime", "Sirocco", "Mirage", "Glassfall", "Barren Core", "Sandstone",
            "Ocotillo", "Celsia", "Saharan", "Dustbowl", "Sol Invictus", "Bleached Reach",
            "Scorched Haven", "Vitreous", "Sunstrike", "Silica Major", "Karst", "Mirage VII",
            "Erg", "Parched", "Saltflat", "Red Sand", "Dustcrawler", "Atacama",
            "Gobi Prime", "Fulgur Glass", "Sunken Oasis", "Barchan", "Sunfire", "Sandspire"
        ]
    },
    "Cyber, Tech & Synthetics (Silicon / Matrix / Automaton)": {
        "sector_names": [
            "Silicon Drift", "Cyber Nexus", "Matrix Rim", "Pulse Array", "Data Reach",
            "Logic Belt", "Circuit Hollow", "Node Rift", "Wire Expanse", "Techno Maw",
            "Binary Deep", "Mainframe Veil", "Proxy Void", "Automaton Reach", "Kernel Ridge"
        ],
        "planet_names": [
            "Mainframe", "Circuitus", "Automaton", "Siliconia", "Proxy-9", "Synthetica",
            "Core Prime", "Data Reach", "Motherboard", "Subnet", "Glitch Prime", "Transistor",
            "Byte Haven", "Protocol IX", "Cyberdine", "Kernel", "Algor", "Unit 734",
            "Binary Major", "Servo", "Clockrate", "Microchip", "Overclock", "Firewall Prime",
            "Silicon Valley", "Nanite", "Logic Gate", "Turing", "Vector", "Memory Bus"
        ]
    },
    "Crystal & Prism (Gem / Quartz / Refraction)": {
        "sector_names": [
            "Crystal Ridge", "Prism Drift", "Shard Expanse", "Geode Belt", "Quartz Reach",
            "Refraction Rim", "Luster Maw", "Facet Hollow", "Diamond Trench", "Jeweled Rift",
            "Gemstone Veil", "Beryl Void", "Specular Reach", "Spire Drift", "Vitreous Belt"
        ],
        "planet_names": [
            "Amethyst", "Quartzite", "Prism Prime", "Refractia", "Geode Major", "Beryl",
            "Emerald Deep", "Topaz Reach", "Kyanite", "Shardfall", "Diamondhead", "Tourmaline",
            "Glass Spire", "Opalis", "Vitrine", "Cristallo", "Sparkstone", "Corundum",
            "Spodumene", "Gemstone", "Garnet Minor", "Sapphire Deep", "Ruby Core", "Crystalline",
            "Fluorite", "Zircon", "Peridot", "Chrysoberyl", "Celestine", "Agate"
        ]
    },
    "Radioactive & Atomic (Fallout / Isotope / Fission)": {
        "sector_names": [
            "Fallout Expanse", "Rad Belt", "Isotope Reach", "Fission Drift", "Gamma Rim",
            "Atomic Hollow", "Meltdown Rift", "Half-Life Maw", "Plutonium Trench", "Decay Ridge",
            "Roentgen Void", "Geiger Expanse", "Curie Drift", "Sievert Reach", "Nuclear Belt"
        ],
        "planet_names": [
            "Radium Prime", "Uranium-235", "Fallout Major", "Isotope", "Cobalt-60", "Chernobog",
            "Fission Core", "Gamma Reach", "Meltdown", "Hazard VII", "Sievert", "Yellowcake",
            "Half-Life", "Geiger", "Atomos", "Strontium", "Curie Haven", "Roentgen",
            "Nuclearis", "Toxic Wasteland", "Becquerel", "Thorium", "Plutonia", "Chain Reaction",
            "Reactor 4", "Neutron Star", "Corium", "Enriched Reach", "Isotope IV", "Decayfall"
        ]
    },
    "Cosmic & Stellar (Star / Corona / Supernova)": {
        "sector_names": [
            "Solar Flare", "Corona Rim", "Astral Drift", "Pulsar Reach", "Supernova Belt",
            "Stellar Expanse", "Nebula Rift", "Quasar Hollow", "Cosmic Trench", "Helios Maw",
            "Starlight Void", "Flare Ridge", "Radiance Reach", "Dawn Drift", "Zenith Belt"
        ],
        "planet_names": [
            "Hyperion", "Solaria", "Pulsar-9", "Corona Major", "Supernova Prime", "Astral Haven",
            "Flarefall", "Polaris", "Zenith", "Dawnbreak", "Sunburst", "Starforge",
            "Radiance", "Lumina", "Raypoint", "Stellaris", "Heliopolis", "Nova",
            "Proton", "Photonia", "Sunbeam", "Alpha Centauri", "Sirius Minor", "Betelgeuse V",
            "Solaris", "Daybreak", "Prominence", "Luminor", "Astro Core", "Starseed"
        ]
    },
    "Metallic & Heavy Alloys (Titanium / Iron / Steel)": {
        "sector_names": [
            "Iron Belt", "Titanium Ridge", "Alloy Expanse", "Chrome Reach", "Cobalt Drift",
            "Steel Maw", "Brass Rim", "Forge Hollow", "Heavy Rift", "Ore Trench",
            "Nickel Void", "Tungsten Expanse", "Bronze Reach", "Lead Belt", "Mithril Rim"
        ],
        "planet_names": [
            "Ferrite", "Titan Major", "Wolfram", "Adamantite", "Cobalt Prime", "Steelgate",
            "Brasshaven", "Bronze Reach", "Magnetite", "Galena", "Pyrite", "Zinc Hollow",
            "Chromium", "Mithril Core", "Stellite", "Anvil Major", "Smelter", "Ingot",
            "Plated Fall", "Ironclad", "Cast Iron", "Bismuth", "Tinplate", "Durasteel",
            "Ferrous IX", "Pewter", "Solder", "Tungsten Core", "Rivet", "Hardened Rock"
        ]
    },
    "Ghost & Spectral (Phantom / Wraith / Tomb)": {
        "sector_names": [
            "Phantom Drift", "Wraith Reach", "Sepulcher Belt", "Tomb Expanse", "Banshee Hollow",
            "Spectral Rim", "Crypt Maw", "Ossuary Ridge", "Ghoul Rift", "Haunted Deep",
            "Mourning Void", "Revenant Reach", "Catacomb Belt", "Spirit Expanse", "Shade Hollow"
        ],
        "planet_names": [
            "Ossuary", "Wraith Prime", "Phantom Haven", "Tombstone", "Sepulchra", "Banshee",
            "Skullrock", "Mortis", "Mourning Fall", "Revenant", "Ghostly Reach", "Cairn",
            "Catacomb", "Haunt Major", "Restless", "Poltergeist", "Apparition", "Pale Haven",
            "Charon", "Cryptic", "Specter IX", "Wraithgate", "Necropolis", "Gravefall",
            "Mausoleum", "Spook", "Haunted Core", "Spirithaunt", "Cadaver", "Sorrow"
        ]
    },
    "Blood & Carnage (Crimson / Sanguine / Gore)": {
        "sector_names": [
            "Crimson Reach", "Sanguine Belt", "Carnage Drift", "Gore Expanse", "Scarlet Rim",
            "Bleeding Hollow", "Brimstone Maw", "Red Rift", "Slaughter Ridge", "Vampiric Deep",
            "Flesh Belt", "Maroon Expanse", "Vein Drift", "Carnal Reach", "Rupture Rim"
        ],
        "planet_names": [
            "Bloodforge", "Sanguis Prime", "Crimson Core", "Gorefang", "Scarlet Deep", "Carnassial",
            "Hemoglobin", "Flay", "Redfang", "Butcher Haven", "Carnage IX", "Rupture",
            "Vein", "Sanguine Reach", "Clot", "Redoubt", "Marrow", "Fleshbound",
            "Vermilion", "Crimson Tears", "Bloodstone", "Artery Major", "Gorefield", "Bloodhaven",
            "Rubyfang", "Slaughter Core", "Vampir Prime", "Bleedout", "Scarletfall", "Pulp"
        ]
    },
    "Celestial & Holy (Sanctum / Seraph / Elysium)": {
        "sector_names": [
            "Sanctum Reach", "Seraph Expanse", "Divine Belt", "Elysian Drift", "Aegis Rim",
            "Halo Hollow", "Sacred Maw", "Zenith Rift", "Hallowed Deep", "Ascension Ridge",
            "Paragon Void", "Eden Expanse", "Bastion Drift", "Grace Reach", "Archon Belt"
        ],
        "planet_names": [
            "Seraphis", "Elysium Prime", "Sanctuary", "Halo Reach", "Aegis Major", "Cherub",
            "Archon", "Divinity", "Heavenfall", "Grace", "Purity", "Paragons Rest",
            "Valhalla", "Empyrean", "Glorious", "Bastion of Light", "Eden", "Zion",
            "Radiant Core", "Apostle", "Saintfall", "Miracle", "Benediction", "Paladin",
            "Virtue IX", "High Sanctum", "Aura", "Holyrock", "Covenant", "Celestia"
        ]
    },
    "Rust & Scrapyard (Derelict / Junk / Salvage)": {
        "sector_names": [
            "Rust Belt", "Scrap Drift", "Derelict Reach", "Salvage Rim", "Junk Expanse",
            "Wreck Hollow", "Ironyard Maw", "Debris Rift", "Flotsam Deep", "Ruin Ridge",
            "Graveyard Void", "Scavenger Expanse", "Shrapnel Drift", "Tetanus Reach", "Heap Belt"
        ],
        "planet_names": [
            "Scraptown", "Rustbucket", "Derelictus", "Ironheap", "Salvage Prime", "Wreckage IX",
            "Clunker", "Hullbreak", "Junkyard Haven", "Shrapnel", "Oxidizer", "Tetanus",
            "Debris Core", "Heap Major", "Scavenger", "Graveyard-4", "Carcass", "Flotsam",
            "Castoff", "Dismantle", "Rustfall", "Corroded", "Iron Rust", "Scrapmetal",
            "Broken Wing", "Hulk", "Remnant VII", "Refuse Reach", "Salvage Bay", "Junker"
        ]
    },
    "Fungal & Spore (Mycelium / Mold / Truffle)": {
        "sector_names": [
            "Mycelium Drift", "Spore Expanse", "Fungal Reach", "Hyphae Belt", "Mildew Hollow",
            "Mushroom Rim", "Cap Maw", "Polypore Rift", "Lichen Deep", "Truffle Ridge",
            "Toadstool Void", "Mold Expanse", "Agaric Drift", "Biolume Reach", "Shroom Belt"
        ],
        "planet_names": [
            "Agaric", "Puffball Prime", "Mycelia", "Chanterelle", "Cordyceps", "Sporefall",
            "Moldhaven", "Morchella", "Stinkhorn", "Hypha Major", "Amanita", "Biolume",
            "Truffle Core", "Capsular", "Fungi IX", "Mildew Deep", "Velvet Cap", "Bolete",
            "Sporehaven", "Sporecloud", "Gills", "Shiitake", "Sporestalk", "Truffler",
            "Mycorrhiza", "Toadstool Major", "Lichenfall", "Fungoid", "Capstone", "Basidiocarp"
        ]
    },
    "Temporal & Chrono (Time / Paradox / Aeon)": {
        "sector_names": [
            "Chrono Rift", "Paradox Drift", "Aeon Expanse", "Epoch Reach", "Stasis Belt",
            "Timewarp Hollow", "Continuum Rim", "Anachron Maw", "Hourglass Deep", "Tesseract Ridge",
            "Retrograde Void", "Interval Expanse", "Pendulum Drift", "Eon Reach", "Flux Belt"
        ],
        "planet_names": [
            "Chronos", "Paradox Prime", "Retrograde", "Aeon Major", "Timeglass", "Pendulum",
            "Epoch-8", "Rewind", "Stasis Core", "Anachronis", "Timewarp", "Yesteryear",
            "Singularity Reach", "Hourglass", "Delay", "Loop-9", "Event Horizon", "Tempora",
            "Flux", "Antiquity", "Tomorrowland", "Chronometry", "Tesseract", "Relativity",
            "Second Prime", "Timeless", "Millennium", "Chrono-Lock", "Dial", "Clockface"
        ]
    },
    "Gas, Mist & Vapor (Aeris / Zephyr / Stratos)": {
        "sector_names": [
            "Vapor Expanse", "Mist Drift", "Zephyr Reach", "Stratos Belt", "Aero Rim",
            "Cloud Hollow", "Smog Maw", "Steam Rift", "Gaseous Deep", "Thermal Ridge",
            "Cirrus Void", "Fog Expanse", "Haze Drift", "Cumulus Reach", "Gale Belt"
        ],
        "planet_names": [
            "Zephyrus", "Stratos Prime", "Aerilon", "Mistveil", "Nimbus Major", "Fume",
            "Steamheart", "Vaporis", "Gale Reach", "Smoghaven", "Cirrus", "Dewpoint",
            "Haze", "Aerostat", "Fogbank", "Vapour-6", "Skychurn", "Cumulus",
            "Gasgiant Major", "Aerosphere", "Floatrock", "Updraft", "Whirlwind", "Cloudbreak",
            "Smokestack", "Sulfurcloud", "Windward", "Pressure Core", "Mistral", "Aura Major"
        ]
    },
    "Gravity & Singularity (Graviton / Horizon / Orbit)": {
        "sector_names": [
            "Graviton Drift", "Singularity Rim", "Horizon Reach", "Pull Belt", "Vortex Expanse",
            "Collapse Hollow", "Well Maw", "Tidal Rift", "Density Deep", "Attractor Ridge",
            "Mass Void", "Inversion Expanse", "Gravity Drift", "Crush Reach", "Centrifugal Belt"
        ],
        "planet_names": [
            "Heavywell", "Singularis", "Event Horizon", "Graviton Prime", "Crushing Core", "Pullpoint",
            "Orbitus", "Dense Major", "Superdense", "Collapsar", "Wellspring", "Black Hole-X",
            "Gravitas", "Tidal Tear", "Heavyreach", "Spacetime", "Warppoint", "Inversion",
            "Mass Prime", "Horizon Fall", "Gravity Well", "High Mass", "Squeeze", "Implosion",
            "Orbital Reach", "Weightless", "Heavy Anchor", "Graviton IX", "Friction", "Centerpoint"
        ]
    },
    "Sonic & Vibration (Echo / Tremor / Resonance)": {
        "sector_names": [
            "Echo Reach", "Resonance Drift", "Sonic Expanse", "Tremor Belt", "Frequency Rim",
            "Decibel Hollow", "Vibration Maw", "Harmonic Rift", "Sonar Deep", "Feedback Ridge",
            "Acoustic Void", "Chime Expanse", "Oscilla Drift", "Pitch Reach", "Discord Belt"
        ],
        "planet_names": [
            "Resonus", "Echo Prime", "Sonar Major", "Decibel", "Shockwave", "Tremorfall",
            "Harmonic", "Pitch", "Subwoofer", "Soundwave", "Feedback", "Reverber",
            "Klang", "Audius", "Chime", "Discord", "Ultrareach", "Sonic Core",
            "Waveform", "Oscilla", "Boomer", "Screamer", "Infrasound", "Pulsewave",
            "Octave", "Vibrato", "Tambour", "Hertz-440", "Cacophony", "Whisper Rock"
        ]
    },
    "Ancient Ruins & Relic (Citadel / Dynasty / Archaic)": {
        "sector_names": [
            "Archaic Reach", "Relic Drift", "Citadel Expanse", "Ruins Belt", "Dynasty Rim",
            "Monolith Hollow", "Heritage Maw", "Pillar Rift", "Monument Deep", "Forgotten Ridge",
            "Ancestral Void", "Obelisk Expanse", "Ziggurat Drift", "Elder Reach", "Pyramid Belt"
        ],
        "planet_names": [
            "Ozymandias", "Ziggurat", "Antiqua Prime", "Relic Major", "Colossus", "Pyramis",
            "Obelisk", "Hieroglyph", "Pillar of Old", "Citadel IX", "Forgotten Core", "Tomb of Kings",
            "Ancestral", "Lost Haven", "Archaion", "Rune", "Oldhold", "Heritage Reach",
            "Inscription", "Monumental", "Stele", "Crumbling Peak", "Dynastic", "Ancient Gate",
            "Reliquary", "Pharaoh", "Pillar Prime", "Ruined Capital", "Remnant IV", "Sanctuary of Old"
        ]
    },
    "Flesh & Organic (Biomass / Sinew / Marrow)": {
        "sector_names": [
            "Biomass Drift", "Sinew Reach", "Marrow Expanse", "Visceral Belt", "Carapace Rim",
            "Organic Hollow", "Neural Maw", "Tissue Rift", "Tendon Deep", "Living Ridge",
            "Cellular Void", "Pulse Expanse", "Chitin Drift", "Heart Reach", "Spine Belt"
        ],
        "planet_names": [
            "Bioma", "Heartbeat", "Ribcage", "Sinew Major", "Carapace Prime", "Neuralis",
            "Brainstem", "Marrow Deep", "Living Core", "Viscera", "Fleshmound", "Tendon Reach",
            "Pulse Haven", "Organa", "Skinfall", "Cellular", "Synapse", "Biomech",
            "Vertebra", "Gutrock", "Carnivore", "Membrane", "Bloodvein", "Spinal Prime",
            "Vessel", "Musclebound", "Eye Cluster", "Jawbone", "Thorax", "Corpus"
        ]
    },
    "Mirror & Illusion (Phantasm / Reflection / Mirage)": {
        "sector_names": [
            "Mirror Drift", "Reflect Expanse", "Mirage Reach", "Echo Rim", "Glasswork Belt",
            "Illusion Hollow", "Refractor Maw", "Prismatic Rift", "Twin Deep", "Spectrum Ridge",
            "Doppel Void", "Shimmer Expanse", "Kaleido Drift", "Gleam Reach", "Reversal Belt"
        ],
        "planet_names": [
            "Speculum", "Doppel", "Mirror Prime", "False Haven", "Mirage Major", "Twinface",
            "Reflector", "Silvered", "Glassheart", "Phantasma", "Hall of Mirrors", "Echo Twin",
            "Chimera", "Illusionis", "Copycat", "Kaleido", "Reversal", "Twinreach",
            "Lookalike", "Inverted", "Distortion", "Symmetry", "Fracture", "Silver Glass",
            "Glimmer", "Phantom Face", "Shadow Twin", "Doubletake", "Glasswork", "Prism Face"
        ]
    },
    "Dark Magic & Eldritch (Occult / Cosmic Horror / Voidborn)": {
        "sector_names": [
            "Eldritch Maw", "Occult Reach", "Cosmic Rift", "Cthulhu Drift", "Voidborn Expanse",
            "Grim Belt", "Hex Hollow", "Rune Rim", "Whisper Deep", "Blighted Ridge",
            "Madness Void", "Sigil Expanse", "Abomination Drift", "Chaos Reach", "Dagon Belt"
        ],
        "planet_names": [
            "R'lyeh", "Yog-Prime", "Shub", "Tendrilis", "Whispering Rock", "Eye of Chaos",
            "Grimoire", "Occultus", "Black Goat", "Elder Haven", "Innsmouth", "Madness Deep",
            "Non-Euclid", "Azathoth Core", "Nightgaunt", "Sigil", "Hexstone", "Cryptic Maw",
            "Abomination", "Dunwich", "Carcosa", "Hastur", "Cultist Haven", "Void Whispers",
            "Dagon Minor", "Black Idol", "Strange Gate", "Tentaculus", "Insanity Peak", "Old One"
        ]
    },
    "Gold, Greed & Treasure (Vault / Aureate / Bullion)": {
        "sector_names": [
            "Gilded Reach", "Aureate Drift", "Vault Expanse", "Plunder Belt", "Treasure Rim",
            "Bullion Hollow", "Midas Maw", "Coin Rift", "Fortune Deep", "Hoard Ridge",
            "Prosperity Void", "Rich Expanse", "Jewel Drift", "Bounty Reach", "Mammon Belt"
        ],
        "planet_names": [
            "El Dorado", "Midas Prime", "Aurum", "Bullion", "Treasury", "Gilded Haven",
            "Coinfall", "Plunder Core", "Opulence", "Fort Knox", "Sovereign Gold", "Doubloon",
            "Treasurestone", "Richrock", "Ingot Major", "Wealth Deep", "Mammon", "Golden Sun",
            "Carat", "Prosperity", "Gilded Spire", "Banker Haven", "Goldmine Prime", "Pelf",
            "Lootrock", "Bounty Major", "Aureus", "Fortune Keep", "Vault-88", "Silvershine"
        ]
    },
    "Neon & Synthwave (Chroma / Cyberlight / Retrowave)": {
        "sector_names": [
            "Neon Drift", "Chroma Reach", "Synth Expanse", "Laser Belt", "Retrowave Rim",
            "Glow Hollow", "Grid Maw", "Cyberlight Rift", "Vaporwave Deep", "Phosphor Ridge",
            "Arcade Void", "Ultraviolet Expanse", "Pixel Drift", "Radwave Reach", "Vector Belt"
        ],
        "planet_names": [
            "Magenta", "Cyberpunk Prime", "Neon City", "Gridrunner", "Outrun", "Laserfall",
            "Phosphor Major", "Glow Haven", "Synthesizer", "Arcade-84", "Ultraviolet", "Hologram",
            "Radwave", "Skyline", "Sunset Overdrive", "Pixel", "Cathode", "Scanline",
            "Miami Prime", "Luminescence", "Cyberpop", "Laserwave", "Floppy", "Vapor Core",
            "Synthpop", "Neon Violet", "Nightdrive", "Vectoria", "Gridlock", "Brite"
        ]
    },
    "Sulfur & Caldera (Volcanic Fumarole / Smolder / Tephra)": {
        "sector_names": [
            "Sulfur Drift", "Caldera Reach", "Ashfall Expanse", "Brimstone Belt", "Vent Rim",
            "Scoria Hollow", "Fumarole Maw", "Pyroclast Rift", "Basalt Deep", "Smolder Ridge",
            "Geysir Void", "Tephra Expanse", "Cragburn Drift", "Hellgate Reach", "Yellowvent Belt"
        ],
        "planet_names": [
            "Sulfur Prime", "Caldera", "Pyroclast", "Ashfall Major", "Brimstone IX", "Fumarole",
            "Scoria", "Geysir", "Yellowvent", "Tephra", "Obsidian Core", "Pumice",
            "Smolderrock", "Magma Vents", "Lavapool", "Cinder Cone", "Black Ash", "Cragburn",
            "Hellgate", "Volcanite", "Sulfura", "Geotherm", "Boilstone", "Hotspring Prime",
            "Sulfuric Peak", "Ash Cloud", "Fire Vent", "Solfatara", "Chokehold", "Sulfur Major"
        ]
    }
}

def main():
    random.seed(42)  # reproducible master list
    
    # 1. Structure the Master JSON
    master_json = {
        "metadata": {
            "title": "Massive Procedural Sci-Fi Sector and Planet Catalog",
            "version": "1.0",
            "total_themes": len(THEMES),
            "total_sector_names": sum(len(t["sector_names"]) for t in THEMES.values()),
            "total_planet_names": sum(len(t["planet_names"]) for t in THEMES.values())
        },
        "themes": {},
        "all_sectors_catalog": []
    }

    # Format text lines for the notepad file
    txt_lines = []
    txt_lines.append("=" * 80)
    txt_lines.append("  MASSIVE SCI-FI SECTOR AND MATCHING PLANETS MASTER NOTEPAD")
    txt_lines.append("=" * 80)
    txt_lines.append("")
    txt_lines.append("This file contains categorized 1-to-2 word sector names and their matching")
    txt_lines.append("thematic planets across 30 rich themes. Use them directly in your generator,")
    txt_lines.append("games, writing, or procedural systems.")
    txt_lines.append("")

    for theme_name, data in THEMES.items():
        master_json["themes"][theme_name] = {
            "sector_names": data["sector_names"],
            "planet_names": data["planet_names"],
            "prebuilt_sectors": []
        }

        txt_lines.append("=" * 80)
        txt_lines.append(f"THEME: {theme_name.upper()}")
        txt_lines.append("=" * 80)
        txt_lines.append(f"Sector Names ({len(data['sector_names'])} Available):")
        txt_lines.append("  " + ", ".join(data["sector_names"]))
        txt_lines.append("")
        txt_lines.append(f"Planet Pool ({len(data['planet_names'])} Available):")
        txt_lines.append("  " + ", ".join(data["planet_names"]))
        txt_lines.append("")
        txt_lines.append("Sample Sector Deployments (Sector + 4-6 Matching Planets):")

        # Assign 4-6 matching planets to each sector name in this theme
        planets_pool = list(data["planet_names"])
        for i, sector in enumerate(data["sector_names"]):
            # Pick 4 to 6 planets with wrapping or sampling
            num_planets = random.randint(4, 6)
            start_idx = (i * 3) % len(planets_pool)
            
            # Slice or pick
            assigned_planets = []
            for offset in range(num_planets):
                idx = (start_idx + offset) % len(planets_pool)
                assigned_planets.append(planets_pool[idx])

            sector_entry = {
                "theme": theme_name,
                "sector_name": sector,
                "planets": assigned_planets
            }

            master_json["themes"][theme_name]["prebuilt_sectors"].append(sector_entry)
            master_json["all_sectors_catalog"].append(sector_entry)

            txt_lines.append(f"  [+] Sector: {sector}")
            txt_lines.append(f"      Planets: {', '.join(assigned_planets)}")

        txt_lines.append("")

    # Output file paths
    json_path = os.path.abspath("sectors_and_planets.json")
    txt_path = os.path.abspath("sectors_and_planets.txt")

    # Write JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(master_json, f, indent=2, ensure_ascii=False)

    # Write Notepad TXT
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(txt_lines))

    print(f"Generated JSON: {json_path} (Size: {os.path.getsize(json_path)} bytes)")
    print(f"Generated TXT: {txt_path} (Size: {os.path.getsize(txt_path)} bytes)")
    print(f"Total themes: {master_json['metadata']['total_themes']}")
    print(f"Total sector names: {master_json['metadata']['total_sector_names']}")
    print(f"Total planet names: {master_json['metadata']['total_planet_names']}")
    print(f"Total ready-to-use prebuilt sectors: {len(master_json['all_sectors_catalog'])}")

if __name__ == "__main__":
    main()
