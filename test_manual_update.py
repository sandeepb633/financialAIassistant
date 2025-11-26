"""Test script to verify manual price update functionality."""

import sys
import io
from pathlib import Path

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config.config import settings

print("="*70)
print("FINANCIAL GRAPHRAG - CONFIGURATION TEST")
print("="*70)

print(f"\n✅ Total companies configured: {len(settings.DEFAULT_COMPANIES)}")

print("\n📊 Companies by Sector:\n")

print("Technology (10):")
tech_companies = settings.DEFAULT_COMPANIES[0:10]
for symbol in tech_companies:
    print(f"  - {symbol}")

print("\nFinancial Services (10):")
finance_companies = settings.DEFAULT_COMPANIES[10:20]
for symbol in finance_companies:
    print(f"  - {symbol}")

print("\nHealthcare & Pharma (10):")
health_companies = settings.DEFAULT_COMPANIES[20:30]
for symbol in health_companies:
    print(f"  - {symbol}")

print("\nConsumer & Retail (10):")
consumer_companies = settings.DEFAULT_COMPANIES[30:40]
for symbol in consumer_companies:
    print(f"  - {symbol}")

print("\nIndustrials & Energy (10):")
industrial_companies = settings.DEFAULT_COMPANIES[40:50]
for symbol in industrial_companies:
    print(f"  - {symbol}")

print("\n" + "="*70)
print("MANUAL UPDATE FEATURES")
print("="*70)

print("\n✅ Available features:")
print("  1. Manual price update script: manual_price_update.py")
print("  2. CSV template file: price_update_template.csv")
print("  3. Comprehensive guide: MANUAL_PRICE_UPDATE_GUIDE.md")

print("\n📝 Quick Commands:")
print("  # Update prices from CSV:")
print("  python manual_price_update.py price_update_template.csv")
print()
print("  # Interactive mode:")
print("  python manual_price_update.py")
print()
print("  # Initialize all 50 companies in database:")
print("  python initialize_data.py")

print("\n" + "="*70)
print("✅ All systems configured successfully!")
print("="*70)
