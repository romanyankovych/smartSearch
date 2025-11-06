"""
LLM-to-SQL Intelligence Query System
Main CLI interface for natural language database queries
"""

import json
import time
from typing import Dict, Any

from llm_parser import LLMQueryParser
from sql_builder import SQLQueryBuilder
from query_logger import QueryLogger


class IntelligenceQuerySystem:
    """Main interface for natural language to SQL queries"""
    
    def __init__(self):
        """Initialize the query system"""
        self.parser = LLMQueryParser()
        self.builder = SQLQueryBuilder()
        self.logger = QueryLogger()
        
        print("\nInitializing Intelligence Query System...")
        
        # Test Ollama connection
        if not self.parser.test_connection():
            print("WARNING: Cannot connect to Ollama at localhost:11434")
            print("Please ensure Ollama is running with: ollama serve")
        else:
            print("Connected to Ollama successfully")
    
    def query(self, natural_language: str) -> Dict[str, Any]:
        """
        Process a natural language query
        
        Args:
            natural_language: User's natural language query
            
        Returns:
            Dictionary containing query results and metadata
        """
        start_time = time.time()
        
        print(f"\n{'='*70}")
        print(f"QUERY: {natural_language}")
        print(f"{'='*70}\n")
        
        result = {
            "user_query": natural_language,
            "success": False,
            "parsed_data": None,
            "sql": None,
            "params": None,
            "results": [],
            "count": 0,
            "error": None
        }
        
        try:
            # Step 1: Parse natural language with LLM
            print("[1/3] Parsing query with LLM...")
            try:
                parsed_data = self.parser.parse_query(natural_language)
                result["parsed_data"] = parsed_data
                print(f"      Parsed structure:")
                print(f"      {json.dumps(parsed_data, indent=6)}\n")
            except Exception as e:
                result["error"] = f"Failed to parse query: {e}"
                print(f"      ERROR: {result['error']}\n")
                self._log_result(result, time.time() - start_time)
                return result
            
            # Step 2: Build SQL query
            print("[2/3] Building SQL query...")
            try:
                sql, params, query_results = self.builder.build_and_execute(parsed_data)
                result["sql"] = sql
                result["params"] = params
                result["results"] = query_results
                result["count"] = len(query_results)
                result["success"] = True
                
                print(f"      SQL: {sql.strip()}")
                print(f"      Parameters: {params}\n")
            except Exception as e:
                result["error"] = f"Failed to build/execute SQL: {e}"
                print(f"      ERROR: {result['error']}\n")
                self._log_result(result, time.time() - start_time)
                return result
            
            # Step 3: Display results
            print(f"[3/3] Query executed successfully")
            print(f"      Found {result['count']} results\n")
            
            # Log successful query
            execution_time = time.time() - start_time
            self._log_result(result, execution_time)
            
            return result
            
        except Exception as e:
            result["error"] = f"Unexpected error: {e}"
            print(f"\nERROR: {result['error']}\n")
            self._log_result(result, time.time() - start_time)
            return result
    
    def _log_result(self, result: Dict[str, Any], execution_time: float):
        """Log query result"""
        self.logger.log_query(
            user_query=result["user_query"],
            parsed_data=result.get("parsed_data"),
            sql_query=result.get("sql"),
            sql_params=result.get("params"),
            result_count=result.get("count"),
            execution_time=execution_time,
            success=result["success"],
            error_message=result.get("error")
        )
    
    def display_results(self, result: Dict[str, Any], max_display: int = 10):
        """
        Display query results in readable format
        
        Args:
            result: Query result dictionary
            max_display: Maximum number of results to display
        """
        if not result["success"]:
            print(f"\n{'='*70}")
            print(f"ERROR: {result['error']}")
            print(f"{'='*70}\n")
            return
        
        if result["count"] == 0:
            print(f"\n{'='*70}")
            print("NO RESULTS FOUND")
            print(f"{'='*70}\n")
            return
        
        print(f"\n{'='*70}")
        print(f"RESULTS ({result['count']} total)")
        print(f"{'='*70}\n")
        
        # Display results
        results_to_show = result["results"][:max_display]
        
        for i, row in enumerate(results_to_show, 1):
            print(f"[{i}]")
            
            # Format based on available fields
            if 'title' in row:
                # Events table
                print(f"  Title: {row.get('title', 'N/A')}")
                print(f"  Type: {row.get('type', 'N/A')} - {row.get('subType', 'N/A')}")
                print(f"  Location: {row.get('location', 'N/A')} ({row.get('countryCode', 'N/A')})")
                print(f"  Timestamp: {row.get('timestamp', 'N/A')}")
                if row.get('fatalities'):
                    print(f"  Fatalities: {row.get('fatalities')}")
                if row.get('dangerScore'):
                    print(f"  Danger Score: {row.get('dangerScore')}")
                print(f"  Coordinates: {row.get('latitude', 'N/A')}, {row.get('longitude', 'N/A')}")
            
            elif 'locName' in row:
                # Location table
                print(f"  Name: {row.get('locName', 'N/A')}")
                print(f"  Type: {row.get('locType', 'N/A')} - {row.get('locSubType', 'N/A')}")
                print(f"  Address: {row.get('locAddrs', 'N/A')}")
                print(f"  Country: {row.get('countryCode', 'N/A')}")
                print(f"  Coordinates: {row.get('latitude', 'N/A')}, {row.get('longitude', 'N/A')}")
                if row.get('locOperator'):
                    print(f"  Operator: {row.get('locOperator')}")
            
            elif 'name' in row and 'mmsi' in row:
                # Vessels table
                print(f"  Vessel: {row.get('name', 'N/A')}")
                print(f"  MMSI: {row.get('mmsi', 'N/A')}")
                print(f"  Call Sign: {row.get('callSign', 'N/A')}")
                print(f"  Destination: {row.get('destination', 'N/A')}")
                print(f"  Timestamp: {row.get('timestamp', 'N/A')}")
                print(f"  Coordinates: {row.get('latitude', 'N/A')}, {row.get('longitude', 'N/A')}")
            
            elif 'frequency' in row:
                # Radio table
                print(f"  Frequency: {row.get('frequency', 'N/A')} Hz")
                print(f"  Band: {row.get('frequencyBand', 'N/A')}")
                print(f"  Country: {row.get('countryCode', 'N/A')}")
                print(f"  Timestamp: {row.get('timestamp', 'N/A')}")
                print(f"  Coordinates: {row.get('latitude', 'N/A')}, {row.get('longitude', 'N/A')}")
            
            else:
                # Generic display
                for key, value in row.items():
                    if value is not None:
                        print(f"  {key}: {value}")
            
            print()  # Blank line between results
        
        if result["count"] > max_display:
            print(f"... and {result['count'] - max_display} more results")
        
        print(f"{'='*70}\n")


def main():
    """Interactive CLI for testing the query system"""
    
    print("\n" + "="*70)
    print(" INTELLIGENCE QUERY SYSTEM")
    print(" Natural Language to SQL Interface")
    print("="*70)
    print("\n Examples:")
    print('   - "bombing Kyiv last week"')
    print('   - "protests Minsk yesterday"')
    print('   - "cargo vessels Black Sea yesterday"')
    print('   - "airports Paris from 1st September"')
    print('   - "mobile signals Donetsk from 21 of September"')
    print('   - "ports Istanbul last week"')
    print("\n Type 'exit' or 'quit' to exit")
    print(" Type 'help' for more examples\n")
    print("="*70)
    
    system = IntelligenceQuerySystem()
    
    while True:
        try:
            # Get user input
            user_input = input("\nQuery> ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\nGoodbye!\n")
                break
            
            if user_input.lower() == 'help':
                print("\nMore example queries:")
                print('  - "bombing Gaza last night"')
                print('  - "attack Tel Aviv from 10th till 15th of August"')
                print('  - "earthquake Mexico City last year"')
                print('  - "railway stations Krakow yesterday"')
                print('  - "powerplants Tehran last week"')
                print('  - "oil refineries Baku from 3rd to 10th July"')
                print('  - "seaports Alexandria last week"')
                print('  - "events Berlin last weekend"')
                continue
            
            # Process query
            result = system.query(user_input)
            
            # Display results
            system.display_results(result)
            
        except KeyboardInterrupt:
            print("\n\nGoodbye!\n")
            break
        except Exception as e:
            print(f"\nUnexpected error: {e}\n")


if __name__ == "__main__":
    main()


