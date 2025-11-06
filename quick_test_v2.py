"""
Quick Test - Test V2 Parser with verified samples
"""

from llm_parser_v2 import LLMQueryParserV2
from sql_builder import SQLQueryBuilder
from test_samples import VERIFIED_SAMPLES

def quick_test(query, expected_table, expected_count):
    """Quick test of a single query"""
    
    print(f"\n{'='*70}")
    print(f"QUERY: '{query}'")
    print(f"{'='*70}")
    print(f"Expected: {expected_table} table, {expected_count} results\n")
    
    try:
        # Parse with V2
        parser = LLMQueryParserV2()
        parsed = parser.parse_query(query)
        
        print(f"\nParsed Result:")
        print(f"  Table: {parsed['primary_table']}")
        print(f"  Location: {parsed.get('location', 'N/A')}")
        print(f"  Date: {parsed.get('date_expression', 'N/A')}")
        
        # Execute query
        builder = SQLQueryBuilder()
        sql, params, results = builder.build_and_execute(parsed)
        
        print(f"\nSQL Query:")
        print(f"  {sql.strip()[:100]}...")
        print(f"\nResults: {len(results)} records")
        
        # Check if correct
        table_ok = parsed['primary_table'] == expected_table
        count_ok = len(results) == expected_count
        
        if table_ok and count_ok:
            print(f"\n[PASS] Correct table and count!")
        else:
            print(f"\n[FAIL]")
            if not table_ok:
                print(f"  Wrong table: expected {expected_table}, got {parsed['primary_table']}")
            if not count_ok:
                print(f"  Wrong count: expected {expected_count}, got {len(results)}")
        
        # Show sample results
        if results and len(results) > 0:
            print(f"\nSample Result:")
            result = results[0]
            for key, value in list(result.items())[:5]:
                print(f"  {key}: {value}")
        
        print(f"{'='*70}\n")
        
        return table_ok and count_ok
        
    except Exception as e:
        print(f"\n[ERROR] {e}")
        print(f"{'='*70}\n")
        return False


if __name__ == "__main__":
    print("\n" + "="*70)
    print(" QUICK TEST - V2 Parser with Verified Samples")
    print("="*70)
    
    # Test a few samples from each table
    tests = [
        # Events
        ("Netherlands 2024", "events", 4),
        ("bombing Netherlands", "events", 2),
        
        # Vessels
        ("VARNA", "vessels", 13),
        ("EXPERT-3", "vessels", 13),
        
        # WiFi
        ("IRN", "wifi", 7),
        ("sara98", "wifi", 1),
        
        # Radio
        ("TKM", "radio", 2),
        
        # Mobility
        ("ARG", "mobility", 9),
    ]
    
    passed = 0
    total = len(tests)
    
    for query, expected_table, expected_count in tests:
        if quick_test(query, expected_table, expected_count):
            passed += 1
    
    print("\n" + "="*70)
    print(f" SUMMARY: {passed}/{total} tests passed ({passed/total*100:.1f}%)")
    print("="*70 + "\n")


