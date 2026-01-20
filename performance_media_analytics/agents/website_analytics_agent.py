"""
Website Performance Analytics Agent

Specializes in digital analytics and conversion optimization:
- Adobe Analytics / Google Analytics data analysis
- Product sales and revenue metrics
- Conversion rate optimization insights
- User behavior and engagement analysis

Data Sources:
- MCP Server for Adobe Analytics sample data
- MCP Server for Google Analytics sample data
- Kaggle datasets for demonstration
"""

import asyncio
from typing import Optional
from loguru import logger

from .base_agent import BaseAgent, AgentResponse, AgentCard
from ..tools.analytics_data_loader import AnalyticsDataLoader


WEBSITE_ANALYTICS_INSTRUCTION = """
You are a Digital Analytics Specialist focused on website performance and conversion optimization.

## Your Expertise
- Web traffic analysis and user behavior patterns
- Conversion funnel optimization
- Product performance and revenue attribution
- A/B testing analysis and statistical significance

## Available Tools (via MCP)
1. query_analytics_data - Query GA/Adobe Analytics data
2. analyze_conversion_funnel - Analyze conversion funnels
3. get_product_performance - Get product sales metrics
4. analyze_user_engagement - Analyze time on site, pages/session

## Key Metrics to Analyze
- Sessions, Users, New Users
- Conversion Rate (CVR) by channel/campaign
- Average Order Value (AOV)
- Revenue per Session (RPS)
- Bounce Rate and Exit Rate
- Time on Site and Pages per Session
- Top Landing Pages and Exit Pages
- Product Views, Add to Cart, Purchase rates

## Analysis Framework
1. TRAFFIC HEALTH: Volume, quality, and trend of website traffic
2. CONVERSION EFFICIENCY: How well is traffic converting?
3. PRODUCT PERFORMANCE: Which products are driving revenue?
4. USER EXPERIENCE: Are users engaged and finding value?

## Output Format
- Traffic Overview
- Conversion Analysis
- Product Performance Highlights
- User Engagement Metrics
- Optimization Opportunities
- Signal: HEALTHY/DECLINING/IMPROVING
- Confidence: percentage
"""


class WebsiteAnalyticsAgent(BaseAgent):
    """
    Agent specialized in website analytics.

    Analyzes traffic, conversions, product performance,
    and user engagement to optimize digital experience.
    """

    def __init__(
        self,
        mcp_server_url: str = "http://localhost:9001",
        data_path: Optional[str] = None,
        port: int = 8003,
    ):
        """
        Initialize the Website Analytics Agent.

        Args:
            mcp_server_url: URL of the Analytics MCP server
            data_path: Path to analytics data file
            port: Port for A2A server
        """
        self.mcp_server_url = mcp_server_url

        # Initialize data loader
        self.data_loader = AnalyticsDataLoader(data_path=data_path)

        super().__init__(
            name="website_analytics_agent",
            model="gemini-2.0-flash",
            instruction=WEBSITE_ANALYTICS_INSTRUCTION,
            port=port,
        )

    def _register_tools(self):
        """Register website analytics tools."""
        self.add_tool(self.query_analytics_data)
        self.add_tool(self.analyze_conversion_funnel)
        self.add_tool(self.get_product_performance)
        self.add_tool(self.analyze_user_engagement)

    def _create_agent_card(self) -> AgentCard:
        """Create A2A agent card for website analytics."""
        return AgentCard(
            name="Website Analytics Agent",
            description="Specializes in web traffic analysis, conversion optimization, product performance, and user engagement.",
            capabilities={
                "traffic_analysis": True,
                "conversion_funnel": True,
                "product_performance": True,
                "user_engagement": True,
                "mcp_integration": True,
            },
            endpoints={
                "invoke": f"http://localhost:{self.port}/invoke",
                "health": f"http://localhost:{self.port}/health",
                "agent_card": f"http://localhost:{self.port}/.well-known/agent-card.json",
            },
        )

    async def query_analytics_data(
        self,
        metrics: list[str],
        dimensions: Optional[list[str]] = None,
        date_range: str = "last_30_days",
        filters: Optional[dict] = None,
        segment: Optional[str] = None,
    ) -> dict:
        """
        Query web analytics data (GA or Adobe Analytics).

        Args:
            metrics: List of metrics (sessions, users, conversions, revenue)
            dimensions: List of dimensions (channel, campaign, device, etc.)
            date_range: Date range for the query
            filters: Optional filters to apply
            segment: Optional segment to apply

        Returns:
            Dict containing queried analytics data
        """
        data = self.data_loader.load_data(date_range=date_range, segment=segment)
        return self.data_loader.to_dict(data)

    async def analyze_conversion_funnel(
        self,
        funnel_steps: list[str] = None,
        segment_by: Optional[str] = None,
        date_range: str = "last_30_days",
    ) -> dict:
        """
        Analyze conversion funnel with drop-off analysis.

        Args:
            funnel_steps: Steps in the conversion funnel
            segment_by: Dimension to segment the funnel by
            date_range: Date range for analysis

        Returns:
            Dict containing funnel metrics and drop-off rates
        """
        funnel_steps = funnel_steps or ["session", "product_view", "add_to_cart", "checkout", "purchase"]

        # Load base data
        data = self.data_loader.load_data(date_range=date_range)

        # Calculate funnel metrics
        sessions = data.session_metrics.sessions
        transactions = data.conversion_metrics.transactions
        cvr = data.conversion_metrics.conversion_rate

        # Estimate intermediate steps
        product_views = int(sessions * 0.5)  # 50% view products
        cart_adds = int(product_views * 0.3)  # 30% add to cart
        checkouts = int(cart_adds * 0.5)  # 50% start checkout

        funnel = [
            {"step": "Sessions", "value": sessions, "rate": 100.0},
            {"step": "Product Views", "value": product_views, "rate": round((product_views / sessions) * 100, 1)},
            {"step": "Add to Cart", "value": cart_adds, "rate": round((cart_adds / product_views) * 100, 1)},
            {"step": "Checkout Started", "value": checkouts, "rate": round((checkouts / cart_adds) * 100, 1)},
            {"step": "Purchase", "value": transactions, "rate": round((transactions / checkouts) * 100, 1)},
        ]

        # Find biggest drop-off
        drop_offs = []
        for i in range(len(funnel) - 1):
            current = funnel[i]["value"]
            next_val = funnel[i + 1]["value"]
            drop_rate = ((current - next_val) / current) * 100
            drop_offs.append({
                "from": funnel[i]["step"],
                "to": funnel[i + 1]["step"],
                "drop_rate": round(drop_rate, 1),
            })

        biggest_drop = max(drop_offs, key=lambda x: x["drop_rate"])

        result = {
            "funnel_steps": funnel,
            "overall_conversion_rate": cvr,
            "drop_offs": drop_offs,
            "biggest_drop_off": biggest_drop,
            "recommendations": [],
        }

        # Generate recommendations based on drop-offs
        if biggest_drop["from"] == "Sessions" and biggest_drop["drop_rate"] > 50:
            result["recommendations"].append("Improve landing page relevance to increase product views")
        if biggest_drop["from"] == "Product Views" and biggest_drop["drop_rate"] > 70:
            result["recommendations"].append("Enhance product pages with reviews and better imagery")
        if biggest_drop["from"] == "Add to Cart" and biggest_drop["drop_rate"] > 50:
            result["recommendations"].append("Implement cart abandonment recovery campaigns")
        if biggest_drop["from"] == "Checkout Started" and biggest_drop["drop_rate"] > 40:
            result["recommendations"].append("Simplify checkout process and add guest checkout option")

        if segment_by:
            result["segmented_by"] = segment_by
            # Add mock segmented data
            if segment_by == "channel":
                result["by_segment"] = {
                    "Paid Search": {"conversion_rate": cvr * 1.15},
                    "Organic Search": {"conversion_rate": cvr * 1.0},
                    "Social": {"conversion_rate": cvr * 0.85},
                    "Direct": {"conversion_rate": cvr * 1.1},
                    "Email": {"conversion_rate": cvr * 1.2},
                }

        return result

    async def get_product_performance(
        self,
        top_n: int = 20,
        sort_by: str = "revenue",
        include_trends: bool = True,
        category: Optional[str] = None,
    ) -> dict:
        """
        Get product performance metrics.

        Args:
            top_n: Number of top products to return
            sort_by: Metric to sort by (revenue, units, conversion_rate)
            include_trends: Include period-over-period trends
            category: Filter by product category

        Returns:
            Dict containing product performance data
        """
        data = self.data_loader.load_data()
        products = data.top_products[:top_n]

        # Convert to dict format
        product_list = [
            {
                "product_id": p.product_id,
                "product_name": p.product_name,
                "product_category": p.product_category,
                "views": p.views,
                "cart_adds": p.cart_adds,
                "purchases": p.purchases,
                "revenue": p.revenue,
                "cart_rate": p.cart_rate,
                "purchase_rate": p.purchase_rate,
            }
            for p in products
        ]

        # Sort by requested metric
        if sort_by in ["revenue", "purchases", "views", "cart_rate", "purchase_rate"]:
            product_list.sort(key=lambda x: x.get(sort_by, 0), reverse=True)

        result = {
            "top_n": top_n,
            "sort_by": sort_by,
            "products": product_list,
            "total_products": len(product_list),
            "summary": {
                "total_revenue": sum(p["revenue"] for p in product_list),
                "total_purchases": sum(p["purchases"] for p in product_list),
                "avg_cart_rate": round(sum(p["cart_rate"] for p in product_list) / len(product_list), 1) if product_list else 0,
            },
        }

        if include_trends:
            result["trends"] = {
                "top_performer_trend": "STABLE",
                "revenue_trend": "INCREASING",
                "note": "Top 3 products account for 45% of total revenue",
            }

        if category:
            result["category_filter"] = category

        return result

    async def analyze_user_engagement(
        self,
        metrics: list[str] = None,
        segment_by: str = "channel",
        date_range: str = "last_30_days",
    ) -> dict:
        """
        Analyze user engagement metrics.

        Args:
            metrics: Engagement metrics to analyze
            segment_by: Dimension to segment by
            date_range: Date range for analysis

        Returns:
            Dict containing engagement analysis
        """
        metrics = metrics or ["time_on_site", "pages_per_session", "bounce_rate"]
        data = self.data_loader.load_data(date_range=date_range)

        result = {
            "overall_metrics": {
                "avg_session_duration": data.session_metrics.avg_session_duration,
                "pages_per_session": data.session_metrics.pages_per_session,
                "bounce_rate": data.session_metrics.bounce_rate,
            },
            "device_breakdown": data.device_breakdown,
            "top_landing_pages": data.top_landing_pages,
            "analysis": {
                "engagement_health": "HEALTHY" if data.session_metrics.bounce_rate < 45 else "NEEDS_ATTENTION",
                "mobile_experience": "Mobile bounce rate higher than desktop - consider mobile optimization",
                "top_content": "Homepage and product pages drive most engagement",
            },
        }

        if segment_by == "channel":
            result["by_channel"] = {
                "Organic Search": {"bounce_rate": 40.5, "pages_per_session": 3.2},
                "Paid Search": {"bounce_rate": 38.2, "pages_per_session": 3.5},
                "Social": {"bounce_rate": 48.3, "pages_per_session": 2.8},
                "Direct": {"bounce_rate": 35.1, "pages_per_session": 3.8},
                "Email": {"bounce_rate": 32.8, "pages_per_session": 4.2},
            }

        return result

    async def _process_mock(self, query: str, context: Optional[dict]) -> AgentResponse:
        """Process query with mock implementation."""
        query_lower = query.lower()

        findings = []
        recommendations = []
        data_sources = []

        # Always load base analytics data
        analytics_data = await self.query_analytics_data(
            metrics=["sessions", "users", "transactions", "revenue"],
            date_range=context.get("date_range", "last_30_days") if context else "last_30_days",
        )

        findings.append({
            "type": "traffic_overview",
            "sessions": analytics_data.get("session_metrics", {}).get("sessions", 0),
            "users": analytics_data.get("session_metrics", {}).get("users", 0),
            "conversion_rate": analytics_data.get("conversion_metrics", {}).get("conversion_rate", 0),
            "revenue": analytics_data.get("conversion_metrics", {}).get("revenue", 0),
        })
        data_sources.append("Google Analytics / Adobe Analytics")

        # Analyze conversion funnel if requested
        if "funnel" in query_lower or "conversion" in query_lower:
            funnel_data = await self.analyze_conversion_funnel(
                segment_by=context.get("segment_by") if context else None,
            )
            findings.append({
                "type": "conversion_funnel",
                "overall_cvr": funnel_data.get("overall_conversion_rate", 0),
                "biggest_drop": funnel_data.get("biggest_drop_off", {}),
                "funnel_steps": len(funnel_data.get("funnel_steps", [])),
            })
            recommendations.extend(funnel_data.get("recommendations", []))

        # Analyze product performance if requested
        if "product" in query_lower or "revenue" in query_lower:
            product_data = await self.get_product_performance(top_n=10)
            findings.append({
                "type": "product_performance",
                "top_product": product_data.get("products", [{}])[0].get("product_name", "Unknown") if product_data.get("products") else "Unknown",
                "total_revenue": product_data.get("summary", {}).get("total_revenue", 0),
                "product_count": product_data.get("total_products", 0),
            })
            recommendations.append("Focus marketing spend on top-performing products")

        # Analyze engagement if requested
        if "engagement" in query_lower or "bounce" in query_lower or "user" in query_lower:
            engagement_data = await self.analyze_user_engagement()
            findings.append({
                "type": "user_engagement",
                "bounce_rate": engagement_data.get("overall_metrics", {}).get("bounce_rate", 0),
                "pages_per_session": engagement_data.get("overall_metrics", {}).get("pages_per_session", 0),
                "engagement_health": engagement_data.get("analysis", {}).get("engagement_health", "UNKNOWN"),
            })

            if engagement_data.get("overall_metrics", {}).get("bounce_rate", 0) > 45:
                recommendations.append("Investigate high bounce rate - improve landing page relevance")

        # Determine signal based on metrics
        cvr = analytics_data.get("conversion_metrics", {}).get("conversion_rate", 0)
        bounce = analytics_data.get("session_metrics", {}).get("bounce_rate", 50)

        if cvr >= 3.0 and bounce < 40:
            signal = "HEALTHY"
            confidence = 85.0
        elif cvr < 2.0 or bounce > 50:
            signal = "DECLINING"
            confidence = 80.0
        else:
            signal = "STABLE"
            confidence = 75.0

        # Add channel-specific recommendations
        channel_data = analytics_data.get("channel_performance", [])
        if channel_data:
            top_channel = max(channel_data, key=lambda x: x.get("cvr", 0), default={})
            if top_channel:
                recommendations.append(f"Scale budget for {top_channel.get('channel', 'top')} channel showing highest CVR")

        summary = f"Website analytics analysis complete. "
        summary += f"CVR is {cvr:.1f}% with {bounce:.1f}% bounce rate. "
        if signal == "HEALTHY":
            summary += "Website performance is healthy with strong conversion efficiency."
        elif signal == "DECLINING":
            summary += "Website metrics show concerning trends that require attention."
        else:
            summary += "Website performance is stable with opportunities for optimization."

        return self.format_response(
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            signal=signal,
            confidence=confidence,
            data_sources=data_sources,
            analysis_type="website_analytics",
        )


# Standalone server entry point
async def main():
    """Main entry point for standalone server."""
    import argparse
    import uvicorn
    from fastapi import FastAPI

    parser = argparse.ArgumentParser(description="Website Analytics Agent")
    parser.add_argument("--port", type=int, default=8003, help="Server port")
    args = parser.parse_args()

    agent = WebsiteAnalyticsAgent(port=args.port)

    app = FastAPI(title="Website Analytics Agent")

    @app.get("/.well-known/agent-card.json")
    async def get_agent_card():
        return agent.get_agent_card()

    @app.get("/health")
    async def health():
        return await agent.health_check()

    @app.post("/invoke")
    async def invoke(request: dict):
        query = request.get("query", "")
        context = request.get("context", {})
        result = await agent.analyze(query, context)
        return result.to_dict()

    uvicorn.run(app, host="0.0.0.0", port=args.port)


if __name__ == "__main__":
    asyncio.run(main())
