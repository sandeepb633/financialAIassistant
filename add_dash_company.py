"""Quick script to add DoorDash (DASH) to the database."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.graph_db.neo4j_connector import Neo4jConnector
from src.graph_db.graph_populator import GraphPopulator

print('='*60)
print('Adding DoorDash (DASH) to Knowledge Graph')
print('='*60)

connector = Neo4jConnector()
print('\n[OK] Connected to Neo4j')

populator = GraphPopulator(connector)
print('[OK] Populator initialized')

print('\n[INFO] Fetching DoorDash data...')
print('This may take 30-60 seconds...\n')

success = populator.populate_company('DASH')

if success:
    print('\n' + '='*60)
    print('[SUCCESS] DoorDash added to knowledge graph')
    print('='*60)

    # Check what was added
    result = connector.execute_query("""
    MATCH (c:Company {symbol: 'DASH'})
    OPTIONAL MATCH (c)<-[:MENTIONS]-(n:News)
    WHERE n.sentiment_label = 'negative'
    RETURN c.name, c.price, c.price_change_pct, count(n) as NegativeNewsCount
    """)

    if result:
        print(f"\nCompany: {result[0].get('c.name', 'DoorDash Inc.')}")
        print(f"Price: ${result[0].get('c.price', 'N/A')}")
        print(f"Change: {result[0].get('c.price_change_pct', 'N/A')}%")
        print(f"Negative News: {result[0].get('NegativeNewsCount', 0)}")

    # Get total news count
    total = connector.execute_query("""
    MATCH (c:Company {symbol: 'DASH'})<-[:MENTIONS]-(n:News)
    RETURN count(n) as Total
    """)

    if total:
        print(f"Total News: {total[0].get('Total', 0)}")

    print('\n[OK] You can now query DoorDash in Neo4j or the Streamlit app!')
else:
    print('\n[ERROR] Failed to add DoorDash')
    print('Check the logs for errors')

connector.close()
print('\nDone!')
