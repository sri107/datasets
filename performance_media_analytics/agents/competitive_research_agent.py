"""
Competitive Research Agent

Specializes in competitive intelligence gathering and analysis:
- Meta Ad Library monitoring for competitor creative strategies
- Google Trends analysis for search interest and seasonality
- Competitor website scraping for offers, pricing, and messaging
- Market share estimation and competitive positioning

Data Sources:
- Meta Ad Library API
- Google Trends (pytrends)
- Web scraping (BeautifulSoup, Playwright)
"""

import asyncio
from typing import Optional
from dataclasses import dataclass
from loguru import logger

from .base_agent import BaseAgent, AgentResponse, AgentCard
from ..tools.meta_ad_library import MetaAdLibraryTool
from ..tools.google_trends import GoogleTrendsTool
from ..tools.competitor_scraper import CompetitorScraperTool


COMPETITIVE_RESEARCH_INSTRUCTION = """
You are a Competitive Intelligence Specialist focused on performance marketing analysis.

## Your Expertise
- Analyzing competitor ad creative strategies and spend patterns
- Identifying market trends and search interest patterns
- Extracting competitor offers, pricing, and promotional strategies
- Providing actionable competitive insights for media planning

## Available Tools
1. meta_ad_library_search - Search Meta's Ad Library for competitor ads
2. google_trends_analysis - Analyze search trends and seasonality
3. scrape_competitor_website - Extract offers and messaging from competitor sites
4. analyze_competitive_positioning - Synthesize competitive landscape

## Analysis Framework
When analyzing competitors:
1. CREATIVE STRATEGY: What messaging, visuals, and CTAs are they using?
2. SPEND PATTERNS: When and how much are they advertising?
3. OFFER STRATEGY: What promotions and pricing are they featuring?
4. TREND ALIGNMENT: How do their activities align with market trends?

## Output Format
Provide structured insights with:
- Competitor Activity Summary
- Key Creative Themes Observed
- Offer/Pricing Intelligence
- Trend Analysis
- Strategic Implications
- Signal: BULLISH/BEARISH/NEUTRAL for competitive position
- Confidence: percentage
"""


class CompetitiveResearchAgent(BaseAgent):
    """
    Agent specialized in competitive intelligence.

    Analyzes competitor advertising activities, market trends,
    and provides strategic insights for marketing planning.
    """

    def __init__(
        self,
        competitive_set: Optional[list[str]] = None,
        port: int = 8001,
    ):
        """
        Initialize the Competitive Research Agent.

        Args:
            competitive_set: List of competitor brand names to monitor
            port: Port for A2A server
        """
        self.competitive_set = competitive_set or []

        # Initialize tools
        self.meta_ad_tool = MetaAdLibraryTool()
        self.trends_tool = GoogleTrendsTool()
        self.scraper_tool = CompetitorScraperTool()

        super().__init__(
            name="competitive_research_agent",
            model="gemini-2.0-flash",
            instruction=COMPETITIVE_RESEARCH_INSTRUCTION,
            port=port,
        )

    def _register_tools(self):
        """Register competitive research tools."""
        self.add_tool(self.meta_ad_library_search)
        self.add_tool(self.google_trends_analysis)
        self.add_tool(self.scrape_competitor_website)
        self.add_tool(self.analyze_competitive_positioning)

    def _create_agent_card(self) -> AgentCard:
        """Create A2A agent card for competitive research."""
        return AgentCard(
            name="Competitive Research Agent",
            description="Specializes in competitive intelligence, ad library monitoring, trend analysis, and market positioning.",
            capabilities={
                "ad_library_search": True,
                "trend_analysis": True,
                "website_scraping": True,
                "competitive_positioning": True,
            },
            endpoints={
                "invoke": f"http://localhost:{self.port}/invoke",
                "health": f"http://localhost:{self.port}/health",
                "agent_card": f"http://localhost:{self.port}/.well-known/agent-card.json",
            },
        )

    async def meta_ad_library_search(
        self,
        advertiser_name: str,
        country: str = "US",
        ad_type: str = "ALL",
        date_range_days: int = 30,
    ) -> dict:
        """
        Search Meta Ad Library for competitor advertisements.

        Args:
            advertiser_name: Name of the advertiser/brand to search
            country: Country code for ad targeting (default: US)
            ad_type: Type of ads (ALL, POLITICAL_AND_ISSUE_ADS, etc.)
            date_range_days: Number of days to look back

        Returns:
            Dict containing ad creatives, estimated spend, and activity metrics
        """
        result = await self.meta_ad_tool.search_ads(
            advertiser_name=advertiser_name,
            country=country,
            ad_type=ad_type,
            date_range_days=date_range_days,
        )
        return self.meta_ad_tool.to_dict(result)

    async def google_trends_analysis(
        self,
        keywords: list[str],
        geo: str = "US",
        timeframe: str = "today 3-m",
        compare_to_category: bool = True,
    ) -> dict:
        """
        Analyze Google Trends data for keywords and competitors.

        Args:
            keywords: List of keywords/brand names to analyze
            geo: Geographic region (default: US)
            timeframe: Time range for analysis
            compare_to_category: Whether to compare to category trends

        Returns:
            Dict containing trend data, seasonality, and related queries
        """
        result = await self.trends_tool.analyze_trends(
            keywords=keywords,
            geo=geo,
            timeframe=timeframe,
        )
        return self.trends_tool.to_dict(result)

    async def scrape_competitor_website(
        self,
        url: str,
        extract_offers: bool = True,
        extract_pricing: bool = True,
        extract_messaging: bool = True,
    ) -> dict:
        """
        Scrape competitor website for offers, pricing, and messaging.

        Args:
            url: Competitor website URL
            extract_offers: Whether to extract promotional offers
            extract_pricing: Whether to extract pricing information
            extract_messaging: Whether to extract key messaging/value props

        Returns:
            Dict containing extracted information from the website
        """
        result = await self.scraper_tool.scrape(
            url=url,
            extract_offers=extract_offers,
            extract_pricing=extract_pricing,
            extract_messaging=extract_messaging,
        )
        return self.scraper_tool.to_dict(result)

    async def analyze_competitive_positioning(
        self,
        brand: str,
        competitors: list[str],
        dimensions: list[str] = None,
    ) -> dict:
        """
        Synthesize competitive positioning analysis.

        Args:
            brand: Your brand name
            competitors: List of competitor brand names
            dimensions: Positioning dimensions to analyze

        Returns:
            Dict containing positioning map and strategic recommendations
        """
        dimensions = dimensions or ["price", "quality", "features", "brand_awareness"]

        # Gather data from all sources
        all_competitors = [brand] + competitors

        # Get trends data
        trends_result = await self.trends_tool.analyze_trends(
            keywords=all_competitors[:5],  # Limit to 5 for Google Trends
            timeframe="today 12-m",
        )

        # Analyze positioning based on trends
        positioning = {}
        for keyword in all_competitors:
            trend_data = next(
                (t for t in trends_result.trend_data if t.keyword == keyword),
                None
            )

            if trend_data:
                positioning[keyword] = {
                    "search_interest": trend_data.average_interest,
                    "trend_direction": trend_data.trend_direction,
                    "percent_change": trend_data.percent_change,
                }
            else:
                positioning[keyword] = {
                    "search_interest": 50,
                    "trend_direction": "STABLE",
                    "percent_change": 0,
                }

        # Generate strategic recommendations
        brand_data = positioning.get(brand, {})
        recommendations = []

        if brand_data.get("trend_direction") == "DECLINING":
            recommendations.append("Consider increasing brand awareness campaigns")
        elif brand_data.get("trend_direction") == "RISING":
            recommendations.append("Capitalize on growing brand momentum with conversion campaigns")

        # Check competitive gaps
        for comp in competitors:
            comp_data = positioning.get(comp, {})
            if comp_data.get("search_interest", 0) > brand_data.get("search_interest", 0):
                recommendations.append(f"Increase competitive targeting against {comp}")

        return {
            "brand": brand,
            "competitors": competitors,
            "positioning_map": positioning,
            "recommendations": recommendations,
            "analysis_dimensions": dimensions,
        }

    async def _process_mock(self, query: str, context: Optional[dict]) -> AgentResponse:
        """Process query with mock implementation."""
        # Determine analysis type from query
        query_lower = query.lower()

        findings = []
        recommendations = []
        data_sources = []

        if "ad" in query_lower or "creative" in query_lower or "meta" in query_lower:
            # Ad library analysis
            competitor = context.get("competitor", "Sample Competitor") if context else "Sample Competitor"
            ad_result = await self.meta_ad_library_search(competitor)

            findings.append({
                "type": "ad_activity",
                "competitor": competitor,
                "total_ads": ad_result.get("total_ads", 0),
                "estimated_spend": ad_result.get("estimated_total_spend", {}),
                "top_themes": ad_result.get("top_creative_themes", []),
            })
            data_sources.append("Meta Ad Library")

            recommendations.append("Monitor competitor creative refresh cycles")
            recommendations.append("Test similar messaging themes that are performing well")

        if "trend" in query_lower or "search" in query_lower:
            # Trends analysis
            keywords = context.get("keywords", ["brand", "competitor"]) if context else ["brand", "competitor"]
            trends_result = await self.google_trends_analysis(keywords)

            findings.append({
                "type": "trend_analysis",
                "keywords": keywords,
                "insights": trends_result.get("insights", []),
            })
            data_sources.append("Google Trends")

            recommendations.append("Align campaign timing with search interest peaks")

        if "website" in query_lower or "offer" in query_lower or "pricing" in query_lower:
            # Website scraping
            url = context.get("url", "https://example.com") if context else "https://example.com"
            scrape_result = await self.scrape_competitor_website(url)

            findings.append({
                "type": "website_intelligence",
                "url": url,
                "offers": scrape_result.get("offers", []),
                "messaging": scrape_result.get("messaging", []),
            })
            data_sources.append("Website Scraping")

            recommendations.append("Monitor competitor promotional calendar")
            recommendations.append("Evaluate pricing competitiveness")

        # Determine signal based on findings
        signal = "NEUTRAL"
        confidence = 75.0

        if findings:
            ad_findings = [f for f in findings if f.get("type") == "ad_activity"]
            if ad_findings:
                active_count = ad_findings[0].get("total_ads", 0)
                if active_count > 10:
                    signal = "BEARISH"  # High competitor activity
                    confidence = 80.0
                elif active_count < 5:
                    signal = "BULLISH"  # Low competitor activity
                    confidence = 70.0

        summary = f"Competitive analysis complete. Analyzed {len(findings)} data sources. "
        if signal == "BULLISH":
            summary += "Competitive landscape appears favorable with limited competitor activity."
        elif signal == "BEARISH":
            summary += "Increased competitor activity detected. Recommend defensive measures."
        else:
            summary += "Competitive landscape is stable with moderate activity levels."

        return self.format_response(
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            signal=signal,
            confidence=confidence,
            data_sources=data_sources,
            analysis_type="competitive_intelligence",
        )


# Standalone server entry point
async def main():
    """Main entry point for standalone server."""
    import argparse
    import uvicorn
    from fastapi import FastAPI

    parser = argparse.ArgumentParser(description="Competitive Research Agent")
    parser.add_argument("--port", type=int, default=8001, help="Server port")
    args = parser.parse_args()

    agent = CompetitiveResearchAgent(port=args.port)

    app = FastAPI(title="Competitive Research Agent")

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
