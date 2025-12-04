"""
Run Tests - Test V3 parser (Async Micro-Prompts) with real database samples
"""

import time

from builders.sql_builder import SQLQueryBuilder, DatabaseUnavailableError
from parsers.llm_parser import LLMQueryParserV3
from tests.test_samples import TEST_SAMPLES, NO_DATA_QUERIES


def test_query(query, expected_table):
    """Test a single query"""
    
    print(f"\nQuery: \"{query}\"")
    print(f"  Expected table: {expected_table}")
    
    try:
        parser = LLMQueryParserV3()
        builder = SQLQueryBuilder()
        
        # Parse
        start = time.time()
        parsed = parser.parse_query(query)
        parse_time = time.time() - start
        
        # Execute
        sql, params, results = builder.build_and_execute(parsed)
        total_time = time.time() - start
        
        # Check
        table_correct = parsed['primary_table'] == expected_table
        status = "[OK]" if table_correct else "[FAIL]"
        
        print(f"  Routed to: {parsed['primary_table']} {status}")
        print(f"  Results: {len(results)} records ({parse_time:.1f}s)")
        print(f"  SQL: {sql.strip()}")
        print(f"  Filters: {builder.last_filters or ['<none>']}")
        print(f"  Params: {builder.last_params or []}")
        
        return table_correct, len(results)
        
    except DatabaseUnavailableError as e:
        print(f"  [ERROR] {e}")
        raise SystemExit("Database unavailable; aborting.") from None
    except Exception as e:
        print(f"  [ERROR] {e}")
        return False, 0


def run_all_tests():
    """Run all test samples"""
    
    print("\n" + "="*70)
    print(" TESTING V3 PARSER (Async Micro-Prompts) - Real Database Queries")
    print("="*70)
    
    table_correct = 0
    found_data = 0
    total = len(TEST_SAMPLES)
    
    for sample in TEST_SAMPLES:
        correct, count = test_query(sample['query'], sample['expected_table'])
        if correct:
            table_correct += 1
        if count >= sample['expected_min']:
            found_data += 1
    
    print("\n" + "="*70)
    print(" RESULTS")
    print("="*70)
    print(f"Table Routing Accuracy: {table_correct}/{total} ({table_correct/total*100:.1f}%)")
    print(f"Found Expected Data: {found_data}/{total} ({found_data/total*100:.1f}%)")
    print("="*70 + "\n")
    
    return table_correct, found_data, total


if __name__ == "__main__":
    try:
        correct, found, total = run_all_tests()
        if correct == total:
            print("SUCCESS: All tests passed!\n")
            exit(0)
        else:
            print(f"PARTIAL: {correct}/{total} tests passed\n")
            exit(1)
    except KeyboardInterrupt:
        print("\n\nInterrupted\n")
        exit(2)


