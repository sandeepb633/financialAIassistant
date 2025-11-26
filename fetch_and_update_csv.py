"""
Fetch stock prices using multiple methods and update CSV.
Method 1: Alpha Vantage API (best for live data, but rate limited)
Method 2: Yahoo Finance (backup)
Method 3: Manual mode - prompts user for prices
"""

import sys
import io
import csv
import requests
import time
from pathlib import Path
from datetime import datetime

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config.config import settings

# Alpha Vantage API Key
ALPHA_VANTAGE_KEY = "JLIXY16JZYO30PNX"  # Free demo key


def fetch_alphavantage(symbol):
    """Fetch from Alpha Vantage API."""
    try:
        url = f'https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol={symbol}&apikey={ALPHA_VANTAGE_KEY}'
        response = requests.get(url, timeout=10)
        data = response.json()

        if 'Global Quote' in data and data['Global Quote']:
            quote = data['Global Quote']
            price = float(quote.get('05. price', 0))
            prev_close = float(quote.get('08. previous close', 0))
            change = float(quote.get('09. change', 0))
            change_pct = float(quote.get('10. change percent', '0').replace('%', ''))
            volume = int(float(quote.get('06. volume', 0)))

            return {
                'price': price,
                'previous_close': prev_close,
                'price_change': change,
                'price_change_pct': change_pct,
                'volume': volume,
                'market_cap': 0,
                'pe_ratio': ''
            }
    except Exception as e:
        print(f"    Alpha Vantage error: {str(e)[:50]}")
    return None


# Company data with sectors
COMPANY_DATA = {
    # Technology
    'AAPL': {'name': 'Apple Inc.', 'sector': 'Technology'},
    'MSFT': {'name': 'Microsoft Corporation', 'sector': 'Technology'},
    'GOOGL': {'name': 'Alphabet Inc.', 'sector': 'Technology'},
    'AMZN': {'name': 'Amazon.com Inc.', 'sector': 'Consumer Cyclical'},
    'NVDA': {'name': 'NVIDIA Corporation', 'sector': 'Technology'},
    'META': {'name': 'Meta Platforms Inc.', 'sector': 'Technology'},
    'TSLA': {'name': 'Tesla Inc.', 'sector': 'Automotive'},
    'AVGO': {'name': 'Broadcom Inc.', 'sector': 'Technology'},
    'ORCL': {'name': 'Oracle Corporation', 'sector': 'Technology'},
    'CSCO': {'name': 'Cisco Systems Inc.', 'sector': 'Technology'},

    # Financial
    'BRK-B': {'name': 'Berkshire Hathaway Inc.', 'sector': 'Financial Services'},
    'JPM': {'name': 'JPMorgan Chase & Co.', 'sector': 'Financial Services'},
    'V': {'name': 'Visa Inc.', 'sector': 'Financial Services'},
    'MA': {'name': 'Mastercard Inc.', 'sector': 'Financial Services'},
    'BAC': {'name': 'Bank of America Corp.', 'sector': 'Financial Services'},
    'WFC': {'name': 'Wells Fargo & Company', 'sector': 'Financial Services'},
    'GS': {'name': 'Goldman Sachs Group Inc.', 'sector': 'Financial Services'},
    'MS': {'name': 'Morgan Stanley', 'sector': 'Financial Services'},
    'AXP': {'name': 'American Express Company', 'sector': 'Financial Services'},
    'C': {'name': 'Citigroup Inc.', 'sector': 'Financial Services'},

    # Healthcare
    'UNH': {'name': 'UnitedHealth Group Inc.', 'sector': 'Healthcare'},
    'JNJ': {'name': 'Johnson & Johnson', 'sector': 'Healthcare'},
    'LLY': {'name': 'Eli Lilly and Company', 'sector': 'Healthcare'},
    'PFE': {'name': 'Pfizer Inc.', 'sector': 'Healthcare'},
    'ABBV': {'name': 'AbbVie Inc.', 'sector': 'Healthcare'},
    'MRK': {'name': 'Merck & Co. Inc.', 'sector': 'Healthcare'},
    'TMO': {'name': 'Thermo Fisher Scientific Inc.', 'sector': 'Healthcare'},
    'ABT': {'name': 'Abbott Laboratories', 'sector': 'Healthcare'},
    'CVS': {'name': 'CVS Health Corporation', 'sector': 'Healthcare'},
    'DHR': {'name': 'Danaher Corporation', 'sector': 'Healthcare'},

    # Consumer
    'WMT': {'name': 'Walmart Inc.', 'sector': 'Consumer Defensive'},
    'HD': {'name': 'The Home Depot Inc.', 'sector': 'Consumer Cyclical'},
    'PG': {'name': 'Procter & Gamble Co.', 'sector': 'Consumer Defensive'},
    'COST': {'name': 'Costco Wholesale Corporation', 'sector': 'Consumer Defensive'},
    'KO': {'name': 'The Coca-Cola Company', 'sector': 'Consumer Defensive'},
    'PEP': {'name': 'PepsiCo Inc.', 'sector': 'Consumer Defensive'},
    'MCD': {'name': 'McDonald\'s Corporation', 'sector': 'Consumer Cyclical'},
    'NKE': {'name': 'Nike Inc.', 'sector': 'Consumer Cyclical'},
    'SBUX': {'name': 'Starbucks Corporation', 'sector': 'Consumer Cyclical'},
    'TGT': {'name': 'Target Corporation', 'sector': 'Consumer Cyclical'},

    # Industrials/Energy
    'XOM': {'name': 'Exxon Mobil Corporation', 'sector': 'Energy'},
    'CVX': {'name': 'Chevron Corporation', 'sector': 'Energy'},
    'BA': {'name': 'The Boeing Company', 'sector': 'Industrials'},
    'CAT': {'name': 'Caterpillar Inc.', 'sector': 'Industrials'},
    'GE': {'name': 'General Electric Company', 'sector': 'Industrials'},
    'UPS': {'name': 'United Parcel Service Inc.', 'sector': 'Industrials'},
    'HON': {'name': 'Honeywell International Inc.', 'sector': 'Industrials'},
    'RTX': {'name': 'Raytheon Technologies Corp.', 'sector': 'Industrials'},
    'LMT': {'name': 'Lockheed Martin Corporation', 'sector': 'Industrials'},
    'DE': {'name': 'Deere & Company', 'sector': 'Industrials'},
}


def fetch_with_alpha_vantage(output_file='price_update_template.csv', max_requests=25):
    """
    Fetch live prices using Alpha Vantage (rate limited - 5 requests/minute).

    Args:
        output_file: Output CSV filename
        max_requests: Maximum number of companies to fetch (default 25, free tier limit)
    """
    print("="*70)
    print("FETCHING LIVE PRICES - ALPHA VANTAGE API")
    print("="*70)
    print(f"⚠️  Free tier: 5 requests/minute, 500/day")
    print(f"📊 Fetching up to {max_requests} companies (will take ~{max_requests * 2 // 60 + 1} minutes)")
    print(f"🔑 Get your own free API key at: https://www.alphavantage.co/support/#api-key")
    print("="*70 + "\n")

    all_data = []
    success = 0
    failed = 0
    request_count = 0

    companies = list(settings.DEFAULT_COMPANIES)[:max_requests]

    for i, symbol in enumerate(companies, 1):
        comp_info = COMPANY_DATA.get(symbol, {'name': '', 'sector': ''})

        print(f"[{i}/{len(companies)}] {symbol} - {comp_info['name'][:30]}...")

        data = fetch_alphavantage(symbol)

        if data and data['price'] > 0:
            all_data.append({
                'symbol': symbol,
                'name': comp_info['name'],
                'sector': comp_info['sector'],
                'price': round(data['price'], 2),
                'previous_close': round(data.get('previous_close', 0), 2),
                'price_change': round(data.get('price_change', 0), 2),
                'price_change_pct': round(data.get('price_change_pct', 0), 2),
                'volume': data.get('volume', 0),
                'market_cap': data.get('market_cap', 0),
                'pe_ratio': data.get('pe_ratio', '')
            })
            print(f"    ✅ ${data['price']:.2f} ({data.get('price_change_pct', 0):+.2f}%)")
            success += 1
        else:
            # Add empty placeholder
            all_data.append({
                'symbol': symbol,
                'name': comp_info['name'],
                'sector': comp_info['sector'],
                'price': '',
                'previous_close': '',
                'price_change': '',
                'price_change_pct': '',
                'volume': '',
                'market_cap': '',
                'pe_ratio': ''
            })
            print(f"    ❌ Failed")
            failed += 1

        request_count += 1

        # Rate limiting: 5 requests per minute
        if request_count % 5 == 0 and i < len(companies):
            print(f"\n⏳ Waiting 60 seconds (rate limit)...\n")
            time.sleep(60)
        else:
            time.sleep(12)  # 12 seconds between requests

    # Add remaining companies with empty data
    remaining = settings.DEFAULT_COMPANIES[max_requests:]
    for symbol in remaining:
        comp_info = COMPANY_DATA.get(symbol, {'name': '', 'sector': ''})
        all_data.append({
            'symbol': symbol,
            'name': comp_info['name'],
            'sector': comp_info['sector'],
            'price': '',
            'previous_close': '',
            'price_change': '',
            'price_change_pct': '',
            'volume': '',
            'market_cap': '',
            'pe_ratio': ''
        })

    # Write CSV
    write_csv(all_data, output_file)

    print("\n" + "="*70)
    print(f"✅ Successfully fetched: {success}")
    print(f"❌ Failed: {failed}")
    print(f"📄 Remaining (not fetched): {len(remaining)}")
    print(f"📁 Saved to: {output_file}")
    print("="*70)


def write_csv(data, filename):
    """Write data to CSV file."""
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        fieldnames = [
            'symbol', 'name', 'sector', 'price', 'previous_close',
            'price_change', 'price_change_pct', 'volume',
            'market_cap', 'pe_ratio'
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


def create_template_with_placeholders(output_file='price_update_template.csv'):
    """Create CSV template with all 50 companies but no prices (for manual entry)."""
    print("="*70)
    print("CREATING MANUAL ENTRY TEMPLATE")
    print("="*70)

    all_data = []

    for symbol in settings.DEFAULT_COMPANIES:
        comp_info = COMPANY_DATA.get(symbol, {'name': '', 'sector': ''})
        all_data.append({
            'symbol': symbol,
            'name': comp_info['name'],
            'sector': comp_info['sector'],
            'price': '',  # Empty for manual entry
            'previous_close': '',
            'price_change': '',
            'price_change_pct': '',
            'volume': '',
            'market_cap': '',
            'pe_ratio': ''
        })

    write_csv(all_data, output_file)

    print(f"\n✅ Created template with {len(all_data)} companies")
    print(f"📁 File: {output_file}")
    print("\n📝 Now you can:")
    print("   1. Open the CSV in Excel")
    print("   2. Fill in the 'price' column manually")
    print("   3. Run: python manual_price_update.py price_update_template.csv")
    print("="*70)


def main():
    """Main menu."""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║     Fetch Stock Prices & Update CSV                         ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

Choose a method:

1. Fetch from Alpha Vantage API (up to 25 companies, ~5 minutes)
2. Create manual entry template (all 50 companies, empty prices)
3. Exit

Note: Alpha Vantage free tier is limited to 5 requests/minute.
For instant results, use option 2 and manually enter prices.

""")

    choice = input("Enter your choice (1-3): ").strip()

    if choice == '1':
        num = input("\nHow many companies to fetch? (1-50, default 25): ").strip()
        try:
            max_req = int(num) if num else 25
            max_req = min(max(1, max_req), 50)
        except:
            max_req = 25

        fetch_with_alpha_vantage(max_requests=max_req)

    elif choice == '2':
        create_template_with_placeholders()

    elif choice == '3':
        print("\n👋 Goodbye!\n")
    else:
        print("\n❌ Invalid choice\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Interrupted by user\n")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}\n")
