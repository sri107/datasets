"""
Analytics Data Loader

Loads and processes website analytics data from:
- Google Analytics sample data
- Adobe Analytics data
- Kaggle datasets
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, field
from loguru import logger

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False
    logger.warning("pandas not installed. Using mock data.")


@dataclass
class SessionMetrics:
    """Website session metrics."""

    sessions: int
    users: int
    new_users: int
    pageviews: int
    pages_per_session: float
    avg_session_duration: float
    bounce_rate: float


@dataclass
class ConversionMetrics:
    """Conversion and revenue metrics."""

    transactions: int
    revenue: float
    conversion_rate: float
    avg_order_value: float
    revenue_per_session: float


@dataclass
class ChannelPerformance:
    """Performance by marketing channel."""

    channel: str
    sessions: int
    users: int
    conversions: int
    revenue: float
    conversion_rate: float
    aov: float


@dataclass
class ProductPerformance:
    """Product-level performance."""

    product_id: str
    product_name: str
    product_category: str
    views: int
    cart_adds: int
    purchases: int
    revenue: float
    cart_rate: float
    purchase_rate: float


@dataclass
class AnalyticsData:
    """Complete analytics data result."""

    date_range: str
    session_metrics: SessionMetrics
    conversion_metrics: ConversionMetrics
    channel_performance: list[ChannelPerformance]
    top_products: list[ProductPerformance]
    top_landing_pages: list[dict]
    device_breakdown: dict[str, dict]
    trend_data: list[dict]


class AnalyticsDataLoader:
    """
    Loader for website analytics data.

    Supports loading from CSV files or generating sample data
    for demonstration purposes.
    """

    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize the analytics data loader.

        Args:
            data_path: Path to analytics data file (CSV)
        """
        self.data_path = data_path
        self._data = None

        if data_path and Path(data_path).exists() and PANDAS_AVAILABLE:
            try:
                self._data = pd.read_csv(data_path)
                logger.info(f"Loaded analytics data from {data_path}")
            except Exception as e:
                logger.error(f"Error loading data: {e}")

    def load_data(
        self,
        date_range: str = "last_30_days",
        segment: Optional[str] = None,
    ) -> AnalyticsData:
        """
        Load analytics data for a date range.

        Args:
            date_range: Date range (last_7_days, last_30_days, last_90_days)
            segment: Optional segment to apply (new_users, returning_users, etc.)

        Returns:
            AnalyticsData with comprehensive metrics
        """
        # Parse date range
        days = self._parse_date_range(date_range)

        if self._data is not None and PANDAS_AVAILABLE:
            return self._load_from_dataframe(days, segment)
        else:
            return self._generate_sample_data(days, segment)

    def _parse_date_range(self, date_range: str) -> int:
        """Parse date range string to number of days."""
        range_map = {
            "last_7_days": 7,
            "last_14_days": 14,
            "last_30_days": 30,
            "last_90_days": 90,
            "last_365_days": 365,
        }
        return range_map.get(date_range, 30)

    def _load_from_dataframe(
        self,
        days: int,
        segment: Optional[str]
    ) -> AnalyticsData:
        """Load data from pandas DataFrame."""
        # Apply date filter if date column exists
        df = self._data.copy()

        if "date" in df.columns:
            cutoff = datetime.now() - timedelta(days=days)
            df["date"] = pd.to_datetime(df["date"])
            df = df[df["date"] >= cutoff]

        # Calculate metrics
        session_metrics = SessionMetrics(
            sessions=int(df.get("sessions", df.shape[0]).sum()) if "sessions" in df.columns else df.shape[0],
            users=int(df.get("users", df.shape[0]).sum()) if "users" in df.columns else df.shape[0],
            new_users=int(df.get("new_users", 0).sum()) if "new_users" in df.columns else 0,
            pageviews=int(df.get("pageviews", 0).sum()) if "pageviews" in df.columns else 0,
            pages_per_session=float(df.get("pages_per_session", 0).mean()) if "pages_per_session" in df.columns else 0,
            avg_session_duration=float(df.get("session_duration", 0).mean()) if "session_duration" in df.columns else 0,
            bounce_rate=float(df.get("bounce_rate", 0).mean()) if "bounce_rate" in df.columns else 0,
        )

        conversion_metrics = ConversionMetrics(
            transactions=int(df.get("transactions", 0).sum()) if "transactions" in df.columns else 0,
            revenue=float(df.get("revenue", 0).sum()) if "revenue" in df.columns else 0,
            conversion_rate=0,
            avg_order_value=0,
            revenue_per_session=0,
        )

        # Calculate derived metrics
        if session_metrics.sessions > 0:
            conversion_metrics.conversion_rate = (conversion_metrics.transactions / session_metrics.sessions) * 100
            conversion_metrics.revenue_per_session = conversion_metrics.revenue / session_metrics.sessions
        if conversion_metrics.transactions > 0:
            conversion_metrics.avg_order_value = conversion_metrics.revenue / conversion_metrics.transactions

        # Generate other components
        channel_performance = self._get_channel_performance(df)
        top_products = self._get_top_products(df)
        trend_data = self._get_trend_data(df, days)

        return AnalyticsData(
            date_range=f"Last {days} days",
            session_metrics=session_metrics,
            conversion_metrics=conversion_metrics,
            channel_performance=channel_performance,
            top_products=top_products,
            top_landing_pages=self._get_sample_landing_pages(),
            device_breakdown=self._get_sample_device_breakdown(),
            trend_data=trend_data,
        )

    def _generate_sample_data(
        self,
        days: int,
        segment: Optional[str]
    ) -> AnalyticsData:
        """Generate sample analytics data."""
        # Scale metrics based on days
        scale = days / 30

        session_metrics = SessionMetrics(
            sessions=int(150000 * scale),
            users=int(120000 * scale),
            new_users=int(80000 * scale),
            pageviews=int(450000 * scale),
            pages_per_session=3.0,
            avg_session_duration=180.5,
            bounce_rate=42.3,
        )

        transactions = int(4500 * scale)
        revenue = transactions * 85.50

        conversion_metrics = ConversionMetrics(
            transactions=transactions,
            revenue=revenue,
            conversion_rate=round((transactions / session_metrics.sessions) * 100, 2),
            avg_order_value=85.50,
            revenue_per_session=round(revenue / session_metrics.sessions, 2),
        )

        channel_performance = [
            ChannelPerformance(
                channel="Organic Search",
                sessions=int(45000 * scale),
                users=int(38000 * scale),
                conversions=int(1350 * scale),
                revenue=115425.0 * scale,
                conversion_rate=3.0,
                aov=85.50,
            ),
            ChannelPerformance(
                channel="Paid Search",
                sessions=int(35000 * scale),
                users=int(30000 * scale),
                conversions=int(1225 * scale),
                revenue=104737.50 * scale,
                conversion_rate=3.5,
                aov=85.50,
            ),
            ChannelPerformance(
                channel="Social",
                sessions=int(30000 * scale),
                users=int(25000 * scale),
                conversions=int(750 * scale),
                revenue=64125.0 * scale,
                conversion_rate=2.5,
                aov=85.50,
            ),
            ChannelPerformance(
                channel="Direct",
                sessions=int(25000 * scale),
                users=int(18000 * scale),
                conversions=int(875 * scale),
                revenue=74812.50 * scale,
                conversion_rate=3.5,
                aov=85.50,
            ),
            ChannelPerformance(
                channel="Email",
                sessions=int(15000 * scale),
                users=int(9000 * scale),
                conversions=int(300 * scale),
                revenue=25650.0 * scale,
                conversion_rate=2.0,
                aov=85.50,
            ),
        ]

        top_products = [
            ProductPerformance(
                product_id=f"SKU{1000 + i}",
                product_name=f"Product {chr(65 + i)}",
                product_category="Category " + ["Electronics", "Apparel", "Home", "Beauty", "Sports"][i],
                views=int((5000 - i * 500) * scale),
                cart_adds=int((800 - i * 100) * scale),
                purchases=int((200 - i * 25) * scale),
                revenue=(200 - i * 25) * 85.50 * scale,
                cart_rate=round(((800 - i * 100) / (5000 - i * 500)) * 100, 1),
                purchase_rate=round(((200 - i * 25) / (800 - i * 100)) * 100, 1),
            )
            for i in range(5)
        ]

        # Generate trend data
        trend_data = []
        for i in range(min(days, 30)):
            date = (datetime.now() - timedelta(days=days - i)).strftime("%Y-%m-%d")
            daily_sessions = int(5000 + (i % 7) * 500)  # Weekly pattern
            daily_revenue = daily_sessions * 0.03 * 85.50
            trend_data.append({
                "date": date,
                "sessions": daily_sessions,
                "transactions": int(daily_sessions * 0.03),
                "revenue": round(daily_revenue, 2),
            })

        return AnalyticsData(
            date_range=f"Last {days} days",
            session_metrics=session_metrics,
            conversion_metrics=conversion_metrics,
            channel_performance=channel_performance,
            top_products=top_products,
            top_landing_pages=self._get_sample_landing_pages(),
            device_breakdown=self._get_sample_device_breakdown(),
            trend_data=trend_data,
        )

    def _get_channel_performance(self, df) -> list[ChannelPerformance]:
        """Extract channel performance from dataframe."""
        if "channel" not in df.columns:
            return []

        channels = []
        for channel in df["channel"].unique():
            channel_df = df[df["channel"] == channel]
            sessions = int(channel_df.get("sessions", channel_df.shape[0]).sum())
            conversions = int(channel_df.get("transactions", 0).sum())
            revenue = float(channel_df.get("revenue", 0).sum())

            channels.append(ChannelPerformance(
                channel=channel,
                sessions=sessions,
                users=int(sessions * 0.85),
                conversions=conversions,
                revenue=revenue,
                conversion_rate=round((conversions / sessions) * 100, 2) if sessions > 0 else 0,
                aov=round(revenue / conversions, 2) if conversions > 0 else 0,
            ))

        return sorted(channels, key=lambda x: x.revenue, reverse=True)

    def _get_top_products(self, df) -> list[ProductPerformance]:
        """Extract top products from dataframe."""
        # Return sample data if product columns not available
        return []

    def _get_trend_data(self, df, days: int) -> list[dict]:
        """Extract trend data from dataframe."""
        if "date" not in df.columns:
            return []

        df["date"] = pd.to_datetime(df["date"])
        daily = df.groupby(df["date"].dt.date).agg({
            "sessions": "sum" if "sessions" in df.columns else "count",
            "transactions": "sum" if "transactions" in df.columns else lambda x: 0,
            "revenue": "sum" if "revenue" in df.columns else lambda x: 0,
        }).reset_index()

        return [
            {
                "date": str(row["date"]),
                "sessions": int(row["sessions"]),
                "transactions": int(row["transactions"]),
                "revenue": float(row["revenue"]),
            }
            for _, row in daily.iterrows()
        ]

    def _get_sample_landing_pages(self) -> list[dict]:
        """Get sample landing page data."""
        return [
            {"page": "/", "sessions": 45000, "bounce_rate": 38.5, "conversion_rate": 2.8},
            {"page": "/products", "sessions": 32000, "bounce_rate": 42.1, "conversion_rate": 3.2},
            {"page": "/sale", "sessions": 28000, "bounce_rate": 35.2, "conversion_rate": 4.5},
            {"page": "/category/electronics", "sessions": 22000, "bounce_rate": 40.8, "conversion_rate": 3.1},
            {"page": "/new-arrivals", "sessions": 18000, "bounce_rate": 44.2, "conversion_rate": 2.6},
        ]

    def _get_sample_device_breakdown(self) -> dict[str, dict]:
        """Get sample device breakdown."""
        return {
            "mobile": {"sessions_pct": 58.2, "conversion_rate": 2.4, "aov": 72.50},
            "desktop": {"sessions_pct": 35.6, "conversion_rate": 4.1, "aov": 98.75},
            "tablet": {"sessions_pct": 6.2, "conversion_rate": 3.2, "aov": 85.25},
        }

    def to_dict(self, data: AnalyticsData) -> dict:
        """Convert data to dictionary for JSON serialization."""
        return {
            "date_range": data.date_range,
            "session_metrics": {
                "sessions": data.session_metrics.sessions,
                "users": data.session_metrics.users,
                "new_users": data.session_metrics.new_users,
                "pageviews": data.session_metrics.pageviews,
                "pages_per_session": data.session_metrics.pages_per_session,
                "avg_session_duration": data.session_metrics.avg_session_duration,
                "bounce_rate": data.session_metrics.bounce_rate,
            },
            "conversion_metrics": {
                "transactions": data.conversion_metrics.transactions,
                "revenue": data.conversion_metrics.revenue,
                "conversion_rate": data.conversion_metrics.conversion_rate,
                "avg_order_value": data.conversion_metrics.avg_order_value,
                "revenue_per_session": data.conversion_metrics.revenue_per_session,
            },
            "channel_performance": [
                {
                    "channel": c.channel,
                    "sessions": c.sessions,
                    "conversions": c.conversions,
                    "revenue": c.revenue,
                    "cvr": c.conversion_rate,
                }
                for c in data.channel_performance
            ],
            "top_products": [
                {
                    "id": p.product_id,
                    "name": p.product_name,
                    "category": p.product_category,
                    "revenue": p.revenue,
                    "purchases": p.purchases,
                }
                for p in data.top_products
            ],
            "device_breakdown": data.device_breakdown,
            "trend_data_points": len(data.trend_data),
        }
