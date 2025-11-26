"""Check for and fix duplicate news articles in Neo4j."""

import logging
import sys
from src.graph_db.neo4j_connector import Neo4jConnector

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def check_duplicate_news(connector: Neo4jConnector):
    """Check for duplicate news articles."""

    # Query 1: Check for duplicate IDs
    query_by_id = """
    MATCH (n:News)
    WITH n.id as newsId, collect(n) as nodes
    WHERE size(nodes) > 1
    RETURN newsId, size(nodes) as duplicateCount
    """

    # Query 2: Check for duplicate URLs
    query_by_url = """
    MATCH (n:News)
    WHERE n.url IS NOT NULL AND n.url <> ''
    WITH n.url as url, collect(n) as nodes
    WHERE size(nodes) > 1
    RETURN url, size(nodes) as duplicateCount,
           [node in nodes | {id: node.id, headline: node.headline}] as articles
    """

    # Query 3: Check for similar headlines (potential duplicates)
    query_by_headline = """
    MATCH (n:News)
    WITH n.headline as headline, collect(n) as nodes
    WHERE size(nodes) > 1
    RETURN headline, size(nodes) as duplicateCount,
           [node in nodes | {id: node.id, url: node.url, source: node.source}] as articles
    ORDER BY duplicateCount DESC
    LIMIT 20
    """

    print("\n" + "="*80)
    print("DUPLICATE NEWS ANALYSIS")
    print("="*80)

    # Check for duplicate IDs (should be impossible with constraint)
    print("\n1. Checking for duplicate News IDs...")
    results = connector.execute_query(query_by_id)
    if results:
        print(f"   ⚠️  Found {len(results)} cases of duplicate IDs:")
        for row in results:
            print(f"      - ID: {row['newsId']}, Count: {row['duplicateCount']}")
    else:
        print("   ✓ No duplicate IDs found (constraint working correctly)")

    # Check for duplicate URLs
    print("\n2. Checking for duplicate URLs...")
    results = connector.execute_query(query_by_url)
    if results:
        print(f"   ⚠️  Found {len(results)} URLs with multiple news nodes:")
        for row in results[:10]:  # Show first 10
            print(f"      - URL: {row['url'][:80]}...")
            print(f"        Count: {row['duplicateCount']}")
            for article in row['articles']:
                print(f"          * ID: {article['id']}, Headline: {article['headline'][:60]}...")
    else:
        print("   ✓ No duplicate URLs found")

    # Check for similar headlines
    print("\n3. Checking for duplicate headlines...")
    results = connector.execute_query(query_by_headline)
    if results:
        print(f"   ⚠️  Found {len(results)} headlines appearing multiple times:")
        for row in results[:10]:  # Show first 10
            print(f"      - Headline: {row['headline'][:80]}...")
            print(f"        Count: {row['duplicateCount']}")
            for article in row['articles'][:3]:  # Show first 3
                print(f"          * ID: {article['id']}, Source: {article['source']}")
    else:
        print("   ✓ No duplicate headlines found")

    # Get overall statistics
    print("\n4. Overall statistics...")
    stats_query = """
    MATCH (n:News)
    RETURN count(n) as totalNews,
           count(DISTINCT n.url) as uniqueUrls,
           count(DISTINCT n.headline) as uniqueHeadlines
    """
    stats = connector.execute_query(stats_query)
    if stats:
        s = stats[0]
        print(f"   Total news articles: {s['totalNews']}")
        print(f"   Unique URLs: {s['uniqueUrls']}")
        print(f"   Unique headlines: {s['uniqueHeadlines']}")

        if s['totalNews'] > s['uniqueHeadlines']:
            potential_dups = s['totalNews'] - s['uniqueHeadlines']
            print(f"   ⚠️  Potential duplicates: {potential_dups} articles with same headlines")


def fix_url_normalization(connector: Neo4jConnector):
    """Fix URLs by removing tracking parameters that might cause duplicates."""

    print("\n" + "="*80)
    print("URL NORMALIZATION")
    print("="*80)

    # This query shows articles that might be duplicates due to URL parameters
    query = """
    MATCH (n:News)
    WHERE n.url CONTAINS '?'
    WITH split(n.url, '?')[0] as baseUrl, collect(n) as nodes
    WHERE size(nodes) > 1
    RETURN baseUrl, size(nodes) as count,
           [node in nodes | {id: node.id, url: node.url, headline: node.headline}] as articles
    LIMIT 10
    """

    results = connector.execute_query(query)
    if results:
        print(f"\n⚠️  Found {len(results)} base URLs with multiple versions (due to query params):")
        for row in results:
            print(f"   Base URL: {row['baseUrl'][:80]}...")
            print(f"   Variations: {row['count']}")
            for article in row['articles']:
                print(f"      - {article['url']}")
                print(f"        Headline: {article['headline'][:60]}...")
    else:
        print("\n✓ No URL parameter issues found")


def remove_duplicate_relationships(connector: Neo4jConnector):
    """Remove duplicate MENTIONS relationships."""

    print("\n" + "="*80)
    print("CHECKING FOR DUPLICATE RELATIONSHIPS")
    print("="*80)

    query = """
    MATCH (n:News)-[r:MENTIONS]->(c:Company)
    WITH n, c, collect(r) as rels
    WHERE size(rels) > 1
    RETURN n.headline as headline, c.symbol as symbol, size(rels) as relationshipCount
    LIMIT 10
    """

    results = connector.execute_query(query)
    if results:
        print(f"\n⚠️  Found {len(results)} cases of duplicate MENTIONS relationships:")
        for row in results:
            print(f"   News: {row['headline'][:60]}...")
            print(f"   Company: {row['symbol']}, Duplicate relationships: {row['relationshipCount']}")

        # Fix duplicates
        print("\n   Removing duplicate relationships...")
        fix_query = """
        MATCH (n:News)-[r:MENTIONS]->(c:Company)
        WITH n, c, collect(r) as rels
        WHERE size(rels) > 1
        FOREACH (rel in tail(rels) | DELETE rel)
        RETURN count(n) as fixed
        """
        result = connector.execute_write(fix_query)
        print(f"   ✓ Fixed duplicate relationships")
    else:
        print("\n✓ No duplicate relationships found")


def main():
    """Main function."""
    try:
        connector = Neo4jConnector()

        # Ensure constraints are in place
        print("Ensuring constraints are created...")
        connector.create_constraints()

        # Check for duplicates
        check_duplicate_news(connector)

        # Check URL normalization issues
        fix_url_normalization(connector)

        # Check and fix duplicate relationships
        remove_duplicate_relationships(connector)

        print("\n" + "="*80)
        print("ANALYSIS COMPLETE")
        print("="*80)

        connector.close()

    except Exception as e:
        logger.error(f"Error: {e}")
        print("\nMake sure:")
        print("1. Neo4j is running")
        print("2. NEO4J_PASSWORD is set in .env file")


if __name__ == "__main__":
    main()
