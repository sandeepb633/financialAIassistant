# Manual Price Update Guide

## Overview

This guide explains how to manually update stock prices in the Financial GraphRAG system when API rate limits are exceeded or for university project demonstrations.

## Why Manual Updates?

- **API Rate Limits**: Yahoo Finance and other APIs have rate limits that may be exceeded
- **Demo Purposes**: Quickly update prices for university presentations without waiting for API calls
- **Offline Mode**: Update prices when internet connectivity is limited
- **Custom Data**: Test with custom price scenarios

---

## Quick Start

### Method 1: Update from CSV File

1. **Create/Download the template CSV file:**
```bash
python manual_price_update.py
# Select option 2 to create template
```

This generates `price_update_template.csv` with all 50 companies and their current data.

2. **Edit the CSV file:**
- Open `price_update_template.csv` in Excel, Google Sheets, or any text editor
- Update the `price` column with new prices
- Optionally update: `previous_close`, `price_change`, `price_change_pct`, `volume`, `market_cap`, `pe_ratio`

3. **Import the updated prices:**
```bash
python manual_price_update.py price_update_template.csv
```

### Method 2: Quick Single Stock Update

```bash
python manual_price_update.py
# Select option 3
# Enter: AAPL
# Enter price: 180.50
# Enter previous close: 179.00 (optional)
```

### Method 3: Interactive Menu

```bash
python manual_price_update.py
```

Choose from the interactive menu:
1. Update prices from CSV file
2. Create/Download CSV template
3. Quick update (single stock)
4. Exit

---

## CSV File Format

### Required Columns
- `symbol` - Stock ticker symbol (e.g., AAPL, MSFT)
- `price` - Current stock price

### Optional Columns
- `name` - Company name
- `sector` - Business sector
- `previous_close` - Previous closing price
- `price_change` - Price change in dollars
- `price_change_pct` - Price change percentage
- `volume` - Trading volume
- `market_cap` - Market capitalization
- `pe_ratio` - Price-to-earnings ratio

### Example CSV

```csv
symbol,price,previous_close,price_change,price_change_pct,volume,market_cap,pe_ratio
AAPL,175.50,174.20,1.30,0.75,55000000,2750000000000,28.5
MSFT,380.25,378.90,1.35,0.36,28000000,2820000000000,35.2
GOOGL,140.80,139.50,1.30,0.93,22000000,1760000000000,26.8
```

---

## Top 50 Companies Included

### Technology (10)
- AAPL - Apple Inc.
- MSFT - Microsoft Corporation
- GOOGL - Alphabet Inc.
- AMZN - Amazon.com Inc.
- NVDA - NVIDIA Corporation
- META - Meta Platforms Inc.
- TSLA - Tesla Inc.
- AVGO - Broadcom Inc.
- ORCL - Oracle Corporation
- CSCO - Cisco Systems Inc.

### Financial Services (10)
- BRK-B - Berkshire Hathaway Inc.
- JPM - JPMorgan Chase & Co.
- V - Visa Inc.
- MA - Mastercard Inc.
- BAC - Bank of America Corp.
- WFC - Wells Fargo & Company
- GS - Goldman Sachs Group Inc.
- MS - Morgan Stanley
- AXP - American Express Company
- C - Citigroup Inc.

### Healthcare & Pharma (10)
- UNH - UnitedHealth Group Inc.
- JNJ - Johnson & Johnson
- LLY - Eli Lilly and Company
- PFE - Pfizer Inc.
- ABBV - AbbVie Inc.
- MRK - Merck & Co. Inc.
- TMO - Thermo Fisher Scientific Inc.
- ABT - Abbott Laboratories
- CVS - CVS Health Corporation
- DHR - Danaher Corporation

### Consumer & Retail (10)
- WMT - Walmart Inc.
- HD - The Home Depot Inc.
- PG - Procter & Gamble Co.
- COST - Costco Wholesale Corporation
- KO - The Coca-Cola Company
- PEP - PepsiCo Inc.
- MCD - McDonald's Corporation
- NKE - Nike Inc.
- SBUX - Starbucks Corporation
- TGT - Target Corporation

### Industrials & Energy (10)
- XOM - Exxon Mobil Corporation
- CVX - Chevron Corporation
- BA - The Boeing Company
- CAT - Caterpillar Inc.
- GE - General Electric Company
- UPS - United Parcel Service Inc.
- HON - Honeywell International Inc.
- RTX - Raytheon Technologies Corp.
- LMT - Lockheed Martin Corporation
- DE - Deere & Company

---

## Usage Examples

### Example 1: Update All 50 Companies

1. Generate template:
```bash
python manual_price_update.py
# Option 2
```

2. Edit `price_update_template.csv` in Excel:
   - Update all prices in the `price` column
   - Save the file

3. Import:
```bash
python manual_price_update.py price_update_template.csv
```

**Output:**
```
📊 Update Summary
============================================================
Total rows processed: 50
✅ Successfully updated: 50
❌ Failed updates: 0
============================================================
```

### Example 2: Update Specific Companies

Create a CSV with only the companies you want to update:

**my_updates.csv:**
```csv
symbol,price
AAPL,180.00
MSFT,385.50
GOOGL,142.00
```

Run:
```bash
python manual_price_update.py my_updates.csv
```

### Example 3: Quick Demo Update

For a quick demo, update a few key stocks:

```bash
python manual_price_update.py
# Option 3 (Quick update)
# Symbol: AAPL
# Price: 185.00
# Previous close: 180.00

# ✅ Successfully updated AAPL to $185.00
```

### Example 4: Simulate Market Movement

Create a CSV with simulated price changes:

```csv
symbol,price,previous_close,price_change,price_change_pct
AAPL,185.00,180.00,5.00,2.78
MSFT,390.00,380.00,10.00,2.63
GOOGL,145.00,140.00,5.00,3.57
NVDA,510.00,495.00,15.00,3.03
```

This is perfect for demonstrating:
- Market trends
- Portfolio performance
- GraphRAG query responses with different market conditions

---

## Command-Line Usage

### Basic Usage
```bash
# Interactive mode
python manual_price_update.py

# Direct CSV import
python manual_price_update.py <csv_file>

# Examples
python manual_price_update.py price_update_template.csv
python manual_price_update.py my_prices.csv
python manual_price_update.py "C:\Users\Data\stocks.csv"
```

### Script Options

**Option 1: Update from CSV**
- Imports prices from a CSV file
- Validates all data before updating
- Shows detailed success/failure report

**Option 2: Create Template**
- Downloads current database state to CSV
- Includes all 50 companies
- Pre-filled with current prices (if available)

**Option 3: Quick Update**
- Updates a single stock instantly
- No CSV file needed
- Perfect for quick demos

---

## Integration with Main System

### After Manual Update

1. **View updates in Streamlit UI:**
```bash
streamlit run src/ui/app.py
```

2. **Query updated prices:**
   - Go to "Market Dashboard" to see all prices
   - Use "AI Assistant" to query: "What's the current price of Apple?"
   - Check "Graph Explorer" to run custom Cypher queries

3. **Verify updates:**
```bash
# In Streamlit UI -> Graph Explorer
# Run this query:

MATCH (c:Company)
WHERE c.symbol IN ['AAPL', 'MSFT', 'GOOGL']
RETURN c.symbol, c.price, c.last_updated
ORDER BY c.symbol
```

---

## Tips for University Demos

### Scenario 1: Market Crash Simulation
```csv
symbol,price,price_change_pct
AAPL,150.00,-15.00
MSFT,320.00,-16.00
GOOGL,115.00,-18.00
```

Then query: "Which tech stocks dropped the most today?"

### Scenario 2: Bull Market
```csv
symbol,price,price_change_pct
AAPL,200.00,12.50
MSFT,420.00,10.26
NVDA,550.00,11.11
```

Then query: "Show me the best performing stocks today"

### Scenario 3: Sector Comparison
Update all Healthcare stocks with +5% gains and all Energy stocks with -3% losses to demonstrate sector analysis.

---

## Troubleshooting

### Error: "Company not found in database"
**Solution:** Run `initialize_data.py` first to populate all 50 companies:
```bash
python initialize_data.py
```

### Error: "Invalid price value"
**Solution:** Ensure prices are numeric (no dollar signs or commas):
- ✅ Correct: `175.50`
- ❌ Wrong: `$175.50` or `175,50`

### Error: "CSV file not found"
**Solution:** Use full path or place CSV in project root:
```bash
python manual_price_update.py "C:\full\path\to\file.csv"
```

### Error: "Neo4j connection failed"
**Solution:**
1. Start Neo4j Desktop or server
2. Check `.env` file has correct credentials
3. Test connection: `python initialize_data.py`

---

## Best Practices

### For Demos
1. **Prepare in advance:** Create CSV files with different scenarios
2. **Use realistic values:** Keep price changes within ±10% for credibility
3. **Update key companies:** Focus on well-known stocks (AAPL, MSFT, GOOGL)
4. **Test queries:** Prepare questions that showcase updated prices

### For Development
1. **Backup first:** Export template before major changes
2. **Validate data:** Check CSV format before importing
3. **Monitor logs:** Watch console output for errors
4. **Incremental updates:** Test with 5-10 companies first

### For Production
1. **Document changes:** Keep a log of manual updates
2. **API fallback:** Only use manual updates when APIs fail
3. **Consistency:** Ensure `previous_close` matches last `price`
4. **Timestamps:** System automatically records update time

---

## API Rate Limit Information

### Yahoo Finance (yfinance)
- **Limit:** ~2000 requests/hour
- **Impact:** 50 companies = 50 requests (safe)
- **When needed:** Multiple rapid refreshes or historical data queries

### Finnhub API
- **Free tier:** 60 calls/minute
- **Impact:** News collection may exceed limits with 50 companies
- **When needed:** Frequent news updates

### NewsAPI
- **Free tier:** 100 requests/day
- **Impact:** Limited daily market news updates
- **When needed:** Daily refreshes

**Recommendation:** Use manual updates during demos to avoid hitting limits during critical presentations.

---

## Advanced Usage

### Update Prices Programmatically

```python
from manual_price_update import ManualPriceUpdater

# Initialize
updater = ManualPriceUpdater()

# Update single price
updater.update_single_price('AAPL', 185.50, previous_close=180.00)

# Update from dictionary
data = {
    'symbol': 'MSFT',
    'price': 390.00,
    'previous_close': 380.00,
    'volume': 25000000,
    'market_cap': 2900000000000
}
updater.update_price_from_dict(data)

# Update from CSV
stats = updater.update_from_csv('my_prices.csv')
print(f"Updated {stats['success']} companies")

# Close connection
updater.close()
```

### Batch Update Script

Create `batch_update.py`:
```python
from manual_price_update import ManualPriceUpdater

updates = [
    {'symbol': 'AAPL', 'price': 185.00},
    {'symbol': 'MSFT', 'price': 390.00},
    {'symbol': 'GOOGL', 'price': 145.00},
]

updater = ManualPriceUpdater()
for data in updates:
    updater.update_price_from_dict(data)
updater.close()
```

---

## Summary

✅ **50 top US companies** now tracked in your system
✅ **Manual price updates** available via CSV or interactive script
✅ **No UI changes** - all updates in backend
✅ **Demo-ready** - perfect for university presentations
✅ **API fallback** - works when rate limits exceeded

**Quick Commands:**
```bash
# Initialize 50 companies
python initialize_data.py

# Create price template
python manual_price_update.py
# Select option 2

# Update from CSV
python manual_price_update.py price_update_template.csv

# Start UI
streamlit run src/ui/app.py
```

---

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review error messages in console output
3. Verify Neo4j connection and credentials
4. Ensure all 50 companies are initialized in database

**Happy demoing! 🚀📈**
