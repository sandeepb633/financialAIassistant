# Quick Start: 50 Companies Setup

## What's New? 🎉

Your Financial GraphRAG system now tracks **50 top US companies** across 5 sectors with **manual price update capability** for university demos!

---

## Setup Instructions

### Step 1: Initialize the Database with 50 Companies

```bash
python initialize_data.py
```

This will:
- Connect to Neo4j
- Create graph schema
- Fetch data for all 50 companies from Yahoo Finance
- Load news and events
- Display summary statistics

**Expected Output:**
```
Companies Updated: 50
Market News Added: 100+
Events: 200+
```

### Step 2: Start the Application

```bash
streamlit run src/ui/app.py
```

Access at: http://localhost:8501

---

## Manual Price Updates (For Demo/API Limits)

### Quick Demo Update (Single Stock)

```bash
python manual_price_update.py
# Select option 3
# Enter symbol: AAPL
# Enter price: 185.50
```

### Bulk Update from CSV

**Option A: Generate Template First**
```bash
python manual_price_update.py
# Select option 2 to create template
# Edit price_update_template.csv in Excel
# Then run: python manual_price_update.py price_update_template.csv
```

**Option B: Use Pre-filled Template**
```bash
# The template already has sample prices for all 50 companies
python manual_price_update.py price_update_template.csv
```

### Update Specific Companies

Create your own CSV (e.g., `demo_prices.csv`):
```csv
symbol,price
AAPL,185.00
MSFT,390.00
GOOGL,145.00
NVDA,510.00
TSLA,250.00
```

Then run:
```bash
python manual_price_update.py demo_prices.csv
```

---

## The 50 Companies

### 🖥️ Technology (10)
AAPL, MSFT, GOOGL, AMZN, NVDA, META, TSLA, AVGO, ORCL, CSCO

### 💰 Financial Services (10)
BRK-B, JPM, V, MA, BAC, WFC, GS, MS, AXP, C

### 🏥 Healthcare & Pharma (10)
UNH, JNJ, LLY, PFE, ABBV, MRK, TMO, ABT, CVS, DHR

### 🛒 Consumer & Retail (10)
WMT, HD, PG, COST, KO, PEP, MCD, NKE, SBUX, TGT

### 🏭 Industrials & Energy (10)
XOM, CVX, BA, CAT, GE, UPS, HON, RTX, LMT, DE

---

## University Demo Scenarios

### Scenario 1: Market Crash Demo

**demo_crash.csv:**
```csv
symbol,price,price_change_pct
AAPL,150.00,-15.00
MSFT,320.00,-16.00
GOOGL,115.00,-18.00
NVDA,400.00,-19.00
```

```bash
python manual_price_update.py demo_crash.csv
```

**Then query:** "Which tech stocks dropped the most?"

### Scenario 2: Sector Performance

Update all Healthcare stocks with +5% gains:
```csv
symbol,price,price_change_pct
UNH,546.00,5.00
JNJ,167.00,5.00
LLY,593.00,5.00
```

**Then query:** "Compare healthcare sector performance"

### Scenario 3: Custom Portfolio Tracking

Track your "demo portfolio":
```csv
symbol,price
AAPL,180.00
GOOGL,142.00
TSLA,245.00
NVDA,500.00
```

**Then query:** "What's the latest on my portfolio companies?"

---

## Verification Commands

### Test Configuration
```bash
python test_manual_update.py
```

Shows all 50 companies by sector.

### Check Database Status
```bash
# In Neo4j Browser (http://localhost:7474)
MATCH (c:Company)
RETURN count(c) as total_companies
```

Should return: 50

### View All Company Prices
```bash
# In Streamlit UI -> Graph Explorer
MATCH (c:Company)
RETURN c.symbol, c.name, c.price, c.sector
ORDER BY c.sector, c.symbol
```

---

## Files Created

| File | Purpose |
|------|---------|
| `manual_price_update.py` | Main script for updating prices |
| `price_update_template.csv` | Pre-filled CSV with all 50 companies |
| `MANUAL_PRICE_UPDATE_GUIDE.md` | Comprehensive documentation |
| `test_manual_update.py` | Verification script |
| `QUICK_START_50_COMPANIES.md` | This file |

---

## When to Use Manual Updates

✅ **Use manual updates when:**
- Demonstrating to professors/classmates
- API rate limits exceeded (Yahoo Finance: 2000/hour)
- Internet connection is slow/unstable
- Testing specific price scenarios
- Quick demo without waiting for API calls

❌ **Use API updates (default) when:**
- Running in production
- Need real-time accurate data
- Plenty of API quota available
- Not presenting/demoing

---

## Common Workflows

### Workflow 1: Fresh Setup
```bash
# 1. Initialize with 50 companies
python initialize_data.py

# 2. Start the app
streamlit run src/ui/app.py

# 3. Explore in browser at http://localhost:8501
```

### Workflow 2: Quick Demo Prep
```bash
# 1. Create template with current data
python manual_price_update.py
# Choose option 2

# 2. Edit prices in Excel for your demo scenario

# 3. Import updated prices
python manual_price_update.py price_update_template.csv

# 4. Start app
streamlit run src/ui/app.py
```

### Workflow 3: API Limit Hit During Demo
```bash
# 1. Quick update key stocks
python manual_price_update.py
# Choose option 3
# Update 5-10 key companies

# 2. Continue demo without interruption
```

---

## Troubleshooting

### "Neo4j connection failed"
**Fix:**
1. Start Neo4j Desktop
2. Check `.env` file has `NEO4J_PASSWORD`
3. Verify Neo4j running at `bolt://localhost:7687`

### "Company not found in database"
**Fix:**
```bash
python initialize_data.py
```

### "No companies in template"
**Fix:** Make sure Neo4j is running before generating template:
```bash
# Start Neo4j first, then:
python manual_price_update.py
# Option 2
```

### CSV not importing
**Fix:** Check CSV format:
- Must have `symbol` and `price` columns
- Use commas as separators (not semicolons)
- No spaces in numbers
- Save as CSV UTF-8

---

## Performance Notes

### Initial Data Load Time
- **50 companies:** ~2-3 minutes (with Yahoo Finance API)
- **Manual CSV update:** ~2-3 seconds

### API Rate Limits
- **Yahoo Finance:** 2000 requests/hour (50 companies = 50 requests ✅)
- **Finnhub News:** 60 calls/minute (may throttle with 50 companies)
- **NewsAPI:** 100 requests/day (use sparingly)

### Recommendation for Demo
Use manual updates to ensure smooth demo without API delays or failures.

---

## Support

### Documentation
- Full guide: `MANUAL_PRICE_UPDATE_GUIDE.md` (detailed examples)
- Architecture: `ARCHITECTURE.md`
- API reference: `API_REFERENCE.md`

### Quick Help
```bash
# Test your setup
python test_manual_update.py

# Interactive help
python manual_price_update.py
# Follow menu options
```

---

## Summary

✅ **50 top US companies** configured and ready
✅ **Manual price updates** via CSV or interactive script
✅ **No UI changes** - all backend functionality
✅ **Demo-ready** - perfect for university presentations
✅ **API fallback** - works when rate limits exceeded

**You're all set for your university demo! Good luck! 🚀**

---

## Next Steps

1. **Initialize database:** `python initialize_data.py`
2. **Test manual updates:** `python manual_price_update.py`
3. **Start UI:** `streamlit run src/ui/app.py`
4. **Prepare demo scenarios:** Edit `price_update_template.csv`
5. **Practice queries** in AI Assistant page

**Recommended demo queries:**
- "What's the current price of Apple?"
- "Show me the top performing tech stocks today"
- "Compare healthcare and energy sectors"
- "What's the latest news about Tesla?"
- "Which companies have the highest market cap?"
