# Performance Tuning Guide

## Overview

This guide covers performance optimization strategies for the Financial GraphRAG system to achieve optimal throughput, low latency, and efficient resource utilization.

---

## Table of Contents

1. [Database Optimization](#database-optimization)
2. [API Rate Limiting](#api-rate-limiting)
3. [Caching Strategies](#caching-strategies)
4. [Query Optimization](#query-optimization)
5. [System Resources](#system-resources)
6. [Monitoring & Profiling](#monitoring--profiling)
7. [Benchmarking](#benchmarking)

---

## Database Optimization

### Neo4j Configuration

#### 1. Memory Settings

Edit `neo4j.conf` to optimize memory allocation:

```properties
# Heap memory (adjust based on available RAM)
dbms.memory.heap.initial_size=2g
dbms.memory.heap.max_size=4g

# Page cache (for faster queries)
dbms.memory.pagecache.size=2g

# Transaction memory
dbms.memory.transaction.total.max=1g
```

**Recommendations:**
- **Heap Size:** 25-50% of system RAM
- **Page Cache:** 50% of system RAM (after heap allocation)
- Monitor with `CALL dbms.queryJmx("org.neo4j:name=Memory Pool")`

#### 2. Query Performance

**Enable Query Logging:**

```properties
# Log slow queries
dbms.logs.query.enabled=true
dbms.logs.query.threshold=1s
dbms.logs.query.parameter_logging_enabled=true
```

**Analyze Slow Queries:**

```cypher
// Profile a query
PROFILE MATCH (c:Company)<-[:MENTIONS]-(n:News)
RETURN c, count(n)

// Explain query plan
EXPLAIN MATCH (c:Company) WHERE c.sector = 'Technology'
RETURN c
```

#### 3. Indexes and Constraints

Our system already creates these, but verify with:

```cypher
// List all constraints
SHOW CONSTRAINTS

// List all indexes
SHOW INDEXES
```

**Add Custom Indexes:**

```cypher
// Index for frequent date-based queries
CREATE INDEX news_date IF NOT EXISTS
FOR (n:News) ON (n.published_at)

// Composite index for multi-property queries
CREATE INDEX company_sector_market
FOR (c:Company) ON (c.sector, c.market_cap)
```

#### 4. Connection Pooling

Configured in `neo4j_connector.py`:

```python
from neo4j import GraphDatabase

driver = GraphDatabase.driver(
    uri,
    auth=(user, password),
    max_connection_pool_size=50,  # Adjust based on concurrency
    connection_acquisition_timeout=60,
    max_transaction_retry_time=30
)
```

---

## API Rate Limiting

### Current Implementation

The system uses `RateLimiter` class with exponential backoff:

```python
from src.utils.rate_limiter import api_rate_limiter

# Rate limits per API
api_rate_limiter.limiters = {
    'yahoo_finance': RateLimiter(max_calls=5, time_window=60),
    'finnhub': RateLimiter(max_calls=30, time_window=60),
    'newsapi': RateLimiter(max_calls=100, time_window=86400),
    'anthropic': RateLimiter(max_calls=50, time_window=60),
    'openai': RateLimiter(max_calls=60, time_window=60)
}
```

### Optimization Strategies

#### 1. Upgrade API Tiers

**Free Tier Limits:**
- Yahoo Finance: ~5 requests/minute
- Finnhub: 30 requests/minute
- NewsAPI: 100 requests/day

**Paid Tier Benefits:**
- Yahoo Finance: Use Finnhub instead (more reliable)
- Finnhub Pro: 300 requests/minute
- NewsAPI Developer: 1000 requests/day

#### 2. Request Batching

Batch requests when possible:

```python
# Instead of:
for symbol in symbols:
    data = collector.get_stock_data(symbol)

# Do this:
data = collector.get_multiple_stocks(symbols)
```

#### 3. Intelligent Caching

Use the built-in caching system:

```python
from src.utils.cache_manager import global_cache

# Cache API responses for 5 minutes
@cached(ttl=300, cache_manager=global_cache)
def get_stock_data(symbol):
    return api_call(symbol)
```

---

## Caching Strategies

### In-Memory Cache

**Configuration:**

```python
from src.utils.cache_manager import CacheManager

# Create cache with 10-minute TTL
cache = CacheManager(default_ttl=600)

# For stock prices (2-minute cache during market hours)
stock_cache = CacheManager(default_ttl=120)

# For news (5-minute cache)
news_cache = CacheManager(default_ttl=300)

# For company info (1-hour cache - rarely changes)
company_cache = CacheManager(default_ttl=3600)
```

### Redis Cache (Advanced)

For production deployments, use Redis:

**Install Redis:**

```bash
# Ubuntu/Debian
sudo apt-get install redis-server

# macOS
brew install redis

# Windows
# Download from https://redis.io/download
```

**Python Integration:**

```python
import redis
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

def redis_cache(ttl=300):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = f"{func.__name__}:{args}:{kwargs}"

            # Try cache first
            cached = redis_client.get(key)
            if cached:
                return json.loads(cached)

            # Call function
            result = func(*args, **kwargs)

            # Store in cache
            redis_client.setex(key, ttl, json.dumps(result))
            return result
        return wrapper
    return decorator
```

### Cache Invalidation Strategy

**Time-Based (Current Implementation):**
- Stock prices: 2 minutes during market hours, 1 hour off-hours
- News: 5 minutes
- Company info: 1 hour
- Market data: 15 minutes

**Event-Based (Advanced):**

```python
def invalidate_company_cache(symbol):
    """Invalidate cache when company data changes."""
    keys = [
        f"stock_data:{symbol}",
        f"company_info:{symbol}",
        f"company_news:{symbol}"
    ]
    for key in keys:
        cache.delete(key)
```

---

## Query Optimization

### GraphRAG Query Engine

#### 1. Optimize Cypher Queries

**Before (Slow):**

```cypher
// Fetches all relationships, then filters
MATCH (c:Company)<-[r:MENTIONS]-(n:News)
WHERE c.symbol = 'AAPL'
RETURN n
```

**After (Fast):**

```cypher
// Filters first, then traverses
MATCH (c:Company {symbol: 'AAPL'})<-[:MENTIONS]-(n:News)
RETURN n
LIMIT 20
```

#### 2. Use Query Hints

```cypher
// Force index usage
MATCH (c:Company)
USING INDEX c:Company(symbol)
WHERE c.symbol = 'AAPL'
RETURN c
```

#### 3. Limit Result Sets

Always use `LIMIT` for better performance:

```cypher
// Good
MATCH (n:News)
RETURN n
ORDER BY n.published_at DESC
LIMIT 50

// Bad - fetches all results
MATCH (n:News)
RETURN n
ORDER BY n.published_at DESC
```

#### 4. Aggregate Efficiently

```cypher
// Use DISTINCT carefully
MATCH (c:Company)<-[:MENTIONS]-(n:News)
RETURN c.symbol, count(n) as news_count

// Instead of
MATCH (c:Company)<-[:MENTIONS]-(n:News)
RETURN DISTINCT c.symbol, count(DISTINCT n)
```

---

## System Resources

### Memory Optimization

#### 1. Python Memory Management

```python
import gc

# Force garbage collection after large operations
def process_large_dataset():
    data = fetch_large_data()
    result = process(data)

    # Clear large objects
    del data
    gc.collect()

    return result
```

#### 2. Streaming Results

For large result sets, use streaming:

```python
def stream_news_articles(connector, batch_size=100):
    """Stream news articles in batches."""
    offset = 0
    while True:
        query = """
        MATCH (n:News)
        RETURN n
        SKIP $offset
        LIMIT $limit
        """

        results = connector.execute_query(
            query,
            {'offset': offset, 'limit': batch_size}
        )

        if not results:
            break

        yield results
        offset += batch_size
```

### CPU Optimization

#### 1. Async Operations

```python
import asyncio

async def fetch_multiple_companies(symbols):
    """Fetch data for multiple companies concurrently."""
    tasks = [fetch_company_async(symbol) for symbol in symbols]
    return await asyncio.gather(*tasks)
```

#### 2. Multiprocessing for CPU-Intensive Tasks

```python
from multiprocessing import Pool

def process_with_multiprocessing(items):
    """Process items using multiple CPU cores."""
    with Pool(processes=4) as pool:
        results = pool.map(expensive_function, items)
    return results
```

---

## Monitoring & Profiling

### Built-in Performance Monitor

```python
from src.utils.performance_monitor import global_performance_monitor

# Monitor function performance
@monitor_performance(monitor=global_performance_monitor)
def expensive_operation():
    # Your code here
    pass

# Get statistics
stats = global_performance_monitor.get_all_statistics()
print(json.dumps(stats, indent=2))

# Get system metrics
system_metrics = global_performance_monitor.get_system_metrics()
```

### Query Performance Tracking

```python
from src.utils.performance_monitor import global_query_tracker

# Track queries
global_query_tracker.record_query(
    query=cypher_query,
    duration=elapsed_time,
    result_count=len(results)
)

# Get slow queries
slow_queries = global_query_tracker.get_slow_queries()

# Export report
global_query_tracker.export_report('reports/query_performance.json')
```

### System Monitoring

```python
import psutil

# Monitor system resources
def get_system_stats():
    return {
        'cpu_percent': psutil.cpu_percent(interval=1),
        'memory_percent': psutil.virtual_memory().percent,
        'disk_usage': psutil.disk_usage('/').percent,
        'network_io': psutil.net_io_counters()
    }
```

---

## Benchmarking

### Run Performance Tests

```bash
# Run all performance tests
pytest tests/test_performance.py -v

# Run specific test
pytest tests/test_performance.py::TestPerformance::test_concurrent_queries -v

# Generate coverage report
pytest tests/test_performance.py --cov=src --cov-report=html
```

### Run System Benchmark

```bash
# Full system benchmark
python scripts/benchmark.py

# Results saved to:
# - reports/benchmark_report.json
# - reports/benchmark_report.md
```

### Performance Targets

**Query Performance:**
- Simple queries: < 100ms
- Complex queries: < 1s
- GraphRAG queries: < 3s

**Throughput:**
- Concurrent queries: > 10 QPS
- Data ingestion: < 5s per company
- News processing: < 500ms per article

**Resource Usage:**
- Memory: < 2GB under normal load
- CPU: < 50% average utilization
- Database connections: < 20 concurrent

---

## Quick Wins for Performance

### Immediate Improvements

1. **Enable Query Result Caching:**
   ```python
   # Add to .env
   ENABLE_QUERY_CACHE=true
   QUERY_CACHE_TTL=300
   ```

2. **Increase Neo4j Memory:**
   ```properties
   dbms.memory.heap.max_size=4g
   dbms.memory.pagecache.size=4g
   ```

3. **Use Finnhub Instead of Yahoo Finance:**
   - More reliable
   - Better rate limits
   - Faster responses

4. **Batch Data Collection:**
   ```python
   # Collect data for multiple companies at once
   symbols = ['AAPL', 'MSFT', 'GOOGL']
   results = populator.populate_multiple_companies(symbols)
   ```

5. **Optimize Auto-Refresh Interval:**
   ```bash
   # During market hours: 2 minutes
   DATA_REFRESH_INTERVAL=120

   # After hours: 15 minutes
   DATA_REFRESH_INTERVAL=900
   ```

---

## Performance Checklist

### Before Production

- [ ] Neo4j heap size optimized (2-4GB)
- [ ] Page cache configured (2-4GB)
- [ ] All indexes created and verified
- [ ] Query logging enabled
- [ ] Caching enabled for all API calls
- [ ] Rate limiting configured
- [ ] Connection pooling optimized
- [ ] Performance tests passing
- [ ] Benchmark targets met
- [ ] Monitoring enabled
- [ ] Slow query alerts configured

### Regular Maintenance

- [ ] Review slow query logs weekly
- [ ] Clean up old cache entries
- [ ] Monitor disk usage
- [ ] Check API usage vs limits
- [ ] Review and optimize indexes
- [ ] Update performance baselines
- [ ] Run benchmark monthly

---

## Troubleshooting

### Slow Queries

**Symptom:** Queries taking > 2 seconds

**Solutions:**
1. Check query execution plan: `EXPLAIN` / `PROFILE`
2. Add missing indexes
3. Limit result sets
4. Use query hints

### High Memory Usage

**Symptom:** Memory > 4GB

**Solutions:**
1. Reduce Neo4j heap size
2. Clear caches: `cache.clear()`
3. Use streaming for large results
4. Force garbage collection

### API Rate Limits

**Symptom:** "Rate limit exceeded" errors

**Solutions:**
1. Increase `DATA_REFRESH_INTERVAL`
2. Enable caching
3. Upgrade API tiers
4. Reduce number of tracked companies

### Database Connection Errors

**Symptom:** "Connection pool exhausted"

**Solutions:**
1. Increase `max_connection_pool_size`
2. Close connections properly
3. Reduce concurrent operations
4. Check for connection leaks

---

## Additional Resources

- [Neo4j Performance Tuning](https://neo4j.com/docs/operations-manual/current/performance/)
- [Python Performance Tips](https://wiki.python.org/moin/PythonSpeed/PerformanceTips)
- [Caching Best Practices](https://aws.amazon.com/caching/best-practices/)

---

**Need Help?**

Check the logs in `logs/` directory or run diagnostics:

```bash
python scripts/diagnostics.py
```
