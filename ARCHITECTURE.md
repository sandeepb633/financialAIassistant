# System Architecture Documentation

## Overview

The Financial GraphRAG system is a multi-layered application that combines knowledge graphs, large language models, and real-time financial data APIs to provide explainable financial intelligence.

---

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface Layer                      │
│                     (Streamlit Web App)                         │
└────────────┬────────────────────────────────────────────────────┘
             │
             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     GraphRAG Query Engine                        │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Query Understanding  →  Graph Retrieval  →  Response   │  │
│  │                                                           │  │
│  │  Natural Language    Cypher Generation    LLM Grounding │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────┬──────────────────────────────┬────────────────────────┘
         │                               │
         ▼                               ▼
┌──────────────────────┐        ┌──────────────────────┐
│  Knowledge Graph     │        │   LLM Integration    │
│    (Neo4j)           │        │  (Claude/GPT-4)      │
│                      │        │                      │
│  • Companies         │        │  • Query             │
│  • News              │        │    Understanding     │
│  • Events            │        │  • Response          │
│  • Sectors           │        │    Generation        │
│  • Relationships     │        │  • Summarization     │
└────────┬─────────────┘        └──────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                   Data Ingestion & Processing                    │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │  Aggregator  │  │   Entity     │  │  Graph Populator    │  │
│  │              │→ │  Extraction  │→ │                     │  │
│  │  Combines    │  │              │  │  Builds Knowledge   │  │
│  │  Data from   │  │  NER/NLP     │  │  Graph              │  │
│  │  All Sources │  │  Sentiment   │  │                     │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└────────┬────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Data Sources (APIs)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐  │
│  │ Yahoo        │  │  Finnhub     │  │   NewsAPI           │  │
│  │ Finance      │  │              │  │                     │  │
│  │              │  │  • News      │  │   • Market News     │  │
│  │ • Prices     │  │  • Company   │  │   • Sentiment       │  │
│  │ • Company    │  │    Info      │  │                     │  │
│  │   Info       │  │  • Financials│  │                     │  │
│  └──────────────┘  └──────────────┘  └──────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘

                              ▲
                              │
                   ┌──────────┴──────────┐
                   │  Utilities Layer    │
                   │                     │
                   │  • Caching          │
                   │  • Rate Limiting    │
                   │  • Performance      │
                   │    Monitoring       │
                   └─────────────────────┘
```

---

## Component Architecture

### 1. User Interface Layer

**Technology:** Streamlit

**Components:**
- `src/ui/app.py` - Main application
- Pages:
  - Home Dashboard
  - AI Assistant (Chat Interface)
  - Market Dashboard
  - News Feed
  - Graph Explorer
  - Settings

**Responsibilities:**
- User interaction
- Query input
- Results visualization
- Real-time updates

---

### 2. GraphRAG Query Engine

**Location:** `src/graphrag_engine/`

**Components:**

#### Query Understanding
- Parses natural language queries
- Identifies intent (company lookup, news search, sentiment analysis, etc.)
- Extracts entities (company names, tickers, sectors)

#### Graph Retrieval
- Generates Cypher queries from understood intent
- Retrieves relevant subgraphs from Neo4j
- Performs multi-hop traversals

#### Response Generation
- Serializes graph context
- Sends to LLM with prompt
- Generates natural language responses
- Provides explainability

**Data Flow:**

```
User Query
   ↓
Intent Classification
   ↓
Entity Extraction
   ↓
Cypher Query Generation
   ↓
Neo4j Execution
   ↓
Context Serialization
   ↓
LLM Grounding
   ↓
Natural Language Response
```

---

### 3. Knowledge Graph (Neo4j)

**Graph Schema:**

```
┌──────────────┐
│   Company    │
│──────────────│
│ symbol (PK)  │
│ name         │
│ sector       │
│ industry     │
│ market_cap   │
│ price        │
│ ...          │
└──────┬───────┘
       │
       │ BELONGS_TO
       ▼
┌──────────────┐
│    Sector    │
│──────────────│
│ name (PK)    │
└──────────────┘

┌──────────────┐
│     News     │
│──────────────│
│ id (PK)      │
│ headline     │
│ summary      │
│ source       │
│ published_at │
│ sentiment    │
└──────┬───────┘
       │
       │ MENTIONS (sentiment)
       ▼
┌──────────────┐
│   Company    │
└──────────────┘

┌──────────────┐
│    Event     │
│──────────────│
│ id (PK)      │
│ type         │
│ description  │
│ timestamp    │
│ impact       │
└──────┬───────┘
       │
       │ IMPACTS
       ▼
┌──────────────┐
│   Company    │
└──────────────┘
```

**Indexes & Constraints:**
- UNIQUE constraint on Company.symbol
- UNIQUE constraint on News.id
- UNIQUE constraint on Event.id
- UNIQUE constraint on Sector.name
- INDEX on Company.name
- INDEX on News.published_at
- INDEX on Event.timestamp

---

### 4. LLM Integration

**Location:** `src/llm_integration/`

**Supported Models:**
- **Anthropic Claude** (claude-3-sonnet, claude-3-haiku)
- **OpenAI GPT** (gpt-4, gpt-3.5-turbo)

**Configuration:**
```python
LLM_PROVIDER=anthropic  # or openai
ANTHROPIC_API_KEY=...
ANTHROPIC_MODEL=claude-3-haiku-20240307
```

**Workflow:**

1. **Query Understanding:**
   ```
   Prompt: "Parse this query: [user query]"
   → Returns: Intent, entities, parameters
   ```

2. **Response Generation:**
   ```
   Prompt: "Given this graph data: [context]
            Answer: [user question]"
   → Returns: Natural language answer
   ```

3. **Summarization:**
   ```
   Prompt: "Summarize these news articles: [articles]"
   → Returns: Summary
   ```

---

### 5. Data Ingestion & Processing

#### Data Aggregator

**Location:** `src/data_ingestion/data_aggregator.py`

**Function:** Collects data from multiple sources and aggregates it.

**Workflow:**

```python
collect_company_data(symbol):
    stock_data = yahoo_collector.get_stock_data(symbol)
    company_info = yahoo_collector.get_company_info(symbol)
    company_news = finnhub_collector.get_company_news(symbol)
    financials = finnhub_collector.get_basic_financials(symbol)

    return {
        'stock_data': stock_data,
        'company_info': company_info,
        'company_news': company_news,
        'financials': financials
    }
```

#### Entity Extraction

**Location:** `src/entity_extraction/entity_extractor.py`

**Technologies:**
- **spaCy** - NER (Named Entity Recognition)
- **FinBERT** - Financial sentiment analysis
- **NLTK** - Text processing

**Process:**

```
News Article
   ↓
Text Preprocessing
   ↓
Named Entity Recognition
   ↓
Ticker Extraction (regex)
   ↓
Event Detection
   ↓
Sentiment Analysis (FinBERT)
   ↓
Structured Output
```

**Output:**

```json
{
  "entities": {
    "companies": ["Apple Inc.", "Microsoft"],
    "tickers": ["AAPL", "MSFT"],
    "people": ["Tim Cook"],
    "locations": ["Cupertino"]
  },
  "events": [
    {
      "type": "product_launch",
      "confidence": 0.92
    }
  ],
  "sentiment": {
    "label": "positive",
    "score": 0.87
  }
}
```

#### Graph Populator

**Location:** `src/graph_db/graph_populator.py`

**Function:** Builds and maintains the knowledge graph.

**Workflow:**

```python
populate_company(symbol):
    # 1. Collect data
    data = aggregator.collect_company_data(symbol)

    # 2. Create/update company node
    create_company(data['company_info'])

    # 3. Update prices
    update_stock_price(data['stock_data'])

    # 4. Process news articles
    for article in data['company_news']:
        # Extract entities and sentiment
        processed = entity_extractor.process(article)

        # Create news node
        create_news(processed)

        # Link to companies
        link_news_to_company(news_id, symbol, sentiment)

        # Create events
        for event in processed['events']:
            create_event(event)
            link_event_to_company(event_id, symbol)
```

---

### 6. Data Sources

#### Yahoo Finance Collector

**Location:** `src/data_ingestion/yahoo_finance_collector.py`

**Library:** `yfinance`

**Data Retrieved:**
- Real-time stock prices
- Historical data
- Company information
- Financial metrics

**Rate Limits:** ~5 requests/minute (unofficial)

#### Finnhub Collector

**Location:** `src/data_ingestion/finnhub_collector.py`

**Library:** `finnhub-python`

**Data Retrieved:**
- Company news
- Company profile
- Financial metrics
- Earnings calendar

**Rate Limits:**
- Free tier: 30 requests/minute, 250 requests/day
- Pro tier: 300 requests/minute

#### News Collector

**Location:** `src/data_ingestion/news_collector.py`

**APIs:**
- NewsAPI
- (Optionally) Reddit via PRAW

**Rate Limits:**
- NewsAPI Free: 100 requests/day

---

### 7. Utilities Layer

#### Cache Manager

**Location:** `src/utils/cache_manager.py`

**Features:**
- In-memory caching with TTL
- Decorator support
- Cache statistics
- Automatic cleanup

**Usage:**

```python
@cached(ttl=300)
def expensive_function(symbol):
    return fetch_data(symbol)
```

#### Rate Limiter

**Location:** `src/utils/rate_limiter.py`

**Features:**
- Token bucket algorithm
- Exponential backoff
- Per-API limits
- Automatic waiting

**Configuration:**

```python
api_rate_limiter = APIRateLimiter()
api_rate_limiter.limiters = {
    'yahoo_finance': RateLimiter(max_calls=5, time_window=60),
    'finnhub': RateLimiter(max_calls=30, time_window=60),
    'newsapi': RateLimiter(max_calls=100, time_window=86400)
}
```

#### Performance Monitor

**Location:** `src/utils/performance_monitor.py`

**Features:**
- Function execution timing
- Memory usage tracking
- System metrics
- Query performance tracking
- Report generation

**Usage:**

```python
@monitor_performance
def my_function():
    # Automatically tracked
    pass
```

---

## Data Flow Diagrams

### Data Ingestion Flow

```
┌──────────────┐
│  Scheduler   │
│  (2 min)     │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│  Graph Populator     │
│  refresh_all_data()  │
└──────┬───────────────┘
       │
       ├──→ [Yahoo Finance API] → Stock Data
       ├──→ [Finnhub API] → Company News
       ├──→ [NewsAPI] → Market News
       │
       ▼
┌──────────────────────┐
│  Entity Extractor    │
│  process_article()   │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  Neo4j Database      │
│  • MERGE nodes       │
│  • CREATE relations  │
└──────────────────────┘
```

### Query Execution Flow

```
┌──────────────┐
│  User Query  │
│  "News about │
│   Apple?"    │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│  Query Engine        │
│  execute_query()     │
└──────┬───────────────┘
       │
       ├──→ [LLM] Parse Query → Extract "AAPL"
       │
       ▼
┌──────────────────────┐
│  Generate Cypher     │
│  MATCH (c:Company    │
│  {symbol:'AAPL'})    │
│  <-[:MENTIONS]-(n)   │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  Neo4j Execute       │
│  Returns: News[]     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  Serialize Context   │
│  Format graph data   │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  LLM Generate        │
│  Natural Language    │
│  Response            │
└──────┬───────────────┘
       │
       ▼
┌──────────────┐
│  Return to   │
│  User        │
└──────────────┘
```

---

## Deployment Architecture

### Development Environment

```
Developer Machine
├── Python 3.11+
├── Neo4j Desktop (localhost:7687)
├── Streamlit Server (localhost:8501)
└── Auto-Refresh Service (background)
```

### Production Environment (Recommended)

```
┌─────────────────────────────────────────┐
│  Load Balancer (nginx)                  │
└─────────┬───────────────────────────────┘
          │
    ┌─────┴─────┬─────────┐
    │           │         │
    ▼           ▼         ▼
┌────────┐  ┌────────┐  ┌────────┐
│ App    │  │ App    │  │ App    │
│ Server │  │ Server │  │ Server │
│ 1      │  │ 2      │  │ 3      │
└───┬────┘  └───┬────┘  └───┬────┘
    │           │           │
    └───────────┴───────────┘
                │
                ▼
        ┌───────────────┐
        │  Neo4j        │
        │  Cluster      │
        │  (HA)         │
        └───────────────┘
                │
                ▼
        ┌───────────────┐
        │  Redis Cache  │
        │  (Shared)     │
        └───────────────┘
```

**Components:**
- **Load Balancer:** nginx or AWS ELB
- **App Servers:** Multiple Streamlit instances
- **Database:** Neo4j Cluster (for high availability)
- **Cache:** Redis (shared across app servers)
- **Background Worker:** Auto-refresh service

---

## Security Architecture

### Authentication & Authorization

```
User
  ↓
Streamlit App (Basic Auth)
  ↓
API Layer (API Keys)
  ↓
Neo4j (User/Password)
```

**Security Measures:**
1. Environment variables for sensitive data
2. No hardcoded credentials
3. HTTPS for production
4. Neo4j authentication
5. API key rotation

### Data Security

- **At Rest:** Neo4j encryption
- **In Transit:** TLS/SSL
- **API Keys:** Stored in .env (not committed)

---

## Scalability Considerations

### Horizontal Scaling

- **Stateless App Servers:** Can run multiple Streamlit instances
- **Neo4j Cluster:** For read/write scalability
- **Redis Cache:** Shared cache across instances

### Vertical Scaling

- **Neo4j Memory:** Increase heap and page cache
- **App Server Resources:** More CPU/RAM for NLP processing

### Performance Optimizations

1. **Caching:**
   - API responses (5 min)
   - Query results (2 min)
   - Company data (1 hour)

2. **Database:**
   - Indexes on frequently queried fields
   - MERGE instead of CREATE (avoid duplicates)
   - Connection pooling

3. **API:**
   - Rate limiting
   - Exponential backoff
   - Request batching

---

## Technology Stack Summary

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Frontend** | Streamlit | Web UI |
| **Backend** | Python 3.11+ | Application logic |
| **Database** | Neo4j 5.15+ | Knowledge graph |
| **Cache** | In-memory / Redis | Performance |
| **LLM** | Claude / GPT-4 | NLU & Generation |
| **NLP** | spaCy, FinBERT | Entity extraction |
| **APIs** | Yahoo, Finnhub, NewsAPI | Data sources |
| **Monitoring** | Custom Python | Performance tracking |

---

## Future Enhancements

1. **Real-time Streaming:**
   - WebSocket for live updates
   - Streaming API integration

2. **Advanced Analytics:**
   - Time-series analysis
   - Predictive modeling
   - Trend detection

3. **Multi-tenancy:**
   - User accounts
   - Personalized watchlists
   - Custom queries

4. **Enhanced Visualization:**
   - Interactive graph visualization
   - Advanced charting
   - Custom dashboards

---

## References

- [Neo4j Architecture](https://neo4j.com/docs/operations-manual/current/clustering/)
- [Streamlit Deployment](https://docs.streamlit.io/streamlit-community-cloud/get-started/deploy-an-app)
- [GraphRAG Paper](https://arxiv.org/abs/2404.16130)

---

*Last Updated: 2025-11-06*
