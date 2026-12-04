"""
Google Trends Tool

Provides search trend analysis using the pytrends library for:
- Keyword interest over time
- Related queries and topics
- Geographic interest distribution
- Seasonal patterns
"""

import asyncio
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field
from loguru import logger

try:
    from pytrends.request import TrendReq
    PYTRENDS_AVAILABLE = True
except ImportError:
    PYTRENDS_AVAILABLE = False
    logger.warning("pytrends not installed. Using mock data.")


@dataclass
class TrendData:
    """Represents trend data for a keyword."""

    keyword: str
    interest_over_time: list[dict]
    average_interest: float
    peak_interest: int
    peak_date: str
    trend_direction: str  # RISING, DECLINING, STABLE
    percent_change: float


@dataclass
class RelatedQuery:
    """Represents a related query."""

    query: str
    value: int
    query_type: str  # TOP or RISING


@dataclass
class GoogleTrendsResult:
    """Complete result from Google Trends analysis."""

    keywords: list[str]
    timeframe: str
    geo: str
    trend_data: list[TrendData]
    related_queries: dict[str, list[RelatedQuery]]
    related_topics: dict[str, list[dict]]
    interest_by_region: dict[str, list[dict]]
    comparison_insights: list[str]


class GoogleTrendsTool:
    """
    Tool for analyzing Google Trends data.

    Provides insights into search interest, seasonality,
    and related search behavior.
    """

    def __init__(self, hl: str = "en-US", tz: int = 360):
        """
        Initialize the Google Trends tool.

        Args:
            hl: Host language for results
            tz: Timezone offset in minutes
        """
        self.hl = hl
        self.tz = tz
        self._pytrends = None

        if PYTRENDS_AVAILABLE:
            try:
                self._pytrends = TrendReq(hl=hl, tz=tz)
            except Exception as e:
                logger.warning(f"Could not initialize pytrends: {e}")

    async def analyze_trends(
        self,
        keywords: list[str],
        geo: str = "US",
        timeframe: str = "today 3-m",
        category: int = 0,
        include_related: bool = True,
        include_regional: bool = True,
    ) -> GoogleTrendsResult:
        """
        Analyze Google Trends data for keywords.

        Args:
            keywords: List of keywords to analyze (max 5)
            geo: Geographic region (default: US)
            timeframe: Time range (e.g., 'today 3-m', 'today 12-m', '2023-01-01 2023-12-31')
            category: Google Trends category ID (0 = all)
            include_related: Whether to fetch related queries
            include_regional: Whether to fetch regional interest

        Returns:
            GoogleTrendsResult with comprehensive trend analysis
        """
        keywords = keywords[:5]  # Limit to 5 keywords

        if not PYTRENDS_AVAILABLE or not self._pytrends:
            return self._get_mock_data(keywords, geo, timeframe)

        try:
            # Build payload
            self._pytrends.build_payload(
                keywords,
                cat=category,
                timeframe=timeframe,
                geo=geo,
            )

            # Get interest over time
            interest_df = self._pytrends.interest_over_time()

            if interest_df.empty:
                return self._get_mock_data(keywords, geo, timeframe)

            # Process trend data
            trend_data = []
            for keyword in keywords:
                if keyword in interest_df.columns:
                    series = interest_df[keyword]
                    trend = self._analyze_single_trend(keyword, series)
                    trend_data.append(trend)

            # Get related queries
            related_queries = {}
            related_topics = {}
            if include_related:
                related_queries = self._get_related_queries(keywords)
                related_topics = self._get_related_topics(keywords)

            # Get regional interest
            interest_by_region = {}
            if include_regional:
                interest_by_region = self._get_regional_interest(keywords)

            # Generate comparison insights
            insights = self._generate_insights(trend_data, keywords)

            return GoogleTrendsResult(
                keywords=keywords,
                timeframe=timeframe,
                geo=geo,
                trend_data=trend_data,
                related_queries=related_queries,
                related_topics=related_topics,
                interest_by_region=interest_by_region,
                comparison_insights=insights,
            )

        except Exception as e:
            logger.error(f"Error fetching Google Trends data: {e}")
            return self._get_mock_data(keywords, geo, timeframe)

    def _analyze_single_trend(self, keyword: str, series) -> TrendData:
        """Analyze trend for a single keyword."""
        values = series.tolist()
        dates = series.index.tolist()

        avg_interest = sum(values) / len(values) if values else 0
        peak_interest = max(values) if values else 0
        peak_idx = values.index(peak_interest) if values else 0
        peak_date = str(dates[peak_idx]) if dates else ""

        # Calculate trend direction
        if len(values) >= 2:
            recent_avg = sum(values[-4:]) / 4 if len(values) >= 4 else values[-1]
            earlier_avg = sum(values[:4]) / 4 if len(values) >= 4 else values[0]

            if earlier_avg > 0:
                percent_change = ((recent_avg - earlier_avg) / earlier_avg) * 100
            else:
                percent_change = 0

            if percent_change > 10:
                direction = "RISING"
            elif percent_change < -10:
                direction = "DECLINING"
            else:
                direction = "STABLE"
        else:
            percent_change = 0
            direction = "STABLE"

        return TrendData(
            keyword=keyword,
            interest_over_time=[
                {"date": str(d), "value": v}
                for d, v in zip(dates, values)
            ],
            average_interest=round(avg_interest, 1),
            peak_interest=peak_interest,
            peak_date=peak_date,
            trend_direction=direction,
            percent_change=round(percent_change, 1),
        )

    def _get_related_queries(self, keywords: list[str]) -> dict:
        """Get related queries for keywords."""
        try:
            related = self._pytrends.related_queries()
            result = {}

            for keyword in keywords:
                if keyword in related:
                    kw_related = related[keyword]
                    queries = []

                    # Top queries
                    if kw_related.get("top") is not None and not kw_related["top"].empty:
                        for _, row in kw_related["top"].head(5).iterrows():
                            queries.append(RelatedQuery(
                                query=row.get("query", ""),
                                value=int(row.get("value", 0)),
                                query_type="TOP",
                            ))

                    # Rising queries
                    if kw_related.get("rising") is not None and not kw_related["rising"].empty:
                        for _, row in kw_related["rising"].head(5).iterrows():
                            queries.append(RelatedQuery(
                                query=row.get("query", ""),
                                value=int(row.get("value", 0)) if str(row.get("value", "")).isdigit() else 0,
                                query_type="RISING",
                            ))

                    result[keyword] = queries

            return result
        except Exception as e:
            logger.warning(f"Could not get related queries: {e}")
            return {}

    def _get_related_topics(self, keywords: list[str]) -> dict:
        """Get related topics for keywords."""
        try:
            topics = self._pytrends.related_topics()
            result = {}

            for keyword in keywords:
                if keyword in topics:
                    kw_topics = topics[keyword]
                    topic_list = []

                    if kw_topics.get("top") is not None and not kw_topics["top"].empty:
                        for _, row in kw_topics["top"].head(5).iterrows():
                            topic_list.append({
                                "topic": row.get("topic_title", ""),
                                "type": row.get("topic_type", ""),
                                "value": int(row.get("value", 0)),
                            })

                    result[keyword] = topic_list

            return result
        except Exception as e:
            logger.warning(f"Could not get related topics: {e}")
            return {}

    def _get_regional_interest(self, keywords: list[str]) -> dict:
        """Get interest by region."""
        try:
            regional = self._pytrends.interest_by_region()
            result = {}

            if regional.empty:
                return {}

            for keyword in keywords:
                if keyword in regional.columns:
                    # Get top regions
                    kw_regional = regional[keyword].sort_values(ascending=False).head(10)
                    result[keyword] = [
                        {"region": region, "value": int(value)}
                        for region, value in kw_regional.items()
                    ]

            return result
        except Exception as e:
            logger.warning(f"Could not get regional interest: {e}")
            return {}

    def _generate_insights(
        self,
        trend_data: list[TrendData],
        keywords: list[str]
    ) -> list[str]:
        """Generate comparison insights from trend data."""
        insights = []

        if not trend_data:
            return insights

        # Find keyword with highest average interest
        if len(trend_data) > 1:
            highest_avg = max(trend_data, key=lambda x: x.average_interest)
            insights.append(
                f"'{highest_avg.keyword}' has the highest average search interest "
                f"({highest_avg.average_interest:.0f})"
            )

        # Find rising trends
        rising = [t for t in trend_data if t.trend_direction == "RISING"]
        if rising:
            rising_kws = ", ".join([f"'{t.keyword}'" for t in rising])
            insights.append(f"Rising search interest: {rising_kws}")

        # Find declining trends
        declining = [t for t in trend_data if t.trend_direction == "DECLINING"]
        if declining:
            declining_kws = ", ".join([f"'{t.keyword}'" for t in declining])
            insights.append(f"Declining search interest: {declining_kws}")

        # Peak timing insights
        for trend in trend_data[:2]:  # Top 2 keywords
            if trend.peak_date:
                insights.append(
                    f"'{trend.keyword}' peaked at {trend.peak_interest} on {trend.peak_date[:10]}"
                )

        return insights

    def _get_mock_data(
        self,
        keywords: list[str],
        geo: str,
        timeframe: str
    ) -> GoogleTrendsResult:
        """Generate mock data for demonstration."""
        trend_data = []

        for i, keyword in enumerate(keywords):
            # Generate mock time series
            base_value = 50 + (i * 10)
            interest = []
            for j in range(12):
                date = datetime.now() - timedelta(weeks=12 - j)
                # Add some variation and trend
                value = int(base_value + (j * 2) + ((j % 3) * 5))
                interest.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "value": min(100, max(0, value)),
                })

            values = [p["value"] for p in interest]
            trend = TrendData(
                keyword=keyword,
                interest_over_time=interest,
                average_interest=sum(values) / len(values),
                peak_interest=max(values),
                peak_date=interest[values.index(max(values))]["date"],
                trend_direction="RISING" if i % 2 == 0 else "STABLE",
                percent_change=15.0 if i % 2 == 0 else 3.0,
            )
            trend_data.append(trend)

        # Mock related queries
        related_queries = {
            kw: [
                RelatedQuery(f"{kw} reviews", 100, "TOP"),
                RelatedQuery(f"{kw} price", 85, "TOP"),
                RelatedQuery(f"{kw} sale", 200, "RISING"),
            ]
            for kw in keywords
        }

        # Mock regional interest
        interest_by_region = {
            kw: [
                {"region": "California", "value": 100},
                {"region": "New York", "value": 92},
                {"region": "Texas", "value": 85},
                {"region": "Florida", "value": 78},
                {"region": "Illinois", "value": 65},
            ]
            for kw in keywords
        }

        return GoogleTrendsResult(
            keywords=keywords,
            timeframe=timeframe,
            geo=geo,
            trend_data=trend_data,
            related_queries=related_queries,
            related_topics={},
            interest_by_region=interest_by_region,
            comparison_insights=self._generate_insights(trend_data, keywords),
        )

    def to_dict(self, result: GoogleTrendsResult) -> dict:
        """Convert result to dictionary for JSON serialization."""
        return {
            "keywords": result.keywords,
            "timeframe": result.timeframe,
            "geo": result.geo,
            "trend_data": [
                {
                    "keyword": t.keyword,
                    "average_interest": t.average_interest,
                    "peak_interest": t.peak_interest,
                    "peak_date": t.peak_date,
                    "trend_direction": t.trend_direction,
                    "percent_change": t.percent_change,
                }
                for t in result.trend_data
            ],
            "related_queries": {
                k: [{"query": q.query, "value": q.value, "type": q.query_type} for q in v]
                for k, v in result.related_queries.items()
            },
            "interest_by_region": result.interest_by_region,
            "insights": result.comparison_insights,
        }
