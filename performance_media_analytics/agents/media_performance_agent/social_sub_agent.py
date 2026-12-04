"""
Social Sub-Agent

Specialized in social media advertising analysis:
- Creative performance (images, videos, carousels)
- Messaging and copy effectiveness
- Creator/influencer content performance
- Audience and targeting insights
"""

import asyncio
from typing import Optional
from loguru import logger


SOCIAL_SUB_AGENT_INSTRUCTION = """
You are a Social Advertising Specialist analyzing paid social performance.

## Your Expertise
- Creative strategy and optimization
- Messaging and copy testing
- Audience targeting and segmentation
- Creator and influencer content analysis

## Creative Types You Analyze
1. STATIC IMAGES: Single image ads
2. VIDEO: Video ads (short-form, long-form)
3. CAROUSEL: Multi-image carousel ads
4. COLLECTION: Shopping collection ads
5. CREATOR CONTENT: Influencer/creator partnership ads

## Key Metrics by Creative Type

### All Creatives
- Impressions, Reach, Frequency
- CTR (Click-through Rate)
- CPM (Cost per 1000 Impressions)
- Engagement Rate
- ThruPlay Rate (for video)
- Conversion Rate, CPA, ROAS

### Video Specific
- 3-second views, 10-second views
- Average watch time
- ThruPlay rate
- Cost per ThruPlay

### Creator Content
- Engagement rate vs brand content
- Authenticity score
- Audience overlap
- Incremental reach

## Analysis Framework
1. CREATIVE WINNERS: Which creatives are top performers?
2. MESSAGING THEMES: What copy/messaging resonates?
3. FORMAT PERFORMANCE: Which formats work best for objectives?
4. CREATOR IMPACT: How does creator content perform vs brand content?

## Output Format
- Creative Performance Summary
- Top Performing Creatives (by format)
- Messaging Insights
- Creator Content Analysis
- Creative Fatigue Indicators
- Recommended Creative Actions
- Signal: STRONG/FATIGUED/NEEDS_REFRESH
"""


class SocialSubAgent:
    """
    Sub-agent specialized in social media advertising.

    Analyzes creative performance, messaging, audiences,
    and creator content for paid social campaigns.
    """

    def __init__(self, data_loader=None):
        """
        Initialize the Social Sub-Agent.

        Args:
            data_loader: Media data loader instance
        """
        self.data_loader = data_loader
        self.instruction = SOCIAL_SUB_AGENT_INSTRUCTION

    async def analyze_creative_performance(
        self,
        creative_format: str = "ALL",
        date_range: str = "last_30_days",
        objective: str = "conversions",
    ) -> dict:
        """
        Analyze creative performance by format.

        Args:
            creative_format: ALL, IMAGE, VIDEO, CAROUSEL, COLLECTION
            date_range: Date range for analysis
            objective: Campaign objective (awareness, traffic, conversions)

        Returns:
            Dict containing creative performance analysis
        """
        # Mock creative data
        creatives = [
            {
                "creative_id": "cre_001",
                "creative_name": "Summer Sale - Hero Video",
                "creative_type": "VIDEO",
                "headline": "Shop Summer Sale - Up to 50% Off",
                "impressions": 800000,
                "reach": 600000,
                "clicks": 12000,
                "ctr": 1.5,
                "cost": 6000,
                "cpm": 7.50,
                "conversions": 360,
                "cpa": 16.67,
                "roas": 5.13,
                "engagement": 24000,
                "engagement_rate": 3.0,
                "video_views": 400000,
                "thruplay": 140000,
                "thruplay_rate": 17.5,
                "video_p25": 280000,
                "video_p50": 200000,
                "video_p75": 160000,
                "video_p100": 120000,
                "days_live": 21,
            },
            {
                "creative_id": "cre_002",
                "creative_name": "Best Sellers Carousel",
                "creative_type": "CAROUSEL",
                "headline": "Discover Our Best Sellers",
                "impressions": 600000,
                "reach": 450000,
                "clicks": 10200,
                "ctr": 1.7,
                "cost": 5100,
                "cpm": 8.50,
                "conversions": 306,
                "cpa": 16.67,
                "roas": 5.13,
                "engagement": 18000,
                "engagement_rate": 3.0,
                "days_live": 28,
            },
            {
                "creative_id": "cre_003",
                "creative_name": "New Arrivals Static",
                "creative_type": "IMAGE",
                "headline": "New Arrivals Just Dropped",
                "impressions": 500000,
                "reach": 380000,
                "clicks": 7500,
                "ctr": 1.5,
                "cost": 3750,
                "cpm": 7.50,
                "conversions": 225,
                "cpa": 16.67,
                "roas": 5.13,
                "engagement": 12500,
                "engagement_rate": 2.5,
                "days_live": 35,
            },
            {
                "creative_id": "cre_004",
                "creative_name": "UGC Creator Content",
                "creative_type": "VIDEO",
                "headline": "Real People, Real Reviews",
                "impressions": 400000,
                "reach": 350000,
                "clicks": 8000,
                "ctr": 2.0,
                "cost": 3200,
                "cpm": 8.00,
                "conversions": 192,
                "cpa": 16.67,
                "roas": 5.13,
                "engagement": 16000,
                "engagement_rate": 4.0,
                "video_views": 200000,
                "thruplay": 80000,
                "thruplay_rate": 20.0,
                "is_creator_content": True,
                "days_live": 14,
            },
        ]

        # Filter by format
        if creative_format != "ALL":
            creatives = [c for c in creatives if c["creative_type"] == creative_format]

        # Calculate summary
        total_impressions = sum(c["impressions"] for c in creatives)
        total_clicks = sum(c["clicks"] for c in creatives)
        total_cost = sum(c["cost"] for c in creatives)
        total_conversions = sum(c["conversions"] for c in creatives)

        # Sort by objective metric
        if objective == "conversions":
            creatives.sort(key=lambda x: x["roas"], reverse=True)
        elif objective == "traffic":
            creatives.sort(key=lambda x: x["ctr"], reverse=True)
        else:  # awareness
            creatives.sort(key=lambda x: x["cpm"])

        result = {
            "creative_format": creative_format,
            "date_range": date_range,
            "objective": objective,
            "summary": {
                "total_creatives": len(creatives),
                "total_impressions": total_impressions,
                "total_clicks": total_clicks,
                "total_cost": total_cost,
                "total_conversions": total_conversions,
                "avg_ctr": round((total_clicks / total_impressions) * 100, 2) if total_impressions > 0 else 0,
                "avg_cpm": round((total_cost / total_impressions) * 1000, 2) if total_impressions > 0 else 0,
                "avg_cpa": round(total_cost / total_conversions, 2) if total_conversions > 0 else 0,
                "overall_roas": round((total_conversions * 85.50) / total_cost, 2) if total_cost > 0 else 0,
            },
            "creatives": creatives,
            "by_format": {
                "VIDEO": {"count": len([c for c in creatives if c["creative_type"] == "VIDEO"]), "avg_ctr": 1.75, "avg_roas": 5.13},
                "CAROUSEL": {"count": len([c for c in creatives if c["creative_type"] == "CAROUSEL"]), "avg_ctr": 1.7, "avg_roas": 5.13},
                "IMAGE": {"count": len([c for c in creatives if c["creative_type"] == "IMAGE"]), "avg_ctr": 1.5, "avg_roas": 5.13},
            },
            "top_performer": creatives[0] if creatives else None,
            "recommendations": [],
            "signal": "STRONG",
        }

        # Generate recommendations
        video_creatives = [c for c in creatives if c["creative_type"] == "VIDEO"]
        if video_creatives:
            avg_thruplay = sum(c.get("thruplay_rate", 0) for c in video_creatives) / len(video_creatives)
            if avg_thruplay < 15:
                result["recommendations"].append("Video completion rates are low - test shorter formats or stronger hooks")

        old_creatives = [c for c in creatives if c.get("days_live", 0) > 30]
        if old_creatives:
            result["recommendations"].append(f"{len(old_creatives)} creatives are over 30 days old - consider refreshing")
            result["signal"] = "NEEDS_REFRESH"

        return result

    async def analyze_messaging_effectiveness(
        self,
        include_headline_analysis: bool = True,
        include_body_analysis: bool = True,
        include_cta_analysis: bool = True,
    ) -> dict:
        """
        Analyze messaging and copy effectiveness.

        Returns insights on which headlines, body copy, and CTAs perform best.

        Args:
            include_headline_analysis: Include headline performance
            include_body_analysis: Include body copy analysis
            include_cta_analysis: Include CTA analysis

        Returns:
            Dict containing messaging insights
        """
        result = {
            "analysis_type": "messaging_effectiveness",
        }

        if include_headline_analysis:
            result["headlines"] = {
                "top_performers": [
                    {"headline": "Shop Summer Sale - Up to 50% Off", "ctr": 1.8, "lift_vs_avg": "+20%"},
                    {"headline": "Free Shipping on Orders $50+", "ctr": 1.6, "lift_vs_avg": "+7%"},
                    {"headline": "Limited Time: Extra 20% Off", "ctr": 1.7, "lift_vs_avg": "+13%"},
                ],
                "themes_that_work": ["Urgency", "Discount %", "Free shipping", "Limited time"],
                "themes_to_avoid": ["Generic brand messaging", "Long headlines"],
            }

        if include_body_analysis:
            result["body_copy"] = {
                "optimal_length": "40-80 characters",
                "top_performers": [
                    {"copy": "Don't miss our biggest sale. Shop now.", "engagement_rate": 3.2},
                    {"copy": "Customer favorites at prices you'll love.", "engagement_rate": 2.9},
                ],
                "recommendations": [
                    "Include specific numbers (50% off, $20 savings)",
                    "Use action verbs (Shop, Discover, Get)",
                    "Create FOMO with limited availability messaging",
                ],
            }

        if include_cta_analysis:
            result["ctas"] = {
                "performance_by_cta": [
                    {"cta": "Shop Now", "ctr": 1.6, "cvr": 3.0},
                    {"cta": "Learn More", "ctr": 1.2, "cvr": 2.2},
                    {"cta": "Get Offer", "ctr": 1.8, "cvr": 3.5},
                    {"cta": "Sign Up", "ctr": 0.9, "cvr": 4.0},
                ],
                "recommendation": "Use 'Get Offer' for conversion campaigns, 'Shop Now' for traffic",
            }

        result["recommendations"] = [
            "Test more urgency-focused headlines",
            "Keep body copy concise (under 80 characters)",
            "Use 'Get Offer' CTA for highest conversion impact",
        ]

        return result

    async def analyze_creator_content(
        self,
        compare_to_brand_content: bool = True,
        creator_ids: Optional[list[str]] = None,
    ) -> dict:
        """
        Analyze creator/influencer content performance.

        Compare creator content to brand-produced content.

        Args:
            compare_to_brand_content: Whether to compare to brand content
            creator_ids: Specific creator IDs to analyze

        Returns:
            Dict containing creator content analysis
        """
        # Mock creator content data
        creator_content = [
            {
                "creator_id": "creator_001",
                "creator_name": "Lifestyle Creator A",
                "content_count": 3,
                "impressions": 400000,
                "reach": 350000,
                "engagement": 16000,
                "engagement_rate": 4.0,
                "clicks": 8000,
                "ctr": 2.0,
                "conversions": 192,
                "cpa": 16.67,
                "cost": 3200,
            },
            {
                "creator_id": "creator_002",
                "creator_name": "Tech Reviewer B",
                "content_count": 2,
                "impressions": 300000,
                "reach": 280000,
                "engagement": 10500,
                "engagement_rate": 3.5,
                "clicks": 5400,
                "ctr": 1.8,
                "conversions": 135,
                "cpa": 18.52,
                "cost": 2500,
            },
        ]

        # Brand content comparison
        brand_content = {
            "impressions": 1900000,
            "reach": 1400000,
            "engagement": 54500,
            "engagement_rate": 2.87,
            "clicks": 29700,
            "ctr": 1.56,
            "conversions": 891,
            "cpa": 16.67,
        }

        # Calculate creator totals
        creator_totals = {
            "impressions": sum(c["impressions"] for c in creator_content),
            "engagement_rate": sum(c["engagement_rate"] for c in creator_content) / len(creator_content),
            "ctr": sum(c["ctr"] for c in creator_content) / len(creator_content),
            "conversions": sum(c["conversions"] for c in creator_content),
        }

        result = {
            "creator_content": creator_content,
            "creator_summary": {
                "total_creators": len(creator_content),
                "total_content": sum(c["content_count"] for c in creator_content),
                "total_impressions": creator_totals["impressions"],
                "avg_engagement_rate": round(creator_totals["engagement_rate"], 2),
                "avg_ctr": round(creator_totals["ctr"], 2),
                "total_conversions": creator_totals["conversions"],
            },
            "recommendations": [],
            "signal": "STRONG",
        }

        if compare_to_brand_content:
            result["brand_comparison"] = {
                "brand_content": brand_content,
                "creator_vs_brand": {
                    "engagement_rate_lift": f"+{round((creator_totals['engagement_rate'] - brand_content['engagement_rate']) / brand_content['engagement_rate'] * 100, 0)}%",
                    "ctr_lift": f"+{round((creator_totals['ctr'] - brand_content['ctr']) / brand_content['ctr'] * 100, 0)}%",
                    "insight": "Creator content outperforms brand content on engagement and CTR",
                },
            }
            result["recommendations"].append("Increase allocation to creator content based on performance lift")

        # Identify top creator
        top_creator = max(creator_content, key=lambda x: x["engagement_rate"])
        result["recommendations"].append(f"Expand partnership with {top_creator['creator_name']} - highest engagement rate")

        return result

    async def detect_creative_fatigue(
        self,
        creative_ids: Optional[list[str]] = None,
        fatigue_threshold_days: int = 14,
    ) -> dict:
        """
        Detect creative fatigue based on declining performance.

        Returns creatives showing signs of fatigue.

        Args:
            creative_ids: Specific creative IDs to analyze
            fatigue_threshold_days: Days after which to check for fatigue

        Returns:
            Dict containing fatigue analysis
        """
        # Mock fatigue data
        creatives = [
            {
                "creative_id": "cre_001",
                "creative_name": "Summer Sale - Hero Video",
                "days_live": 21,
                "initial_ctr": 1.8,
                "current_ctr": 1.4,
                "ctr_decline": -22.2,
                "initial_frequency": 1.5,
                "current_frequency": 2.8,
                "fatigue_status": "SHOWING_SIGNS",
            },
            {
                "creative_id": "cre_002",
                "creative_name": "Best Sellers Carousel",
                "days_live": 28,
                "initial_ctr": 1.9,
                "current_ctr": 1.3,
                "ctr_decline": -31.6,
                "initial_frequency": 1.5,
                "current_frequency": 3.2,
                "fatigue_status": "FATIGUED",
            },
            {
                "creative_id": "cre_003",
                "creative_name": "New Arrivals Static",
                "days_live": 35,
                "initial_ctr": 1.7,
                "current_ctr": 1.1,
                "ctr_decline": -35.3,
                "initial_frequency": 1.5,
                "current_frequency": 4.1,
                "fatigue_status": "SEVERELY_FATIGUED",
            },
            {
                "creative_id": "cre_004",
                "creative_name": "UGC Creator Content",
                "days_live": 14,
                "initial_ctr": 2.0,
                "current_ctr": 1.9,
                "ctr_decline": -5.0,
                "initial_frequency": 1.3,
                "current_frequency": 1.8,
                "fatigue_status": "HEALTHY",
            },
        ]

        # Categorize creatives
        fatigued = [c for c in creatives if c["fatigue_status"] in ["FATIGUED", "SEVERELY_FATIGUED"]]
        showing_signs = [c for c in creatives if c["fatigue_status"] == "SHOWING_SIGNS"]
        healthy = [c for c in creatives if c["fatigue_status"] == "HEALTHY"]

        result = {
            "fatigue_threshold_days": fatigue_threshold_days,
            "summary": {
                "total_creatives": len(creatives),
                "fatigued": len(fatigued),
                "showing_signs": len(showing_signs),
                "healthy": len(healthy),
            },
            "creatives": creatives,
            "fatigued_creatives": fatigued,
            "recommendations": [],
            "signal": "FATIGUED" if fatigued else "SHOWING_SIGNS" if showing_signs else "HEALTHY",
        }

        if fatigued:
            result["recommendations"].append(f"Replace {len(fatigued)} fatigued creatives immediately")
            for c in fatigued:
                result["recommendations"].append(f"- Retire '{c['creative_name']}' (CTR down {c['ctr_decline']:.1f}%)")

        if showing_signs:
            result["recommendations"].append(f"Prepare replacements for {len(showing_signs)} creatives showing fatigue signs")

        return result

    async def get_audience_insights(
        self,
        breakdown_by: str = "age_gender",
        include_interests: bool = True,
    ) -> dict:
        """
        Get audience performance breakdown.

        Args:
            breakdown_by: Dimension to break down by (age_gender, placement, device)
            include_interests: Include interest-based insights

        Returns:
            Dict containing audience insights
        """
        result = {
            "breakdown_by": breakdown_by,
        }

        if breakdown_by == "age_gender":
            result["demographics"] = {
                "18-24": {"male": {"ctr": 1.2, "cvr": 2.0, "share": 8}, "female": {"ctr": 1.5, "cvr": 2.5, "share": 12}},
                "25-34": {"male": {"ctr": 1.4, "cvr": 2.8, "share": 15}, "female": {"ctr": 1.8, "cvr": 3.2, "share": 20}},
                "35-44": {"male": {"ctr": 1.6, "cvr": 3.0, "share": 12}, "female": {"ctr": 1.9, "cvr": 3.5, "share": 18}},
                "45-54": {"male": {"ctr": 1.3, "cvr": 2.5, "share": 6}, "female": {"ctr": 1.5, "cvr": 2.8, "share": 7}},
                "55+": {"male": {"ctr": 1.0, "cvr": 2.0, "share": 1}, "female": {"ctr": 1.1, "cvr": 2.2, "share": 1}},
            }
            result["top_segment"] = "Females 35-44 (highest CVR at 3.5%)"

        elif breakdown_by == "placement":
            result["placements"] = {
                "facebook_feed": {"ctr": 1.6, "cpm": 8.50, "share": 40},
                "instagram_feed": {"ctr": 1.8, "cpm": 10.00, "share": 25},
                "instagram_stories": {"ctr": 1.2, "cpm": 6.00, "share": 20},
                "audience_network": {"ctr": 0.8, "cpm": 3.00, "share": 10},
                "messenger": {"ctr": 0.6, "cpm": 4.00, "share": 5},
            }
            result["recommendation"] = "Increase allocation to Instagram Feed (highest CTR)"

        if include_interests:
            result["interests"] = {
                "top_performing": [
                    {"interest": "Online Shopping", "ctr": 1.9, "cvr": 3.5},
                    {"interest": "Technology", "ctr": 1.7, "cvr": 3.2},
                    {"interest": "Fashion", "ctr": 1.6, "cvr": 3.0},
                ],
                "underperforming": [
                    {"interest": "Entertainment", "ctr": 0.9, "cvr": 1.5},
                ],
            }

        return result

    async def analyze(self, query: str, context: Optional[dict] = None) -> dict:
        """
        Perform comprehensive social analysis based on query.

        Args:
            query: Analysis query
            context: Optional context

        Returns:
            Dict containing social analysis
        """
        results = {
            "agent": "social_sub_agent",
            "analyses": [],
            "recommendations": [],
        }

        query_lower = query.lower()

        if "creative" in query_lower or "performance" in query_lower or "all" in query_lower:
            creative_result = await self.analyze_creative_performance()
            results["analyses"].append({"type": "creative_performance", "data": creative_result})
            results["recommendations"].extend(creative_result.get("recommendations", []))

        if "messaging" in query_lower or "copy" in query_lower:
            messaging_result = await self.analyze_messaging_effectiveness()
            results["analyses"].append({"type": "messaging_effectiveness", "data": messaging_result})
            results["recommendations"].extend(messaging_result.get("recommendations", []))

        if "creator" in query_lower or "influencer" in query_lower or "ugc" in query_lower:
            creator_result = await self.analyze_creator_content()
            results["analyses"].append({"type": "creator_content", "data": creator_result})
            results["recommendations"].extend(creator_result.get("recommendations", []))

        if "fatigue" in query_lower or "refresh" in query_lower:
            fatigue_result = await self.detect_creative_fatigue()
            results["analyses"].append({"type": "creative_fatigue", "data": fatigue_result})
            results["recommendations"].extend(fatigue_result.get("recommendations", []))

        if "audience" in query_lower or "targeting" in query_lower:
            audience_result = await self.get_audience_insights()
            results["analyses"].append({"type": "audience_insights", "data": audience_result})

        return results
