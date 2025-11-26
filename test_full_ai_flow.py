"""Test full AI assistant flow with Target Corporation."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.graph_db.neo4j_connector import Neo4jConnector
from src.graphrag_engine.query_engine import GraphRAGQueryEngine
from src.llm_integration.llm_client import LLMClient, GraphRAGGenerator

print("="*70)
print("Testing Full AI Assistant Flow with Target Corporation")
print("="*70)

# Initialize components
conn = Neo4jConnector()
engine = GraphRAGQueryEngine(conn)
llm_client = LLMClient()
generator = GraphRAGGenerator(llm_client)

# Test query
test_query = "What is the share price of Target Corporation?"
print(f"\nUser Query: {test_query}\n")

# Step 1: Execute graph query
print("Step 1: Executing graph query...")
query_result = engine.execute_query(test_query)
print(f"  - Intent: {query_result.get('intent')}")
print(f"  - Entities: {query_result.get('entities')}")
print(f"  - Results found: {query_result.get('num_results')}")

if query_result.get('results'):
    print("\n  Graph Results:")
    for r in query_result['results']:
        print(f"    - {r.get('name')} ({r.get('symbol')}): ${r.get('price')}")

# Step 2: Generate AI response
print("\nStep 2: Generating AI response...")
response = generator.generate_grounded_response(test_query, query_result)

print("\n" + "="*70)
print("AI Assistant Response:")
print("="*70)
print(response['response'])
print("="*70)

# Test with more companies
print("\n\nTesting with more companies...")
test_companies = [
    ('Apple', 'AAPL'),
    ('Microsoft', 'MSFT'),
    ('Target', 'TGT'),
    ('Nike', 'NKE'),
    ('Pfizer', 'PFE'),
    ('Boeing', 'BA'),
    ('Deere', 'DE')
]

print("\nCompany Quick Test:")
for company_name, expected_symbol in test_companies:
    result = engine.execute_query(f"Tell me about {company_name}")
    if result.get('results'):
        company = result['results'][0]
        status = "✓" if company.get('symbol') == expected_symbol else "✗"
        print(f"  {status} {company.get('name')[:30]:30} ({company.get('symbol'):6}): ${company.get('price'):8.2f}")
    else:
        print(f"  ✗ {company_name}: Not found")

conn.close()
print("\n" + "="*70)
print("Test Complete!")
print("="*70)
