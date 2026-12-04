"""
News API Tool

Provides news search and sentiment analysis for:
- Economic news and market sentiment
- Industry trends and developments
- Competitor mentions and coverage
- Consumer behavior insights
"""

import os
import asyncio
import aiohttp
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field
from loguru import logger


@dataclass
class NewsArticle:
    """Represents a single news article."""

    title: str
    description: str
    source: str
    author: Optional[str]
    url: str
    published_at: str
    content_snippet: Optional[str]
    sentiment: str  # POSITIVE, NEGATIVE, NEUTRAL
    relevance_score: float


@dataclass
class NewsSearchResult:
    """Complete result from news search."""

    query: str
    total_results: int
    articles: list[NewsArticle]
    overall_sentiment: str
    sentiment_breakdown: dict[str, int]
    key_themes: list[str]
    date_range: str


class NewsAPITool:
    """
    Tool for searching and analyzing news articles.

    Uses NewsAPI.org for comprehensive news coverage.
    """

    BASE_URL = "https://newsapi.org/v2"

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the News API tool.

        Args:
            api_key: NewsAPI.org API key. If not provided,
                    will attempt to read from NEWS_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("NEWS_API_KEY", "")
        if not self.api_key:
            logger.warning("No News API key provided. Using mock data.")

    async def search_news(
        self,
        keywords: list[str],
        days_back: int = 7,
        sources: Optional[list[str]] = None,
        language: str = "en",
        sort_by: str = "relevancy",
        page_size: int = 20,
    ) -> NewsSearchResult:
        """
        Search for news articles.

        Args:
            keywords: Keywords to search for
            days_back: Number of days to look back
            sources: Specific news sources to include (e.g., ['bbc-news', 'cnn'])
            language: Language of articles (default: en)
            sort_by: Sort order (relevancy, popularity, publishedAt)
            page_size: Number of articles to return (max 100)

        Returns:
            NewsSearchResult with articles and analysis
        """
        query = " OR ".join(keywords)
        from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        to_date = datetime.now().strftime("%Y-%m-%d")

        if not self.api_key:
            return self._get_mock_data(keywords, days_back)

        try:
            params = {
                "apiKey": self.api_key,
                "q": query,
                "from": from_date,
                "to": to_date,
                "language": language,
                "sortBy": sort_by,
                "pageSize": min(page_size, 100),
            }

            if sources:
                params["sources"] = ",".join(sources)

            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.BASE_URL}/everything",
                    params=params
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        logger.error(f"News API error: {error_text}")
                        return self._get_mock_data(keywords, days_back)

                    data = await response.json()
                    return self._parse_response(keywords, data, days_back)

        except Exception as e:
            logger.error(f"Error fetching news: {e}")
            return self._get_mock_data(keywords, days_back)

    def _parse_response(
        self,
        keywords: list[str],
        data: dict,
        days_back: int
    ) -> NewsSearchResult:
        """Parse API response into structured result."""
        articles = []
        sentiment_counts = {"POSITIVE": 0, "NEGATIVE": 0, "NEUTRAL": 0}

        for article_data in data.get("articles", []):
            # Analyze sentiment
            sentiment = self._analyze_sentiment(
                article_data.get("title", ""),
                article_data.get("description", "")
            )
            sentiment_counts[sentiment] += 1

            # Calculate relevance
            relevance = self._calculate_relevance(
                keywords,
                article_data.get("title", ""),
                article_data.get("description", "")
            )

            article = NewsArticle(
                title=article_data.get("title", ""),
                description=article_data.get("description", ""),
                source=article_data.get("source", {}).get("name", "Unknown"),
                author=article_data.get("author"),
                url=article_data.get("url", ""),
                published_at=article_data.get("publishedAt", ""),
                content_snippet=article_data.get("content", "")[:200] if article_data.get("content") else None,
                sentiment=sentiment,
                relevance_score=relevance,
            )
            articles.append(article)

        # Sort by relevance
        articles.sort(key=lambda x: x.relevance_score, reverse=True)

        # Determine overall sentiment
        total = sum(sentiment_counts.values())
        if total > 0:
            if sentiment_counts["POSITIVE"] / total > 0.5:
                overall_sentiment = "POSITIVE"
            elif sentiment_counts["NEGATIVE"] / total > 0.5:
                overall_sentiment = "NEGATIVE"
            else:
                overall_sentiment = "MIXED"
        else:
            overall_sentiment = "NEUTRAL"

        # Extract key themes
        themes = self._extract_themes(articles)

        return NewsSearchResult(
            query=" OR ".join(keywords),
            total_results=data.get("totalResults", len(articles)),
            articles=articles,
            overall_sentiment=overall_sentiment,
            sentiment_breakdown=sentiment_counts,
            key_themes=themes,
            date_range=f"Last {days_back} days",
        )

    def _analyze_sentiment(self, title: str, description: str) -> str:
        """Simple sentiment analysis based on keywords."""
        text = f"{title} {description}".lower()

        positive_words = [
            "growth", "gains", "rise", "positive", "boost", "success",
            "optimism", "strong", "surge", "improvement", "record",
            "bullish", "rally", "uptick", "recovery", "profit",
        ]
        negative_words = [
            "decline", "fall", "drop", "negative", "concern", "worry",
            "pessimism", "weak", "slump", "downturn", "loss", "bearish",
            "crisis", "recession", "inflation", "crash", "fear",
        ]

        positive_count = sum(1 for word in positive_words if word in text)
        negative_count = sum(1 for word in negative_words if word in text)

        if positive_count > negative_count:
            return "POSITIVE"
        elif negative_count > positive_count:
            return "NEGATIVE"
        else:
            return "NEUTRAL"

    def _calculate_relevance(
        self,
        keywords: list[str],
        title: str,
        description: str
    ) -> float:
        """Calculate relevance score based on keyword matches."""
        text = f"{title} {description}".lower()

        # Count keyword matches
        matches = sum(1 for kw in keywords if kw.lower() in text)

        # Title matches are worth more
        title_matches = sum(1 for kw in keywords if kw.lower() in title.lower())

        # Calculate score (0-1)
        base_score = (matches / len(keywords)) * 0.6
        title_bonus = (title_matches / len(keywords)) * 0.4

        return min(1.0, base_score + title_bonus)

    def _extract_themes(self, articles: list[NewsArticle]) -> list[str]:
        """Extract common themes from articles."""
        theme_keywords = {
            "consumer spending": ["consumer", "spending", "retail", "shopping"],
            "economic growth": ["gdp", "growth", "economy", "economic"],
            "inflation": ["inflation", "prices", "cpi", "cost"],
            "employment": ["jobs", "employment", "hiring", "unemployment"],
            "interest rates": ["fed", "rate", "rates", "interest", "monetary"],
            "market trends": ["market", "stock", "stocks", "trading"],
            "technology": ["tech", "technology", "digital", "ai"],
            "supply chain": ["supply", "chain", "logistics", "shipping"],
        }

        all_text = " ".join([
            f"{a.title} {a.description}".lower()
            for a in articles
        ])

        theme_scores = {}
        for theme, keywords in theme_keywords.items():
            score = sum(1 for kw in keywords if kw in all_text)
            if score > 0:
                theme_scores[theme] = score

        # Return top themes
        sorted_themes = sorted(theme_scores.items(), key=lambda x: x[1], reverse=True)
        return [theme for theme, _ in sorted_themes[:5]]

    def _get_mock_data(
        self,
        keywords: list[str],
        days_back: int
    ) -> NewsSearchResult:
        """Generate mock data for demonstration."""
        query_str = " ".join(keywords)

        mock_articles = [
            NewsArticle(
                title=f"Consumer Spending Shows Resilience Despite Economic Headwinds",
                description=f"New data shows {query_str} sector maintaining steady growth as consumers adapt to changing economic conditions.",
                source="Reuters",
                author="Financial Desk",
                url="https://example.com/article1",
                published_at=(datetime.now() - timedelta(days=1)).isoformat(),
                content_snippet="Consumer spending data released today shows...",
                sentiment="POSITIVE",
                relevance_score=0.9,
            ),
            NewsArticle(
                title=f"Retail Industry Faces Mixed Signals Ahead of Holiday Season",
                description=f"Industry analysts weigh in on {query_str} performance expectations amid inflationary pressures.",
                source="Wall Street Journal",
                author="Retail Reporter",
                url="https://example.com/article2",
                published_at=(datetime.now() - timedelta(days=2)).isoformat(),
                content_snippet="As retailers prepare for the crucial...",
                sentiment="NEUTRAL",
                relevance_score=0.85,
            ),
            NewsArticle(
                title=f"Digital Advertising Spend Continues Growth Trajectory",
                description=f"Marketing budgets shift further toward digital channels as {query_str} brands optimize for performance.",
                source="Ad Age",
                author="Marketing Editor",
                url="https://example.com/article3",
                published_at=(datetime.now() - timedelta(days=3)).isoformat(),
                content_snippet="New report shows digital ad spending...",
                sentiment="POSITIVE",
                relevance_score=0.8,
            ),
            NewsArticle(
                title=f"Economic Uncertainty Weighs on Consumer Confidence",
                description=f"Survey shows consumers in {query_str} market expressing caution about future purchases.",
                source="Bloomberg",
                author="Economics Team",
                url="https://example.com/article4",
                published_at=(datetime.now() - timedelta(days=4)).isoformat(),
                content_snippet="Consumer confidence fell slightly...",
                sentiment="NEGATIVE",
                relevance_score=0.75,
            ),
            NewsArticle(
                title=f"E-commerce Growth Accelerates in Key Demographics",
                description=f"Online retail continues to capture market share as {query_str} consumers embrace digital shopping.",
                source="TechCrunch",
                author="Commerce Reporter",
                url="https://example.com/article5",
                published_at=(datetime.now() - timedelta(days=5)).isoformat(),
                content_snippet="E-commerce penetration reached new highs...",
                sentiment="POSITIVE",
                relevance_score=0.7,
            ),
        ]

        return NewsSearchResult(
            query=" OR ".join(keywords),
            total_results=len(mock_articles),
            articles=mock_articles,
            overall_sentiment="POSITIVE",
            sentiment_breakdown={"POSITIVE": 3, "NEGATIVE": 1, "NEUTRAL": 1},
            key_themes=["consumer spending", "economic growth", "technology", "market trends"],
            date_range=f"Last {days_back} days",
        )

    async def get_top_headlines(
        self,
        category: str = "business",
        country: str = "us",
        page_size: int = 10,
    ) -> NewsSearchResult:
        """
        Get top headlines for a category.

        Args:
            category: News category (business, technology, etc.)
            country: Country code
            page_size: Number of headlines

        Returns:
            NewsSearchResult with top headlines
        """
        if not self.api_key:
            return self._get_mock_data(["business", "economy"], 1)

        try:
            params = {
                "apiKey": self.api_key,
                "category": category,
                "country": country,
                "pageSize": min(page_size, 100),
            }

            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.BASE_URL}/top-headlines",
                    params=params
                ) as response:
                    if response.status != 200:
                        return self._get_mock_data([category], 1)

                    data = await response.json()
                    return self._parse_response([category], data, 1)

        except Exception as e:
            logger.error(f"Error fetching headlines: {e}")
            return self._get_mock_data([category], 1)

    def to_dict(self, result: NewsSearchResult) -> dict:
        """Convert result to dictionary for JSON serialization."""
        return {
            "query": result.query,
            "total_results": result.total_results,
            "overall_sentiment": result.overall_sentiment,
            "sentiment_breakdown": result.sentiment_breakdown,
            "key_themes": result.key_themes,
            "date_range": result.date_range,
            "articles": [
                {
                    "title": a.title,
                    "description": a.description,
                    "source": a.source,
                    "published_at": a.published_at,
                    "sentiment": a.sentiment,
                    "relevance": a.relevance_score,
                    "url": a.url,
                }
                for a in result.articles[:10]  # Limit to top 10
            ],
        }
