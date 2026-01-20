"""
Media Performance Analytics Agent

Main agent that coordinates media analysis across channels.
Contains two specialized sub-agents:
1. Search Sub-Agent - Brand Search, Non-Brand, PLAs
2. Social Sub-Agent - Creative and messaging performance

Data Sources:
- MCP Server for Facebook Ads Manager data
- MCP Server for SA360/Google Ads data
- Kaggle sample datasets
"""

import asyncio
from typing import Optional
from loguru import logger

import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agents.base_agent import BaseAgent, AgentResponse, AgentCard
from agents.media_performance_agent.search_sub_agent import SearchSubAgent
from agents.media_performance_agent.social_sub_agent import SocialSubAgent
from tools.media_data_loader import MediaDataLoader


MEDIA_PERFORMANCE_INSTRUCTION = """
You are a Media Performance Analytics Director overseeing all paid media channels.

## Your Role
You coordinate two specialized sub-agents:
1. Search Sub-Agent - Analyzes Search campaigns (Brand, Non-Brand, PLAs)
2. Social Sub-Agent - Analyzes Social campaigns (creatives, messaging, creators)

## Available Tools
1. route_to_search_agent - Send search-related queries to Search Sub-Agent
2. route_to_social_agent - Send social-related queries to Social Sub-Agent
3. get_cross_channel_performance - Compare performance across channels
4. analyze_media_mix - Analyze spend allocation and efficiency

## Key Performance Indicators
- Impressions, Clicks, CTR
- Cost, CPC, CPM
- Conversions, CVR, CPA
- ROAS (Return on Ad Spend)
- View-through conversions
- Frequency and Reach

## Analysis Framework
1. DELIVERY: Are campaigns delivering to plan?
2. EFFICIENCY: Are we hitting cost targets?
3. EFFECTIVENESS: Are we driving conversions/revenue?
4. OPTIMIZATION: Where are the opportunities to improve?

## Output Format
- Channel Performance Summary
- Search Performance (from Search Sub-Agent)
- Social Performance (from Social Sub-Agent)
- Cross-Channel Insights
- Budget Allocation Recommendations
- Signal: OUTPERFORMING/UNDERPERFORMING/ON_TARGET
- Confidence: percentage
"""


class MediaPerformanceAgent(BaseAgent):
    """
    Agent specialized in media performance analytics.

    Coordinates Search and Social sub-agents to provide
    comprehensive paid media analysis.
    """

    def __init__(
        self,
        mcp_server_url: str = "http://localhost:9002",
        data_path: Optional[str] = None,
        port: int = 8004,
    ):
        """
        Initialize the Media Performance Agent.

        Args:
            mcp_server_url: URL of the Media MCP server
            data_path: Path to media data file
            port: Port for A2A server
        """
        self.mcp_server_url = mcp_server_url

        # Initialize data loader
        self.data_loader = MediaDataLoader(data_path=data_path)

        # Initialize sub-agents
        self.search_sub_agent = SearchSubAgent(data_loader=self.data_loader)
        self.social_sub_agent = SocialSubAgent(data_loader=self.data_loader)

        super().__init__(
            name="media_performance_agent",
            model="gemini-2.0-flash",
            instruction=MEDIA_PERFORMANCE_INSTRUCTION,
            port=port,
        )

    def _register_tools(self):
        """Register media performance tools."""
        self.add_tool(self.route_to_search_agent)
        self.add_tool(self.route_to_social_agent)
        self.add_tool(self.get_cross_channel_performance)
        self.add_tool(self.analyze_media_mix)

    def _create_agent_card(self) -> AgentCard:
        """Create A2A agent card for media performance."""
        return AgentCard(
            name="Media Performance Agent",
            description="Coordinates search and social media analysis with specialized sub-agents for comprehensive paid media insights.",
            capabilities={
                "search_analysis": True,
                "social_analysis": True,
                "cross_channel": True,
                "media_mix": True,
                "sub_agents": ["search_sub_agent", "social_sub_agent"],
            },
            endpoints={
                "invoke": f"http://localhost:{self.port}/invoke",
                "health": f"http://localhost:{self.port}/health",
                "agent_card": f"http://localhost:{self.port}/.well-known/agent-card.json",
            },
        )

    async def route_to_search_agent(
        self,
        query: str,
        campaign_type: str = "all",
    ) -> dict:
        """
        Route search-related queries to Search Sub-Agent.

        Args:
            query: Search-related query
            campaign_type: Type of campaigns to analyze (brand, nonbrand, pla, all)

        Returns:
            Dict containing search analysis from sub-agent
        """
        return await self.search_sub_agent.analyze(query, {"campaign_type": campaign_type})

    async def route_to_social_agent(
        self,
        query: str,
        analysis_type: str = "all",
    ) -> dict:
        """
        Route social-related queries to Social Sub-Agent.

        Args:
            query: Social-related query
            analysis_type: Type of analysis (creative, messaging, creator, fatigue)

        Returns:
            Dict containing social analysis from sub-agent
        """
        return await self.social_sub_agent.analyze(query, {"analysis_type": analysis_type})

    async def get_cross_channel_performance(
        self,
        date_range: str = "last_30_days",
        metrics: Optional[list[str]] = None,
    ) -> dict:
        """
        Compare performance across all media channels.

        Args:
            date_range: Date range for analysis
            metrics: Specific metrics to compare

        Returns:
            Dict containing cross-channel performance comparison
        """
        media_data = self.data_loader.load_data(date_range=date_range)

        # Aggregate by platform
        platforms = {}
        for campaign in media_data.campaigns:
            platform = campaign.platform
            if platform not in platforms:
                platforms[platform] = {
                    "impressions": 0,
                    "clicks": 0,
                    "cost": 0,
                    "conversions": 0,
                    "revenue": 0,
                }
            platforms[platform]["impressions"] += campaign.impressions
            platforms[platform]["clicks"] += campaign.clicks
            platforms[platform]["cost"] += campaign.cost
            platforms[platform]["conversions"] += campaign.conversions
            platforms[platform]["revenue"] += campaign.conversion_value

        # Calculate derived metrics for each platform
        for platform, metrics_dict in platforms.items():
            metrics_dict["ctr"] = round((metrics_dict["clicks"] / metrics_dict["impressions"]) * 100, 2) if metrics_dict["impressions"] > 0 else 0
            metrics_dict["cpc"] = round(metrics_dict["cost"] / metrics_dict["clicks"], 2) if metrics_dict["clicks"] > 0 else 0
            metrics_dict["cpa"] = round(metrics_dict["cost"] / metrics_dict["conversions"], 2) if metrics_dict["conversions"] > 0 else 0
            metrics_dict["roas"] = round(metrics_dict["revenue"] / metrics_dict["cost"], 2) if metrics_dict["cost"] > 0 else 0

        # Identify best/worst performers
        by_roas = sorted(platforms.items(), key=lambda x: x[1]["roas"], reverse=True)
        by_cpa = sorted(platforms.items(), key=lambda x: x[1]["cpa"])

        result = {
            "date_range": date_range,
            "platforms": platforms,
            "best_roas": {"platform": by_roas[0][0], "roas": by_roas[0][1]["roas"]} if by_roas else None,
            "best_cpa": {"platform": by_cpa[0][0], "cpa": by_cpa[0][1]["cpa"]} if by_cpa else None,
            "totals": {
                "impressions": media_data.total_impressions,
                "clicks": media_data.total_clicks,
                "cost": media_data.total_cost,
                "conversions": media_data.total_conversions,
                "revenue": media_data.total_revenue,
                "overall_roas": media_data.overall_roas,
                "overall_cpa": media_data.overall_cpa,
            },
            "recommendations": [],
        }

        # Generate cross-channel recommendations
        if len(platforms) > 1:
            roas_diff = by_roas[0][1]["roas"] - by_roas[-1][1]["roas"]
            if roas_diff > 1.0:
                result["recommendations"].append(
                    f"Consider shifting budget from {by_roas[-1][0]} to {by_roas[0][0]} (ROAS gap: {roas_diff:.2f})"
                )

        return result

    async def analyze_media_mix(
        self,
        date_range: str = "last_30_days",
        target_roas: float = 4.0,
        target_cpa: float = 20.0,
    ) -> dict:
        """
        Analyze spend allocation and efficiency across media mix.

        Args:
            date_range: Date range for analysis
            target_roas: Target ROAS
            target_cpa: Target CPA

        Returns:
            Dict containing media mix analysis and recommendations
        """
        media_data = self.data_loader.load_data(date_range=date_range)

        # Analyze by campaign type
        campaign_types = {}
        for campaign in media_data.campaigns:
            camp_type = campaign.campaign_type
            if camp_type not in campaign_types:
                campaign_types[camp_type] = {
                    "cost": 0,
                    "conversions": 0,
                    "revenue": 0,
                    "campaigns": 0,
                }
            campaign_types[camp_type]["cost"] += campaign.cost
            campaign_types[camp_type]["conversions"] += campaign.conversions
            campaign_types[camp_type]["revenue"] += campaign.conversion_value
            campaign_types[camp_type]["campaigns"] += 1

        # Calculate metrics and share
        total_cost = sum(ct["cost"] for ct in campaign_types.values())
        for camp_type, metrics in campaign_types.items():
            metrics["spend_share"] = round((metrics["cost"] / total_cost) * 100, 1) if total_cost > 0 else 0
            metrics["cpa"] = round(metrics["cost"] / metrics["conversions"], 2) if metrics["conversions"] > 0 else 0
            metrics["roas"] = round(metrics["revenue"] / metrics["cost"], 2) if metrics["cost"] > 0 else 0
            metrics["vs_target_roas"] = round(metrics["roas"] - target_roas, 2)
            metrics["vs_target_cpa"] = round(target_cpa - metrics["cpa"], 2)

        # Categorize performance
        above_target = [ct for ct, m in campaign_types.items() if m["roas"] >= target_roas]
        below_target = [ct for ct, m in campaign_types.items() if m["roas"] < target_roas]

        result = {
            "date_range": date_range,
            "targets": {"roas": target_roas, "cpa": target_cpa},
            "campaign_types": campaign_types,
            "mix_summary": {
                "total_cost": total_cost,
                "total_conversions": sum(ct["conversions"] for ct in campaign_types.values()),
                "total_revenue": sum(ct["revenue"] for ct in campaign_types.values()),
                "blended_roas": media_data.overall_roas,
                "blended_cpa": media_data.overall_cpa,
            },
            "performance_categorization": {
                "above_target": above_target,
                "below_target": below_target,
            },
            "recommendations": [],
        }

        # Generate mix recommendations
        if above_target:
            result["recommendations"].append(
                f"Scale budget for {', '.join(above_target)} - performing above ROAS target"
            )
        if below_target:
            result["recommendations"].append(
                f"Optimize or reduce spend on {', '.join(below_target)} - below ROAS target"
            )

        # Check for concentration risk
        max_share = max(ct["spend_share"] for ct in campaign_types.values())
        if max_share > 50:
            result["recommendations"].append(
                f"Consider diversifying media mix - over 50% spend concentrated in one channel"
            )

        return result

    async def _process_mock(self, query: str, context: Optional[dict]) -> AgentResponse:
        """Process query with mock implementation."""
        query_lower = query.lower()

        findings = []
        recommendations = []
        data_sources = []

        # Get cross-channel performance
        cross_channel = await self.get_cross_channel_performance()
        findings.append({
            "type": "cross_channel_summary",
            "total_cost": cross_channel["totals"]["cost"],
            "total_conversions": cross_channel["totals"]["conversions"],
            "overall_roas": cross_channel["totals"]["overall_roas"],
            "best_platform": cross_channel.get("best_roas", {}).get("platform", "Unknown"),
        })
        data_sources.append("Media Platform APIs")

        # Route to Search Sub-Agent if relevant
        if "search" in query_lower or "keyword" in query_lower or "pla" in query_lower or "all" in query_lower:
            search_result = await self.route_to_search_agent(query, campaign_type="all")
            findings.append({
                "type": "search_performance",
                "source": "search_sub_agent",
                "analyses_count": len(search_result.get("analyses", [])),
            })
            recommendations.extend(search_result.get("recommendations", []))
            data_sources.append("Google Ads / SA360")

        # Route to Social Sub-Agent if relevant
        if "social" in query_lower or "creative" in query_lower or "facebook" in query_lower or "all" in query_lower:
            social_result = await self.route_to_social_agent(query, analysis_type="all")
            findings.append({
                "type": "social_performance",
                "source": "social_sub_agent",
                "analyses_count": len(social_result.get("analyses", [])),
            })
            recommendations.extend(social_result.get("recommendations", []))
            data_sources.append("Meta Ads Manager")

        # Analyze media mix
        media_mix = await self.analyze_media_mix()
        findings.append({
            "type": "media_mix",
            "blended_roas": media_mix["mix_summary"]["blended_roas"],
            "above_target": media_mix["performance_categorization"]["above_target"],
            "below_target": media_mix["performance_categorization"]["below_target"],
        })
        recommendations.extend(media_mix.get("recommendations", []))

        # Determine overall signal
        overall_roas = cross_channel["totals"]["overall_roas"]
        overall_cpa = cross_channel["totals"]["overall_cpa"]

        if overall_roas >= 5.0 and overall_cpa <= 18:
            signal = "OUTPERFORMING"
            confidence = 85.0
        elif overall_roas < 3.5 or overall_cpa > 25:
            signal = "UNDERPERFORMING"
            confidence = 80.0
        else:
            signal = "ON_TARGET"
            confidence = 75.0

        summary = f"Media performance analysis complete. "
        summary += f"Overall ROAS: {overall_roas:.2f}, CPA: ${overall_cpa:.2f}. "
        if signal == "OUTPERFORMING":
            summary += "Campaigns are outperforming targets with strong efficiency."
        elif signal == "UNDERPERFORMING":
            summary += "Performance below targets - optimization required."
        else:
            summary += "Performance on track with opportunities for optimization."

        return self.format_response(
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            signal=signal,
            confidence=confidence,
            data_sources=data_sources,
            analysis_type="media_performance",
            metadata={
                "sub_agents_used": ["search_sub_agent", "social_sub_agent"],
            },
        )


# Standalone server entry point
async def main():
    """Main entry point for standalone server."""
    import argparse
    import uvicorn
    from fastapi import FastAPI

    parser = argparse.ArgumentParser(description="Media Performance Agent")
    parser.add_argument("--port", type=int, default=8004, help="Server port")
    args = parser.parse_args()

    agent = MediaPerformanceAgent(port=args.port)

    app = FastAPI(title="Media Performance Agent")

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
