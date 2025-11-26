"""Remove duplicate news articles from Neo4j database."""

import logging
import sys
from src.graph_db.neo4j_connector import Neo4jConnector

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def remove_duplicate_by_headline(connector: Neo4jConnector, dry_run: bool = True):
    """
    Remove duplicate news articles that have the same headline.
    Keeps the oldest article (by published_at) and removes the rest.

    Args:
        connector: Neo4j connector instance
        dry_run: If True, only show what would be deleted without deleting
    """

    print("\n" + "="*80)
    print("REMOVING DUPLICATE NEWS BY HEADLINE")
    print("="*80)

    # Find duplicates by headline
    find_query = """
    MATCH (n:News)
    WITH n.headline as headline, collect(n) as nodes
    WHERE size(nodes) > 1
    RETURN headline,
           [node in nodes | {
               id: node.id,
               url: node.url,
               source: node.source,
               published_at: node.published_at
           }] as articles,
           size(nodes) as count
    ORDER BY count DESC
    """

    duplicates = connector.execute_query(find_query)

    if not duplicates:
        print("\n✓ No duplicate headlines found!")
        return 0

    print(f"\nFound {len(duplicates)} headlines with duplicates:")
    total_to_remove = 0

    for dup in duplicates:
        headline = dup['headline']
        count = dup['count']
        articles = dup['articles']

        print(f"\n  Headline: {headline[:80]}...")
        print(f"  Duplicate count: {count}")

        # Sort by published_at to keep the oldest
        sorted_articles = sorted(articles, key=lambda x: x.get('published_at', ''))
        keep_article = sorted_articles[0]
        remove_articles = sorted_articles[1:]

        print(f"  KEEPING: ID={keep_article['id']}, Published={keep_article.get('published_at', 'N/A')}")
        print(f"  REMOVING {len(remove_articles)} duplicate(s):")

        for article in remove_articles:
            print(f"    - ID={article['id']}, Source={article['source']}, Published={article.get('published_at', 'N/A')}")
            total_to_remove += 1

    if dry_run:
        print(f"\n[DRY RUN] Would remove {total_to_remove} duplicate articles")
        print("Run with dry_run=False to actually remove them")
        return 0

    # Actually remove duplicates
    print(f"\nRemoving {total_to_remove} duplicate articles...")

    remove_query = """
    MATCH (n:News)
    WITH n.headline as headline, collect(n) as nodes
    WHERE size(nodes) > 1
    WITH headline, nodes,
         [node in nodes | node.published_at] as dates,
         reduce(minDate = head([node in nodes | node.published_at]),
                date in tail([node in nodes | node.published_at]) |
                CASE WHEN date < minDate THEN date ELSE minDate END) as oldestDate
    UNWIND nodes as node
    WITH node, oldestDate
    WHERE node.published_at <> oldestDate
    DETACH DELETE node
    RETURN count(node) as deletedCount
    """

    result = connector.execute_query(remove_query)
    deleted = result[0]['deletedCount'] if result else 0

    print(f"✓ Successfully removed {deleted} duplicate articles")
    return deleted


def remove_duplicate_by_url_and_headline(connector: Neo4jConnector, dry_run: bool = True):
    """
    Remove articles that have both the same URL AND headline.
    This handles true duplicates where the article was inserted twice.

    Args:
        connector: Neo4j connector instance
        dry_run: If True, only show what would be deleted without deleting
    """

    print("\n" + "="*80)
    print("REMOVING EXACT DUPLICATES (SAME URL + HEADLINE)")
    print("="*80)

    # Find exact duplicates
    find_query = """
    MATCH (n:News)
    WHERE n.url IS NOT NULL AND n.url <> ''
    WITH n.url as url, n.headline as headline, collect(n) as nodes
    WHERE size(nodes) > 1
    RETURN url, headline,
           [node in nodes | {
               id: node.id,
               source: node.source,
               published_at: node.published_at
           }] as articles,
           size(nodes) as count
    """

    duplicates = connector.execute_query(find_query)

    if not duplicates:
        print("\n✓ No exact duplicates found!")
        return 0

    print(f"\nFound {len(duplicates)} cases of exact duplicates:")
    total_to_remove = 0

    for dup in duplicates:
        url = dup['url']
        headline = dup['headline']
        count = dup['count']
        articles = dup['articles']

        print(f"\n  URL: {url[:80]}...")
        print(f"  Headline: {headline[:80]}...")
        print(f"  Duplicate count: {count}")

        # Keep the first one, remove the rest
        keep_article = articles[0]
        remove_articles = articles[1:]

        print(f"  KEEPING: ID={keep_article['id']}")
        print(f"  REMOVING {len(remove_articles)} duplicate(s):")

        for article in remove_articles:
            print(f"    - ID={article['id']}, Source={article['source']}")
            total_to_remove += 1

    if dry_run:
        print(f"\n[DRY RUN] Would remove {total_to_remove} exact duplicate articles")
        print("Run with dry_run=False to actually remove them")
        return 0

    # Actually remove duplicates
    print(f"\nRemoving {total_to_remove} exact duplicate articles...")

    remove_query = """
    MATCH (n:News)
    WHERE n.url IS NOT NULL AND n.url <> ''
    WITH n.url as url, n.headline as headline, collect(n) as nodes
    WHERE size(nodes) > 1
    UNWIND tail(nodes) as node
    DETACH DELETE node
    RETURN count(node) as deletedCount
    """

    result = connector.execute_query(remove_query)
    deleted = result[0]['deletedCount'] if result else 0

    print(f"✓ Successfully removed {deleted} exact duplicate articles")
    return deleted


def get_stats(connector: Neo4jConnector):
    """Get database statistics."""
    stats = connector.get_database_stats()
    print("\nDatabase Statistics:")
    print(f"  Companies: {stats.get('companies', 0)}")
    print(f"  News: {stats.get('news', 0)}")
    print(f"  Events: {stats.get('events', 0)}")
    print(f"  Relationships: {stats.get('relationships', 0)}")


def main():
    """Main function."""
    import argparse

    parser = argparse.ArgumentParser(description='Remove duplicate news articles from Neo4j')
    parser.add_argument('--execute', action='store_true',
                        help='Actually remove duplicates (default is dry-run)')
    parser.add_argument('--type', choices=['headline', 'exact', 'both'], default='both',
                        help='Type of duplicates to remove: headline, exact, or both')

    args = parser.parse_args()
    dry_run = not args.execute

    try:
        connector = Neo4jConnector()

        print("="*80)
        print("DUPLICATE REMOVAL TOOL")
        print("="*80)

        if dry_run:
            print("\n⚠️  DRY RUN MODE - No changes will be made")
            print("Use --execute flag to actually remove duplicates")
        else:
            print("\n⚠️  EXECUTE MODE - Duplicates will be removed!")

        print("\nBefore removal:")
        get_stats(connector)

        total_removed = 0

        # Remove exact duplicates (same URL + headline)
        if args.type in ['exact', 'both']:
            removed = remove_duplicate_by_url_and_headline(connector, dry_run)
            total_removed += removed

        # Remove duplicates by headline only
        if args.type in ['headline', 'both']:
            removed = remove_duplicate_by_headline(connector, dry_run)
            total_removed += removed

        if not dry_run and total_removed > 0:
            print("\nAfter removal:")
            get_stats(connector)

        print("\n" + "="*80)
        print("DONE")
        print("="*80)

        connector.close()

    except Exception as e:
        logger.error(f"Error: {e}")
        print("\nMake sure:")
        print("1. Neo4j is running")
        print("2. NEO4J_PASSWORD is set in .env file")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
