"""
FRED API Tool

Provides access to Federal Reserve Economic Data (FRED) for:
- GDP, inflation, unemployment data
- Consumer spending indicators
- Retail sales trends
- Interest rates and monetary policy
"""

import os
import asyncio
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field
from loguru import logger

try:
    from fredapi import Fred
    FRED_AVAILABLE = True
except ImportError:
    FRED_AVAILABLE = False
    logger.warning("fredapi not installed. Using mock data.")


@dataclass
class EconomicSeries:
    """Represents a single economic data series."""

    series_id: str
    title: str
    units: str
    frequency: str
    data: list[dict]  # List of {date, value}
    latest_value: float
    latest_date: str
    percent_change_yoy: Optional[float]
    percent_change_mom: Optional[float]
    trend: str  # INCREASING, DECREASING, STABLE


@dataclass
class FREDResult:
    """Complete result from FRED API queries."""

    series: list[EconomicSeries]
    query_date: str
    economic_summary: str
    signals: dict[str, str]  # signal name -> POSITIVE/NEGATIVE/NEUTRAL


# Common FRED series for marketing/retail analysis
COMMON_SERIES = {
    "GDPC1": {"title": "Real GDP", "units": "Billions of 2017 Dollars"},
    "UNRATE": {"title": "Unemployment Rate", "units": "Percent"},
    "CPIAUCSL": {"title": "Consumer Price Index", "units": "Index 1982-84=100"},
    "UMCSENT": {"title": "Consumer Sentiment", "units": "Index 1966:Q1=100"},
    "RSAFS": {"title": "Retail Sales", "units": "Millions of Dollars"},
    "PCE": {"title": "Personal Consumption Expenditures", "units": "Billions of Dollars"},
    "FEDFUNDS": {"title": "Federal Funds Rate", "units": "Percent"},
    "HOUST": {"title": "Housing Starts", "units": "Thousands of Units"},
    "TOTALSL": {"title": "Consumer Credit", "units": "Billions of Dollars"},
    "DSPIC96": {"title": "Real Disposable Personal Income", "units": "Billions of 2017 Dollars"},
    "ECOMPCTNSA": {"title": "E-Commerce Retail Sales", "units": "Millions of Dollars"},
    "PSAVERT": {"title": "Personal Saving Rate", "units": "Percent"},
}


class FREDAPITool:
    """
    Tool for fetching economic data from FRED.

    Provides access to key economic indicators for
    macroeconomic analysis and consumer behavior insights.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the FRED API tool.

        Args:
            api_key: FRED API key. If not provided,
                    will attempt to read from FRED_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("FRED_API_KEY", "")
        self._fred = None

        if FRED_AVAILABLE and self.api_key:
            try:
                self._fred = Fred(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Could not initialize FRED: {e}")

    async def fetch_data(
        self,
        series_ids: list[str],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        frequency: str = "monthly",
    ) -> FREDResult:
        """
        Fetch economic data from FRED.

        Args:
            series_ids: List of FRED series IDs (e.g., ['GDPC1', 'UNRATE'])
            start_date: Start date (YYYY-MM-DD), defaults to 2 years ago
            end_date: End date (YYYY-MM-DD), defaults to today
            frequency: Data frequency (daily, weekly, monthly, quarterly)

        Returns:
            FREDResult containing time series data for each indicator

        Common Series IDs:
            GDPC1 - Real GDP
            UNRATE - Unemployment Rate
            CPIAUCSL - Consumer Price Index
            UMCSENT - Consumer Sentiment
            RSAFS - Retail Sales
            PCE - Personal Consumption Expenditures
            FEDFUNDS - Federal Funds Rate
        """
        # Set default dates
        if not end_date:
            end_date = datetime.now().strftime("%Y-%m-%d")
        if not start_date:
            start_date = (datetime.now() - timedelta(days=730)).strftime("%Y-%m-%d")

        if not FRED_AVAILABLE or not self._fred:
            return self._get_mock_data(series_ids, start_date, end_date)

        series_list = []
        signals = {}

        for series_id in series_ids:
            try:
                # Fetch series data
                data = self._fred.get_series(
                    series_id,
                    observation_start=start_date,
                    observation_end=end_date,
                )

                # Get series info
                info = self._fred.get_series_info(series_id)

                # Process the data
                series = self._process_series(series_id, data, info)
                series_list.append(series)

                # Generate signal
                signal = self._generate_signal(series_id, series)
                signals[series_id] = signal

            except Exception as e:
                logger.error(f"Error fetching {series_id}: {e}")
                # Use mock data for this series
                mock_series = self._get_mock_series(series_id, start_date, end_date)
                series_list.append(mock_series)
                signals[series_id] = "NEUTRAL"

        # Generate economic summary
        summary = self._generate_summary(series_list, signals)

        return FREDResult(
            series=series_list,
            query_date=datetime.now().isoformat(),
            economic_summary=summary,
            signals=signals,
        )

    def _process_series(self, series_id: str, data, info) -> EconomicSeries:
        """Process raw FRED data into structured format."""
        # Convert to list of dicts
        data_points = [
            {"date": str(idx.date()), "value": float(val)}
            for idx, val in data.items()
            if not pd_isna(val)
        ]

        if not data_points:
            return self._get_mock_series(series_id, "", "")

        # Get latest values
        latest = data_points[-1]
        latest_value = latest["value"]
        latest_date = latest["date"]

        # Calculate changes
        yoy_change = None
        mom_change = None

        if len(data_points) >= 12:
            yoy_val = data_points[-12]["value"]
            if yoy_val != 0:
                yoy_change = ((latest_value - yoy_val) / abs(yoy_val)) * 100

        if len(data_points) >= 2:
            mom_val = data_points[-2]["value"]
            if mom_val != 0:
                mom_change = ((latest_value - mom_val) / abs(mom_val)) * 100

        # Determine trend
        if len(data_points) >= 3:
            recent = [p["value"] for p in data_points[-3:]]
            if recent[-1] > recent[0] * 1.01:
                trend = "INCREASING"
            elif recent[-1] < recent[0] * 0.99:
                trend = "DECREASING"
            else:
                trend = "STABLE"
        else:
            trend = "STABLE"

        return EconomicSeries(
            series_id=series_id,
            title=info.get("title", COMMON_SERIES.get(series_id, {}).get("title", series_id)),
            units=info.get("units", COMMON_SERIES.get(series_id, {}).get("units", "")),
            frequency=info.get("frequency", "Monthly"),
            data=data_points[-24:],  # Last 24 periods
            latest_value=round(latest_value, 2),
            latest_date=latest_date,
            percent_change_yoy=round(yoy_change, 2) if yoy_change else None,
            percent_change_mom=round(mom_change, 2) if mom_change else None,
            trend=trend,
        )

    def _generate_signal(self, series_id: str, series: EconomicSeries) -> str:
        """Generate economic signal based on series data."""
        # Define what's positive/negative for each series
        positive_when_rising = ["GDPC1", "UMCSENT", "RSAFS", "PCE", "DSPIC96", "ECOMPCTNSA"]
        positive_when_falling = ["UNRATE", "CPIAUCSL", "FEDFUNDS"]

        if series_id in positive_when_rising:
            if series.trend == "INCREASING":
                return "POSITIVE"
            elif series.trend == "DECREASING":
                return "NEGATIVE"
        elif series_id in positive_when_falling:
            if series.trend == "DECREASING":
                return "POSITIVE"
            elif series.trend == "INCREASING":
                return "NEGATIVE"

        return "NEUTRAL"

    def _generate_summary(
        self,
        series_list: list[EconomicSeries],
        signals: dict[str, str]
    ) -> str:
        """Generate overall economic summary."""
        positive_count = sum(1 for s in signals.values() if s == "POSITIVE")
        negative_count = sum(1 for s in signals.values() if s == "NEGATIVE")

        if positive_count > negative_count:
            overall = "FAVORABLE"
        elif negative_count > positive_count:
            overall = "UNFAVORABLE"
        else:
            overall = "MIXED"

        # Build summary text
        summaries = []
        for series in series_list:
            if series.percent_change_yoy is not None:
                direction = "up" if series.percent_change_yoy > 0 else "down"
                summaries.append(
                    f"{series.title} is {direction} {abs(series.percent_change_yoy):.1f}% YoY"
                )

        summary_text = f"Economic conditions are {overall}. "
        summary_text += "; ".join(summaries[:3]) + "."

        return summary_text

    def _get_mock_series(
        self,
        series_id: str,
        start_date: str,
        end_date: str
    ) -> EconomicSeries:
        """Generate mock series data."""
        info = COMMON_SERIES.get(series_id, {"title": series_id, "units": "Index"})

        # Generate mock data points
        data_points = []
        base_values = {
            "GDPC1": 22000,
            "UNRATE": 3.8,
            "CPIAUCSL": 310,
            "UMCSENT": 68,
            "RSAFS": 700000,
            "PCE": 18000,
            "FEDFUNDS": 5.25,
            "HOUST": 1400,
            "TOTALSL": 5000,
            "DSPIC96": 17000,
            "ECOMPCTNSA": 250000,
            "PSAVERT": 4.5,
        }
        base = base_values.get(series_id, 100)

        for i in range(24):
            date = (datetime.now() - timedelta(days=30 * (24 - i))).strftime("%Y-%m-%d")
            # Add some realistic variation
            variation = 1 + ((i / 24) * 0.05) + (0.01 * (i % 3))
            value = round(base * variation, 2)
            data_points.append({"date": date, "value": value})

        latest = data_points[-1]
        yoy_val = data_points[-12]["value"]
        mom_val = data_points[-2]["value"]

        return EconomicSeries(
            series_id=series_id,
            title=info["title"],
            units=info["units"],
            frequency="Monthly",
            data=data_points,
            latest_value=latest["value"],
            latest_date=latest["date"],
            percent_change_yoy=round(((latest["value"] - yoy_val) / yoy_val) * 100, 2),
            percent_change_mom=round(((latest["value"] - mom_val) / mom_val) * 100, 2),
            trend="STABLE",
        )

    def _get_mock_data(
        self,
        series_ids: list[str],
        start_date: str,
        end_date: str
    ) -> FREDResult:
        """Generate complete mock result."""
        series_list = [
            self._get_mock_series(sid, start_date, end_date)
            for sid in series_ids
        ]

        signals = {
            sid: self._generate_signal(sid, series)
            for sid, series in zip(series_ids, series_list)
        }

        return FREDResult(
            series=series_list,
            query_date=datetime.now().isoformat(),
            economic_summary=self._generate_summary(series_list, signals),
            signals=signals,
        )

    def to_dict(self, result: FREDResult) -> dict:
        """Convert result to dictionary for JSON serialization."""
        return {
            "query_date": result.query_date,
            "economic_summary": result.economic_summary,
            "signals": result.signals,
            "series": [
                {
                    "id": s.series_id,
                    "title": s.title,
                    "units": s.units,
                    "latest_value": s.latest_value,
                    "latest_date": s.latest_date,
                    "yoy_change": s.percent_change_yoy,
                    "mom_change": s.percent_change_mom,
                    "trend": s.trend,
                    "data_points": len(s.data),
                }
                for s in result.series
            ],
        }


def pd_isna(val) -> bool:
    """Check if value is NaN without requiring pandas."""
    try:
        import pandas as pd
        return pd.isna(val)
    except ImportError:
        import math
        return val is None or (isinstance(val, float) and math.isnan(val))
