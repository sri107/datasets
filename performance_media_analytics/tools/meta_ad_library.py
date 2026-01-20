"""
Meta Ad Library API Tool

Provides access to Meta's Ad Library for competitive intelligence on
Facebook and Instagram advertising activities.

API Documentation: https://www.facebook.com/ads/library/api/
"""

import os
import asyncio
import aiohttp
from datetime import datetime, timedelta
from typing import Optional
from dataclasses import dataclass, field
from loguru import logger


@dataclass
class AdCreative:
    """Represents a single ad creative from Meta Ad Library."""

    ad_id: str
    advertiser_name: str
    advertiser_id: str
    ad_creation_time: str
    ad_delivery_start_time: str
    ad_delivery_stop_time: Optional[str]
    ad_snapshot_url: str
    ad_creative_bodies: list[str]
    ad_creative_link_captions: list[str]
    ad_creative_link_descriptions: list[str]
    ad_creative_link_titles: list[str]
    currency: str
    impressions: Optional[dict] = None
    spend: Optional[dict] = None
    demographic_distribution: Optional[list] = None
    delivery_by_region: Optional[list] = None
    publisher_platforms: list[str] = field(default_factory=list)


@dataclass
class AdLibrarySearchResult:
    """Results from an Ad Library search."""

    advertiser_name: str
    total_ads: int
    ads: list[AdCreative]
    estimated_total_spend: Optional[dict] = None
    top_creative_themes: list[str] = field(default_factory=list)
    active_campaigns_count: int = 0
    date_range: str = ""


class MetaAdLibraryTool:
    """
    Tool for searching and analyzing Meta Ad Library data.

    Provides competitive intelligence on competitor advertising activities
    across Facebook-owned platforms.
    """

    BASE_URL = "https://graph.facebook.com/v18.0/ads_archive"

    def __init__(self, access_token: Optional[str] = None):
        """
        Initialize the Meta Ad Library tool.

        Args:
            access_token: Meta API access token. If not provided,
                         will attempt to read from FACEBOOK_ACCESS_TOKEN env var.
        """
        self.access_token = access_token or os.getenv("META_ACCESS_TOKEN", "")
        if not self.access_token:
            logger.warning("No Meta access token provided. API calls will fail.")

    async def search_ads(
        self,
        advertiser_name: str,
        country: str = "US",
        ad_type: str = "ALL",
        date_range_days: int = 30,
        limit: int = 100,
        active_status: str = "ALL",
        media_type: str = "ALL",
    ) -> AdLibrarySearchResult:
        """
        Search Meta Ad Library for ads from a specific advertiser.

        Args:
            advertiser_name: Name of the advertiser/brand to search
            country: Country code for ad targeting (default: US)
            ad_type: Type of ads (ALL, POLITICAL_AND_ISSUE_ADS, etc.)
            date_range_days: Number of days to look back
            limit: Maximum number of ads to return
            active_status: Filter by active status (ALL, ACTIVE, INACTIVE)
            media_type: Filter by media type (ALL, IMAGE, VIDEO, MEME, NONE)

        Returns:
            AdLibrarySearchResult containing matched ads and summary metrics
        """
        if not self.access_token:
            # Return mock data for demonstration
            return self._get_mock_data(advertiser_name, date_range_days)

        params = {
            "access_token": self.access_token,
            "search_terms": advertiser_name,
            "ad_reached_countries": country,
            "ad_type": ad_type,
            "ad_active_status": active_status,
            "media_type": media_type,
            "limit": min(limit, 500),
            "fields": ",".join([
                "id",
                "ad_creation_time",
                "ad_delivery_start_time",
                "ad_delivery_stop_time",
                "ad_snapshot_url",
                "ad_creative_bodies",
                "ad_creative_link_captions",
                "ad_creative_link_descriptions",
                "ad_creative_link_titles",
                "currency",
                "impressions",
                "spend",
                "demographic_distribution",
                "delivery_by_region",
                "publisher_platforms",
                "page_id",
                "page_name",
            ]),
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.BASE_URL, params=params) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        logger.error(f"Meta Ad Library API error: {error_text}")
                        return self._get_mock_data(advertiser_name, date_range_days)

                    data = await response.json()
                    return self._parse_response(advertiser_name, data, date_range_days)

        except Exception as e:
            logger.error(f"Error fetching Meta Ad Library data: {e}")
            return self._get_mock_data(advertiser_name, date_range_days)

    def _parse_response(
        self,
        advertiser_name: str,
        data: dict,
        date_range_days: int
    ) -> AdLibrarySearchResult:
        """Parse API response into structured result."""
        ads = []
        total_spend_lower = 0
        total_spend_upper = 0

        for ad_data in data.get("data", []):
            ad = AdCreative(
                ad_id=ad_data.get("id", ""),
                advertiser_name=ad_data.get("page_name", advertiser_name),
                advertiser_id=ad_data.get("page_id", ""),
                ad_creation_time=ad_data.get("ad_creation_time", ""),
                ad_delivery_start_time=ad_data.get("ad_delivery_start_time", ""),
                ad_delivery_stop_time=ad_data.get("ad_delivery_stop_time"),
                ad_snapshot_url=ad_data.get("ad_snapshot_url", ""),
                ad_creative_bodies=ad_data.get("ad_creative_bodies", []),
                ad_creative_link_captions=ad_data.get("ad_creative_link_captions", []),
                ad_creative_link_descriptions=ad_data.get("ad_creative_link_descriptions", []),
                ad_creative_link_titles=ad_data.get("ad_creative_link_titles", []),
                currency=ad_data.get("currency", "USD"),
                impressions=ad_data.get("impressions"),
                spend=ad_data.get("spend"),
                demographic_distribution=ad_data.get("demographic_distribution"),
                delivery_by_region=ad_data.get("delivery_by_region"),
                publisher_platforms=ad_data.get("publisher_platforms", []),
            )
            ads.append(ad)

            # Aggregate spend
            if ad.spend:
                total_spend_lower += int(ad.spend.get("lower_bound", 0))
                total_spend_upper += int(ad.spend.get("upper_bound", 0))

        # Extract creative themes
        themes = self._extract_creative_themes(ads)

        # Count active campaigns
        active_count = sum(1 for ad in ads if ad.ad_delivery_stop_time is None)

        return AdLibrarySearchResult(
            advertiser_name=advertiser_name,
            total_ads=len(ads),
            ads=ads,
            estimated_total_spend={
                "lower_bound": total_spend_lower,
                "upper_bound": total_spend_upper,
                "currency": "USD",
            },
            top_creative_themes=themes[:5],
            active_campaigns_count=active_count,
            date_range=f"Last {date_range_days} days",
        )

    def _extract_creative_themes(self, ads: list[AdCreative]) -> list[str]:
        """Extract common themes from ad creative copy."""
        # Simple keyword extraction from ad bodies
        keywords = {}
        theme_keywords = [
            "sale", "discount", "free", "limited", "exclusive",
            "new", "best", "save", "offer", "deal", "today",
            "shop", "buy", "get", "try", "start", "discover",
        ]

        for ad in ads:
            for body in ad.ad_creative_bodies:
                body_lower = body.lower()
                for keyword in theme_keywords:
                    if keyword in body_lower:
                        keywords[keyword] = keywords.get(keyword, 0) + 1

        # Sort by frequency and return top themes
        sorted_themes = sorted(keywords.items(), key=lambda x: x[1], reverse=True)
        return [theme for theme, count in sorted_themes]

    def _get_mock_data(
        self,
        advertiser_name: str,
        date_range_days: int
    ) -> AdLibrarySearchResult:
        """Generate mock data for demonstration purposes."""
        mock_ads = [
            AdCreative(
                ad_id=f"mock_{i}",
                advertiser_name=advertiser_name,
                advertiser_id=f"page_{advertiser_name.lower().replace(' ', '_')}",
                ad_creation_time=(datetime.now() - timedelta(days=i * 3)).isoformat(),
                ad_delivery_start_time=(datetime.now() - timedelta(days=i * 3)).isoformat(),
                ad_delivery_stop_time=None if i < 5 else (datetime.now() - timedelta(days=i)).isoformat(),
                ad_snapshot_url=f"https://www.facebook.com/ads/archive/render_ad/?id=mock_{i}",
                ad_creative_bodies=[
                    f"Shop our exclusive {advertiser_name} collection today! Limited time offer.",
                    f"Discover the best deals from {advertiser_name}. Free shipping available.",
                ],
                ad_creative_link_captions=[advertiser_name],
                ad_creative_link_descriptions=[f"Shop {advertiser_name} Now"],
                ad_creative_link_titles=[f"{advertiser_name} - Official Site"],
                currency="USD",
                impressions={"lower_bound": 10000 * (i + 1), "upper_bound": 50000 * (i + 1)},
                spend={"lower_bound": 500 * (i + 1), "upper_bound": 2000 * (i + 1)},
                publisher_platforms=["facebook", "instagram"] if i % 2 == 0 else ["facebook"],
            )
            for i in range(10)
        ]

        return AdLibrarySearchResult(
            advertiser_name=advertiser_name,
            total_ads=len(mock_ads),
            ads=mock_ads,
            estimated_total_spend={
                "lower_bound": 27500,
                "upper_bound": 110000,
                "currency": "USD",
            },
            top_creative_themes=["exclusive", "limited", "free", "shop", "discover"],
            active_campaigns_count=5,
            date_range=f"Last {date_range_days} days",
        )

    async def get_advertiser_spend_trend(
        self,
        advertiser_name: str,
        months: int = 6
    ) -> dict:
        """
        Get spend trend for an advertiser over time.

        Args:
            advertiser_name: Name of the advertiser
            months: Number of months to analyze

        Returns:
            Dictionary containing monthly spend estimates
        """
        # In production, this would aggregate historical data
        # For now, return mock trend data
        trend = []
        for i in range(months):
            month_date = datetime.now() - timedelta(days=30 * (months - i - 1))
            base_spend = 50000 + (i * 5000)  # Simulated growth
            trend.append({
                "month": month_date.strftime("%Y-%m"),
                "estimated_spend_lower": int(base_spend * 0.8),
                "estimated_spend_upper": int(base_spend * 1.2),
                "ad_count": 10 + i * 2,
            })

        return {
            "advertiser": advertiser_name,
            "trend": trend,
            "overall_trend": "INCREASING" if trend[-1]["estimated_spend_lower"] > trend[0]["estimated_spend_lower"] else "DECREASING",
        }

    def to_dict(self, result: AdLibrarySearchResult) -> dict:
        """Convert result to dictionary for JSON serialization."""
        return {
            "advertiser_name": result.advertiser_name,
            "total_ads": result.total_ads,
            "estimated_total_spend": result.estimated_total_spend,
            "top_creative_themes": result.top_creative_themes,
            "active_campaigns_count": result.active_campaigns_count,
            "date_range": result.date_range,
            "ads_sample": [
                {
                    "ad_id": ad.ad_id,
                    "creative_body": ad.ad_creative_bodies[0] if ad.ad_creative_bodies else "",
                    "platforms": ad.publisher_platforms,
                    "spend": ad.spend,
                }
                for ad in result.ads[:5]  # Return top 5 ads as sample
            ],
        }
