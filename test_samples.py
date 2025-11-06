"""
Test Samples - Based ONLY on actual data in intelligence.db
"""

# What we actually have in the database:
# - Events: 10 records in Netherlands (bombings, crimes, protests, fires)
# - Vessels: 13 records - ship "EXPERT-3" going to VARNA
# - WiFi: 7 records in Iran (IRN) - various SSIDs
# - Radio: 9 records in Iran, Iraq, Turkmenistan, Uzbekistan
# - Mobility: 9 records in Argentina
# - CellTower: 11 records with operators KT, LG Telecom, SK Telecom
# - Location: 3 airports in USA

TEST_SAMPLES = [
    # EVENTS (Netherlands data)
    {"query": "bombing Netherlands", "expected_table": "events", "expected_min": 1},
    {"query": "Netherlands 2024", "expected_table": "events", "expected_min": 1},
    {"query": "fire Netherlands", "expected_table": "events", "expected_min": 1},
    {"query": "protest Netherlands", "expected_table": "events", "expected_min": 1},
    {"query": "Amsterdam crime", "expected_table": "events", "expected_min": 1},
    
    # VESSELS (EXPERT-3 ship)
    {"query": "ship EXPERT-3", "expected_table": "vessels", "expected_min": 1},
    {"query": "vessel VARNA", "expected_table": "vessels", "expected_min": 1},
    {"query": "cargo vessels", "expected_table": "vessels", "expected_min": 0},  # General query
    
    # WIFI (Iran networks)
    {"query": "WiFi Iran", "expected_table": "wifi", "expected_min": 1},
    {"query": "wireless networks", "expected_table": "wifi", "expected_min": 0},  # General query
    
    # RADIO (Central Asia/Middle East)
    {"query": "radio Iran", "expected_table": "radio", "expected_min": 1},
    {"query": "radio signals", "expected_table": "radio", "expected_min": 0},  # General query
    {"query": "radio frequency", "expected_table": "radio", "expected_min": 0},  # General query
    
    # MOBILITY (Argentina)
    {"query": "mobile Argentina", "expected_table": "mobility", "expected_min": 1},
    {"query": "cellular data", "expected_table": "mobility", "expected_min": 0},  # General query
    
    # CELLTOWER (Korea)
    {"query": "cell tower SK Telecom", "expected_table": "celltower", "expected_min": 1},
    {"query": "LTE towers", "expected_table": "celltower", "expected_min": 1},
    
    # LOCATION (USA airports)
    {"query": "airport USA", "expected_table": "location", "expected_min": 1},
    {"query": "heliport", "expected_table": "location", "expected_min": 1},
]


# Queries that WON'T find data (not in our database)
NO_DATA_QUERIES = [
    {"query": "bombing Kyiv", "reason": "No Ukraine data"},
    {"query": "Black Sea vessels", "reason": "No Black Sea data"},
    {"query": "Germany WiFi", "reason": "No Germany data"},
    {"query": "last week", "reason": "Data is old (2022-2024)"},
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
