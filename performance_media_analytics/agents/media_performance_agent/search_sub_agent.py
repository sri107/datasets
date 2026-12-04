"""
Search Sub-Agent

Specialized in search advertising analysis:
- Brand Search campaigns
- Non-Brand/Generic campaigns
- Product Listing Ads (PLAs/Shopping)
- Keyword and ad-level performance
"""

import asyncio
from typing import Optional
from dataclasses import dataclass
from loguru import logger


SEARCH_SUB_AGENT_INSTRUCTION = """
You are a Search Advertising Specialist analyzing paid search performance.

## Your Expertise
- Brand vs Non-Brand search strategy
- Keyword and ad copy optimization
- Shopping/PLA campaign management
- Quality Score and Ad Rank optimization

## Campaign Types You Analyze
1. BRAND SEARCH: Branded keyword campaigns protecting brand terms
2. NON-BRAND SEARCH: Generic/category keyword campaigns for conquest
3. PLAs/SHOPPING: Product listing ads and shopping campaigns

## Key Metrics by Campaign Type

### Brand Search
- Impression Share (IS)
- Click Share
- Top of Page Rate
- Absolute Top of Page Rate
- CPC trend (brand CPC inflation)

### Non-Brand Search
- Impression Share
- CTR by match type
- Conversion Rate
- CPA vs target
- Quality Score distribution

### PLAs/Shopping
- Product coverage
- Benchmark CTR
- Benchmark CPC
- ROAS by product category
- Impression share by product

## Output Format
- Campaign Type Performance Summary
- Top Performing Keywords/Products
- Optimization Opportunities
- Competitive Position (Impression Share analysis)
- Recommended Actions
- Signal: STRONG/WEAK/NEEDS_ATTENTION per campaign type
"""


@dataclass
class SearchAnalysisResult:
    """Result from search analysis."""

    campaign_type: str
    summary: dict
    top_performers: list[dict]
    underperformers: list[dict]
    recommendations: list[str]
    signal: str
    confidence: float


class SearchSubAgent:
    """
    Sub-agent specialized in search advertising.

    Analyzes Brand, Non-Brand, and PLA/Shopping campaigns.
    """

    def __init__(self, data_loader=None):
        """
        Initialize the Search Sub-Agent.

        Args:
            data_loader: Media data loader instance
        """
        self.data_loader = data_loader
        self.instruction = SEARCH_SUB_AGENT_INSTRUCTION

    async def analyze_brand_search(
        self,
        date_range: str = "last_30_days",
        include_competitor_conquesting: bool = True,
    ) -> dict:
        """
        Analyze Brand Search campaign performance.

        Focus on: IS, Click Share, Top of Page Rate, CPC trends

        Args:
            date_range: Date range for analysis
            include_competitor_conquesting: Include competitor brand bidding analysis

        Returns:
            Dict containing brand search analysis
        """
        # Mock brand search data
        brand_keywords = [
            {
                "keyword": "[brand name]",
                "match_type": "exact",
                "impressions": 200000,
                "impression_share": 95.0,
                "top_impression_share": 90.0,
                "absolute_top_is": 85.0,
                "clicks": 30000,
                "ctr": 15.0,
                "cost": 6000,
                "cpc": 0.20,
                "conversions": 900,
                "cpa": 6.67,
                "quality_score": 10,
            },
            {
                "keyword": "[brand name] sale",
                "match_type": "exact",
                "impressions": 50000,
                "impression_share": 92.0,
                "top_impression_share": 88.0,
                "absolute_top_is": 82.0,
                "clicks": 7500,
                "ctr": 15.0,
                "cost": 2250,
                "cpc": 0.30,
                "conversions": 300,
                "cpa": 7.50,
                "quality_score": 9,
            },
            {
                "keyword": "[brand name] coupon",
                "match_type": "exact",
                "impressions": 30000,
                "impression_share": 88.0,
                "top_impression_share": 82.0,
                "absolute_top_is": 75.0,
                "clicks": 4500,
                "ctr": 15.0,
                "cost": 1800,
                "cpc": 0.40,
                "conversions": 180,
                "cpa": 10.00,
                "quality_score": 8,
            },
        ]

        # Calculate summary metrics
        total_impressions = sum(k["impressions"] for k in brand_keywords)
        total_clicks = sum(k["clicks"] for k in brand_keywords)
        total_cost = sum(k["cost"] for k in brand_keywords)
        total_conversions = sum(k["conversions"] for k in brand_keywords)
        avg_is = sum(k["impression_share"] for k in brand_keywords) / len(brand_keywords)

        result = {
            "campaign_type": "brand",
            "date_range": date_range,
            "summary": {
                "total_impressions": total_impressions,
                "total_clicks": total_clicks,
                "total_cost": total_cost,
                "total_conversions": total_conversions,
                "avg_impression_share": round(avg_is, 1),
                "avg_ctr": round((total_clicks / total_impressions) * 100, 2),
                "avg_cpc": round(total_cost / total_clicks, 2),
                "avg_cpa": round(total_cost / total_conversions, 2),
                "roas": round((total_conversions * 85.50) / total_cost, 2),
            },
            "keywords": brand_keywords,
            "analysis": {
                "impression_share_status": "STRONG" if avg_is > 90 else "NEEDS_ATTENTION",
                "cpc_trend": "STABLE",
                "quality_score_avg": round(sum(k["quality_score"] for k in brand_keywords) / len(brand_keywords), 1),
            },
            "recommendations": [],
            "signal": "STRONG" if avg_is > 90 else "NEEDS_ATTENTION",
        }

        # Generate recommendations
        if avg_is < 95:
            result["recommendations"].append("Increase bids on brand terms to capture lost impression share")
        if any(k["quality_score"] < 9 for k in brand_keywords):
            result["recommendations"].append("Improve ad relevance for lower QS keywords")

        if include_competitor_conquesting:
            result["competitor_activity"] = {
                "competitors_bidding_on_brand": ["Competitor A", "Competitor B"],
                "estimated_lost_share": 5.0,
                "recommendation": "Monitor competitor brand bidding and consider defensive measures",
            }

        return result

    async def analyze_nonbrand_search(
        self,
        date_range: str = "last_30_days",
        segment_by: str = "match_type",
    ) -> dict:
        """
        Analyze Non-Brand Search campaign performance.

        Focus on: CTR, CVR, CPA, Quality Score, IS

        Args:
            date_range: Date range for analysis
            segment_by: Dimension to segment by (match_type, keyword_theme)

        Returns:
            Dict containing non-brand search analysis
        """
        # Mock non-brand search data
        nonbrand_keywords = [
            {
                "keyword": "buy electronics online",
                "match_type": "phrase",
                "impressions": 300000,
                "impression_share": 45.0,
                "clicks": 9000,
                "ctr": 3.0,
                "cost": 5400,
                "cpc": 0.60,
                "conversions": 225,
                "cvr": 2.5,
                "cpa": 24.0,
                "quality_score": 7,
            },
            {
                "keyword": "best deals online",
                "match_type": "broad",
                "impressions": 500000,
                "impression_share": 35.0,
                "clicks": 10000,
                "ctr": 2.0,
                "cost": 7000,
                "cpc": 0.70,
                "conversions": 200,
                "cvr": 2.0,
                "cpa": 35.0,
                "quality_score": 6,
            },
            {
                "keyword": "[wireless headphones]",
                "match_type": "exact",
                "impressions": 80000,
                "impression_share": 55.0,
                "clicks": 4000,
                "ctr": 5.0,
                "cost": 3200,
                "cpc": 0.80,
                "conversions": 160,
                "cvr": 4.0,
                "cpa": 20.0,
                "quality_score": 8,
            },
        ]

        total_impressions = sum(k["impressions"] for k in nonbrand_keywords)
        total_clicks = sum(k["clicks"] for k in nonbrand_keywords)
        total_cost = sum(k["cost"] for k in nonbrand_keywords)
        total_conversions = sum(k["conversions"] for k in nonbrand_keywords)
        avg_is = sum(k["impression_share"] for k in nonbrand_keywords) / len(nonbrand_keywords)

        result = {
            "campaign_type": "nonbrand",
            "date_range": date_range,
            "summary": {
                "total_impressions": total_impressions,
                "total_clicks": total_clicks,
                "total_cost": total_cost,
                "total_conversions": total_conversions,
                "avg_impression_share": round(avg_is, 1),
                "avg_ctr": round((total_clicks / total_impressions) * 100, 2),
                "avg_cpc": round(total_cost / total_clicks, 2),
                "avg_cpa": round(total_cost / total_conversions, 2),
                "avg_cvr": round((total_conversions / total_clicks) * 100, 2),
                "roas": round((total_conversions * 85.50) / total_cost, 2),
            },
            "keywords": nonbrand_keywords,
            "by_match_type": {
                "exact": {"ctr": 5.0, "cvr": 4.0, "cpa": 20.0},
                "phrase": {"ctr": 3.0, "cvr": 2.5, "cpa": 24.0},
                "broad": {"ctr": 2.0, "cvr": 2.0, "cpa": 35.0},
            },
            "quality_score_distribution": {
                "8-10": 1,
                "5-7": 2,
                "1-4": 0,
            },
            "recommendations": [],
            "signal": "NEEDS_ATTENTION" if avg_is < 50 else "STABLE",
        }

        # Generate recommendations
        if avg_is < 50:
            result["recommendations"].append("Increase bids or budget to capture more impression share")
        low_qs = [k for k in nonbrand_keywords if k["quality_score"] < 7]
        if low_qs:
            result["recommendations"].append(f"Improve Quality Score for {len(low_qs)} keywords through better ad relevance")
        high_cpa = [k for k in nonbrand_keywords if k["cpa"] > 30]
        if high_cpa:
            result["recommendations"].append(f"Review {len(high_cpa)} keywords with CPA above target")

        return result

    async def analyze_pla_performance(
        self,
        date_range: str = "last_30_days",
        segment_by: str = "product_category",
    ) -> dict:
        """
        Analyze PLA/Shopping campaign performance.

        Focus on: ROAS, IS, CTR benchmarks, product coverage

        Args:
            date_range: Date range for analysis
            segment_by: Dimension to segment by (product_category, brand)

        Returns:
            Dict containing PLA/Shopping analysis
        """
        # Mock PLA data
        products = [
            {
                "product_id": "SKU1001",
                "product_name": "Wireless Headphones Pro",
                "category": "Electronics",
                "impressions": 100000,
                "impression_share": 65.0,
                "clicks": 4000,
                "ctr": 4.0,
                "cost": 2800,
                "cpc": 0.70,
                "conversions": 120,
                "revenue": 11400,
                "roas": 4.07,
            },
            {
                "product_id": "SKU1002",
                "product_name": "Smart Watch Elite",
                "category": "Electronics",
                "impressions": 80000,
                "impression_share": 55.0,
                "clicks": 2800,
                "ctr": 3.5,
                "cost": 2100,
                "cpc": 0.75,
                "conversions": 70,
                "revenue": 8400,
                "roas": 4.0,
            },
            {
                "product_id": "SKU1003",
                "product_name": "Running Shoes Pro",
                "category": "Footwear",
                "impressions": 60000,
                "impression_share": 40.0,
                "clicks": 1500,
                "ctr": 2.5,
                "cost": 1050,
                "cpc": 0.70,
                "conversions": 35,
                "revenue": 3500,
                "roas": 3.33,
            },
        ]

        total_impressions = sum(p["impressions"] for p in products)
        total_clicks = sum(p["clicks"] for p in products)
        total_cost = sum(p["cost"] for p in products)
        total_revenue = sum(p["revenue"] for p in products)
        total_conversions = sum(p["conversions"] for p in products)

        result = {
            "campaign_type": "pla",
            "date_range": date_range,
            "summary": {
                "total_impressions": total_impressions,
                "total_clicks": total_clicks,
                "total_cost": total_cost,
                "total_conversions": total_conversions,
                "total_revenue": total_revenue,
                "avg_ctr": round((total_clicks / total_impressions) * 100, 2),
                "avg_cpc": round(total_cost / total_clicks, 2),
                "overall_roas": round(total_revenue / total_cost, 2),
            },
            "products": products,
            "by_category": {
                "Electronics": {"roas": 4.05, "impression_share": 60.0},
                "Footwear": {"roas": 3.33, "impression_share": 40.0},
            },
            "product_coverage": {
                "total_products": 500,
                "active_products": 350,
                "coverage_rate": 70.0,
            },
            "recommendations": [],
            "signal": "STRONG" if total_revenue / total_cost > 4 else "STABLE",
        }

        # Generate recommendations
        low_is_products = [p for p in products if p["impression_share"] < 50]
        if low_is_products:
            result["recommendations"].append(f"Increase bids on {len(low_is_products)} products with low impression share")
        if result["product_coverage"]["coverage_rate"] < 80:
            result["recommendations"].append("Improve product feed to increase coverage from 70% to 80%+")
        low_roas = [p for p in products if p["roas"] < 3.5]
        if low_roas:
            result["recommendations"].append(f"Review {len(low_roas)} products with ROAS below target")

        return result

    async def get_keyword_insights(
        self,
        campaign_type: str,
        top_n: int = 50,
        sort_by: str = "cost",
    ) -> dict:
        """
        Get keyword-level performance data.

        Args:
            campaign_type: Type of campaign (brand, nonbrand)
            top_n: Number of keywords to return
            sort_by: Metric to sort by

        Returns:
            Dict containing keyword insights
        """
        if campaign_type == "brand":
            data = await self.analyze_brand_search()
        else:
            data = await self.analyze_nonbrand_search()

        keywords = data.get("keywords", [])
        keywords.sort(key=lambda x: x.get(sort_by, 0), reverse=True)

        return {
            "campaign_type": campaign_type,
            "keywords": keywords[:top_n],
            "total_keywords": len(keywords),
            "sort_by": sort_by,
        }

    async def get_ad_copy_performance(
        self,
        campaign_type: str,
        include_extensions: bool = True,
    ) -> dict:
        """
        Get ad copy performance with headline/description analysis.

        Args:
            campaign_type: Type of campaign
            include_extensions: Include extension performance

        Returns:
            Dict containing ad copy insights
        """
        # Mock ad copy data
        ads = [
            {
                "ad_id": "ad_001",
                "headline_1": "Shop [Brand] - Official Site",
                "headline_2": "Free Shipping Over $50",
                "headline_3": "New Arrivals Daily",
                "description_1": "Discover the best selection at amazing prices.",
                "description_2": "Easy returns. Shop now with confidence.",
                "impressions": 150000,
                "clicks": 15000,
                "ctr": 10.0,
                "conversions": 600,
                "cvr": 4.0,
            },
            {
                "ad_id": "ad_002",
                "headline_1": "Sale - Up to 50% Off",
                "headline_2": "[Brand] Official Store",
                "headline_3": "Limited Time Only",
                "description_1": "Don't miss our biggest sale of the season.",
                "description_2": "Premium quality at unbeatable prices.",
                "impressions": 100000,
                "clicks": 12000,
                "ctr": 12.0,
                "conversions": 480,
                "cvr": 4.0,
            },
        ]

        result = {
            "campaign_type": campaign_type,
            "ads": ads,
            "top_performing_headlines": [
                {"headline": "Sale - Up to 50% Off", "ctr_lift": "+20%"},
                {"headline": "Free Shipping Over $50", "ctr_lift": "+15%"},
            ],
            "recommendations": [
                "Test more urgency-focused headlines",
                "Include specific discount percentages in headlines",
            ],
        }

        if include_extensions:
            result["extensions"] = {
                "sitelinks": {"ctr_impact": "+8%", "top_performer": "Shop Sale"},
                "callouts": {"ctr_impact": "+3%", "active": 4},
                "structured_snippets": {"ctr_impact": "+2%", "type": "Brands"},
            }

        return result

    async def analyze(self, query: str, context: Optional[dict] = None) -> dict:
        """
        Perform comprehensive search analysis based on query.

        Args:
            query: Analysis query
            context: Optional context

        Returns:
            Dict containing search analysis
        """
        results = {
            "agent": "search_sub_agent",
            "analyses": [],
            "recommendations": [],
        }

        query_lower = query.lower()

        if "brand" in query_lower or "all" in query_lower:
            brand_result = await self.analyze_brand_search()
            results["analyses"].append(brand_result)
            results["recommendations"].extend(brand_result.get("recommendations", []))

        if "nonbrand" in query_lower or "generic" in query_lower or "all" in query_lower:
            nonbrand_result = await self.analyze_nonbrand_search()
            results["analyses"].append(nonbrand_result)
            results["recommendations"].extend(nonbrand_result.get("recommendations", []))

        if "pla" in query_lower or "shopping" in query_lower or "all" in query_lower:
            pla_result = await self.analyze_pla_performance()
            results["analyses"].append(pla_result)
            results["recommendations"].extend(pla_result.get("recommendations", []))

        return results
