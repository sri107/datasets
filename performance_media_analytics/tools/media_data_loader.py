"""
Media Data Loader

Loads and processes paid media data from:
- Facebook/Meta Ads sample data
- Google Ads/SA360 sample data
- Kaggle datasets
"""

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
class CampaignMetrics:
    """Campaign-level metrics."""

    campaign_id: str
    campaign_name: str
    campaign_type: str
    platform: str
    impressions: int
    clicks: int
    cost: float
    conversions: int
    conversion_value: float
    ctr: float
    cpc: float
    cpm: float
    cvr: float
    cpa: float
    roas: float


@dataclass
class CreativeMetrics:
    """Creative-level metrics."""

    creative_id: str
    creative_name: str
    creative_type: str
    headline: str
    impressions: int
    clicks: int
    cost: float
    conversions: int
    ctr: float
    cpa: float
    video_views: Optional[int] = None
    thruplay_rate: Optional[float] = None


@dataclass
class KeywordMetrics:
    """Keyword-level metrics for search campaigns."""

    keyword: str
    match_type: str
    quality_score: Optional[int]
    impressions: int
    impression_share: float
    clicks: int
    cost: float
    conversions: int
    ctr: float
    cpc: float
    cpa: float


@dataclass
class AudienceMetrics:
    """Audience segment metrics."""

    audience_name: str
    audience_type: str
    impressions: int
    clicks: int
    cost: float
    conversions: int
    ctr: float
    cpa: float


@dataclass
class MediaData:
    """Complete media performance data."""

    date_range: str
    platform: str
    total_impressions: int
    total_clicks: int
    total_cost: float
    total_conversions: int
    total_revenue: float
    overall_ctr: float
    overall_cpc: float
    overall_cpm: float
    overall_cpa: float
    overall_roas: float
    campaigns: list[CampaignMetrics]
    creatives: list[CreativeMetrics]
    keywords: list[KeywordMetrics]
    audiences: list[AudienceMetrics]
    trend_data: list[dict]


class MediaDataLoader:
    """
    Loader for paid media performance data.

    Supports loading from CSV files or generating sample data
    for demonstration purposes.
    """

    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize the media data loader.

        Args:
            data_path: Path to media data file (CSV)
        """
        self.data_path = data_path
        self._data = None

        if data_path and Path(data_path).exists() and PANDAS_AVAILABLE:
            try:
                self._data = pd.read_csv(data_path)
                logger.info(f"Loaded media data from {data_path}")
            except Exception as e:
                logger.error(f"Error loading data: {e}")

    def load_data(
        self,
        platform: str = "all",
        campaign_type: Optional[str] = None,
        date_range: str = "last_30_days",
    ) -> MediaData:
        """
        Load media performance data.

        Args:
            platform: Platform filter (all, facebook, google)
            campaign_type: Campaign type filter (brand, nonbrand, pla, social)
            date_range: Date range (last_7_days, last_30_days, last_90_days)

        Returns:
            MediaData with comprehensive metrics
        """
        days = self._parse_date_range(date_range)

        if self._data is not None and PANDAS_AVAILABLE:
            return self._load_from_dataframe(platform, campaign_type, days)
        else:
            return self._generate_sample_data(platform, campaign_type, days)

    def _parse_date_range(self, date_range: str) -> int:
        """Parse date range string to number of days."""
        range_map = {
            "last_7_days": 7,
            "last_14_days": 14,
            "last_30_days": 30,
            "last_90_days": 90,
        }
        return range_map.get(date_range, 30)

    def _load_from_dataframe(
        self,
        platform: str,
        campaign_type: Optional[str],
        days: int
    ) -> MediaData:
        """Load data from pandas DataFrame."""
        df = self._data.copy()

        # Apply filters
        if platform != "all" and "platform" in df.columns:
            df = df[df["platform"].str.lower() == platform.lower()]

        if campaign_type and "campaign_type" in df.columns:
            df = df[df["campaign_type"].str.lower() == campaign_type.lower()]

        # Calculate totals
        total_impressions = int(df.get("impressions", 0).sum())
        total_clicks = int(df.get("clicks", 0).sum())
        total_cost = float(df.get("cost", 0).sum())
        total_conversions = int(df.get("conversions", 0).sum())
        total_revenue = float(df.get("conversion_value", df.get("revenue", 0)).sum())

        # Calculate derived metrics
        overall_ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0
        overall_cpc = (total_cost / total_clicks) if total_clicks > 0 else 0
        overall_cpm = (total_cost / total_impressions * 1000) if total_impressions > 0 else 0
        overall_cpa = (total_cost / total_conversions) if total_conversions > 0 else 0
        overall_roas = (total_revenue / total_cost) if total_cost > 0 else 0

        return MediaData(
            date_range=f"Last {days} days",
            platform=platform,
            total_impressions=total_impressions,
            total_clicks=total_clicks,
            total_cost=round(total_cost, 2),
            total_conversions=total_conversions,
            total_revenue=round(total_revenue, 2),
            overall_ctr=round(overall_ctr, 2),
            overall_cpc=round(overall_cpc, 2),
            overall_cpm=round(overall_cpm, 2),
            overall_cpa=round(overall_cpa, 2),
            overall_roas=round(overall_roas, 2),
            campaigns=self._get_campaigns(df),
            creatives=self._get_creatives(df),
            keywords=self._get_keywords(df),
            audiences=self._get_audiences(df),
            trend_data=self._get_trend_data(df, days),
        )

    def _generate_sample_data(
        self,
        platform: str,
        campaign_type: Optional[str],
        days: int
    ) -> MediaData:
        """Generate sample media data."""
        scale = days / 30

        # Base metrics
        total_impressions = int(5000000 * scale)
        total_clicks = int(150000 * scale)
        total_cost = 75000.0 * scale
        total_conversions = int(4500 * scale)
        total_revenue = total_conversions * 85.50

        campaigns = [
            CampaignMetrics(
                campaign_id="camp_001",
                campaign_name="Brand Search - Core",
                campaign_type="brand",
                platform="google",
                impressions=int(500000 * scale),
                clicks=int(50000 * scale),
                cost=15000.0 * scale,
                conversions=int(1500 * scale),
                conversion_value=1500 * 85.50 * scale,
                ctr=10.0,
                cpc=0.30,
                cpm=30.0,
                cvr=3.0,
                cpa=10.0,
                roas=8.55,
            ),
            CampaignMetrics(
                campaign_id="camp_002",
                campaign_name="Non-Brand Search - Generic",
                campaign_type="nonbrand",
                platform="google",
                impressions=int(1500000 * scale),
                clicks=int(45000 * scale),
                cost=25000.0 * scale,
                conversions=int(1125 * scale),
                conversion_value=1125 * 85.50 * scale,
                ctr=3.0,
                cpc=0.56,
                cpm=16.67,
                cvr=2.5,
                cpa=22.22,
                roas=3.85,
            ),
            CampaignMetrics(
                campaign_id="camp_003",
                campaign_name="Shopping - All Products",
                campaign_type="pla",
                platform="google",
                impressions=int(800000 * scale),
                clicks=int(24000 * scale),
                cost=12000.0 * scale,
                conversions=int(720 * scale),
                conversion_value=720 * 85.50 * scale,
                ctr=3.0,
                cpc=0.50,
                cpm=15.0,
                cvr=3.0,
                cpa=16.67,
                roas=5.13,
            ),
            CampaignMetrics(
                campaign_id="camp_004",
                campaign_name="Facebook - Prospecting",
                campaign_type="social",
                platform="facebook",
                impressions=int(1500000 * scale),
                clicks=int(22500 * scale),
                cost=15000.0 * scale,
                conversions=int(750 * scale),
                conversion_value=750 * 85.50 * scale,
                ctr=1.5,
                cpc=0.67,
                cpm=10.0,
                cvr=3.33,
                cpa=20.0,
                roas=4.28,
            ),
            CampaignMetrics(
                campaign_id="camp_005",
                campaign_name="Facebook - Retargeting",
                campaign_type="social",
                platform="facebook",
                impressions=int(700000 * scale),
                clicks=int(8500 * scale),
                cost=8000.0 * scale,
                conversions=int(405 * scale),
                conversion_value=405 * 85.50 * scale,
                ctr=1.21,
                cpc=0.94,
                cpm=11.43,
                cvr=4.76,
                cpa=19.75,
                roas=4.33,
            ),
        ]

        creatives = [
            CreativeMetrics(
                creative_id="cre_001",
                creative_name="Summer Sale - Video",
                creative_type="VIDEO",
                headline="Shop Summer Sale - Up to 50% Off",
                impressions=int(800000 * scale),
                clicks=int(12000 * scale),
                cost=6000.0 * scale,
                conversions=int(360 * scale),
                ctr=1.5,
                cpa=16.67,
                video_views=int(400000 * scale),
                thruplay_rate=35.0,
            ),
            CreativeMetrics(
                creative_id="cre_002",
                creative_name="Product Carousel - Best Sellers",
                creative_type="CAROUSEL",
                headline="Discover Our Best Sellers",
                impressions=int(600000 * scale),
                clicks=int(10200 * scale),
                cost=5100.0 * scale,
                conversions=int(306 * scale),
                ctr=1.7,
                cpa=16.67,
            ),
            CreativeMetrics(
                creative_id="cre_003",
                creative_name="Static Image - New Arrivals",
                creative_type="IMAGE",
                headline="New Arrivals Just Dropped",
                impressions=int(500000 * scale),
                clicks=int(7500 * scale),
                cost=3750.0 * scale,
                conversions=int(225 * scale),
                ctr=1.5,
                cpa=16.67,
            ),
        ]

        keywords = [
            KeywordMetrics(
                keyword="[brand name]",
                match_type="exact",
                quality_score=10,
                impressions=int(200000 * scale),
                impression_share=95.0,
                clicks=int(30000 * scale),
                cost=6000.0 * scale,
                conversions=int(900 * scale),
                ctr=15.0,
                cpc=0.20,
                cpa=6.67,
            ),
            KeywordMetrics(
                keyword="[brand name] sale",
                match_type="exact",
                quality_score=9,
                impressions=int(50000 * scale),
                impression_share=92.0,
                clicks=int(7500 * scale),
                cost=2250.0 * scale,
                conversions=int(300 * scale),
                ctr=15.0,
                cpc=0.30,
                cpa=7.50,
            ),
            KeywordMetrics(
                keyword="buy electronics online",
                match_type="phrase",
                quality_score=7,
                impressions=int(300000 * scale),
                impression_share=45.0,
                clicks=int(9000 * scale),
                cost=5400.0 * scale,
                conversions=int(225 * scale),
                ctr=3.0,
                cpc=0.60,
                cpa=24.0,
            ),
            KeywordMetrics(
                keyword="best deals online",
                match_type="broad",
                quality_score=6,
                impressions=int(500000 * scale),
                impression_share=35.0,
                clicks=int(10000 * scale),
                cost=7000.0 * scale,
                conversions=int(200 * scale),
                ctr=2.0,
                cpc=0.70,
                cpa=35.0,
            ),
        ]

        audiences = [
            AudienceMetrics(
                audience_name="Cart Abandoners",
                audience_type="remarketing",
                impressions=int(300000 * scale),
                clicks=int(4500 * scale),
                cost=3600.0 * scale,
                conversions=int(180 * scale),
                ctr=1.5,
                cpa=20.0,
            ),
            AudienceMetrics(
                audience_name="Past Purchasers",
                audience_type="remarketing",
                impressions=int(200000 * scale),
                clicks=int(2600 * scale),
                cost=2080.0 * scale,
                conversions=int(130 * scale),
                ctr=1.3,
                cpa=16.0,
            ),
            AudienceMetrics(
                audience_name="Lookalike - High Value",
                audience_type="lookalike",
                impressions=int(800000 * scale),
                clicks=int(8800 * scale),
                cost=6160.0 * scale,
                conversions=int(220 * scale),
                ctr=1.1,
                cpa=28.0,
            ),
            AudienceMetrics(
                audience_name="Interest - Online Shopping",
                audience_type="interest",
                impressions=int(600000 * scale),
                clicks=int(5400 * scale),
                cost=3780.0 * scale,
                conversions=int(108 * scale),
                ctr=0.9,
                cpa=35.0,
            ),
        ]

        # Generate trend data
        trend_data = []
        for i in range(min(days, 30)):
            date = (datetime.now() - timedelta(days=days - i)).strftime("%Y-%m-%d")
            daily_cost = 2500 + (i % 7) * 200  # Weekly pattern
            daily_conversions = int(daily_cost / 16.67)
            trend_data.append({
                "date": date,
                "impressions": int(daily_cost * 66.67),
                "clicks": int(daily_cost * 2),
                "cost": round(daily_cost, 2),
                "conversions": daily_conversions,
                "revenue": round(daily_conversions * 85.50, 2),
            })

        return MediaData(
            date_range=f"Last {days} days",
            platform=platform,
            total_impressions=total_impressions,
            total_clicks=total_clicks,
            total_cost=round(total_cost, 2),
            total_conversions=total_conversions,
            total_revenue=round(total_revenue, 2),
            overall_ctr=round((total_clicks / total_impressions) * 100, 2),
            overall_cpc=round(total_cost / total_clicks, 2),
            overall_cpm=round((total_cost / total_impressions) * 1000, 2),
            overall_cpa=round(total_cost / total_conversions, 2),
            overall_roas=round(total_revenue / total_cost, 2),
            campaigns=campaigns,
            creatives=creatives,
            keywords=keywords,
            audiences=audiences,
            trend_data=trend_data,
        )

    def _get_campaigns(self, df) -> list[CampaignMetrics]:
        """Extract campaign metrics from dataframe."""
        return []

    def _get_creatives(self, df) -> list[CreativeMetrics]:
        """Extract creative metrics from dataframe."""
        return []

    def _get_keywords(self, df) -> list[KeywordMetrics]:
        """Extract keyword metrics from dataframe."""
        return []

    def _get_audiences(self, df) -> list[AudienceMetrics]:
        """Extract audience metrics from dataframe."""
        return []

    def _get_trend_data(self, df, days: int) -> list[dict]:
        """Extract trend data from dataframe."""
        return []

    def to_dict(self, data: MediaData) -> dict:
        """Convert data to dictionary for JSON serialization."""
        return {
            "date_range": data.date_range,
            "platform": data.platform,
            "summary": {
                "impressions": data.total_impressions,
                "clicks": data.total_clicks,
                "cost": data.total_cost,
                "conversions": data.total_conversions,
                "revenue": data.total_revenue,
                "ctr": data.overall_ctr,
                "cpc": data.overall_cpc,
                "cpm": data.overall_cpm,
                "cpa": data.overall_cpa,
                "roas": data.overall_roas,
            },
            "campaigns": [
                {
                    "id": c.campaign_id,
                    "name": c.campaign_name,
                    "type": c.campaign_type,
                    "platform": c.platform,
                    "cost": c.cost,
                    "conversions": c.conversions,
                    "roas": c.roas,
                }
                for c in data.campaigns
            ],
            "top_creatives": [
                {
                    "id": c.creative_id,
                    "name": c.creative_name,
                    "type": c.creative_type,
                    "ctr": c.ctr,
                    "cpa": c.cpa,
                }
                for c in data.creatives[:5]
            ],
            "top_keywords": [
                {
                    "keyword": k.keyword,
                    "match_type": k.match_type,
                    "impression_share": k.impression_share,
                    "cpa": k.cpa,
                }
                for k in data.keywords[:5]
            ],
            "trend_data_points": len(data.trend_data),
        }
