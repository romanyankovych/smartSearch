"""
Quick demonstration of the Intelligence Query System
Run this to see the system in action
"""

from llm_to_sql import IntelligenceQuerySystem

print("\n" + "="*70)
print(" INTELLIGENCE QUERY SYSTEM - DEMO")
print("="*70)

system = IntelligenceQuerySystem()

# Demo query that will find results in our database
demo_query = "bombing Netherlands 2024"

print(f"\nDemo Query: '{demo_query}'")
print("\nProcessing...\n")

result = system.query(demo_query)
system.display_results(result, max_display=5)

print("\n" + "="*70)
print(" DEMO COMPLETE")
print("="*70)
print("\nTo run interactively: python llm_to_sql.py")
print("See QUICKSTART.md for more examples")
print("="*70 + "\n")


