"""
Test Samples - Based ONLY on actual data in intelligence.db
Comprehensive test coverage for all 7 tables with various query formulations
"""

from utils.date_parser import DateParser

# Database contents:
# - Events: 10 records Netherlands (fires, bombings, crimes, protests) 2022-2024
# - Vessels: 13 records - ship EXPERT-3 to VARNA, MMSI 312754000, April 2022
# - WiFi: 7 records Iran - SSIDs: sara98, postal, ML141_44B4, Galaxy A03s8aa3, Honor 8X
# - Radio: 9 records VHF - Iran(5), Turkmenistan(2), Uzbekistan(1), Iraq(1), Feb 2023
# - Mobility: 9 records Argentina - Telefonica de Argentina, Oct 2022
# - CellTower: 11 records Korea - KT/LG/SK Telecom, LTE/UMTS, 2016-2020
# - Location: 3 USA locations - heliport IL, small airports WV & AL

TEST_SAMPLES = [
    # ===== EVENTS TABLE (Netherlands 2022-2024) =====
    
    # Event type queries
    {"query": "bombing Netherlands", "expected_table": "events", "expected_min": 2},  # 2 bombing events
    {"query": "fire Netherlands", "expected_table": "events", "expected_min": 1},
    {"query": "arson Netherlands", "expected_table": "events", "expected_min": 1},
    {"query": "protest Netherlands", "expected_table": "events", "expected_min": 1},
    {"query": "vandalism Netherlands", "expected_table": "events", "expected_min": 1},
    {"query": "robbery Amsterdam", "expected_table": "events", "expected_min": 1},
    {"query": "burglary Netherlands", "expected_table": "events", "expected_min": 1},
    {"query": "drug possession Amsterdam", "expected_table": "events", "expected_min": 1},
    {"query": "IED Netherlands", "expected_table": "events", "expected_min": 2},
    
    # Location-based queries
    {"query": "Amsterdam events", "expected_table": "events", "expected_min": 6},
    {"query": "Badhoevedorp incidents", "expected_table": "events", "expected_min": 4},
    {"query": "Netherlands 2024", "expected_table": "events", "expected_min": 4},
    {"query": "Netherlands 2022", "expected_table": "events", "expected_min": 4},
    {"query": "Netherlands 2023", "expected_table": "events", "expected_min": 2},
    
    # Natural language variations
    {"query": "events Netherlands", "expected_table": "events", "expected_min": 10},
    {"query": "Netherlands incidents", "expected_table": "events", "expected_min": 10},
    {"query": "Amsterdam crime 2022", "expected_table": "events", "expected_min": 3},
    {"query": "explosives Netherlands", "expected_table": "events", "expected_min": 2},
    {"query": "Extinction Rebellion", "expected_table": "events", "expected_min": 2},
    
    # ===== VESSELS TABLE (EXPERT-3 to VARNA, Apr 2022) =====
    
    {"query": "ship EXPERT-3", "expected_table": "vessels", "expected_min": 13},
    {"query": "vessel EXPERT-3", "expected_table": "vessels", "expected_min": 13},
    {"query": "vessel VARNA", "expected_table": "vessels", "expected_min": 13},  # destination
    {"query": "ship destination VARNA", "expected_table": "vessels", "expected_min": 13},
    {"query": "MMSI 312754000", "expected_table": "vessels", "expected_min": 13},
    {"query": "vessels 2022", "expected_table": "vessels", "expected_min": 13},
    {"query": "vessels April 2022", "expected_table": "vessels", "expected_min": 13},
    {"query": "cargo vessels", "expected_table": "vessels", "expected_min": 0},  # too vague
    
    # ===== WIFI TABLE (Iran networks) =====
    
    {"query": "WiFi Iran", "expected_table": "wifi", "expected_min": 7},
    {"query": "wireless Iran", "expected_table": "wifi", "expected_min": 7},
    {"query": "WiFi networks Iran", "expected_table": "wifi", "expected_min": 7},
    {"query": "SSID sara98", "expected_table": "wifi", "expected_min": 1},
    {"query": "WiFi postal", "expected_table": "wifi", "expected_min": 2},  # 2 "postal" SSIDs
    {"query": "Honor 8X WiFi", "expected_table": "wifi", "expected_min": 2},  # 2 Honor 8X
    {"query": "WiFi Galaxy", "expected_table": "wifi", "expected_min": 1},
    {"query": "wireless networks", "expected_table": "wifi", "expected_min": 0},  # too vague
    
    # ===== RADIO TABLE (VHF in Central Asia/Middle East, Feb 2023) =====
    
    {"query": "radio Iran", "expected_table": "radio", "expected_min": 5},
    {"query": "VHF Iran", "expected_table": "radio", "expected_min": 5},
    {"query": "radio Turkmenistan", "expected_table": "radio", "expected_min": 2},
    {"query": "radio Uzbekistan", "expected_table": "radio", "expected_min": 1},
    {"query": "radio Iraq", "expected_table": "radio", "expected_min": 1},
    {"query": "VHF signals", "expected_table": "radio", "expected_min": 0},  # too vague
    {"query": "radio signals 2023", "expected_table": "radio", "expected_min": 9},
    {"query": "radio February 2023", "expected_table": "radio", "expected_min": 9},
    {"query": "Very high frequency", "expected_table": "radio", "expected_min": 0},  # too vague
    
    # ===== MOBILITY TABLE (Argentina, Oct 2022) =====
    
    {"query": "mobile Argentina", "expected_table": "mobility", "expected_min": 9},
    {"query": "cellular Argentina", "expected_table": "mobility", "expected_min": 9},
    {"query": "Telefonica Argentina", "expected_table": "mobility", "expected_min": 3},
    {"query": "mobile networks Argentina", "expected_table": "mobility", "expected_min": 9},
    {"query": "Argentina October 2022", "expected_table": "mobility", "expected_min": 9},
    {"query": "mobile signals 2022", "expected_table": "mobility", "expected_min": 9},
    {"query": "cellular data", "expected_table": "mobility", "expected_min": 0},  # too vague
    
    # ===== CELLTOWER TABLE (Korea, 2016-2020) =====
    
    {"query": "cell tower SK Telecom", "expected_table": "celltower", "expected_min": 5},
    {"query": "SK Telecom towers", "expected_table": "celltower", "expected_min": 5},
    {"query": "KT towers", "expected_table": "celltower", "expected_min": 4},
    {"query": "LG Telecom cell", "expected_table": "celltower", "expected_min": 2},
    {"query": "LTE towers", "expected_table": "celltower", "expected_min": 8},
    {"query": "UMTS towers", "expected_table": "celltower", "expected_min": 2},
    {"query": "cell tower 2020", "expected_table": "celltower", "expected_min": 5},
    {"query": "towers 2019", "expected_table": "celltower", "expected_min": 2},
    {"query": "cell infrastructure", "expected_table": "celltower", "expected_min": 0},  # too vague
    
    # ===== LOCATION TABLE (USA airports) =====
    
    {"query": "airport USA", "expected_table": "location", "expected_min": 2},  # 2 small airports
    {"query": "heliport", "expected_table": "location", "expected_min": 1},
    {"query": "heliport Illinois", "expected_table": "location", "expected_min": 1},
    {"query": "Elmhurst Memorial", "expected_table": "location", "expected_min": 1},
    {"query": "Fairview Airport", "expected_table": "location", "expected_min": 1},
    {"query": "Pratt Landing", "expected_table": "location", "expected_min": 1},
    {"query": "small airport", "expected_table": "location", "expected_min": 2},
    {"query": "airport Alabama", "expected_table": "location", "expected_min": 1},
    {"query": "airport West Virginia", "expected_table": "location", "expected_min": 1},
    {"query": "locations USA", "expected_table": "location", "expected_min": 3},
]

MANAGER_TEST_SAMPLES = [
    {"query": "pevents Odessa last month", "expected_table": "events", "expected_min": 0},
    {"query": "bombing Kyiv last week", "expected_table": "events", "expected_min": 0},
    {"query": "protests Minsk yesterday", "expected_table": "events", "expected_min": 0},
    {"query": "Kharkiv attack September", "expected_table": "events", "expected_min": 0},
    {"query": "Tokyo earthquake last year", "expected_table": "events", "expected_min": 0},
    {"query": "port attack Doha", "expected_table": "events", "expected_min": 0},
    {"query": "port closure Sevastopol", "expected_table": "location", "expected_min": 0},
    {"query": "Malaysia ports", "expected_table": "location", "expected_min": 0},
    {"query": "Russia powerplants", "expected_table": "location", "expected_min": 0},
    {"query": "Germany airports", "expected_table": "location", "expected_min": 0},
    {"query": "Nizhny Novgorod railway stations", "expected_table": "location", "expected_min": 0},
    {"query": "Moscow railway stations", "expected_table": "location", "expected_min": 0},
    {"query": "Dubai seaports", "expected_table": "location", "expected_min": 0},
    {"query": "London metro stations", "expected_table": "location", "expected_min": 0},
    {"query": "Siberia oil refineries", "expected_table": "location", "expected_min": 0},
    {"query": "Ruhr valley industrial plants", "expected_table": "location", "expected_min": 0},
    {"query": "ports Istanbul last week", "expected_table": "location", "expected_min": 0},
    {"query": "cargo vessels Black Sea yesterday", "expected_table": "vessels", "expected_min": 0},
    {"query": "mobile signals Donetsk from 21 of September", "expected_table": "mobility", "expected_min": 0},
    {"query": "radio signals Baltic Sea from 1st till 12th of September", "expected_table": "radio", "expected_min": 0},
    {"query": "events Warsaw last month", "expected_table": "events", "expected_min": 0},
    {"query": "bombing Gaza last night", "expected_table": "events", "expected_min": 0},
    {"query": "attack Tel Aviv from 10th till 15th of August", "expected_table": "events", "expected_min": 0},
    {"query": "earthquake Mexico City last year", "expected_table": "events", "expected_min": 0},
    {"query": "railway stations Krakow yesterday", "expected_table": "location", "expected_min": 0},
    {"query": "airports Paris from 1st September till 5th September", "expected_table": "location", "expected_min": 0},
    {"query": "powerplants Tehran last week", "expected_table": "location", "expected_min": 0},
    {"query": "industrial plants Shanghai last month", "expected_table": "location", "expected_min": 0},
    {"query": "oil refineries Baku from 3rd to 10th July", "expected_table": "location", "expected_min": 0},
    {"query": "metro stations New York last night", "expected_table": "location", "expected_min": 0},
    {"query": "seaports Alexandria last week", "expected_table": "location", "expected_min": 0},
    {"query": "ports Hamburg from 12th till 20th of May", "expected_table": "location", "expected_min": 0},
    {"query": "events Berlin last weekend", "expected_table": "events", "expected_min": 0},
    {"query": "earthquake San Francisco 1990", "expected_table": "events", "expected_min": 0},
    {"query": "explosion Beirut August", "expected_table": "events", "expected_min": 0},
    {"query": "airports Rome last summer", "expected_table": "location", "expected_min": 0},
    {"query": "cargo ships Rotterdam from 1st to 15th June", "expected_table": "vessels", "expected_min": 0},
    {"query": "train stations Lviv last Friday", "expected_table": "location", "expected_min": 0},
    {"query": "metro stations Kyiv from 2nd till 4th January", "expected_table": "location", "expected_min": 0},
    {"query": "bombing Aleppo 2022", "expected_table": "events", "expected_min": 0},
    {"query": "ports Gdansk last 3 days", "expected_table": "location", "expected_min": 0},
    {"query": "refineries Houston yesterday", "expected_table": "location", "expected_min": 0},
    {"query": "events Madrid July", "expected_table": "events", "expected_min": 0},
    {"query": "radio towers Warsaw last night", "expected_table": "radio", "expected_min": 0},
    {"query": "mobile networks Tbilisi last week", "expected_table": "mobility", "expected_min": 0},
    {"query": "ship movements Singapore from 1st till 10th April", "expected_table": "vessels", "expected_min": 0},
    {"query": "port closure Odessa from 15th to 20th", "expected_table": "location", "expected_min": 0},
    {"query": "flooding Venice last November", "expected_table": "events", "expected_min": 0},
    {"query": "hurricane New Orleans 2023", "expected_table": "events", "expected_min": 0},
    {"query": "ports Thessaloniki last week", "expected_table": "location", "expected_min": 0},
    {"query": "vessel movements Arctic Ocean yesterday", "expected_table": "vessels", "expected_min": 0},
    {"query": "submarine signals Barents Sea from 5th to 10th August", "expected_table": "vessels", "expected_min": 0},
    {"query": "earthquake Santiago Chile 24", "expected_table": "events", "expected_min": 0},
    {"query": "bridge collapse Genoa August", "expected_table": "events", "expected_min": 0},
    {"query": "airports Oslo from 12th till 18th February", "expected_table": "location", "expected_min": 0},
    {"query": "railway stations Tashkent yesterday", "expected_table": "location", "expected_min": 0},
    {"query": "protests Belgrade last weekend", "expected_table": "events", "expected_min": 0},
    {"query": "explosion Kabul July", "expected_table": "events", "expected_min": 0},
    {"query": "industrial plants Osaka last year", "expected_table": "location", "expected_min": 0},
    {"query": "metro stations Prague from 3rd till 5th June", "expected_table": "location", "expected_min": 0},
    {"query": "oil terminals Kuwait 2025", "expected_table": "location", "expected_min": 0},
    {"query": "radio signals North Sea last Monday", "expected_table": "radio", "expected_min": 0},
    {"query": "mobile coverage Helsinki from 2nd till 6th September", "expected_table": "mobility", "expected_min": 0},
    {"query": "dam failure Brazil January", "expected_table": "events", "expected_min": 0},
    {"query": "tsunami Phuket 2025", "expected_table": "events", "expected_min": 0},
    {"query": "powerplants Mumbai last summer", "expected_table": "location", "expected_min": 0},
    {"query": "events Geneva March", "expected_table": "events", "expected_min": 0},
    {"query": "seaports Manila from 7th till 9th May", "expected_table": "location", "expected_min": 0},
    {"query": "railway stations Tbilisi last Thursday", "expected_table": "location", "expected_min": 0},
    {"query": "cargo ships Suez Canal yesterday", "expected_table": "vessels", "expected_min": 0},
    {"query": "pipeline explosion Nigeria 2025", "expected_table": "events", "expected_min": 0},
    {"query": "ports Casablanca April", "expected_table": "location", "expected_min": 0},
    {"query": "metro disruption Seoul last week", "expected_table": "location", "expected_min": 0},
    {"query": "earthquake Christchurch New Zealand 2022", "expected_table": "events", "expected_min": 0},
    {"query": "storm London 2025", "expected_table": "events", "expected_min": 0},
    {"query": "industrial plants Antwerp from 1st till 4th July", "expected_table": "location", "expected_min": 0},
    {"query": "protests Hong Kong 2023", "expected_table": "events", "expected_min": 0},
    {"query": "airports Zurich from 10th to 15th October", "expected_table": "location", "expected_min": 0},
    {"query": "shipwreck Mediterranean Sea last year", "expected_table": "vessels", "expected_min": 0},
    {"query": "radio interference Arctic Circle June", "expected_table": "radio", "expected_min": 0},
    {"query": "mobile signals Tallinn last Tuesday", "expected_table": "mobility", "expected_min": 0},
    {"query": "refineries Abu Dhabi last quarter", "expected_table": "location", "expected_min": 0},
    {"query": "dam construction Ethiopia 2023", "expected_table": "location", "expected_min": 0},
    {"query": "earthquake Alaska 2024", "expected_table": "events", "expected_min": 0},
    {"query": "events Brussels last month", "expected_table": "events", "expected_min": 0},
    {"query": "ports Dakar from 5th till 12th March", "expected_table": "location", "expected_min": 0},
    {"query": "ports and vessels signals in Odesa yesterday", "expected_table": "vessels", "expected_min": 0},
    {"query": "Kharkiv attack or bombing in September", "expected_table": "events", "expected_min": 0},
    {"query": "airports and railway stations in Warsaw last week", "expected_table": "location", "expected_min": 0},
    {"query": "powerplants and oil refineries in Tehran from 2nd till 6th June", "expected_table": "location", "expected_min": 0},
    {"query": "protests or political events in Belgrade last month", "expected_table": "events", "expected_min": 0},
    {"query": "cargo ships and port closures in Rotterdam yesterday", "expected_table": "vessels", "expected_min": 0},
    {"query": "earthquake or flooding in Jakarta 2021", "expected_table": "events", "expected_min": 0},
    {"query": "metro stations and train hubs in Berlin from 10th to 15th October", "expected_table": "location", "expected_min": 0},
    {"query": "industrial plants and oil terminals in Houston last summer", "expected_table": "location", "expected_min": 0},
    {"query": "radio or mobile signals in Donetsk last night", "expected_table": "radio", "expected_min": 0},
    {"query": "seaports and vessel movements in Singapore from 1st till 5th July", "expected_table": "vessels", "expected_min": 0},
    {"query": "explosions or attacks in Kabul August", "expected_table": "events", "expected_min": 0},
    {"query": "railway stations and airports in Minsk yesterday", "expected_table": "location", "expected_min": 0},
    {"query": "dam failure or flooding in Brazil January", "expected_table": "events", "expected_min": 0},
    {"query": "mobile networks and radio towers in Riga last weekend", "expected_table": "radio", "expected_min": 0},
    {"query": "ports or cargo vessels in Gdansk last Friday", "expected_table": "vessels", "expected_min": 0},
    {"query": "airports and seaports in Istanbul from 2nd till 4th March", "expected_table": "location", "expected_min": 0},
    {"query": "bombing or shelling in Aleppo 2016", "expected_table": "events", "expected_min": 0},
    {"query": "tsunami or earthquake in Japan 2011", "expected_table": "events", "expected_min": 0},
    {"query": "oil pipelines and powerplants in Nigeria last year", "expected_table": "location", "expected_min": 0},
    {"query": "metro disruptions and protests in Paris last week", "expected_table": "events", "expected_min": 0},
    {"query": "railway stations or metro hubs in Kyiv yesterday", "expected_table": "location", "expected_min": 0},
    {"query": "industrial zones and chemical plants in Shanghai last month", "expected_table": "location", "expected_min": 0},
    {"query": "radio signals and vessel tracking in Black Sea from 20th till 25th June", "expected_table": "vessels", "expected_min": 0},
    {"query": "ports or shipwrecks in Mediterranean Sea last year", "expected_table": "vessels", "expected_min": 0},
    {"query": "airports and oil refineries in Dubai from 3rd till 6th May", "expected_table": "location", "expected_min": 0},
    {"query": "earthquake or volcanic eruption in Chile 2010", "expected_table": "events", "expected_min": 0},
    {"query": "mobile coverage and radio interference in Tallinn last Tuesday", "expected_table": "radio", "expected_min": 0},
    {"query": "railway stations or seaports in Helsinki last summer", "expected_table": "location", "expected_min": 0},
    {"query": "cargo vessels and submarine signals in Barents Sea from 1st till 10th August", "expected_table": "vessels", "expected_min": 0},
    {"query": "attacks or explosions in Baghdad December", "expected_table": "events", "expected_min": 0},
    {"query": "industrial plants or power stations in Ruhr Valley last century", "expected_table": "location", "expected_min": 0},
    {"query": "airports and train stations in Madrid last weekend", "expected_table": "location", "expected_min": 0},
    {"query": "ports or vessel signals in Casablanca from 5th to 7th March", "expected_table": "vessels", "expected_min": 0},
    {"query": "metro stations and railway hubs in Rome yesterday", "expected_table": "location", "expected_min": 0},
    {"query": "oil refineries or gas plants in Baku from 2nd till 6th September", "expected_table": "location", "expected_min": 0},
    {"query": "earthquake or storm in Mexico 1985", "expected_table": "events", "expected_min": 0},
    {"query": "protests and public events in Hong Kong 2019", "expected_table": "events", "expected_min": 0},
    {"query": "ports and cargo terminals in Alexandria last Monday", "expected_table": "location", "expected_min": 0},
    {"query": "airports or seaports in Doha last year", "expected_table": "location", "expected_min": 0},
]

TEST_SAMPLES.extend(MANAGER_TEST_SAMPLES)


# Queries that WON'T find data (not in our database)
NO_DATA_QUERIES = [
    # Wrong locations
    {"query": "bombing Kyiv", "expected_table": "events", "reason": "No Ukraine data"},
    {"query": "events Berlin", "expected_table": "events", "reason": "No Germany data"},
    {"query": "Black Sea vessels", "expected_table": "vessels", "reason": "No Black Sea vessels"},
    {"query": "WiFi Germany", "expected_table": "wifi", "reason": "No Germany WiFi"},
    {"query": "radio France", "expected_table": "radio", "reason": "No France radio"},
    {"query": "mobile Brazil", "expected_table": "mobility", "reason": "No Brazil data"},
    {"query": "cell tower Japan", "expected_table": "celltower", "reason": "No Japan towers"},
    {"query": "airport Russia", "expected_table": "location", "reason": "No Russia airports"},
    
    # Wrong time periods
    {"query": "Netherlands last week", "expected_table": "events", "reason": "No recent data"},
    {"query": "vessels yesterday", "expected_table": "vessels", "reason": "Data from 2022"},
    
    # Too vague (no location/specific info)
    {"query": "bombing", "expected_table": "events", "reason": "Too vague, needs location"},
    {"query": "vessels", "expected_table": "vessels", "reason": "Too vague, needs specifics"},
    {"query": "WiFi", "expected_table": "wifi", "reason": "Too vague, needs location"},
]


def print_summary():
    """Print test summary"""
    print("\n" + "="*70)
    print("TEST SAMPLES - Based on actual database content")
    print("="*70)
    
    by_table = {}
    for sample in TEST_SAMPLES:
        table = sample['expected_table']
        if table not in by_table:
            by_table[table] = []
        by_table[table].append(sample['query'])
    
    for table, queries in sorted(by_table.items()):
        print(f"\n{table.upper()} ({len(queries)} queries):")
        for i, query in enumerate(queries, 1):
            print(f"  {i}. \"{query}\"")
    
    print(f"\n{'='*70}")
    print(f"Total test queries: {len(TEST_SAMPLES)}")
    print(f"Queries with no data: {len(NO_DATA_QUERIES)}")
    print("="*70 + "\n")


if __name__ == "__main__":
    print_summary()


def _run_date_parser_smoke_tests() -> None:
    parser = DateParser()
    cases = [
        ("last week", 6),
        ("between 1st September and 5th September 2024", 4),
        ("Q2 2023", 90),
    ]
    for expression, minimum_span in cases:
        start, end = parser.parse_date_expression(expression)
        assert start <= end, f"Start must be <= end for {expression}"
        span_days = (end - start).days
        assert span_days >= minimum_span, f"Unexpected span for '{expression}': {span_days} days"
        assert start.tzinfo is not None and end.tzinfo is not None, "Dates must be timezone-aware"


_run_date_parser_smoke_tests()
