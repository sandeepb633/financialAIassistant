"""Configuration management for Financial GraphRAG system."""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings(BaseSettings):
    """Application settings."""

    # Neo4j Configuration
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER: str = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "")

    # LLM Configuration
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-3-sonnet-20240229")

    # Financial Data APIs
    FINNHUB_API_KEY: str = os.getenv("FINNHUB_API_KEY", "")
    NEWSAPI_KEY: str = os.getenv("NEWSAPI_KEY", "")

    # Reddit API
    REDDIT_CLIENT_ID: str = os.getenv("REDDIT_CLIENT_ID", "")
    REDDIT_CLIENT_SECRET: str = os.getenv("REDDIT_CLIENT_SECRET", "")
    REDDIT_USER_AGENT: str = os.getenv("REDDIT_USER_AGENT", "FinancialGraphRAG/1.0")

    # Application Settings
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    DATA_REFRESH_INTERVAL: int = int(os.getenv("DATA_REFRESH_INTERVAL", "300"))
    MAX_COMPANIES: int = int(os.getenv("MAX_COMPANIES", "100"))
    ENABLE_SENTIMENT_ANALYSIS: bool = os.getenv("ENABLE_SENTIMENT_ANALYSIS", "true").lower() == "true"

    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent
    DATA_DIR: Path = BASE_DIR / "data"
    LOGS_DIR: Path = BASE_DIR / "logs"

    # Default Companies to Track - Top 50 US Companies by Market Cap
    DEFAULT_COMPANIES: list = [
        # Top 10 Tech Giants
        "AAPL",   # Apple Inc.
        "MSFT",   # Microsoft Corporation
        "GOOGL",  # Alphabet Inc.
        "AMZN",   # Amazon.com Inc.
        "NVDA",   # NVIDIA Corporation
        "META",   # Meta Platforms Inc.
        "TSLA",   # Tesla Inc.
        "AVGO",   # Broadcom Inc.
        "ORCL",   # Oracle Corporation
        "CSCO",   # Cisco Systems Inc.

        # Financial Services (10)
        "BRK-B",  # Berkshire Hathaway Inc.
        "JPM",    # JPMorgan Chase & Co.
        "V",      # Visa Inc.
        "MA",     # Mastercard Inc.
        "BAC",    # Bank of America Corp.
        "WFC",    # Wells Fargo & Company
        "GS",     # Goldman Sachs Group Inc.
        "MS",     # Morgan Stanley
        "AXP",    # American Express Company
        "C",      # Citigroup Inc.

        # Healthcare & Pharma (10)
        "UNH",    # UnitedHealth Group Inc.
        "JNJ",    # Johnson & Johnson
        "LLY",    # Eli Lilly and Company
        "PFE",    # Pfizer Inc.
        "ABBV",   # AbbVie Inc.
        "MRK",    # Merck & Co. Inc.
        "TMO",    # Thermo Fisher Scientific Inc.
        "ABT",    # Abbott Laboratories
        "CVS",    # CVS Health Corporation
        "DHR",    # Danaher Corporation

        # Consumer & Retail (10)
        "WMT",    # Walmart Inc.
        "HD",     # The Home Depot Inc.
        "PG",     # Procter & Gamble Co.
        "COST",   # Costco Wholesale Corporation
        "KO",     # The Coca-Cola Company
        "PEP",    # PepsiCo Inc.
        "MCD",    # McDonald's Corporation
        "NKE",    # Nike Inc.
        "SBUX",   # Starbucks Corporation
        "TGT",    # Target Corporation

        # Industrials & Energy (10)
        "XOM",    # Exxon Mobil Corporation
        "CVX",    # Chevron Corporation
        "BA",     # The Boeing Company
        "CAT",    # Caterpillar Inc.
        "GE",     # General Electric Company
        "UPS",    # United Parcel Service Inc.
        "HON",    # Honeywell International Inc.
        "RTX",    # Raytheon Technologies Corp.
        "LMT",    # Lockheed Martin Corporation
        "DE",     # Deere & Company
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()

# Create necessary directories
settings.DATA_DIR.mkdir(exist_ok=True)
settings.LOGS_DIR.mkdir(exist_ok=True)
