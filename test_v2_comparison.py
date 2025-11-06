"""
Test V2 Parser vs V1 Parser
Compare 2-step approach with original single-step approach
"""

from llm_parser import LLMQueryParser as ParserV1
from llm_parser_v2 import LLMQueryParserV2 as ParserV2
from sql_builder import SQLQueryBuilder
from test_samples import VERIFIED_SAMPLES
import time


def test_single_query(query, expected_table, expected_count, parser_version="v2"):
    """Test a single query with specified parser"""
    
    # Choose parser
    if parser_version == "v2":
        parser = ParserV2()
    else:
        parser = ParserV1()
    
    builder = SQLQueryBuilder()
    
    try:
        # Parse query
        start = time.time()
        parsed = parser.parse_query(query)
        parse_time = time.time() - start
        
        # Build and execute SQL
        sql, params, results = builder.build_and_execute(parsed)
        total_time = time.time() - start
        
        # Check results
        table_correct = parsed['primary_table'] == expected_table
        count_correct = len(results) == expected_count
        overall_pass = table_correct and count_correct
        
        return {
            "query": query,
            "expected_table": expected_table,
            "expected_count": expected_count,
            "actual_table": parsed['primary_table'],
            "actual_count": len(results),
            "table_correct": table_correct,
            "count_correct": count_correct,
            "passed": overall_pass,
            "parse_time": parse_time,
            "total_time": total_time,
            "error": None
        }
        
    except Exception as e:
        return {
            "query": query,
            "expected_table": expected_table,
            "expected_count": expected_count,
            "actual_table": None,
            "actual_count": 0,
            "table_correct": False,
            "count_correct": False,
            "passed": False,
            "parse_time": 0,
            "total_time": 0,
            "error": str(e)
        }


def run_comparison_tests(num_samples=5):
    """Run comparison between V1 and V2 parsers"""
    
    print("\n" + "="*80)
    print(" PARSER COMPARISON TEST: V1 (Single-Step) vs V2 (Two-Step)")
    print("="*80)
    
    # Collect test queries
    test_queries = []
    for table, samples in VERIFIED_SAMPLES.items():
        for sample in samples[:num_samples]:  # Limit samples per table
            test_queries.append({
                "query": sample["query"],
                "expected_table": sample["expected_table"],
                "expected_count": sample["expected_count"],
                "description": sample["description"]
            })
    
    print(f"\nTesting {len(test_queries)} queries with both parsers...\n")
    
    v1_results = []
    v2_results = []
    
    for i, test in enumerate(test_queries, 1):
        print(f"\n[{i}/{len(test_queries)}] Testing: '{test['query']}'")
        print(f"      Expected: {test['expected_table']} table, {test['expected_count']} results")
        
        # Test V1
        print("\n   V1 (Single-Step):")
        v1_result = test_single_query(
            test['query'], 
            test['expected_table'], 
            test['expected_count'],
            parser_version="v1"
        )
        v1_results.append(v1_result)
        
        status_v1 = "[PASS]" if v1_result['passed'] else "[FAIL]"
        print(f"      Result: {status_v1} Table={v1_result['actual_table']}, "
              f"Count={v1_result['actual_count']} ({v1_result['parse_time']:.1f}s)")
        
        # Test V2
        print("\n   V2 (Two-Step):")
        v2_result = test_single_query(
            test['query'], 
            test['expected_table'], 
            test['expected_count'],
            parser_version="v2"
        )
        v2_results.append(v2_result)
        
        status_v2 = "[PASS]" if v2_result['passed'] else "[FAIL]"
        print(f"      Result: {status_v2} Table={v2_result['actual_table']}, "
              f"Count={v2_result['actual_count']} ({v2_result['parse_time']:.1f}s)")
        
        print(f"      {'='*70}")
    
    # Print summary
    print("\n" + "="*80)
    print(" COMPARISON SUMMARY")
    print("="*80)
    
    v1_passed = sum(1 for r in v1_results if r['passed'])
    v2_passed = sum(1 for r in v2_results if r['passed'])
    
    v1_table_correct = sum(1 for r in v1_results if r['table_correct'])
    v2_table_correct = sum(1 for r in v2_results if r['table_correct'])
    
    v1_count_correct = sum(1 for r in v1_results if r['count_correct'])
    v2_count_correct = sum(1 for r in v2_results if r['count_correct'])
    
    total = len(test_queries)
    
    print(f"\nV1 (Single-Step):")
    print(f"  Overall Pass Rate:       {v1_passed}/{total} ({v1_passed/total*100:.1f}%)")
    print(f"  Table Routing Accuracy:  {v1_table_correct}/{total} ({v1_table_correct/total*100:.1f}%)")
    print(f"  Result Count Accuracy:   {v1_count_correct}/{total} ({v1_count_correct/total*100:.1f}%)")
    
    print(f"\nV2 (Two-Step):")
    print(f"  Overall Pass Rate:       {v2_passed}/{total} ({v2_passed/total*100:.1f}%)")
    print(f"  Table Routing Accuracy:  {v2_table_correct}/{total} ({v2_table_correct/total*100:.1f}%)")
    print(f"  Result Count Accuracy:   {v2_count_correct}/{total} ({v2_count_correct/total*100:.1f}%)")
    
    print(f"\nIMPROVEMENT:")
    improvement = v2_passed - v1_passed
    improvement_pct = (v2_passed - v1_passed) / total * 100 if total > 0 else 0
    print(f"  Overall: {'+' if improvement >= 0 else ''}{improvement} queries "
          f"({'+' if improvement_pct >= 0 else ''}{improvement_pct:.1f}%)")
    
    table_improvement = v2_table_correct - v1_table_correct
    table_improvement_pct = (v2_table_correct - v1_table_correct) / total * 100 if total > 0 else 0
    print(f"  Table Routing: {'+' if table_improvement >= 0 else ''}{table_improvement} queries "
          f"({'+' if table_improvement_pct >= 0 else ''}{table_improvement_pct:.1f}%)")
    
    print("\n" + "="*80)
    
    # Show failures
    print("\nV2 FAILURES (if any):")
    v2_failures = [r for r in v2_results if not r['passed']]
    if v2_failures:
        for f in v2_failures:
            print(f"\n  Query: '{f['query']}'")
            print(f"  Expected: {f['expected_table']} table, {f['expected_count']} results")
            print(f"  Got: {f['actual_table']} table, {f['actual_count']} results")
            if f['error']:
                print(f"  Error: {f['error']}")
    else:
        print("  None! All tests passed!")
    
    print("\n" + "="*80 + "\n")
    
    return {
        "v1": {"results": v1_results, "passed": v1_passed, "total": total},
        "v2": {"results": v2_results, "passed": v2_passed, "total": total}
    }


if __name__ == "__main__":
    import sys
    
    # Can specify number of samples per table (default 5, use 'all' for everything)
    if len(sys.argv) > 1 and sys.argv[1] == 'all':
        num_samples = 999  # Test all
    else:
        num_samples = 2  # Test 2 from each table for quick check
    
    try:
        results = run_comparison_tests(num_samples)
        
        # Exit with appropriate code
        if results['v2']['passed'] == results['v2']['total']:
            print("SUCCESS: All V2 tests passed!")
            sys.exit(0)
        else:
            print(f"PARTIAL: {results['v2']['passed']}/{results['v2']['total']} passed")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user\n")
        sys.exit(2)
    except Exception as e:
        print(f"\n\nTest error: {e}\n")
        sys.exit(3)


