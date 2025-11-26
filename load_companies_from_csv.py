"""Load companies from CSV and create them in Neo4j database."""

import sys
import csv
import logging
from pathlib import Path
from datetime import datetime

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.graph_db.neo4j_connector import Neo4jConnector
from config.config import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_companies_from_csv(csv_file: str):
    """
    Load companies from CSV and create them in Neo4j database.

    Args:
        csv_file: Path to CSV file with company data
    """
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     Load Companies from CSV into Neo4j                       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
""")

    connector = Neo4jConnector()

    stats = {
        'created': 0,
        'updated': 0,
        'failed': 0,
        'total': 0
    }

    try:
        # Read CSV file
        print(f"📂 Reading CSV file: {csv_file}\n")

        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            companies = list(reader)

        print(f"Found {len(companies)} companies in CSV\n")
        print("="*70)

        for row in companies:
            stats['total'] += 1
            symbol = row.get('symbol', '').strip().upper()
            name = row.get('name', '').strip()
            sector = row.get('sector', '').strip()

            if not symbol or not name:
                logger.warning(f"⚠️ Skipping row with missing symbol or name")
                stats['failed'] += 1
                continue

            try:
                # Parse price data (handle empty values)
                price = float(row.get('price', 0) or 0)
                previous_close = float(row.get('previous_close', 0) or 0)
                price_change = float(row.get('price_change', 0) or 0)
                price_change_pct = float(row.get('price_change_pct', 0) or 0)
                volume = int(float(row.get('volume', 0) or 0))
                market_cap = int(float(row.get('market_cap', 0) or 0))
                pe_ratio_str = row.get('pe_ratio', '').strip()
                pe_ratio = float(pe_ratio_str) if pe_ratio_str else None

                # Create or update company in Neo4j using MERGE
                query = """
                MERGE (c:Company {symbol: $symbol})
                ON CREATE SET
                    c.name = $name,
                    c.sector = $sector,
                    c.price = $price,
                    c.previous_close = $previous_close,
                    c.price_change = $price_change,
                    c.price_change_pct = $price_change_pct,
                    c.volume = $volume,
                    c.market_cap = $market_cap,
                    c.pe_ratio = $pe_ratio,
                    c.last_updated = $timestamp,
                    c.created_at = $timestamp
                ON MATCH SET
                    c.name = $name,
                    c.sector = $sector,
                    c.price = $price,
                    c.previous_close = $previous_close,
                    c.price_change = $price_change,
                    c.price_change_pct = $price_change_pct,
                    c.volume = $volume,
                    c.market_cap = $market_cap,
                    c.pe_ratio = $pe_ratio,
                    c.last_updated = $timestamp
                WITH c
                MERGE (s:Sector {name: $sector})
                MERGE (c)-[:BELONGS_TO]->(s)
                RETURN c.symbol as symbol,
                       EXISTS((c)-[:BELONGS_TO]->()) as was_existing
                """

                result = connector.execute_query(query, {
                    'symbol': symbol,
                    'name': name,
                    'sector': sector,
                    'price': price,
                    'previous_close': previous_close,
                    'price_change': price_change,
                    'price_change_pct': price_change_pct,
                    'volume': volume,
                    'market_cap': market_cap,
                    'pe_ratio': pe_ratio,
                    'timestamp': datetime.now().isoformat()
                })

                if result:
                    # Check if it was existing by looking at previous query
                    check_query = "MATCH (c:Company {symbol: $symbol}) RETURN c.created_at as created, c.last_updated as updated"
                    check_result = connector.execute_query(check_query, {'symbol': symbol})

                    created = check_result[0]['created']
                    updated = check_result[0]['updated']

                    if created == updated:
                        print(f"✅ Created: {symbol:6} - {name[:40]}")
                        stats['created'] += 1
                    else:
                        print(f"🔄 Updated: {symbol:6} - {name[:40]}")
                        stats['updated'] += 1
                else:
                    logger.error(f"❌ Failed to create/update: {symbol}")
                    stats['failed'] += 1

            except Exception as e:
                logger.error(f"❌ Error processing {symbol}: {str(e)}")
                stats['failed'] += 1

        # Display summary
        print("\n" + "="*70)
        print("📊 Summary")
        print("="*70)
        print(f"Total companies processed: {stats['total']}")
        print(f"✅ Companies created: {stats['created']}")
        print(f"🔄 Companies updated: {stats['updated']}")
        print(f"❌ Failed: {stats['failed']}")
        print("="*70)

        # Get database stats
        db_stats = connector.get_database_stats()
        print("\n" + "="*70)
        print("🗄️ Database Statistics")
        print("="*70)
        print(f"Total companies: {db_stats['companies']}")
        print(f"Total sectors: {db_stats['sectors']}")
        print("="*70)

        connector.close()
        print("\n✅ Successfully loaded companies from CSV!\n")

    except FileNotFoundError:
        print(f"\n❌ Error: CSV file not found: {csv_file}\n")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error loading companies: {str(e)}", exc_info=True)
        print(f"\n❌ Error: {str(e)}\n")
        sys.exit(1)


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("\nUsage: python load_companies_from_csv.py <csv_file>\n")
        print("Example:")
        print("  python load_companies_from_csv.py price_update_template.csv\n")
        sys.exit(1)

    csv_file = sys.argv[1]
    load_companies_from_csv(csv_file)


if __name__ == "__main__":
    main()
