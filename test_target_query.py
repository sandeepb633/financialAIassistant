"""Test query for Target Corporation."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from src.graph_db.neo4j_connector import Neo4jConnector
from src.graphrag_engine.query_engine import GraphRAGQueryEngine

conn = Neo4jConnector()
engine = GraphRAGQueryEngine(conn)

# Test query for Target
result = engine.execute_query('What is the share price of Target Corporation')

print('Query: What is the share price of Target Corporation')
print('Intent:', result.get('intent'))
print('Entities:', result.get('entities'))
print('Num Results:', result.get('num_results'))
print('Cypher Query:', result.get('cypher_query'))

if result.get('results'):
    print('\nResults found:')
    for r in result.get('results'):
        print(f"  - {r.get('name')}: ${r.get('price')}")
else:
    print('\nNo results found')

# Direct query for Target
print('\n--- Direct Database Query for Target ---')
direct_result = conn.execute_query("MATCH (c:Company) WHERE c.symbol = 'TGT' OR c.name CONTAINS 'Target' RETURN c.symbol, c.name, c.price")
if direct_result:
    for r in direct_result:
        print(f"  {r['c.symbol']}: {r['c.name']} - ${r['c.price']}")
else:
    print("  Not found in database")

conn.close()
