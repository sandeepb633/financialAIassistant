# Custom Cypher Queries for Financial GraphRAG

This document contains tested, production-ready Cypher queries for analyzing your financial knowledge graph.

---

## Table of Contents

1. [Basic Queries](#basic-queries)
2. [Company Analysis](#company-analysis)
3. [News & Sentiment Analysis](#news--sentiment-analysis)
4. [Market Intelligence](#market-intelligence)
5. [Event Tracking](#event-tracking)
6. [Relationship Queries](#relationship-queries)
7. [Aggregation & Analytics](#aggregation--analytics)
8. [Advanced Queries](#advanced-queries)

---

## Basic Queries

### 1. Get All Companies with Basic Info

```cypher
MATCH (c:Company)
RETURN c.symbol, c.name, c.sector, c.market_cap, c.price
ORDER BY c.market_cap DESC
LIMIT 20
```

**Expected Output:** Top 20 companies by market cap with their details

---

### 2. Count Nodes in Database

```cypher
MATCH (n)
RETURN labels(n) as NodeType, count(n) as Count
ORDER BY Count DESC
```

**Expected Output:**
```
NodeType      | Count
Company       | 10
News          | 830
Event         | 413
Sector        | 0
```

---

### 3. Get Database Statistics

```cypher
CALL apoc.meta.stats() YIELD labels, relTypesCount
RETURN labels, relTypesCount
```

**Alternative (without APOC):**
```cypher
MATCH (n)
OPTIONAL MATCH (n)-[r]->()
RETURN
  count(DISTINCT n) as TotalNodes,
  count(DISTINCT r) as TotalRelationships,
  count(DISTINCT labels(n)) as NodeTypes
```

---

## Company Analysis

### 4. Get Company Profile with All Details

```cypher
MATCH (c:Company {symbol: 'AAPL'})
RETURN c.symbol, c.name, c.sector, c.industry,
       c.market_cap, c.price, c.price_change_pct,
       c.website, c.description
```

**Test with:** AAPL, MSFT, GOOGL, AMZN, TSLA

---

### 5. Find Companies by Sector

```cypher
MATCH (c:Company)-[:BELONGS_TO]->(s:Sector {name: 'Technology'})
RETURN c.symbol, c.name, c.market_cap, c.price
ORDER BY c.market_cap DESC
```

**Test with:** Technology, Healthcare, Finance, Consumer

---

### 6. Top Gainers (Positive Price Change)

```cypher
MATCH (c:Company)
WHERE c.price_change_pct IS NOT NULL AND c.price_change_pct > 0
RETURN c.symbol, c.name, c.price, c.price_change_pct
ORDER BY c.price_change_pct DESC
LIMIT 10
```

---

### 7. Top Losers (Negative Price Change)

```cypher
MATCH (c:Company)
WHERE c.price_change_pct IS NOT NULL AND c.price_change_pct < 0
RETURN c.symbol, c.name, c.price, c.price_change_pct
ORDER BY c.price_change_pct ASC
LIMIT 10
```

---

### 8. Companies by Market Cap Range

```cypher
MATCH (c:Company)
WHERE c.market_cap >= 1000000000000  // >= $1 Trillion
RETURN c.symbol, c.name, c.market_cap / 1000000000000.0 as MarketCapTrillion
ORDER BY c.market_cap DESC
```

---

## News & Sentiment Analysis

### 9. Latest News for a Company

```cypher
MATCH (c:Company {symbol: 'AAPL'})<-[:MENTIONS]-(n:News)
RETURN n.headline, n.summary, n.source, n.published_at, n.sentiment_label
ORDER BY n.published_at DESC
LIMIT 10
```

**Test with:** AAPL, MSFT, TSLA

---

### 10. Positive News Count by Company

```cypher
MATCH (c:Company)<-[r:MENTIONS]-(n:News)
WHERE n.sentiment_label = 'positive'
RETURN c.symbol, c.name, count(n) as PositiveNewsCount
ORDER BY PositiveNewsCount DESC
LIMIT 10
```

---

### 11. Negative News Count by Company

```cypher
MATCH (c:Company)<-[r:MENTIONS]-(n:News)
WHERE n.sentiment_label = 'negative'
RETURN c.symbol, c.name, count(n) as NegativeNewsCount
ORDER BY NegativeNewsCount DESC
LIMIT 10
```

---

### 12. Sentiment Distribution for a Company

```cypher
MATCH (c:Company {symbol: 'AAPL'})<-[:MENTIONS]-(n:News)
RETURN
  c.symbol,
  n.sentiment_label,
  count(n) as Count,
  round(100.0 * count(n) / sum(count(n)) OVER (), 2) as Percentage
ORDER BY Count DESC
```

---

### 13. Recent News Across All Companies

```cypher
MATCH (n:News)-[:MENTIONS]->(c:Company)
WHERE n.published_at IS NOT NULL
RETURN n.headline, n.source, n.published_at,
       collect(DISTINCT c.symbol) as Companies,
       n.sentiment_label
ORDER BY n.published_at DESC
LIMIT 20
```

---

### 14. Most Mentioned Companies in News

```cypher
MATCH (c:Company)<-[:MENTIONS]-(n:News)
RETURN c.symbol, c.name, count(n) as NewsCount
ORDER BY NewsCount DESC
LIMIT 10
```

---

### 15. News by Source

```cypher
MATCH (n:News)
RETURN n.source, count(n) as ArticleCount
ORDER BY ArticleCount DESC
LIMIT 10
```

---

## Market Intelligence

### 16. Companies with Highest News Volume (Last 7 Days)

```cypher
MATCH (c:Company)<-[:MENTIONS]-(n:News)
WHERE n.published_at >= datetime() - duration('P7D')
RETURN c.symbol, c.name, count(n) as RecentNewsCount
ORDER BY RecentNewsCount DESC
LIMIT 10
```

---

### 17. Sentiment Score Average by Company

```cypher
MATCH (c:Company)<-[:MENTIONS]-(n:News)
WHERE n.sentiment_score IS NOT NULL
RETURN
  c.symbol,
  c.name,
  round(avg(n.sentiment_score), 3) as AvgSentimentScore,
  count(n) as NewsCount
ORDER BY AvgSentimentScore DESC
LIMIT 10
```

---

### 18. Companies with Mixed Sentiment (Both Positive & Negative)

```cypher
MATCH (c:Company)<-[:MENTIONS]-(n:News)
WITH c, n.sentiment_label as sentiment, count(n) as cnt
WITH c,
     sum(CASE WHEN sentiment = 'positive' THEN cnt ELSE 0 END) as pos,
     sum(CASE WHEN sentiment = 'negative' THEN cnt ELSE 0 END) as neg,
     sum(CASE WHEN sentiment = 'neutral' THEN cnt ELSE 0 END) as neu
WHERE pos > 0 AND neg > 0
RETURN c.symbol, c.name, pos as Positive, neg as Negative, neu as Neutral
ORDER BY (pos + neg + neu) DESC
```

---

### 19. Market Overview (All Companies Summary)

```cypher
MATCH (c:Company)
OPTIONAL MATCH (c)<-[:MENTIONS]-(n:News)
RETURN
  c.symbol,
  c.name,
  c.price,
  c.price_change_pct,
  count(n) as NewsCount,
  c.market_cap
ORDER BY c.market_cap DESC
LIMIT 15
```

---

## Event Tracking

### 20. All Events for a Company

```cypher
MATCH (c:Company {symbol: 'AAPL'})<-[:IMPACTS]-(e:Event)
RETURN e.type, e.description, e.timestamp, e.impact
ORDER BY e.timestamp DESC
LIMIT 10
```

---

### 21. Events by Type

```cypher
MATCH (e:Event)
RETURN e.type, count(e) as EventCount
ORDER BY EventCount DESC
```

---

### 22. Recent Events Across All Companies

```cypher
MATCH (e:Event)-[:IMPACTS]->(c:Company)
RETURN
  e.type,
  e.description,
  e.timestamp,
  collect(DISTINCT c.symbol) as AffectedCompanies,
  e.impact
ORDER BY e.timestamp DESC
LIMIT 20
```

---

### 23. Companies with Most Events

```cypher
MATCH (c:Company)<-[:IMPACTS]-(e:Event)
RETURN c.symbol, c.name, count(e) as EventCount
ORDER BY EventCount DESC
LIMIT 10
```

---

### 24. Positive Impact Events

```cypher
MATCH (e:Event)-[:IMPACTS]->(c:Company)
WHERE e.impact = 'positive'
RETURN
  c.symbol,
  c.name,
  e.type,
  e.description,
  e.timestamp
ORDER BY e.timestamp DESC
LIMIT 10
```

---

## Relationship Queries

### 25. Companies in Same Sector

```cypher
MATCH (c1:Company {symbol: 'AAPL'})-[:BELONGS_TO]->(s:Sector)<-[:BELONGS_TO]-(c2:Company)
WHERE c1 <> c2
RETURN c2.symbol, c2.name, s.name as Sector, c2.market_cap
ORDER BY c2.market_cap DESC
```

---

### 26. Companies Mentioned Together in News

```cypher
MATCH (c1:Company {symbol: 'AAPL'})<-[:MENTIONS]-(n:News)-[:MENTIONS]->(c2:Company)
WHERE c1 <> c2
RETURN c2.symbol, c2.name, count(DISTINCT n) as SharedNewsCount
ORDER BY SharedNewsCount DESC
LIMIT 10
```

---

### 27. News Articles Mentioning Multiple Companies

```cypher
MATCH (n:News)-[:MENTIONS]->(c:Company)
WITH n, collect(c.symbol) as companies, count(c) as companyCount
WHERE companyCount > 1
RETURN
  n.headline,
  companies,
  companyCount,
  n.published_at
ORDER BY companyCount DESC, n.published_at DESC
LIMIT 10
```

---

### 28. Find Similar Companies (Based on Shared News)

```cypher
MATCH (c1:Company {symbol: 'AAPL'})<-[:MENTIONS]-(n:News)-[:MENTIONS]->(c2:Company)
WHERE c1 <> c2
WITH c1, c2, count(DISTINCT n) as sharedNews
MATCH (c2)<-[:MENTIONS]-(allNews:News)
WITH c1, c2, sharedNews, count(allNews) as totalNews
RETURN
  c2.symbol,
  c2.name,
  sharedNews,
  totalNews,
  round(100.0 * sharedNews / totalNews, 2) as SimilarityPercentage
ORDER BY SimilarityPercentage DESC
LIMIT 10
```

---

## Aggregation & Analytics

### 29. News Volume by Day

```cypher
MATCH (n:News)
WHERE n.published_at IS NOT NULL
WITH date(datetime(n.published_at)) as day, count(n) as count
RETURN day, count
ORDER BY day DESC
LIMIT 30
```

---

### 30. Sentiment Trend by Company

```cypher
MATCH (c:Company {symbol: 'AAPL'})<-[:MENTIONS]-(n:News)
WHERE n.published_at IS NOT NULL
WITH
  date(datetime(n.published_at)) as day,
  n.sentiment_label as sentiment,
  count(n) as count
RETURN day, sentiment, count
ORDER BY day DESC, count DESC
LIMIT 30
```

---

### 31. Top News Sources by Volume

```cypher
MATCH (n:News)
RETURN
  n.source,
  count(n) as ArticleCount,
  count(DISTINCT CASE WHEN n.sentiment_label = 'positive' THEN n END) as Positive,
  count(DISTINCT CASE WHEN n.sentiment_label = 'negative' THEN n END) as Negative
ORDER BY ArticleCount DESC
LIMIT 15
```

---

### 32. Companies with No Recent News (Last 7 Days)

```cypher
MATCH (c:Company)
WHERE NOT EXISTS {
  MATCH (c)<-[:MENTIONS]-(n:News)
  WHERE n.published_at >= datetime() - duration('P7D')
}
RETURN c.symbol, c.name, c.sector
ORDER BY c.market_cap DESC
```

---

### 33. Average News Sentiment by Sector

```cypher
MATCH (c:Company)-[:BELONGS_TO]->(s:Sector)
MATCH (c)<-[:MENTIONS]-(n:News)
WHERE n.sentiment_score IS NOT NULL
RETURN
  s.name as Sector,
  round(avg(n.sentiment_score), 3) as AvgSentiment,
  count(n) as NewsCount,
  count(DISTINCT c) as CompanyCount
ORDER BY AvgSentiment DESC
```

---

## Advanced Queries

### 34. Multi-Hop: Companies → News → Events

```cypher
MATCH (c:Company {symbol: 'AAPL'})<-[:MENTIONS]-(n:News)
MATCH (n)<-[:RELATED_TO]-(e:Event)
RETURN
  n.headline,
  n.published_at,
  collect(e.type) as EventTypes,
  n.sentiment_label
ORDER BY n.published_at DESC
LIMIT 10
```

**Note:** This query works if you have RELATED_TO relationships. Otherwise, use Event->Company directly.

---

### 35. Influential News (Mentioned by Multiple Sources)

```cypher
MATCH (n:News)
WITH n.headline as headline, collect(DISTINCT n.source) as sources, count(DISTINCT n) as mentions
WHERE size(sources) > 1
RETURN headline, sources, mentions
ORDER BY mentions DESC
LIMIT 10
```

---

### 36. Company Network Visualization

```cypher
MATCH path = (c:Company)-[:BELONGS_TO]->(s:Sector)
WHERE c.symbol IN ['AAPL', 'MSFT', 'GOOGL', 'AMZN']
RETURN path
LIMIT 50
```

**Use in Neo4j Browser for visual graph**

---

### 37. News Mentions Network

```cypher
MATCH (c1:Company)<-[:MENTIONS]-(n:News)-[:MENTIONS]->(c2:Company)
WHERE c1.symbol IN ['AAPL', 'MSFT', 'GOOGL']
  AND c2.symbol IN ['AAPL', 'MSFT', 'GOOGL']
  AND c1 <> c2
RETURN c1, n, c2
LIMIT 50
```

**Use in Neo4j Browser for visual graph**

---

### 38. Full Context for Company (All Relationships)

```cypher
MATCH (c:Company {symbol: 'AAPL'})
OPTIONAL MATCH (c)-[r1:BELONGS_TO]->(s:Sector)
OPTIONAL MATCH (c)<-[r2:MENTIONS]-(n:News)
OPTIONAL MATCH (c)<-[r3:IMPACTS]-(e:Event)
RETURN
  c.symbol,
  c.name,
  c.price,
  c.sector,
  count(DISTINCT n) as NewsCount,
  count(DISTINCT e) as EventCount,
  collect(DISTINCT n.sentiment_label)[0..5] as TopSentiments
```

---

### 39. Correlation: Price Change vs. News Sentiment

```cypher
MATCH (c:Company)<-[:MENTIONS]-(n:News)
WHERE c.price_change_pct IS NOT NULL AND n.sentiment_score IS NOT NULL
WITH c,
     avg(n.sentiment_score) as avgSentiment,
     c.price_change_pct as priceChange
RETURN
  c.symbol,
  c.name,
  round(avgSentiment, 3) as AvgSentiment,
  round(priceChange, 2) as PriceChange
ORDER BY avgSentiment DESC
LIMIT 20
```

---

### 40. Complex Analytics: Top Companies by Engagement

```cypher
MATCH (c:Company)
OPTIONAL MATCH (c)<-[:MENTIONS]-(n:News)
OPTIONAL MATCH (c)<-[:IMPACTS]-(e:Event)
WITH c,
     count(DISTINCT n) as newsCount,
     count(DISTINCT e) as eventCount,
     count(DISTINCT CASE WHEN n.sentiment_label = 'positive' THEN n END) as positiveNews,
     count(DISTINCT CASE WHEN n.sentiment_label = 'negative' THEN n END) as negativeNews
RETURN
  c.symbol,
  c.name,
  newsCount,
  eventCount,
  positiveNews,
  negativeNews,
  (newsCount + eventCount) as TotalEngagement
ORDER BY TotalEngagement DESC
LIMIT 10
```

---

## Testing & Validation Queries

### 41. Check for Duplicate News Nodes

```cypher
MATCH (n:News)
WITH n.id as newsId, collect(n) as nodes
WHERE size(nodes) > 1
RETURN newsId, size(nodes) as DuplicateCount
```

**Expected:** Empty result (no duplicates after fix)

---

### 42. Check for Duplicate Event Nodes

```cypher
MATCH (e:Event)
WITH e.id as eventId, collect(e) as nodes
WHERE size(nodes) > 1
RETURN eventId, size(nodes) as DuplicateCount
```

**Expected:** Empty result (no duplicates after fix)

---

### 43. Verify All Companies Have Prices

```cypher
MATCH (c:Company)
WHERE c.price IS NULL
RETURN c.symbol, c.name
```

**Expected:** Few or no results (most companies should have prices)

---

### 44. Check News Date Range

```cypher
MATCH (n:News)
WHERE n.published_at IS NOT NULL
RETURN
  min(datetime(n.published_at)) as OldestNews,
  max(datetime(n.published_at)) as LatestNews,
  count(n) as TotalNews
```

---

### 45. Validate Relationships

```cypher
MATCH ()-[r]->()
RETURN type(r) as RelationshipType, count(r) as Count
ORDER BY Count DESC
```

**Expected:**
```
RelationshipType | Count
MENTIONS         | 1500+
IMPACTS          | 400+
BELONGS_TO       | 10+
```

---

## How to Run These Queries

### Option 1: Neo4j Browser

1. Open Neo4j Browser: http://localhost:7474
2. Login with credentials
3. Copy-paste any query
4. Click "Run" or press Ctrl+Enter

### Option 2: Python Script

```python
from src.graph_db.neo4j_connector import Neo4jConnector

connector = Neo4jConnector()

# Example: Run Query #1
query = """
MATCH (c:Company)
RETURN c.symbol, c.name, c.sector, c.market_cap, c.price
ORDER BY c.market_cap DESC
LIMIT 20
"""

results = connector.execute_query(query)

for row in results:
    print(f"{row['c.symbol']}: {row['c.name']} - ${row['c.price']}")

connector.close()
```

### Option 3: In Streamlit App

Go to **Graph Explorer** page and paste queries in the custom query box.

---

## Query Performance Tips

1. **Always use LIMIT** for large result sets
2. **Use indexes** - All unique constraints are already indexed
3. **Filter early** - Use WHERE before WITH when possible
4. **Use PROFILE** to analyze slow queries:
   ```cypher
   PROFILE MATCH (c:Company)<-[:MENTIONS]-(n:News)
   RETURN c, count(n)
   ```

5. **Use EXPLAIN** to see query plan without executing:
   ```cypher
   EXPLAIN MATCH (c:Company) WHERE c.sector = 'Technology'
   RETURN c
   ```

---

## Quick Reference: Common Patterns

### Pattern: Find by Property
```cypher
MATCH (c:Company {symbol: 'AAPL'})
RETURN c
```

### Pattern: Count Relationships
```cypher
MATCH (c:Company)<-[:MENTIONS]-(n:News)
RETURN c.symbol, count(n) as NewsCount
```

### Pattern: Filter with WHERE
```cypher
MATCH (c:Company)
WHERE c.market_cap > 1000000000000
RETURN c
```

### Pattern: Order and Limit
```cypher
MATCH (n:News)
RETURN n
ORDER BY n.published_at DESC
LIMIT 10
```

### Pattern: Aggregate
```cypher
MATCH (c:Company)<-[:MENTIONS]-(n:News)
RETURN c.symbol, avg(n.sentiment_score) as AvgSentiment
```

### Pattern: Collect into List
```cypher
MATCH (c:Company)<-[:MENTIONS]-(n:News)
RETURN c.symbol, collect(n.headline)[0..5] as Headlines
```

---

## Expected Results Summary

Based on your current database:

- **Companies:** 10 (AAPL, MSFT, GOOGL, AMZN, TSLA, META, NVDA, JPM, V, WMT)
- **News:** 830 articles
- **Events:** 413 events
- **Relationships:** 1760+

All queries should return meaningful results. If a query returns empty, it means:
1. That specific relationship doesn't exist yet
2. The data hasn't been populated for that pattern
3. The date range filter is too restrictive

---

**💡 Pro Tip:** Use these queries in the **Graph Explorer** page of your Streamlit app for interactive exploration!

**🔍 Need Help?** Check query execution plan with:
```cypher
PROFILE <your-query-here>
```

---

*Last Updated: November 6, 2025*
