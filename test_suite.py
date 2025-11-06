"""
Comprehensive Test Suite for Intelligence Query System
Tests all example queries with expected results
"""

import json
from llm_to_sql import IntelligenceQuerySystem
from datetime import datetime


class TestResult:
    """Store test results"""
    def __init__(self, query, expected_count, actual_count, success, error=None):
        self.query = query
        self.expected_count = expected_count
        self.actual_count = actual_count
        self.success = success
        self.error = error
        self.passed = (actual_count == expected_count) if expected_count != "any" else actual_count > 0


def run_test_suite():
    """Run comprehensive test suite"""
    
    print("\n" + "="*80)
    print(" INTELLIGENCE QUERY SYSTEM - COMPREHENSIVE TEST SUITE")
    print("="*80)
    print(f" Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80 + "\n")
    
    system = IntelligenceQuerySystem()
    results = []
    
    # Test categories with expected results
    test_cases = {
        "EVENTS - Should Find Results (Netherlands 2022-2024)": [
            ("bombing Netherlands 2024", 1, "1 IED incident"),
            ("explosives Amsterdam 2022", 2, "IED find + bombing"),
            ("criminality Netherlands 2024", 3, "vandalism, protest, fire"),
            ("arson Netherlands 2022", 1, "car torched"),
            ("protest Amsterdam 2024", 1, "Extinction Rebellion"),
            ("armed robbery Amsterdam 2022", 1, "gunpoint robbery"),
            ("drug possession Amsterdam 2022", 1, "cocaine seizure"),
            ("events Netherlands 2022", "any", "multiple events"),
            ("events Amsterdam", "any", "multiple events"),
        ],
        
        "EVENTS - Should NOT Find Results (Missing Data)": [
            ("bombing Kyiv last week", 0, "no Ukraine data"),
            ("protests Minsk yesterday", 0, "no Belarus data"),
            ("earthquake Tokyo last year", 0, "no Japan data"),
            ("attack Tel Aviv August", 0, "no Israel data"),
            ("explosion Beirut", 0, "no Lebanon data"),
            ("events Berlin last weekend", 0, "no Germany data"),
            ("bombing Gaza last night", 0, "no Palestine data"),
        ],
        
        "VESSELS - Should Find Results (Bulgaria April 2022)": [
            ("vessels Bulgaria 2022", 13, "EXPERT-3 tracking"),
            ("ship EXPERT-3 April 2022", 13, "all positions"),
            ("cargo vessels VARNA 2022", 13, "destination match"),
            ("MMSI 312754000", 13, "vessel identifier"),
        ],
        
        "VESSELS - Should NOT Find Results": [
            ("cargo vessels Black Sea yesterday", 0, "no recent data"),
            ("vessels Singapore", 0, "no Singapore data"),
            ("ship movements Arctic Ocean", 0, "no Arctic data"),
        ],
        
        "RADIO - Should Find Results (Central Asia/Middle East Feb 2023)": [
            ("radio signals Iran 2023", 5, "Iran VHF signals"),
            ("radio signals Turkmenistan 2023", 2, "Turkmenistan signals"),
            ("radio signals Uzbekistan 2023", 1, "Uzbekistan signal"),
            ("radio signals Iraq 2023", 1, "Iraq signal"),
            ("VHF signals February 2023", 9, "all VHF records"),
        ],
        
        "RADIO - Should NOT Find Results": [
            ("radio signals Baltic Sea", 0, "no Baltic data"),
            ("radio towers Warsaw", 0, "no Poland data"),
            ("submarine signals Barents Sea", 0, "no submarine data"),
        ],
        
        "WIFI - Should Find Results (Iran)": [
            ("WiFi Iran", 7, "all WiFi records"),
            ("WiFi networks Iran", 7, "all networks"),
            ("wireless access points Iran", "any", "should find WiFi"),
        ],
        
        "MOBILITY - Should Find Results (Argentina Oct 2022)": [
            ("mobile signals Argentina 2022", 9, "all mobility records"),
            ("mobile networks Argentina October 2022", 9, "date match"),
            ("cellular data Argentina", 9, "carrier data"),
        ],
        
        "MOBILITY - Should NOT Find Results": [
            ("mobile signals Donetsk", 0, "no Ukraine data"),
            ("mobile networks Tbilisi", 0, "no Georgia data"),
        ],
        
        "CELLTOWER - Should Find Results (South Korea 2016-2020)": [
            ("cell towers South Korea 2020", 5, "2020 towers"),
            ("SK Telecom towers", "any", "SK operator"),
            ("LTE towers South Korea", 8, "LTE vs UMTS"),
        ],
        
        "LOCATION - Should Find Results (USA Airports)": [
            ("airports USA", 2, "small airports"),
            ("heliport Illinois", 1, "Elmhurst Memorial"),
            ("small airport Alabama", 1, "Pratt Landing"),
        ],
        
        "LOCATION - Should NOT Find Results": [
            ("airports Paris", 0, "no France data"),
            ("ports Istanbul", 0, "no Turkey ports"),
            ("seaports Alexandria", 0, "no Egypt data"),
            ("railway stations Krakow", 0, "no Poland railways"),
            ("metro stations New York", 0, "no metro data"),
            ("powerplants Tehran", 0, "no powerplants"),
            ("oil refineries Baku", 0, "no refineries"),
        ],
        
        "DATE EXPRESSIONS - Testing Date Parser": [
            ("events Netherlands 2024", "any", "specific year"),
            ("events Netherlands 2022", "any", "specific year"),
            ("bombing Netherlands last week", 0, "no recent data"),
            ("events Amsterdam yesterday", 0, "no yesterday data"),
        ],
        
        "EDGE CASES - System Behavior": [
            ("WiFi", 0, "too vague, needs location"),
            ("bombing", 0, "too vague, needs location"),
            ("Netherlands", "any", "location only"),
            ("2024", 0, "date only, too vague"),
        ],
    }
    
    # Run all tests
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    
    for category, tests in test_cases.items():
        print(f"\n{'='*80}")
        print(f" {category}")
        print('='*80)
        
        for query, expected_count, description in tests:
            total_tests += 1
            
            try:
                # Run query
                result = system.query(query)
                actual_count = result['count']
                
                # Check if test passed
                if expected_count == "any":
                    passed = actual_count > 0
                else:
                    passed = actual_count == expected_count
                
                # Store result
                test_result = TestResult(
                    query=query,
                    expected_count=expected_count,
                    actual_count=actual_count,
                    success=result['success'],
                    error=result.get('error')
                )
                test_result.passed = passed
                results.append(test_result)
                
                # Print result
                status = "[PASS]" if passed else "[FAIL]"
                
                print(f"\n{status}")
                print(f"  Query: '{query}'")
                print(f"  Expected: {expected_count} results | Actual: {actual_count} results")
                print(f"  Note: {description}")
                
                if passed:
                    passed_tests += 1
                else:
                    failed_tests += 1
                    if test_result.error:
                        print(f"  Error: {test_result.error}")
                
            except Exception as e:
                failed_tests += 1
                print(f"\n[FAIL] (Exception)")
                print(f"  Query: '{query}'")
                print(f"  Error: {str(e)}")
                results.append(TestResult(
                    query=query,
                    expected_count=expected_count,
                    actual_count=0,
                    success=False,
                    error=str(e)
                ))
    
    # Print summary
    print(f"\n{'='*80}")
    print(" TEST SUMMARY")
    print('='*80)
    print(f"  Total Tests:    {total_tests}")
    print(f"  Passed:         {passed_tests} ({passed_tests/total_tests*100:.1f}%)")
    print(f"  Failed:         {failed_tests} ({failed_tests/total_tests*100:.1f}%)")
    print(f"  Success Rate:   {passed_tests/total_tests*100:.1f}%")
    print('='*80)
    
    # Print failed tests
    if failed_tests > 0:
        print(f"\n{'='*80}")
        print(" FAILED TESTS DETAIL")
        print('='*80)
        for r in results:
            if not r.passed:
                print(f"\n  Query: '{r.query}'")
                print(f"  Expected: {r.expected_count} | Actual: {r.actual_count}")
                if r.error:
                    print(f"  Error: {r.error}")
    
    # Save detailed results to file
    print(f"\n{'='*80}")
    print(" SAVING DETAILED RESULTS")
    print('='*80)
    
    with open('test_results.json', 'w', encoding='utf-8') as f:
        json.dump([{
            'query': r.query,
            'expected_count': r.expected_count,
            'actual_count': r.actual_count,
            'passed': r.passed,
            'success': r.success,
            'error': r.error
        } for r in results], f, indent=2, ensure_ascii=False)
    
    print(f"  Detailed results saved to: test_results.json")
    
    print(f"\n{'='*80}")
    print(f" Test Suite Completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print('='*80 + "\n")
    
    return passed_tests, failed_tests, total_tests


if __name__ == "__main__":
    try:
        passed, failed, total = run_test_suite()
        
        # Exit code based on results
        exit(0 if failed == 0 else 1)
        
    except KeyboardInterrupt:
        print("\n\nTest suite interrupted by user\n")
        exit(2)
    except Exception as e:
        print(f"\n\nTest suite error: {e}\n")
        exit(3)

