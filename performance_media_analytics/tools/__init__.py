"""
Tools module for Performance Media Analytics Agent Suite.

This module provides wrappers for external APIs and data sources:
- Meta Ad Library API
- Google Trends (pytrends)
- FRED API for economic data
- News API for market intelligence
- Web scraping utilities
- Analytics and media data loaders
"""

from .meta_ad_library import MetaAdLibraryTool
from .google_trends import GoogleTrendsTool
from .competitor_scraper import CompetitorScraperTool
from .fred_api import FREDAPITool
from .umich_consumer import UMichConsumerSentimentTool
from .news_api import NewsAPITool
from .analytics_data_loader import AnalyticsDataLoader
from .media_data_loader import MediaDataLoader

__all__ = [
    "MetaAdLibraryTool",
    "GoogleTrendsTool",
    "CompetitorScraperTool",
    "FREDAPITool",
    "UMichConsumerSentimentTool",
    "NewsAPITool",
    "AnalyticsDataLoader",
    "MediaDataLoader",
]
