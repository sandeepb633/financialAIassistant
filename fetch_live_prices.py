"""Fetch live stock prices and update CSV template file."""

import sys
import io
import csv
from pathlib import Path
from datetime import datetime

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.data_ingestion.yahoo_finance_collector import YahooFinanceCollector
from config.config import settings
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def fetch_and_update_csv(output_file='price_update_template.csv'):
    """
    Fetch live prices for all 50 companies and save to CSV.

    Args:
        output_file: Output CSV file path
    """
    print("="*70)
    print("FETCHING LIVE STOCK PRICES FOR 50 COMPANIES")
    print("="*70)

    # Initialize collector
    collector = YahooFinanceCollector()

    # Get all companies
    companies = settings.DEFAULT_COMPANIES
    print(f"\n📊 Fetching data for {len(companies)} companies...")
    print("⏳ This may take 1-2 minutes...\n")

    # Fetch data
    success_count = 0
    failed_count = 0
    all_data = []

    for i, symbol in enumerate(companies, 1):
        print(f"[{i}/{len(companies)}] Fetching {symbol}...", end=" ")

        try:
            data = collector.get_stock_data(symbol)

            if data:
                all_data.append({
                    'symbol': data['symbol'],
                    'name': data.get('name', ''),
                    'sector': data.get('sector', ''),
                    'price': round(data['price'], 2),
                    'previous_close': round(data.get('previous_close', 0), 2),
                    'price_change': round(data.get('price_change', 0), 2),
                    'price_change_pct': round(data.get('price_change_pct', 0), 2),
                    'volume': data.get('volume', 0),
                    'market_cap': data.get('market_cap', 0),
                    'pe_ratio': round(data.get('pe_ratio', 0), 2) if data.get('pe_ratio') else ''
                })
                success_count += 1
                print(f"✅ ${data['price']:.2f}")
            else:
                failed_count += 1
                print("❌ Failed")
                # Add placeholder for failed stocks
                all_data.append({
                    'symbol': symbol,
                    'name': '',
                    'sector': '',
                    'price': '',
                    'previous_close': '',
                    'price_change': '',
                    'price_change_pct': '',
                    'volume': '',
                    'market_cap': '',
                    'pe_ratio': ''
                })
        except Exception as e:
            logger.error(f"Error fetching {symbol}: {str(e)}")
            failed_count += 1
            print(f"❌ Error: {str(e)}")
            # Add placeholder
            all_data.append({
                'symbol': symbol,
                'name': '',
                'sector': '',
                'price': '',
                'previous_close': '',
                'price_change': '',
                'price_change_pct': '',
                'volume': '',
                'market_cap': '',
                'pe_ratio': ''
            })

    # Write to CSV
    print(f"\n💾 Writing data to {output_file}...")

    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = [
            'symbol', 'name', 'sector', 'price', 'previous_close',
            'price_change', 'price_change_pct', 'volume',
            'market_cap', 'pe_ratio'
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_data)

    print(f"✅ CSV file updated successfully!")

    # Print summary
    print("\n" + "="*70)
    print("📈 SUMMARY")
    print("="*70)
    print(f"Total companies: {len(companies)}")
    print(f"✅ Successfully fetched: {success_count}")
    print(f"❌ Failed: {failed_count}")
    print(f"📄 Output file: {output_file}")
    print(f"⏰ Updated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70)

    # Show sample data
    if all_data:
        print("\n📊 Sample Data (First 5 companies):\n")
        print(f"{'Symbol':<8} {'Name':<30} {'Price':<12} {'Change %':<10}")
        print("-" * 70)

        for item in all_data[:5]:
            if item['price']:
                change_pct = item['price_change_pct'] if item['price_change_pct'] else 0
                change_symbol = '📈' if change_pct > 0 else '📉' if change_pct < 0 else '➡️'
                print(f"{item['symbol']:<8} {item['name'][:28]:<30} ${item['price']:<11} {change_symbol} {change_pct:>6}%")

    print("\n✅ You can now use this CSV file with:")
    print(f"   python manual_price_update.py {output_file}")
    print()


def main():
    """Main function."""
    import argparse

    parser = argparse.ArgumentParser(description='Fetch live stock prices and update CSV')
    parser.add_argument(
        '-o', '--output',
        default='price_update_template.csv',
        help='Output CSV file path (default: price_update_template.csv)'
    )

    args = parser.parse_args()

    try:
        fetch_and_update_csv(args.output)
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error: {str(e)}", exc_info=True)
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
