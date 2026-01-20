"""
University of Michigan Consumer Sentiment Tool

Provides access to consumer sentiment data including:
- Index of Consumer Sentiment (ICS)
- Index of Consumer Expectations (ICE)
- Index of Current Economic Conditions (ICC)
"""

import asyncio
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass
from loguru import logger


@dataclass
class SentimentData:
    """Represents consumer sentiment data point."""

    date: str
    ics: float  # Index of Consumer Sentiment
    ice: float  # Index of Consumer Expectations
    icc: float  # Index of Current Economic Conditions


@dataclass
class SentimentAnalysis:
    """Analysis of consumer sentiment trends."""

    current: SentimentData
    historical: list[SentimentData]
    ics_trend: str  # IMPROVING, DECLINING, STABLE
    ics_yoy_change: float
    ics_mom_change: float
    ice_trend: str
    ice_yoy_change: float
    icc_trend: str
    icc_yoy_change: float
    sentiment_signal: str  # OPTIMISTIC, PESSIMISTIC, NEUTRAL
    analysis_summary: str


class UMichConsumerSentimentTool:
    """
    Tool for analyzing University of Michigan Consumer Sentiment data.

    The Consumer Sentiment Index is a key leading indicator for
    consumer spending and retail performance.
    """

    # Historical benchmark values
    HISTORICAL_AVERAGE_ICS = 85.0
    HISTORICAL_AVERAGE_ICE = 80.0
    HISTORICAL_AVERAGE_ICC = 95.0

    def __init__(self, fred_api_key: Optional[str] = None):
        """
        Initialize the Consumer Sentiment tool.

        Args:
            fred_api_key: Optional FRED API key for fetching data
        """
        self.fred_api_key = fred_api_key

    async def get_sentiment(
        self,
        months_back: int = 24,
        include_expectations: bool = True,
        include_conditions: bool = True,
    ) -> SentimentAnalysis:
        """
        Get University of Michigan Consumer Sentiment data and analysis.

        Args:
            months_back: Number of months of historical data to fetch
            include_expectations: Include Index of Consumer Expectations
            include_conditions: Include Index of Current Economic Conditions

        Returns:
            SentimentAnalysis with current values, trends, and insights
        """
        # In production, this would fetch from FRED
        # Series IDs: UMCSENT (ICS), UMCSENT1 (ICE preliminary), UMCSENT2 (ICC)
        # For now, use representative mock data

        historical = self._generate_historical_data(months_back)
        current = historical[-1]

        # Calculate trends and changes
        ics_trend, ics_yoy, ics_mom = self._calculate_trends(
            [d.ics for d in historical]
        )
        ice_trend, ice_yoy, ice_mom = self._calculate_trends(
            [d.ice for d in historical]
        )
        icc_trend, icc_yoy, icc_mom = self._calculate_trends(
            [d.icc for d in historical]
        )

        # Determine overall sentiment signal
        sentiment_signal = self._determine_signal(current, ics_trend)

        # Generate analysis summary
        summary = self._generate_summary(
            current, ics_trend, ice_trend, icc_trend, sentiment_signal
        )

        return SentimentAnalysis(
            current=current,
            historical=historical,
            ics_trend=ics_trend,
            ics_yoy_change=ics_yoy,
            ics_mom_change=ics_mom,
            ice_trend=ice_trend,
            ice_yoy_change=ice_yoy,
            icc_trend=icc_trend,
            icc_yoy_change=icc_yoy,
            sentiment_signal=sentiment_signal,
            analysis_summary=summary,
        )

    def _generate_historical_data(self, months: int) -> list[SentimentData]:
        """Generate historical sentiment data."""
        data = []

        # Simulate realistic sentiment trajectory
        # Base values with some cyclical patterns
        base_ics = 68.0  # Recent sentiment levels
        base_ice = 65.0
        base_icc = 75.0

        for i in range(months):
            date = (datetime.now() - timedelta(days=30 * (months - i))).strftime("%Y-%m")

            # Add cyclical and trend components
            cycle = 3 * (1 + (i % 6 - 3) / 3)  # Cyclical component
            trend = i * 0.2  # Slight upward trend

            ics = round(base_ics + cycle + trend + (i % 2), 1)
            ice = round(base_ice + cycle * 0.9 + trend * 0.8, 1)
            icc = round(base_icc + cycle * 1.1 + trend * 0.5, 1)

            data.append(SentimentData(
                date=date,
                ics=min(100, max(50, ics)),
                ice=min(100, max(45, ice)),
                icc=min(110, max(55, icc)),
            ))

        return data

    def _calculate_trends(self, values: list[float]) -> tuple[str, float, float]:
        """Calculate trend and percentage changes."""
        if len(values) < 2:
            return "STABLE", 0.0, 0.0

        current = values[-1]
        month_ago = values[-2] if len(values) >= 2 else current
        year_ago = values[-12] if len(values) >= 12 else values[0]

        # Calculate percentage changes
        mom_change = ((current - month_ago) / month_ago) * 100 if month_ago != 0 else 0
        yoy_change = ((current - year_ago) / year_ago) * 100 if year_ago != 0 else 0

        # Determine trend based on 3-month moving average
        if len(values) >= 6:
            recent_avg = sum(values[-3:]) / 3
            earlier_avg = sum(values[-6:-3]) / 3

            if recent_avg > earlier_avg * 1.02:
                trend = "IMPROVING"
            elif recent_avg < earlier_avg * 0.98:
                trend = "DECLINING"
            else:
                trend = "STABLE"
        else:
            trend = "STABLE"

        return trend, round(yoy_change, 1), round(mom_change, 1)

    def _determine_signal(self, current: SentimentData, ics_trend: str) -> str:
        """Determine overall sentiment signal."""
        # Compare to historical averages
        ics_vs_avg = current.ics / self.HISTORICAL_AVERAGE_ICS
        ice_vs_avg = current.ice / self.HISTORICAL_AVERAGE_ICE

        # Weight current level and trend
        if ics_vs_avg > 1.05 and ics_trend == "IMPROVING":
            return "OPTIMISTIC"
        elif ics_vs_avg < 0.85 or (ics_vs_avg < 0.95 and ics_trend == "DECLINING"):
            return "PESSIMISTIC"
        elif ics_trend == "IMPROVING":
            return "CAUTIOUSLY_OPTIMISTIC"
        elif ics_trend == "DECLINING":
            return "CAUTIOUSLY_PESSIMISTIC"
        else:
            return "NEUTRAL"

    def _generate_summary(
        self,
        current: SentimentData,
        ics_trend: str,
        ice_trend: str,
        icc_trend: str,
        signal: str,
    ) -> str:
        """Generate analysis summary."""
        summary_parts = []

        # Current level assessment
        if current.ics >= 80:
            level_desc = "elevated"
        elif current.ics >= 70:
            level_desc = "moderate"
        else:
            level_desc = "subdued"

        summary_parts.append(
            f"Consumer sentiment is at {level_desc} levels (ICS: {current.ics})"
        )

        # Trend assessment
        trend_map = {
            "IMPROVING": "improving",
            "DECLINING": "weakening",
            "STABLE": "stable",
        }
        summary_parts.append(f"The trend is {trend_map.get(ics_trend, 'mixed')}")

        # Expectations vs conditions
        if current.ice > current.icc:
            summary_parts.append(
                "Consumers are more optimistic about the future than current conditions"
            )
        elif current.icc > current.ice:
            summary_parts.append(
                "Current conditions rated higher than future expectations"
            )

        # Signal interpretation
        signal_interpretations = {
            "OPTIMISTIC": "This suggests favorable conditions for consumer spending.",
            "PESSIMISTIC": "This suggests potential headwinds for consumer spending.",
            "CAUTIOUSLY_OPTIMISTIC": "Consumers show cautious optimism, supporting moderate spending.",
            "CAUTIOUSLY_PESSIMISTIC": "Consumers show caution, potentially limiting discretionary spending.",
            "NEUTRAL": "Mixed signals suggest stable but not accelerating consumer activity.",
        }
        summary_parts.append(signal_interpretations.get(signal, ""))

        return " ".join(summary_parts)

    async def compare_to_period(
        self,
        comparison_date: str,
    ) -> dict:
        """
        Compare current sentiment to a specific historical period.

        Args:
            comparison_date: Date to compare to (YYYY-MM format)

        Returns:
            Dictionary with comparison analysis
        """
        current_data = await self.get_sentiment(months_back=36)
        current = current_data.current

        # Find comparison period in historical data
        comparison = None
        for data in current_data.historical:
            if data.date == comparison_date:
                comparison = data
                break

        if not comparison:
            # Default to earliest available
            comparison = current_data.historical[0]

        return {
            "current": {
                "date": current.date,
                "ics": current.ics,
                "ice": current.ice,
                "icc": current.icc,
            },
            "comparison": {
                "date": comparison.date,
                "ics": comparison.ics,
                "ice": comparison.ice,
                "icc": comparison.icc,
            },
            "changes": {
                "ics_change": round(current.ics - comparison.ics, 1),
                "ics_pct_change": round(((current.ics - comparison.ics) / comparison.ics) * 100, 1),
                "ice_change": round(current.ice - comparison.ice, 1),
                "icc_change": round(current.icc - comparison.icc, 1),
            },
        }

    def to_dict(self, result: SentimentAnalysis) -> dict:
        """Convert result to dictionary for JSON serialization."""
        return {
            "current": {
                "date": result.current.date,
                "ics": result.current.ics,
                "ice": result.current.ice,
                "icc": result.current.icc,
            },
            "trends": {
                "ics": {
                    "trend": result.ics_trend,
                    "yoy_change": result.ics_yoy_change,
                    "mom_change": result.ics_mom_change,
                },
                "ice": {
                    "trend": result.ice_trend,
                    "yoy_change": result.ice_yoy_change,
                },
                "icc": {
                    "trend": result.icc_trend,
                    "yoy_change": result.icc_yoy_change,
                },
            },
            "signal": result.sentiment_signal,
            "summary": result.analysis_summary,
            "historical_data_points": len(result.historical),
        }
