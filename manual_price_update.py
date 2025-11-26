"""Manual stock price update utility for Financial GraphRAG system.

This script allows manual updating of stock prices from a CSV file when API limits are exceeded.
Useful for university project demos or when API rate limits are reached.
"""

import sys
import csv
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict
import pandas as pd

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


class ManualPriceUpdater:
    """Handles manual price updates from CSV files."""

    def __init__(self):
        """Initialize the manual price updater."""
        self.connector = Neo4jConnector()

    def update_price_from_dict(self, data: Dict) -> bool:
        """
        Update a single company's stock price from dictionary data.

        Args:
            data: Dictionary with keys: symbol, price, and optional:
                  previous_close, price_change, price_change_pct, volume,
                  market_cap, pe_ratio

        Returns:
            True if successful, False otherwise
        """
        try:
            symbol = data.get('symbol', '').upper()
            price = float(data.get('price', 0))

            if not symbol or price <= 0:
                logger.error(f"Invalid data: symbol={symbol}, price={price}")
                return False

            # Prepare update data
            update_data = {
                'price': price,
                'previous_close': float(data.get('previous_close', price)),
                'price_change': float(data.get('price_change', 0)),
                'price_change_pct': float(data.get('price_change_pct', 0)),
                'volume': int(data.get('volume', 0)),
                'market_cap': int(data.get('market_cap', 0)),
                'pe_ratio': float(data.get('pe_ratio', 0)) if data.get('pe_ratio') else None,
                'timestamp': datetime.now().isoformat()
            }

            # Update in Neo4j
            query = """
            MATCH (c:Company {symbol: $symbol})
            SET c.price = $price,
                c.previous_close = $previous_close,
                c.price_change = $price_change,
                c.price_change_pct = $price_change_pct,
                c.volume = $volume,
                c.market_cap = $market_cap,
                c.pe_ratio = $pe_ratio,
                c.last_updated = $timestamp
            RETURN c.name as name
            """

            result = self.connector.execute_query(
                query,
                {'symbol': symbol, **update_data}
            )

            if result:
                company_name = result[0].get('name', symbol)
                logger.info(f"✅ Updated {symbol} ({company_name}): ${price:.2f}")
                return True
            else:
                logger.warning(f"⚠️ Company {symbol} not found in database")
                return False

        except Exception as e:
            logger.error(f"❌ Error updating {data.get('symbol', 'UNKNOWN')}: {str(e)}")
            return False

    def update_from_csv(self, csv_file: str) -> Dict[str, int]:
        """
        Update stock prices from a CSV file.

        CSV Format:
        symbol,price,previous_close,price_change,price_change_pct,volume,market_cap,pe_ratio
        AAPL,150.25,149.50,0.75,0.50,50000000,2500000000000,28.5

        Args:
            csv_file: Path to CSV file

        Returns:
            Dictionary with statistics: {success: int, failed: int, total: int}
        """
        stats = {'success': 0, 'failed': 0, 'total': 0}

        try:
            # Read CSV file
            df = pd.read_csv(csv_file)
            required_columns = ['symbol', 'price']

            # Check required columns
            if not all(col in df.columns for col in required_columns):
                logger.error(f"CSV must contain columns: {required_columns}")
                return stats

            # Process each row
            for _, row in df.iterrows():
                stats['total'] += 1
                data = row.to_dict()

                if self.update_price_from_dict(data):
                    stats['success'] += 1
                else:
                    stats['failed'] += 1

            return stats

        except FileNotFoundError:
            logger.error(f"CSV file not found: {csv_file}")
            return stats
        except Exception as e:
            logger.error(f"Error reading CSV file: {str(e)}")
            return stats

    def create_template_csv(self, output_file: str = "price_update_template.csv"):
        """
        Create a template CSV file for manual price updates.

        Args:
            output_file: Output file path
        """
        try:
            # Get all companies from database
            query = """
            MATCH (c:Company)
            RETURN c.symbol as symbol,
                   c.name as name,
                   c.price as current_price,
                   c.sector as sector
            ORDER BY c.symbol
            """

            results = self.connector.execute_query(query)

            if not results:
                logger.warning("No companies found in database")
                return

            # Create CSV with current data
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                fieldnames = [
                    'symbol', 'name', 'sector', 'price', 'previous_close',
                    'price_change', 'price_change_pct', 'volume',
                    'market_cap', 'pe_ratio'
                ]
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()

                for row in results:
                    current_price = row.get('current_price', 0)
                    writer.writerow({
                        'symbol': row['symbol'],
                        'name': row.get('name', ''),
                        'sector': row.get('sector', ''),
                        'price': current_price if current_price else '',
                        'previous_close': '',
                        'price_change': '',
                        'price_change_pct': '',
                        'volume': '',
                        'market_cap': '',
                        'pe_ratio': ''
                    })

            logger.info(f"✅ Template CSV created: {output_file}")
            print(f"\n📄 Template file created: {output_file}")
            print(f"📝 Fill in the price and other columns, then run:")
            print(f"   python manual_price_update.py {output_file}")

        except Exception as e:
            logger.error(f"Error creating template: {str(e)}")

    def update_single_price(self, symbol: str, price: float,
                           previous_close: float = None) -> bool:
        """
        Update a single company's price (quick update).

        Args:
            symbol: Stock ticker symbol
            price: Current price
            previous_close: Previous closing price (optional)

        Returns:
            True if successful, False otherwise
        """
        if previous_close is None:
            previous_close = price

        price_change = price - previous_close
        price_change_pct = (price_change / previous_close * 100) if previous_close else 0

        data = {
            'symbol': symbol.upper(),
            'price': price,
            'previous_close': previous_close,
            'price_change': price_change,
            'price_change_pct': price_change_pct,
            'volume': 0,
            'market_cap': 0,
            'pe_ratio': None
        }

        return self.update_price_from_dict(data)

    def close(self):
        """Close database connection."""
        self.connector.close()


def print_menu():
    """Display the menu options."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║          Manual Stock Price Update Utility                   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

Choose an option:

1. Update prices from CSV file
2. Create/Download CSV template
3. Quick update (single stock)
4. Exit

""")


def main():
    """Main function."""
    if len(sys.argv) > 1:
        # Command line mode
        csv_file = sys.argv[1]
        print(f"\n📂 Loading data from: {csv_file}\n")

        updater = ManualPriceUpdater()
        stats = updater.update_from_csv(csv_file)

        print("\n" + "="*60)
        print("📊 Update Summary")
        print("="*60)
        print(f"Total rows processed: {stats['total']}")
        print(f"✅ Successfully updated: {stats['success']}")
        print(f"❌ Failed updates: {stats['failed']}")
        print("="*60)

        updater.close()
        return

    # Interactive mode
    updater = ManualPriceUpdater()

    try:
        while True:
            print_menu()
            choice = input("Enter your choice (1-4): ").strip()

            if choice == '1':
                csv_file = input("\nEnter CSV file path: ").strip()
                if not csv_file:
                    print("❌ Invalid file path")
                    continue

                print(f"\n📂 Loading data from: {csv_file}\n")
                stats = updater.update_from_csv(csv_file)

                print("\n" + "="*60)
                print("📊 Update Summary")
                print("="*60)
                print(f"Total rows processed: {stats['total']}")
                print(f"✅ Successfully updated: {stats['success']}")
                print(f"❌ Failed updates: {stats['failed']}")
                print("="*60)
                input("\nPress Enter to continue...")

            elif choice == '2':
                filename = input("\nEnter filename (default: price_update_template.csv): ").strip()
                if not filename:
                    filename = "price_update_template.csv"

                updater.create_template_csv(filename)
                input("\nPress Enter to continue...")

            elif choice == '3':
                print("\n" + "="*60)
                print("Quick Price Update")
                print("="*60)

                symbol = input("Enter stock symbol (e.g., AAPL): ").strip().upper()
                if not symbol:
                    print("❌ Invalid symbol")
                    continue

                try:
                    price = float(input("Enter current price: ").strip())
                    prev_close = input("Enter previous close (optional, press Enter to skip): ").strip()
                    prev_close = float(prev_close) if prev_close else None

                    if updater.update_single_price(symbol, price, prev_close):
                        print(f"\n✅ Successfully updated {symbol} to ${price:.2f}")
                    else:
                        print(f"\n❌ Failed to update {symbol}")

                except ValueError:
                    print("❌ Invalid price value")

                input("\nPress Enter to continue...")

            elif choice == '4':
                print("\n👋 Goodbye!\n")
                break

            else:
                print("\n❌ Invalid choice. Please try again.\n")
                input("Press Enter to continue...")

    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!\n")
    finally:
        updater.close()


if __name__ == "__main__":
    main()
