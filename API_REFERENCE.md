# API Reference Documentation

## Overview

This document provides comprehensive API reference for the Financial GraphRAG system modules and classes.

---

## Table of Contents

1. [Data Ingestion](#data-ingestion)
2. [Graph Database](#graph-database)
3. [GraphRAG Engine](#graphrag-engine)
4. [LLM Integration](#llm-integration)
5. [Entity Extraction](#entity-extraction)
6. [Utilities](#utilities)

---

## Data Ingestion

### YahooFinanceCollector

Collects stock prices and company information from Yahoo Finance.

```python
from src.data_ingestion.yahoo_finance_collector import YahooFinanceCollector

collector = YahooFinanceCollector()
```

#### Methods

##### `get_stock_data(symbol: str, period: str = "1d") -> Optional[Dict]`

Get stock data for a symbol.

**Parameters:**
- `symbol` (str): Stock ticker symbol (e.g., "AAPL")
- `period` (str): Time period - "1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"

**Returns:**
- `Dict` containing:
  - `symbol`: Stock ticker
  - `name`: Company name
  - `price`: Current price
  - `price_change`: Price change
  - `price_change_pct`: Percentage change
  - `volume`: Trading volume
  - `market_cap`: Market capitalization
  - And more...

**Example:**

```python
data = collector.get_stock_data("AAPL")
print(f"{data['name']}: ${data['price']:.2f} ({data['price_change_pct']:+.2f}%)")
```

##### `get_multiple_stocks(symbols: List[str]) -> List[Dict]`

Get stock data for multiple symbols.

**Parameters:**
- `symbols` (List[str]): List of ticker symbols

**Returns:**
- List of stock data dictionaries

**Example:**

```python
stocks = collector.get_multiple_stocks(["AAPL", "MSFT", "GOOGL"])
for stock in stocks:
    print(f"{stock['symbol']}: ${stock['price']:.2f}")
```

##### `get_company_info(symbol: str) -> Optional[Dict]`

Get detailed company information.

**Parameters:**
- `symbol` (str): Stock ticker symbol

**Returns:**
- Dictionary with company details

---

### FinnhubCollector

Collects financial news and data from Finnhub API.

```python
from src.data_ingestion.finnhub_collector import FinnhubCollector

collector = FinnhubCollector()  # Uses API key from config
```

#### Methods

##### `get_company_news(symbol: str, days: int = 7) -> List[Dict]`

Get company news for a symbol.

**Parameters:**
- `symbol` (str): Stock ticker symbol
- `days` (int): Number of days to look back (default: 7)

**Returns:**
- List of news articles with:
  - `headline`: Article headline
  - `summary`: Article summary
  - `source`: News source
  - `url`: Article URL
  - `published_at`: Publication timestamp

**Example:**

```python
news = collector.get_company_news("AAPL", days=3)
for article in news[:5]:
    print(f"- {article['headline']}")
```

##### `get_market_news(category: str = 'general') -> List[Dict]`

Get general market news.

**Parameters:**
- `category` (str): News category - "general", "forex", "crypto", "merger"

**Returns:**
- List of news articles

##### `get_company_profile(symbol: str) -> Optional[Dict]`

Get company profile information.

**Parameters:**
- `symbol` (str): Stock ticker symbol

**Returns:**
- Dictionary with company profile

##### `get_basic_financials(symbol: str) -> Optional[Dict]`

Get basic financial metrics.

**Parameters:**
- `symbol` (str): Stock ticker symbol

**Returns:**
- Dictionary with financial metrics (P/E, P/S, ROE, etc.)

---

### DataAggregator

Aggregates data from multiple sources.

```python
from src.data_ingestion.data_aggregator import DataAggregator

aggregator = DataAggregator()
```

#### Methods

##### `collect_company_data(symbol: str) -> Dict`

Collect comprehensive data for a company from all sources.

**Parameters:**
- `symbol` (str): Stock ticker symbol

**Returns:**
- Dictionary containing:
  - `stock_data`: Stock price information
  - `company_info`: Company details
  - `company_news`: Recent news articles
  - `financials`: Financial metrics

**Example:**

```python
data = aggregator.collect_company_data("AAPL")
print(f"Stock Price: ${data['stock_data']['price']}")
print(f"News Articles: {len(data['company_news'])}")
```

##### `collect_market_news() -> List[Dict]`

Collect general market news.

**Returns:**
- List of market news articles

---

## Graph Database

### Neo4jConnector

Manages connection and operations with Neo4j database.

```python
from src.graph_db.neo4j_connector import Neo4jConnector

connector = Neo4jConnector()  # Uses config from .env
```

#### Methods

##### `execute_query(query: str, parameters: Optional[Dict] = None) -> List[Dict]`

Execute a Cypher query.

**Parameters:**
- `query` (str): Cypher query string
- `parameters` (Optional[Dict]): Query parameters

**Returns:**
- List of result dictionaries

**Example:**

```python
query = "MATCH (c:Company) WHERE c.sector = $sector RETURN c"
results = connector.execute_query(query, {'sector': 'Technology'})
```

##### `execute_write(query: str, parameters: Optional[Dict] = None) -> Any`

Execute a write query (CREATE, UPDATE, DELETE).

**Parameters:**
- `query` (str): Cypher query string
- `parameters` (Optional[Dict]): Query parameters

##### `get_database_stats() -> Dict`

Get database statistics.

**Returns:**
- Dictionary with:
  - `companies`: Number of company nodes
  - `events`: Number of event nodes
  - `news`: Number of news nodes
  - `sectors`: Number of sector nodes
  - `relationships`: Number of relationships

**Example:**

```python
stats = connector.get_database_stats()
print(f"Companies: {stats['companies']}")
print(f"News Articles: {stats['news']}")
```

##### `create_constraints()`

Create necessary constraints and indexes for the database.

##### `close()`

Close the database connection.

---

### GraphOperations

High-level graph operations.

```python
from src.graph_db.neo4j_connector import GraphOperations

ops = GraphOperations(connector)
```

#### Methods

##### `create_company(company_data: Dict) -> bool`

Create or update a company node.

**Parameters:**
- `company_data` (Dict): Dictionary with company information
  - Required: `symbol`, `name`, `sector`, `industry`
  - Optional: `market_cap`, `website`, `description`

**Returns:**
- `True` if successful

**Example:**

```python
ops.create_company({
    'symbol': 'AAPL',
    'name': 'Apple Inc.',
    'sector': 'Technology',
    'industry': 'Consumer Electronics',
    'market_cap': 3000000000000
})
```

##### `create_news(news_data: Dict) -> bool`

Create or update a news node.

**Parameters:**
- `news_data` (Dict): News article data
  - Required: `id`, `headline`, `summary`, `source`, `url`, `published_at`
  - Optional: `sentiment_label`, `sentiment_score`

##### `create_event(event_data: Dict) -> bool`

Create or update an event node.

**Parameters:**
- `event_data` (Dict): Event data
  - Required: `id`, `type`, `description`, `timestamp`, `impact`

##### `link_news_to_company(news_id: str, symbol: str, sentiment: str) -> bool`

Link a news article to a company.

**Parameters:**
- `news_id` (str): News article ID
- `symbol` (str): Company symbol
- `sentiment` (str): Sentiment label ("positive", "negative", "neutral")

##### `update_stock_price(symbol: str, price_data: Dict) -> bool`

Update stock price information for a company.

**Parameters:**
- `symbol` (str): Company symbol
- `price_data` (Dict): Price data
  - `price`, `price_change`, `price_change_pct`, `volume`

---

### GraphPopulator

Populates Neo4j graph with financial data.

```python
from src.graph_db.graph_populator import GraphPopulator

populator = GraphPopulator(connector)
```

#### Methods

##### `populate_company(symbol: str) -> bool`

Populate comprehensive data for a company.

**Parameters:**
- `symbol` (str): Stock ticker symbol

**Returns:**
- `True` if successful

**Example:**

```python
success = populator.populate_company("AAPL")
if success:
    print("Company data populated successfully")
```

##### `populate_multiple_companies(symbols: List[str]) -> Dict[str, bool]`

Populate data for multiple companies.

**Parameters:**
- `symbols` (List[str]): List of ticker symbols

**Returns:**
- Dictionary mapping symbols to success status

##### `refresh_all_data(symbols: List[str]) -> Dict`

Refresh all data in the graph.

**Parameters:**
- `symbols` (List[str]): List of ticker symbols

**Returns:**
- Dictionary with refresh statistics:
  - `companies_updated`: Number of companies updated
  - `companies_failed`: Number of failures
  - `market_news_added`: Number of news articles added
  - `timestamp`: Timestamp of refresh

---

## GraphRAG Engine

### QueryEngine

Executes GraphRAG queries with LLM integration.

```python
from src.graphrag_engine.query_engine import QueryEngine

engine = QueryEngine(connector)
```

#### Methods

##### `execute_query(query: str) -> Dict`

Execute a natural language query using GraphRAG.

**Parameters:**
- `query` (str): Natural language query

**Returns:**
- Dictionary with:
  - `answer`: Generated answer
  - `context`: Retrieved graph context
  - `cypher_query`: Generated Cypher query (if applicable)
  - `graph_data`: Relevant graph data

**Example:**

```python
result = engine.execute_query("What's the latest news about Apple?")
print(result['answer'])
```

---

## LLM Integration

### LLMClient

Client for LLM API (OpenAI or Anthropic).

```python
from src.llm_integration.llm_client import LLMClient

client = LLMClient()  # Uses config from .env
```

#### Methods

##### `generate_response(prompt: str, context: str = "") -> str`

Generate a response using the LLM.

**Parameters:**
- `prompt` (str): User query/prompt
- `context` (str): Additional context (optional)

**Returns:**
- Generated response string

**Example:**

```python
response = client.generate_response(
    prompt="Summarize the news about Apple",
    context="Apple announced new iPhone..."
)
```

---

## Entity Extraction

### EntityExtractor

Extracts entities and events from text using NLP.

```python
from src.entity_extraction.entity_extractor import EntityExtractor

extractor = EntityExtractor()
```

#### Methods

##### `process_news_article(article: Dict) -> Dict`

Process a news article and extract entities/events.

**Parameters:**
- `article` (Dict): News article data

**Returns:**
- Dictionary with:
  - `original`: Original article
  - `extracted`: Extracted information
    - `entities`: Companies, people, locations
    - `tickers`: Stock tickers mentioned
    - `events`: Financial events
    - `sentiment`: Sentiment analysis

**Example:**

```python
article = {
    'headline': 'Apple announces new iPhone',
    'summary': 'Apple Inc. unveiled its latest iPhone...'
}

result = extractor.process_news_article(article)
print(f"Companies: {result['extracted']['entities']['companies']}")
print(f"Sentiment: {result['extracted']['sentiment']['label']}")
```

---

## Utilities

### CacheManager

In-memory cache with TTL support.

```python
from src.utils.cache_manager import CacheManager

cache = CacheManager(default_ttl=300)  # 5 minutes
```

#### Methods

##### `get(key: str) -> Optional[Any]`

Get value from cache.

##### `set(key: str, value: Any, ttl: Optional[int] = None)`

Set value in cache.

##### `delete(key: str)`

Delete value from cache.

##### `clear()`

Clear all cache entries.

##### `get_stats() -> Dict`

Get cache statistics.

**Example:**

```python
cache.set("stock:AAPL", stock_data, ttl=120)
data = cache.get("stock:AAPL")
```

#### Decorator

```python
from src.utils.cache_manager import cached

@cached(ttl=300)
def expensive_function(symbol):
    # Function result will be cached for 5 minutes
    return fetch_data(symbol)
```

---

### RateLimiter

Rate limiter with exponential backoff.

```python
from src.utils.rate_limiter import RateLimiter

limiter = RateLimiter(max_calls=10, time_window=60)
```

#### Methods

##### `can_proceed() -> bool`

Check if a new call can be made.

##### `add_call()`

Record a new API call.

##### `wait_if_needed()`

Wait if rate limit is exceeded.

#### Decorator

```python
from src.utils.rate_limiter import rate_limited

@rate_limited(max_calls=5, time_window=60)
def api_call(symbol):
    # Function will be rate-limited to 5 calls per minute
    return make_request(symbol)
```

---

### PerformanceMonitor

Monitor and track performance metrics.

```python
from src.utils.performance_monitor import PerformanceMonitor

monitor = PerformanceMonitor()
```

#### Methods

##### `record_metric(name: str, value: float, metadata: Optional[Dict] = None)`

Record a performance metric.

##### `get_statistics(name: str) -> Dict`

Get statistics for a metric.

##### `get_system_metrics() -> Dict`

Get current system metrics (CPU, memory, etc.).

#### Decorator

```python
from src.utils.performance_monitor import monitor_performance

@monitor_performance(metric_name="my_function")
def my_function():
    # Function performance will be monitored
    pass

# Get statistics
stats = my_function.get_stats()
```

---

## Configuration

### Environment Variables

All configuration is stored in `.env` file:

```bash
# Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password

# LLM (choose one)
LLM_PROVIDER=anthropic  # or openai
ANTHROPIC_API_KEY=your_key
OPENAI_API_KEY=your_key

# Data APIs
FINNHUB_API_KEY=your_key
NEWSAPI_KEY=your_key

# App Settings
DATA_REFRESH_INTERVAL=120  # seconds
LOG_LEVEL=INFO
```

### Settings Object

```python
from config.config import settings

# Access settings
print(settings.NEO4J_URI)
print(settings.FINNHUB_API_KEY)
print(settings.DATA_REFRESH_INTERVAL)
```

---

## Error Handling

### Common Exceptions

```python
try:
    connector = Neo4jConnector()
except ValueError as e:
    print(f"Configuration error: {e}")
except Exception as e:
    print(f"Connection failed: {e}")
```

### Best Practices

1. **Always close connections:**
   ```python
   connector = Neo4jConnector()
   try:
       # Use connector
       pass
   finally:
       connector.close()
   ```

2. **Handle API errors:**
   ```python
   try:
       data = collector.get_stock_data("AAPL")
   except Exception as e:
       logger.error(f"API error: {e}")
       data = None
   ```

3. **Validate inputs:**
   ```python
   if not symbol or len(symbol) > 10:
       raise ValueError("Invalid symbol")
   ```

---

## Examples

### Complete Workflow Example

```python
from src.graph_db.neo4j_connector import Neo4jConnector
from src.graph_db.graph_populator import GraphPopulator
from src.graphrag_engine.query_engine import QueryEngine

# 1. Connect to database
connector = Neo4jConnector()

# 2. Populate data
populator = GraphPopulator(connector)
populator.populate_company("AAPL")

# 3. Query the system
engine = QueryEngine(connector)
result = engine.execute_query("What's the latest news about Apple?")
print(result['answer'])

# 4. Cleanup
connector.close()
```

### Custom Query Example

```python
# Execute custom Cypher query
query = """
MATCH (c:Company)-[:BELONGS_TO]->(s:Sector)
WHERE s.name = $sector
RETURN c.symbol, c.name, c.market_cap
ORDER BY c.market_cap DESC
LIMIT 10
"""

results = connector.execute_query(query, {'sector': 'Technology'})

for company in results:
    print(f"{company['symbol']}: {company['name']} - ${company['market_cap']:,.0f}")
```

---

## Further Reading

- [Neo4j Cypher Manual](https://neo4j.com/docs/cypher-manual/current/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [Pytest Documentation](https://docs.pytest.org/)

---

**Questions or Issues?**

Check the logs in `logs/` directory or refer to the [troubleshooting guide](PERFORMANCE_TUNING.md#troubleshooting).
