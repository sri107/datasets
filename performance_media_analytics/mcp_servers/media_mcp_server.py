"""
MCP Server for Media Data

Exposes paid media data (Facebook Ads / Google Ads sample)
to agents via the Model Context Protocol.

This server provides:
- Campaign performance metrics
- Creative performance data
- Keyword-level search data
- Audience segment performance
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Any, Optional
from dataclasses import dataclass
from loguru import logger

# MCP SDK imports
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent, Resource
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    logger.warning("MCP SDK not installed. Server will use fallback mode.")


class MediaMCPServer:
    """
    MCP Server for paid media performance data.

    Provides tools for querying campaign, creative, keyword,
    and audience performance data.
    """

    def __init__(self, data_path: Optional[str] = None, port: int = 9002):
        """
        Initialize the Media MCP Server.

        Args:
            data_path: Path to media data file (CSV)
            port: Port to run the server on
        """
        self.data_path = data_path
        self.port = port
        self._data = self._load_sample_data()

        if MCP_AVAILABLE:
            self.server = Server("media-mcp-server")
            self._register_tools()
            self._register_resources()

    def _load_sample_data(self) -> dict:
        """Load or generate sample media data."""
        return {
            "campaigns": self._generate_campaign_data(),
            "creatives": self._generate_creative_data(),
            "keywords": self._generate_keyword_data(),
            "audiences": self._generate_audience_data(),
        }

    def _generate_campaign_data(self) -> list[dict]:
        """Generate sample campaign data."""
        campaigns = [
            {
                "campaign_id": "camp_001",
                "campaign_name": "Brand Search - Core",
                "campaign_type": "brand",
                "platform": "google",
                "objective": "conversions",
                "status": "active",
            },
            {
                "campaign_id": "camp_002",
                "campaign_name": "Non-Brand Search - Generic",
                "campaign_type": "nonbrand",
                "platform": "google",
                "objective": "conversions",
                "status": "active",
            },
            {
                "campaign_id": "camp_003",
                "campaign_name": "Shopping - All Products",
                "campaign_type": "pla",
                "platform": "google",
                "objective": "conversions",
                "status": "active",
            },
            {
                "campaign_id": "camp_004",
                "campaign_name": "Facebook - Prospecting",
                "campaign_type": "social",
                "platform": "facebook",
                "objective": "conversions",
                "status": "active",
            },
            {
                "campaign_id": "camp_005",
                "campaign_name": "Facebook - Retargeting",
                "campaign_type": "remarketing",
                "platform": "facebook",
                "objective": "conversions",
                "status": "active",
            },
            {
                "campaign_id": "camp_006",
                "campaign_name": "Instagram - Awareness",
                "campaign_type": "awareness",
                "platform": "facebook",
                "objective": "reach",
                "status": "active",
            },
        ]

        # Add daily metrics for each campaign
        data = []
        for campaign in campaigns:
            for i in range(30):
                date = (datetime.now() - timedelta(days=30 - i)).strftime("%Y-%m-%d")

                # Base metrics vary by campaign type
                if campaign["campaign_type"] == "brand":
                    impressions = 15000 + (i % 7) * 1000
                    ctr = 10.0
                    cpc = 0.30
                    cvr = 3.0
                elif campaign["campaign_type"] == "nonbrand":
                    impressions = 50000 + (i % 7) * 3000
                    ctr = 3.0
                    cpc = 0.55
                    cvr = 2.5
                elif campaign["campaign_type"] == "pla":
                    impressions = 25000 + (i % 7) * 2000
                    ctr = 3.0
                    cpc = 0.50
                    cvr = 3.0
                elif campaign["campaign_type"] in ["social", "remarketing"]:
                    impressions = 40000 + (i % 7) * 2500
                    ctr = 1.5
                    cpc = 0.65
                    cvr = 3.5 if campaign["campaign_type"] == "remarketing" else 2.5
                else:
                    impressions = 60000 + (i % 7) * 4000
                    ctr = 0.8
                    cpc = 0.40
                    cvr = 0.5

                clicks = int(impressions * ctr / 100)
                cost = clicks * cpc
                conversions = int(clicks * cvr / 100)
                revenue = conversions * 85.50

                data.append({
                    **campaign,
                    "date": date,
                    "impressions": impressions,
                    "reach": int(impressions * 0.7),
                    "frequency": round(impressions / (impressions * 0.7), 2),
                    "clicks": clicks,
                    "cost": round(cost, 2),
                    "conversions": conversions,
                    "conversion_value": round(revenue, 2),
                    "ctr": round(ctr, 2),
                    "cpc": round(cpc, 2),
                    "cpm": round((cost / impressions) * 1000, 2),
                    "cvr": round(cvr, 2),
                    "cpa": round(cost / conversions, 2) if conversions > 0 else 0,
                    "roas": round(revenue / cost, 2) if cost > 0 else 0,
                })

        return data

    def _generate_creative_data(self) -> list[dict]:
        """Generate sample creative data."""
        creatives = [
            {
                "creative_id": "cre_001",
                "creative_name": "Summer Sale - Hero Video",
                "creative_type": "VIDEO",
                "headline": "Shop Summer Sale - Up to 50% Off",
                "body": "Don't miss our biggest sale of the season. Free shipping on orders over $50.",
                "cta": "Shop Now",
                "campaign_id": "camp_004",
            },
            {
                "creative_id": "cre_002",
                "creative_name": "Best Sellers Carousel",
                "creative_type": "CAROUSEL",
                "headline": "Discover Our Best Sellers",
                "body": "Customer favorites at amazing prices.",
                "cta": "Shop Collection",
                "campaign_id": "camp_004",
            },
            {
                "creative_id": "cre_003",
                "creative_name": "New Arrivals Static",
                "creative_type": "IMAGE",
                "headline": "New Arrivals Just Dropped",
                "body": "Be the first to shop our latest collection.",
                "cta": "See What's New",
                "campaign_id": "camp_004",
            },
            {
                "creative_id": "cre_004",
                "creative_name": "Retargeting - Cart Recovery",
                "creative_type": "IMAGE",
                "headline": "You Left Something Behind",
                "body": "Complete your order and get free shipping today!",
                "cta": "Return to Cart",
                "campaign_id": "camp_005",
            },
            {
                "creative_id": "cre_005",
                "creative_name": "UGC Creator Content",
                "creative_type": "VIDEO",
                "headline": "Real People, Real Reviews",
                "body": "See why customers love our products.",
                "cta": "Shop Now",
                "campaign_id": "camp_004",
            },
        ]

        data = []
        for i, creative in enumerate(creatives):
            base_impressions = 200000 - (i * 30000)
            ctr = 1.8 - (i * 0.15)
            cpa = 15 + (i * 2)

            clicks = int(base_impressions * ctr / 100)
            cost = clicks * 0.65
            conversions = int(cost / cpa)

            record = {
                **creative,
                "impressions": base_impressions,
                "clicks": clicks,
                "cost": round(cost, 2),
                "conversions": conversions,
                "conversion_value": round(conversions * 85.50, 2),
                "ctr": round(ctr, 2),
                "cpc": round(cost / clicks, 2) if clicks > 0 else 0,
                "cpa": round(cpa, 2),
                "engagement": int(base_impressions * 0.02),
                "engagement_rate": 2.0,
            }

            # Add video metrics for video creatives
            if creative["creative_type"] == "VIDEO":
                record["video_views"] = int(base_impressions * 0.4)
                record["thruplay"] = int(base_impressions * 0.15)
                record["thruplay_rate"] = round((record["thruplay"] / base_impressions) * 100, 1)
                record["video_p25"] = int(base_impressions * 0.35)
                record["video_p50"] = int(base_impressions * 0.25)
                record["video_p75"] = int(base_impressions * 0.18)
                record["video_p100"] = int(base_impressions * 0.12)

            data.append(record)

        return data

    def _generate_keyword_data(self) -> list[dict]:
        """Generate sample keyword data."""
        keywords = [
            # Brand keywords
            {"keyword": "[brand name]", "match_type": "exact", "campaign_type": "brand", "qs": 10},
            {"keyword": "[brand name] sale", "match_type": "exact", "campaign_type": "brand", "qs": 9},
            {"keyword": "[brand name] coupon", "match_type": "exact", "campaign_type": "brand", "qs": 8},
            {"keyword": "brand name", "match_type": "phrase", "campaign_type": "brand", "qs": 9},

            # Non-brand keywords
            {"keyword": "buy electronics online", "match_type": "phrase", "campaign_type": "nonbrand", "qs": 7},
            {"keyword": "best deals online", "match_type": "broad", "campaign_type": "nonbrand", "qs": 6},
            {"keyword": "online shopping", "match_type": "broad", "campaign_type": "nonbrand", "qs": 5},
            {"keyword": "discount electronics", "match_type": "phrase", "campaign_type": "nonbrand", "qs": 6},
            {"keyword": "cheap headphones", "match_type": "exact", "campaign_type": "nonbrand", "qs": 7},
            {"keyword": "wireless earbuds", "match_type": "phrase", "campaign_type": "nonbrand", "qs": 8},
        ]

        data = []
        for i, kw in enumerate(keywords):
            is_brand = kw["campaign_type"] == "brand"

            if is_brand:
                impressions = 50000 - (i * 8000)
                impression_share = 95 - (i * 3)
                top_is = 90 - (i * 4)
                abs_top_is = 85 - (i * 5)
                ctr = 12 - (i * 0.5)
                cpc = 0.25 + (i * 0.05)
                cvr = 3.5 - (i * 0.2)
            else:
                impressions = 100000 - (i * 10000)
                impression_share = 45 - (i * 5)
                top_is = 35 - (i * 4)
                abs_top_is = 25 - (i * 3)
                ctr = 3 - (i * 0.2)
                cpc = 0.55 + (i * 0.1)
                cvr = 2.5 - (i * 0.15)

            clicks = int(impressions * ctr / 100)
            cost = clicks * cpc
            conversions = int(clicks * cvr / 100)

            data.append({
                "keyword": kw["keyword"],
                "match_type": kw["match_type"],
                "campaign_type": kw["campaign_type"],
                "quality_score": kw["qs"],
                "impressions": max(1000, impressions),
                "impression_share": max(10, impression_share),
                "top_impression_share": max(5, top_is),
                "absolute_top_impression_share": max(3, abs_top_is),
                "clicks": max(100, clicks),
                "cost": round(max(50, cost), 2),
                "conversions": max(5, conversions),
                "conversion_value": round(max(5, conversions) * 85.50, 2),
                "ctr": round(max(0.5, ctr), 2),
                "cpc": round(cpc, 2),
                "cpa": round(cost / conversions, 2) if conversions > 0 else 0,
                "roas": round((conversions * 85.50) / cost, 2) if cost > 0 else 0,
            })

        return data

    def _generate_audience_data(self) -> list[dict]:
        """Generate sample audience data."""
        audiences = [
            {"name": "Cart Abandoners (1-7 days)", "type": "remarketing"},
            {"name": "Past Purchasers (30 days)", "type": "remarketing"},
            {"name": "Website Visitors (14 days)", "type": "remarketing"},
            {"name": "Lookalike - High Value Customers", "type": "lookalike"},
            {"name": "Lookalike - Cart Abandoners", "type": "lookalike"},
            {"name": "Interest - Online Shopping", "type": "interest"},
            {"name": "Interest - Electronics", "type": "interest"},
            {"name": "Custom - Email Subscribers", "type": "custom"},
        ]

        data = []
        for i, audience in enumerate(audiences):
            if audience["type"] == "remarketing":
                impressions = 100000 - (i * 15000)
                ctr = 1.8 - (i * 0.1)
                cvr = 4.5 - (i * 0.3)
            elif audience["type"] == "lookalike":
                impressions = 300000 - (i * 30000)
                ctr = 1.2 - (i * 0.05)
                cvr = 2.8 - (i * 0.2)
            elif audience["type"] == "interest":
                impressions = 400000 - (i * 40000)
                ctr = 0.9 - (i * 0.05)
                cvr = 1.5 - (i * 0.1)
            else:
                impressions = 150000
                ctr = 1.5
                cvr = 3.5

            clicks = int(impressions * ctr / 100)
            cost = clicks * 0.60
            conversions = int(clicks * cvr / 100)

            data.append({
                "audience_name": audience["name"],
                "audience_type": audience["type"],
                "impressions": max(50000, impressions),
                "reach": int(max(50000, impressions) * 0.75),
                "clicks": max(500, clicks),
                "cost": round(max(300, cost), 2),
                "conversions": max(10, conversions),
                "conversion_value": round(max(10, conversions) * 85.50, 2),
                "ctr": round(max(0.5, ctr), 2),
                "cpc": round(cost / clicks, 2) if clicks > 0 else 0,
                "cpa": round(cost / conversions, 2) if conversions > 0 else 0,
                "roas": round((conversions * 85.50) / cost, 2) if cost > 0 else 0,
            })

        return data

    def _register_tools(self):
        """Register MCP tools."""
        if not MCP_AVAILABLE:
            return

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            return [
                Tool(
                    name="query_campaign_performance",
                    description="Query campaign-level performance data with filters for platform and campaign type",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "platform": {
                                "type": "string",
                                "enum": ["all", "facebook", "google"],
                                "description": "Filter by platform",
                                "default": "all"
                            },
                            "campaign_type": {
                                "type": "string",
                                "enum": ["all", "brand", "nonbrand", "pla", "social", "remarketing", "awareness"],
                                "description": "Filter by campaign type"
                            },
                            "date_range": {
                                "type": "string",
                                "description": "Date range: last_7_days, last_30_days",
                                "default": "last_30_days"
                            },
                            "metrics": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Specific metrics to include"
                            }
                        }
                    }
                ),
                Tool(
                    name="query_creative_performance",
                    description="Query creative-level performance data with filters for creative type",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "creative_type": {
                                "type": "string",
                                "enum": ["all", "VIDEO", "IMAGE", "CAROUSEL", "COLLECTION"],
                                "description": "Filter by creative type",
                                "default": "all"
                            },
                            "top_n": {
                                "type": "integer",
                                "description": "Number of top creatives to return",
                                "default": 10
                            },
                            "sort_by": {
                                "type": "string",
                                "description": "Metric to sort by: ctr, cpa, conversions, roas",
                                "default": "conversions"
                            }
                        }
                    }
                ),
                Tool(
                    name="query_keyword_performance",
                    description="Query keyword-level performance data for search campaigns",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "campaign_type": {
                                "type": "string",
                                "enum": ["all", "brand", "nonbrand"],
                                "description": "Filter by campaign type",
                                "default": "all"
                            },
                            "top_n": {
                                "type": "integer",
                                "description": "Number of keywords to return",
                                "default": 20
                            },
                            "sort_by": {
                                "type": "string",
                                "description": "Metric to sort by: cost, conversions, impression_share",
                                "default": "cost"
                            }
                        }
                    }
                ),
                Tool(
                    name="query_audience_performance",
                    description="Query audience segment performance data",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "audience_type": {
                                "type": "string",
                                "enum": ["all", "remarketing", "lookalike", "interest", "custom"],
                                "description": "Filter by audience type",
                                "default": "all"
                            },
                            "sort_by": {
                                "type": "string",
                                "description": "Metric to sort by: roas, cpa, conversions",
                                "default": "roas"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_media_summary",
                    description="Get overall media performance summary across all platforms",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "date_range": {
                                "type": "string",
                                "description": "Date range for summary",
                                "default": "last_30_days"
                            }
                        }
                    }
                ),
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict) -> list[TextContent]:
            try:
                if name == "query_campaign_performance":
                    result = self._query_campaign_performance(**arguments)
                elif name == "query_creative_performance":
                    result = self._query_creative_performance(**arguments)
                elif name == "query_keyword_performance":
                    result = self._query_keyword_performance(**arguments)
                elif name == "query_audience_performance":
                    result = self._query_audience_performance(**arguments)
                elif name == "get_media_summary":
                    result = self._get_media_summary(**arguments)
                else:
                    result = {"error": f"Unknown tool: {name}"}

                return [TextContent(type="text", text=json.dumps(result, indent=2))]

            except Exception as e:
                logger.error(f"Error calling tool {name}: {e}")
                return [TextContent(type="text", text=json.dumps({"error": str(e)}))]

    def _register_resources(self):
        """Register MCP resources."""
        if not MCP_AVAILABLE:
            return

        @self.server.list_resources()
        async def list_resources() -> list[Resource]:
            return [
                Resource(
                    uri="media://campaigns/summary",
                    name="Campaign Summary",
                    description="Summary of all campaign performance",
                    mimeType="application/json"
                ),
                Resource(
                    uri="media://creatives/top",
                    name="Top Creatives",
                    description="Top performing creatives",
                    mimeType="application/json"
                ),
            ]

    def _query_campaign_performance(
        self,
        platform: str = "all",
        campaign_type: Optional[str] = None,
        date_range: str = "last_30_days",
        metrics: Optional[list[str]] = None,
    ) -> dict:
        """Query campaign performance data."""
        data = self._data["campaigns"]

        # Apply filters
        if platform != "all":
            data = [d for d in data if d["platform"] == platform]
        if campaign_type and campaign_type != "all":
            data = [d for d in data if d["campaign_type"] == campaign_type]

        # Aggregate by campaign
        campaigns = {}
        for record in data:
            camp_id = record["campaign_id"]
            if camp_id not in campaigns:
                campaigns[camp_id] = {
                    "campaign_id": camp_id,
                    "campaign_name": record["campaign_name"],
                    "campaign_type": record["campaign_type"],
                    "platform": record["platform"],
                    "impressions": 0,
                    "clicks": 0,
                    "cost": 0,
                    "conversions": 0,
                    "revenue": 0,
                }
            campaigns[camp_id]["impressions"] += record["impressions"]
            campaigns[camp_id]["clicks"] += record["clicks"]
            campaigns[camp_id]["cost"] += record["cost"]
            campaigns[camp_id]["conversions"] += record["conversions"]
            campaigns[camp_id]["revenue"] += record["conversion_value"]

        # Calculate derived metrics
        campaign_list = []
        for camp in campaigns.values():
            camp["ctr"] = round((camp["clicks"] / camp["impressions"]) * 100, 2) if camp["impressions"] > 0 else 0
            camp["cpc"] = round(camp["cost"] / camp["clicks"], 2) if camp["clicks"] > 0 else 0
            camp["cpa"] = round(camp["cost"] / camp["conversions"], 2) if camp["conversions"] > 0 else 0
            camp["roas"] = round(camp["revenue"] / camp["cost"], 2) if camp["cost"] > 0 else 0
            camp["cost"] = round(camp["cost"], 2)
            camp["revenue"] = round(camp["revenue"], 2)
            campaign_list.append(camp)

        # Sort by cost
        campaign_list.sort(key=lambda x: x["cost"], reverse=True)

        return {
            "date_range": date_range,
            "filters": {"platform": platform, "campaign_type": campaign_type},
            "campaigns": campaign_list,
            "totals": {
                "impressions": sum(c["impressions"] for c in campaign_list),
                "clicks": sum(c["clicks"] for c in campaign_list),
                "cost": round(sum(c["cost"] for c in campaign_list), 2),
                "conversions": sum(c["conversions"] for c in campaign_list),
                "revenue": round(sum(c["revenue"] for c in campaign_list), 2),
            },
        }

    def _query_creative_performance(
        self,
        creative_type: str = "all",
        top_n: int = 10,
        sort_by: str = "conversions",
    ) -> dict:
        """Query creative performance data."""
        data = self._data["creatives"]

        if creative_type != "all":
            data = [d for d in data if d["creative_type"] == creative_type]

        # Sort
        data = sorted(data, key=lambda x: x.get(sort_by, 0), reverse=True)

        return {
            "filters": {"creative_type": creative_type},
            "sort_by": sort_by,
            "creatives": data[:top_n],
            "total_creatives": len(data),
        }

    def _query_keyword_performance(
        self,
        campaign_type: str = "all",
        top_n: int = 20,
        sort_by: str = "cost",
    ) -> dict:
        """Query keyword performance data."""
        data = self._data["keywords"]

        if campaign_type != "all":
            data = [d for d in data if d["campaign_type"] == campaign_type]

        # Sort
        data = sorted(data, key=lambda x: x.get(sort_by, 0), reverse=True)

        return {
            "filters": {"campaign_type": campaign_type},
            "sort_by": sort_by,
            "keywords": data[:top_n],
            "total_keywords": len(data),
            "avg_quality_score": round(sum(k["quality_score"] for k in data) / len(data), 1) if data else 0,
        }

    def _query_audience_performance(
        self,
        audience_type: str = "all",
        sort_by: str = "roas",
    ) -> dict:
        """Query audience performance data."""
        data = self._data["audiences"]

        if audience_type != "all":
            data = [d for d in data if d["audience_type"] == audience_type]

        # Sort
        reverse = sort_by not in ["cpa"]  # Lower CPA is better
        data = sorted(data, key=lambda x: x.get(sort_by, 0), reverse=reverse)

        return {
            "filters": {"audience_type": audience_type},
            "sort_by": sort_by,
            "audiences": data,
            "total_audiences": len(data),
        }

    def _get_media_summary(
        self,
        date_range: str = "last_30_days",
    ) -> dict:
        """Get overall media summary."""
        campaigns = self._query_campaign_performance(date_range=date_range)
        totals = campaigns["totals"]

        return {
            "date_range": date_range,
            "summary": {
                "total_impressions": totals["impressions"],
                "total_clicks": totals["clicks"],
                "total_cost": totals["cost"],
                "total_conversions": totals["conversions"],
                "total_revenue": totals["revenue"],
                "overall_ctr": round((totals["clicks"] / totals["impressions"]) * 100, 2) if totals["impressions"] > 0 else 0,
                "overall_cpc": round(totals["cost"] / totals["clicks"], 2) if totals["clicks"] > 0 else 0,
                "overall_cpa": round(totals["cost"] / totals["conversions"], 2) if totals["conversions"] > 0 else 0,
                "overall_roas": round(totals["revenue"] / totals["cost"], 2) if totals["cost"] > 0 else 0,
            },
            "by_platform": {
                "google": self._query_campaign_performance(platform="google", date_range=date_range)["totals"],
                "facebook": self._query_campaign_performance(platform="facebook", date_range=date_range)["totals"],
            },
            "campaign_count": len(campaigns["campaigns"]),
        }

    async def run(self):
        """Run the MCP server."""
        if not MCP_AVAILABLE:
            logger.error("MCP SDK not installed. Cannot start server.")
            return

        logger.info(f"Starting Media MCP Server on port {self.port}")
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


# Standalone server entry point
async def main():
    """Main entry point for standalone server."""
    import argparse

    parser = argparse.ArgumentParser(description="Media MCP Server")
    parser.add_argument("--port", type=int, default=9002, help="Server port")
    parser.add_argument("--data-path", type=str, help="Path to media data CSV")
    args = parser.parse_args()

    server = MediaMCPServer(data_path=args.data_path, port=args.port)
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())
