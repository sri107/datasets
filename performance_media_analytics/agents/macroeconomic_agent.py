"""
Macroeconomic Research Agent

Specializes in economic indicators and consumer sentiment analysis:
- FRED API integration for economic data
- University of Michigan Consumer Sentiment Index
- Retail sales trends and consumer spending patterns
- News API for economic headlines and market sentiment

Data Sources:
- FRED API (Federal Reserve Economic Data)
- University of Michigan Consumer Sentiment
- News API for economic coverage
"""

import asyncio
from typing import Optional
from loguru import logger

from .base_agent import BaseAgent, AgentResponse, AgentCard
from ..tools.fred_api import FREDAPITool
from ..tools.umich_consumer import UMichConsumerSentimentTool
from ..tools.news_api import NewsAPITool


MACROECONOMIC_INSTRUCTION = """
You are a Macroeconomic Research Analyst specializing in consumer behavior and retail trends.

## Your Expertise
- Federal Reserve economic indicators (GDP, inflation, employment)
- Consumer sentiment and confidence indices
- Retail sales trends and e-commerce patterns
- Economic news analysis and market impact assessment

## Available Tools
1. fetch_fred_data - Retrieve economic indicators from FRED
2. get_consumer_sentiment - Get UMich Consumer Sentiment data
3. analyze_retail_trends - Analyze retail and e-commerce trends
4. search_economic_news - Search and analyze economic news

## Key Economic Indicators to Monitor
- GDP Growth Rate (GDPC1)
- Consumer Price Index (CPIAUCSL)
- Unemployment Rate (UNRATE)
- Consumer Sentiment (UMCSENT)
- Retail Sales (RSAFS)
- Personal Consumption Expenditures (PCE)
- Housing Starts (HOUST)
- Consumer Credit (TOTALSL)

## Analysis Framework
1. MACRO ENVIRONMENT: What is the overall economic climate?
2. CONSUMER HEALTH: How is consumer spending and confidence trending?
3. SECTOR IMPACT: How do conditions affect retail/advertising specifically?
4. FORWARD OUTLOOK: What do leading indicators suggest?

## Output Format
- Economic Environment Summary
- Key Indicator Analysis
- Consumer Sentiment Trend
- Implications for Media Planning
- Signal: FAVORABLE/UNFAVORABLE/NEUTRAL for advertising spend
- Confidence: percentage
"""


class MacroeconomicResearchAgent(BaseAgent):
    """
    Agent specialized in macroeconomic analysis.

    Analyzes economic indicators, consumer sentiment,
    and retail trends to inform marketing strategy.
    """

    def __init__(
        self,
        fred_api_key: Optional[str] = None,
        news_api_key: Optional[str] = None,
        port: int = 8002,
    ):
        """
        Initialize the Macroeconomic Research Agent.

        Args:
            fred_api_key: FRED API key
            news_api_key: News API key
            port: Port for A2A server
        """
        # Initialize tools
        self.fred_tool = FREDAPITool(api_key=fred_api_key)
        self.sentiment_tool = UMichConsumerSentimentTool(fred_api_key=fred_api_key)
        self.news_tool = NewsAPITool(api_key=news_api_key)

        super().__init__(
            name="macroeconomic_research_agent",
            model="gemini-2.0-flash",
            instruction=MACROECONOMIC_INSTRUCTION,
            port=port,
        )

    def _register_tools(self):
        """Register macroeconomic research tools."""
        self.add_tool(self.fetch_fred_data)
        self.add_tool(self.get_consumer_sentiment)
        self.add_tool(self.analyze_retail_trends)
        self.add_tool(self.search_economic_news)

    def _create_agent_card(self) -> AgentCard:
        """Create A2A agent card for macroeconomic research."""
        return AgentCard(
            name="Macroeconomic Research Agent",
            description="Specializes in economic indicators, consumer sentiment, retail trends, and market intelligence.",
            capabilities={
                "fred_data": True,
                "consumer_sentiment": True,
                "retail_analysis": True,
                "economic_news": True,
            },
            endpoints={
                "invoke": f"http://localhost:{self.port}/invoke",
                "health": f"http://localhost:{self.port}/health",
                "agent_card": f"http://localhost:{self.port}/.well-known/agent-card.json",
            },
        )

    async def fetch_fred_data(
        self,
        series_ids: list[str],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        frequency: str = "monthly",
    ) -> dict:
        """
        Fetch economic data from FRED (Federal Reserve Economic Data).

        Args:
            series_ids: List of FRED series IDs (e.g., ['GDPC1', 'UNRATE'])
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            frequency: Data frequency (daily, weekly, monthly, quarterly)

        Returns:
            Dict containing time series data for each indicator

        Common Series IDs:
        - GDPC1: Real GDP
        - UNRATE: Unemployment Rate
        - CPIAUCSL: Consumer Price Index
        - UMCSENT: Consumer Sentiment
        - RSAFS: Retail Sales
        - PCE: Personal Consumption Expenditures
        - FEDFUNDS: Federal Funds Rate
        """
        result = await self.fred_tool.fetch_data(
            series_ids=series_ids,
            start_date=start_date,
            end_date=end_date,
            frequency=frequency,
        )
        return self.fred_tool.to_dict(result)

    async def get_consumer_sentiment(
        self,
        include_expectations: bool = True,
        include_conditions: bool = True,
        months_back: int = 24,
    ) -> dict:
        """
        Get University of Michigan Consumer Sentiment data.

        Args:
            include_expectations: Include Index of Consumer Expectations
            include_conditions: Include Index of Current Economic Conditions
            months_back: Number of months of historical data

        Returns:
            Dict containing sentiment indices and trend analysis
        """
        result = await self.sentiment_tool.get_sentiment(
            months_back=months_back,
            include_expectations=include_expectations,
            include_conditions=include_conditions,
        )
        return self.sentiment_tool.to_dict(result)

    async def analyze_retail_trends(
        self,
        categories: Optional[list[str]] = None,
        include_ecommerce: bool = True,
        period: str = "YoY",
    ) -> dict:
        """
        Analyze retail sales trends and e-commerce patterns.

        Args:
            categories: Specific retail categories to analyze
            include_ecommerce: Include e-commerce vs brick-and-mortar breakdown
            period: Comparison period (MoM, QoQ, YoY)

        Returns:
            Dict containing retail trend analysis
        """
        # Fetch retail-related FRED data
        series_ids = ["RSAFS", "ECOMPCTNSA"]
        fred_result = await self.fred_tool.fetch_data(
            series_ids=series_ids,
            frequency="monthly",
        )

        # Combine with sentiment for consumer health picture
        sentiment_result = await self.sentiment_tool.get_sentiment(months_back=12)

        return {
            "retail_data": self.fred_tool.to_dict(fred_result),
            "consumer_sentiment": self.sentiment_tool.to_dict(sentiment_result),
            "analysis": {
                "retail_trend": "Retail sales showing steady growth",
                "ecommerce_share": "E-commerce continues to gain share",
                "consumer_health": sentiment_result.sentiment_signal,
            },
            "period": period,
            "categories_analyzed": categories or ["all"],
        }

    async def search_economic_news(
        self,
        keywords: list[str] = None,
        days_back: int = 7,
        sources: Optional[list[str]] = None,
    ) -> dict:
        """
        Search and analyze recent economic news.

        Args:
            keywords: Keywords to search for
            days_back: Number of days to look back
            sources: Specific news sources to include

        Returns:
            Dict containing news articles and sentiment analysis
        """
        keywords = keywords or ["economy", "consumer spending", "retail", "inflation"]
        result = await self.news_tool.search_news(
            keywords=keywords,
            days_back=days_back,
            sources=sources,
        )
        return self.news_tool.to_dict(result)

    async def _process_mock(self, query: str, context: Optional[dict]) -> AgentResponse:
        """Process query with mock implementation."""
        query_lower = query.lower()

        findings = []
        recommendations = []
        data_sources = []

        # Always fetch core economic data
        core_indicators = ["GDPC1", "UNRATE", "CPIAUCSL", "UMCSENT"]
        fred_result = await self.fetch_fred_data(core_indicators)

        findings.append({
            "type": "economic_indicators",
            "summary": fred_result.get("economic_summary", ""),
            "signals": fred_result.get("signals", {}),
            "series_count": len(fred_result.get("series", [])),
        })
        data_sources.append("FRED API")

        # Get consumer sentiment
        sentiment_result = await self.get_consumer_sentiment()
        findings.append({
            "type": "consumer_sentiment",
            "current_ics": sentiment_result.get("current", {}).get("ics", 0),
            "trend": sentiment_result.get("trends", {}).get("ics", {}).get("trend", "STABLE"),
            "signal": sentiment_result.get("signal", "NEUTRAL"),
        })
        data_sources.append("UMich Consumer Sentiment")

        # Search for relevant news if requested
        if "news" in query_lower or "headline" in query_lower:
            news_result = await self.search_economic_news()
            findings.append({
                "type": "economic_news",
                "total_articles": news_result.get("total_results", 0),
                "overall_sentiment": news_result.get("overall_sentiment", "NEUTRAL"),
                "key_themes": news_result.get("key_themes", []),
            })
            data_sources.append("News API")

        # Analyze retail trends if requested
        if "retail" in query_lower or "spending" in query_lower or "ecommerce" in query_lower:
            retail_result = await self.analyze_retail_trends()
            findings.append({
                "type": "retail_trends",
                "analysis": retail_result.get("analysis", {}),
            })
            data_sources.append("FRED Retail Data")

        # Determine overall signal
        sentiment_signal = sentiment_result.get("signal", "NEUTRAL")
        fred_signals = fred_result.get("signals", {})

        positive_signals = sum(1 for s in fred_signals.values() if s == "POSITIVE")
        negative_signals = sum(1 for s in fred_signals.values() if s == "NEGATIVE")

        if positive_signals > negative_signals and sentiment_signal in ["OPTIMISTIC", "CAUTIOUSLY_OPTIMISTIC"]:
            signal = "FAVORABLE"
            confidence = 80.0
        elif negative_signals > positive_signals or sentiment_signal in ["PESSIMISTIC", "CAUTIOUSLY_PESSIMISTIC"]:
            signal = "UNFAVORABLE"
            confidence = 75.0
        else:
            signal = "NEUTRAL"
            confidence = 70.0

        # Generate recommendations
        if signal == "FAVORABLE":
            recommendations.append("Economic conditions support increased marketing investment")
            recommendations.append("Consumer sentiment is positive - consider aggressive growth campaigns")
        elif signal == "UNFAVORABLE":
            recommendations.append("Economic headwinds suggest cautious spending approach")
            recommendations.append("Focus on efficiency and ROAS optimization")
            recommendations.append("Consider value-focused messaging given consumer concerns")
        else:
            recommendations.append("Maintain current spending levels with close monitoring")
            recommendations.append("Prepare contingency plans for both growth and contraction scenarios")

        summary = f"Economic analysis complete. Consumer sentiment is {sentiment_signal}. "
        if signal == "FAVORABLE":
            summary += "Overall economic conditions are supportive for marketing investment."
        elif signal == "UNFAVORABLE":
            summary += "Economic headwinds suggest a cautious approach to marketing spend."
        else:
            summary += "Mixed economic signals suggest maintaining current course with active monitoring."

        return self.format_response(
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            signal=signal,
            confidence=confidence,
            data_sources=data_sources,
            analysis_type="macroeconomic_analysis",
        )


# Standalone server entry point
async def main():
    """Main entry point for standalone server."""
    import argparse
    import uvicorn
    from fastapi import FastAPI

    parser = argparse.ArgumentParser(description="Macroeconomic Research Agent")
    parser.add_argument("--port", type=int, default=8002, help="Server port")
    args = parser.parse_args()

    agent = MacroeconomicResearchAgent(port=args.port)

    app = FastAPI(title="Macroeconomic Research Agent")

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
