"""
Test Samples - Based ONLY on actual data in intelligence.db
Comprehensive test coverage for all 7 tables with various query formulations
"""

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
