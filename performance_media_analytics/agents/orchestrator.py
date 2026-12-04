"""
Performance Media Analytics Orchestrator

This is the root coordinator agent that:
1. Receives user queries about marketing/media performance
2. Decomposes complex queries into sub-tasks
3. Routes tasks to specialized agents via A2A Protocol
4. Synthesizes responses from all agents
5. Maintains session state and memory across interactions

Key Capabilities:
- Multi-agent coordination using Sequential, Parallel, and Loop workflows
- Dynamic routing based on query intent classification
- Cross-agent data sharing and context propagation
- Comprehensive response synthesis with confidence scoring
"""

import asyncio
import json
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field
from loguru import logger

from .base_agent import BaseAgent, AgentResponse, AgentCard


ORCHESTRATOR_INSTRUCTION = """
You are the Performance Media Analytics Orchestrator, a senior Marketing Science director
coordinating a team of specialized AI agents to deliver comprehensive marketing insights.

## Your Role
You coordinate 6 specialized agents to answer complex marketing analytics questions:
1. Competitive Research Agent - Market intelligence and competitor analysis
2. Macroeconomic Research Agent - Economic trends and consumer sentiment
3. Website Analytics Agent - Digital experience and conversion metrics
4. Media Performance Agent - Advertising delivery and efficiency metrics
5. Forecasting Agent - Predictive analytics and projections
6. Experimental Design Agent - Test & Learn strategy recommendations

## Workflow Guidelines
1. ANALYZE the user query to identify which agents are needed
2. DECOMPOSE complex queries into specific sub-tasks for each agent
3. EXECUTE tasks in parallel when possible, sequentially when dependencies exist
4. SYNTHESIZE all agent responses into a cohesive, actionable insight
5. PROVIDE confidence scores and data source citations

## Response Format
Always structure your final response with:
- Executive Summary (2-3 sentences)
- Key Findings (bullet points from each relevant agent)
- Recommended Actions (prioritized list)
- Confidence Score (0-100%)
- Data Sources Used

## Important Rules
- Always cite which agent provided which insight
- Flag any conflicting signals between agents
- Recommend follow-up analyses when appropriate
- Maintain context across conversation turns
"""


@dataclass
class AgentTask:
    """Represents a task to be executed by a specialized agent."""

    agent_name: str
    query: str
    context: dict = field(default_factory=dict)
    priority: int = 1
    depends_on: list[str] = field(default_factory=list)


@dataclass
class OrchestratorResponse:
    """Structured response from the orchestrator."""

    executive_summary: str
    key_findings: dict[str, list[str]]
    recommended_actions: list[str]
    confidence_score: float
    data_sources: list[str]
    agent_responses: dict[str, AgentResponse]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    conflicting_signals: list[str] = field(default_factory=list)
    follow_up_suggestions: list[str] = field(default_factory=list)


class PerformanceMediaOrchestrator(BaseAgent):
    """
    Root orchestrator agent for Performance Media Analytics.

    Coordinates all specialized agents and synthesizes
    comprehensive marketing insights.
    """

    def __init__(self, port: int = 8000):
        """
        Initialize the Performance Media Analytics Orchestrator.

        Args:
            port: Port for A2A server
        """
        self.port = port
        self._agents = {}
        self._session_memory = {}

        super().__init__(
            name="performance_media_orchestrator",
            model="gemini-2.0-flash",
            instruction=ORCHESTRATOR_INSTRUCTION,
            port=port,
        )

        # Initialize specialized agents
        self._initialize_agents()

    def _initialize_agents(self):
        """Initialize all specialized agents."""
        from .competitive_research_agent import CompetitiveResearchAgent
        from .macroeconomic_agent import MacroeconomicResearchAgent
        from .website_analytics_agent import WebsiteAnalyticsAgent
        from .media_performance_agent import MediaPerformanceAgent
        from .forecasting_agent import ForecastingAgent
        from .experimental_design_agent import ExperimentalDesignAgent

        self._agents = {
            "competitive": CompetitiveResearchAgent(port=8001),
            "macroeconomic": MacroeconomicResearchAgent(port=8002),
            "website_analytics": WebsiteAnalyticsAgent(port=8003),
            "media_performance": MediaPerformanceAgent(port=8004),
            "forecasting": ForecastingAgent(port=8005),
            "experimental_design": ExperimentalDesignAgent(port=8006),
        }
        logger.info(f"Initialized {len(self._agents)} specialized agents")

    def _register_tools(self):
        """Register orchestrator tools."""
        self.add_tool(self.route_to_competitive_agent)
        self.add_tool(self.route_to_macroeconomic_agent)
        self.add_tool(self.route_to_website_analytics_agent)
        self.add_tool(self.route_to_media_performance_agent)
        self.add_tool(self.route_to_forecasting_agent)
        self.add_tool(self.route_to_experimental_design_agent)
        self.add_tool(self.parallel_agent_execution)
        self.add_tool(self.synthesize_multi_agent_response)

    def _create_agent_card(self) -> AgentCard:
        """Create A2A agent card for orchestrator."""
        return AgentCard(
            name="Performance Media Analytics Orchestrator",
            description="Central coordinator for marketing science analysis across competitive, macroeconomic, website, media, forecasting, and experimental design domains.",
            capabilities={
                "multi_agent_coordination": True,
                "parallel_execution": True,
                "session_management": True,
                "memory": True,
            },
            endpoints={
                "invoke": f"http://localhost:{self.port}/invoke",
                "health": f"http://localhost:{self.port}/health",
                "agent_card": f"http://localhost:{self.port}/.well-known/agent-card.json",
            },
        )

    def _classify_query_intent(self, query: str) -> list[str]:
        """Classify query intent to determine which agents to invoke."""
        query_lower = query.lower()
        agents_needed = []

        # Competitive intelligence keywords
        if any(kw in query_lower for kw in ["competitor", "competitive", "market", "trend", "ad library"]):
            agents_needed.append("competitive")

        # Macroeconomic keywords
        if any(kw in query_lower for kw in ["economic", "consumer", "sentiment", "gdp", "inflation", "spending"]):
            agents_needed.append("macroeconomic")

        # Website analytics keywords
        if any(kw in query_lower for kw in ["website", "conversion", "funnel", "traffic", "session", "bounce"]):
            agents_needed.append("website_analytics")

        # Media performance keywords
        if any(kw in query_lower for kw in ["media", "campaign", "ad", "creative", "search", "social", "roas", "cpa"]):
            agents_needed.append("media_performance")

        # Forecasting keywords
        if any(kw in query_lower for kw in ["forecast", "predict", "projection", "expect", "next month", "pacing"]):
            agents_needed.append("forecasting")

        # Experimental design keywords
        if any(kw in query_lower for kw in ["test", "experiment", "a/b", "hypothesis", "significance"]):
            agents_needed.append("experimental_design")

        # Comprehensive queries
        if any(kw in query_lower for kw in ["comprehensive", "overall", "full analysis", "everything", "all"]):
            agents_needed = list(self._agents.keys())

        # Default to key agents if no specific intent detected
        if not agents_needed:
            agents_needed = ["website_analytics", "media_performance"]

        return agents_needed

    async def route_to_competitive_agent(
        self,
        query: str,
        competitive_set: Optional[list[str]] = None,
    ) -> dict:
        """Route competitive intelligence queries to the Competitive Research Agent."""
        context = {"competitive_set": competitive_set} if competitive_set else {}
        result = await self._agents["competitive"].analyze(query, context)
        return result.to_dict()

    async def route_to_macroeconomic_agent(
        self,
        query: str,
        indicators: Optional[list[str]] = None,
    ) -> dict:
        """Route economic queries to the Macroeconomic Research Agent."""
        context = {"indicators": indicators} if indicators else {}
        result = await self._agents["macroeconomic"].analyze(query, context)
        return result.to_dict()

    async def route_to_website_analytics_agent(
        self,
        query: str,
        date_range: str = "last_30_days",
    ) -> dict:
        """Route website analytics queries to the Website Analytics Agent."""
        context = {"date_range": date_range}
        result = await self._agents["website_analytics"].analyze(query, context)
        return result.to_dict()

    async def route_to_media_performance_agent(
        self,
        query: str,
        platform: Optional[str] = None,
    ) -> dict:
        """Route media performance queries to the Media Performance Agent."""
        context = {"platform": platform} if platform else {}
        result = await self._agents["media_performance"].analyze(query, context)
        return result.to_dict()

    async def route_to_forecasting_agent(
        self,
        query: str,
        metric: Optional[str] = None,
        horizon: str = "daily",
    ) -> dict:
        """Route forecasting queries to the Forecasting Agent."""
        context = {"metric": metric, "horizon": horizon}
        result = await self._agents["forecasting"].analyze(query, context)
        return result.to_dict()

    async def route_to_experimental_design_agent(
        self,
        query: str,
        focus_area: str = "all",
    ) -> dict:
        """Route experimental design queries to the Experimental Design Agent."""
        context = {"focus_area": focus_area}
        result = await self._agents["experimental_design"].analyze(query, context)
        return result.to_dict()

    async def parallel_agent_execution(
        self,
        agent_tasks: dict[str, str],
    ) -> dict:
        """
        Execute multiple agent queries in parallel.

        Args:
            agent_tasks: Dict mapping agent names to their queries

        Returns:
            Dict containing all agent responses
        """
        tasks = []
        agent_names = []

        for agent_name, query in agent_tasks.items():
            if agent_name in self._agents:
                tasks.append(self._agents[agent_name].analyze(query, {}))
                agent_names.append(agent_name)
            else:
                logger.warning(f"Unknown agent: {agent_name}")

        # Execute in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        responses = {}
        for name, result in zip(agent_names, results):
            if isinstance(result, Exception):
                logger.error(f"Error from {name}: {result}")
                responses[name] = {"error": str(result)}
            else:
                responses[name] = result.to_dict()

        return responses

    async def synthesize_multi_agent_response(
        self,
        agent_responses: dict[str, dict],
    ) -> OrchestratorResponse:
        """
        Synthesize responses from multiple agents.

        Args:
            agent_responses: Dict of agent responses

        Returns:
            OrchestratorResponse with synthesized insights
        """
        # Collect findings from each agent
        key_findings = {}
        all_recommendations = []
        data_sources = []
        signals = {}

        for agent_name, response in agent_responses.items():
            if "error" in response:
                continue

            # Extract findings
            agent_findings = []
            for finding in response.get("findings", []):
                if isinstance(finding, dict):
                    agent_findings.append(finding.get("type", str(finding)))
            key_findings[agent_name] = agent_findings

            # Collect recommendations
            all_recommendations.extend(response.get("recommendations", []))

            # Collect data sources
            data_sources.extend(response.get("data_sources", []))

            # Track signals
            signals[agent_name] = response.get("signal", "NEUTRAL")

        # Detect conflicting signals
        conflicting = []
        positive_signals = ["POSITIVE", "FAVORABLE", "HEALTHY", "STRONG", "BULLISH", "OUTPERFORMING"]
        negative_signals = ["NEGATIVE", "UNFAVORABLE", "DECLINING", "WEAK", "BEARISH", "UNDERPERFORMING"]

        has_positive = any(s in positive_signals for s in signals.values())
        has_negative = any(s in negative_signals for s in signals.values())

        if has_positive and has_negative:
            pos_agents = [a for a, s in signals.items() if s in positive_signals]
            neg_agents = [a for a, s in signals.items() if s in negative_signals]
            conflicting.append(
                f"Conflicting signals: {', '.join(pos_agents)} show positive outlook while {', '.join(neg_agents)} show concerns"
            )

        # Calculate overall confidence
        confidences = [r.get("confidence", 70) for r in agent_responses.values() if "confidence" in r]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 70

        # Generate executive summary
        num_agents = len([r for r in agent_responses.values() if "error" not in r])
        executive_summary = f"Analysis complete using {num_agents} specialized agents. "

        if has_positive and not has_negative:
            executive_summary += "Overall outlook is positive with favorable conditions across analyzed dimensions."
        elif has_negative and not has_positive:
            executive_summary += "Analysis reveals areas of concern that require attention."
        else:
            executive_summary += "Mixed signals detected - recommend targeted optimization while monitoring key metrics."

        # Deduplicate recommendations
        unique_recommendations = list(dict.fromkeys(all_recommendations))[:10]

        # Deduplicate data sources
        unique_sources = list(dict.fromkeys(data_sources))

        # Generate follow-up suggestions
        follow_ups = []
        if "forecasting" not in agent_responses:
            follow_ups.append("Request forecasting analysis for forward-looking projections")
        if "experimental_design" not in agent_responses:
            follow_ups.append("Consider test recommendations to validate optimization opportunities")
        if conflicting:
            follow_ups.append("Conduct deeper analysis to resolve conflicting signals")

        return OrchestratorResponse(
            executive_summary=executive_summary,
            key_findings=key_findings,
            recommended_actions=unique_recommendations,
            confidence_score=avg_confidence,
            data_sources=unique_sources,
            agent_responses={
                name: AgentResponse(**resp) if isinstance(resp, dict) and "error" not in resp else None
                for name, resp in agent_responses.items()
            },
            conflicting_signals=conflicting,
            follow_up_suggestions=follow_ups,
        )

    async def _process_mock(self, query: str, context: Optional[dict]) -> AgentResponse:
        """Process query through the orchestration workflow."""
        # Classify query intent
        agents_needed = self._classify_query_intent(query)
        logger.info(f"Query requires agents: {agents_needed}")

        # Create tasks for parallel execution
        agent_tasks = {agent: query for agent in agents_needed}

        # Execute in parallel
        agent_responses = await self.parallel_agent_execution(agent_tasks)

        # Synthesize response
        synthesized = await self.synthesize_multi_agent_response(agent_responses)

        # Convert to standard AgentResponse
        findings = []
        for agent_name, agent_findings in synthesized.key_findings.items():
            findings.append({
                "source_agent": agent_name,
                "findings": agent_findings,
                "signal": agent_responses.get(agent_name, {}).get("signal", "NEUTRAL"),
            })

        # Determine overall signal
        if synthesized.conflicting_signals:
            signal = "MIXED"
        elif any(s in ["POSITIVE", "FAVORABLE", "HEALTHY", "STRONG", "OUTPERFORMING"]
                 for r in agent_responses.values() for s in [r.get("signal", "")]):
            signal = "POSITIVE"
        elif any(s in ["NEGATIVE", "UNFAVORABLE", "DECLINING", "WEAK", "UNDERPERFORMING"]
                 for r in agent_responses.values() for s in [r.get("signal", "")]):
            signal = "NEGATIVE"
        else:
            signal = "NEUTRAL"

        return self.format_response(
            summary=synthesized.executive_summary,
            findings=findings,
            recommendations=synthesized.recommended_actions,
            signal=signal,
            confidence=synthesized.confidence_score,
            data_sources=synthesized.data_sources,
            analysis_type="comprehensive_analysis",
            metadata={
                "agents_invoked": agents_needed,
                "conflicting_signals": synthesized.conflicting_signals,
                "follow_up_suggestions": synthesized.follow_up_suggestions,
            },
        )

    async def analyze_comprehensive(self, query: str) -> OrchestratorResponse:
        """
        Run comprehensive analysis using all agents.

        Args:
            query: User query

        Returns:
            OrchestratorResponse with full analysis
        """
        # Invoke all agents
        agent_tasks = {name: query for name in self._agents.keys()}
        agent_responses = await self.parallel_agent_execution(agent_tasks)
        return await self.synthesize_multi_agent_response(agent_responses)


# Standalone server entry point
async def main():
    """Main entry point for standalone server."""
    import argparse
    import uvicorn
    from fastapi import FastAPI

    parser = argparse.ArgumentParser(description="Performance Media Analytics Orchestrator")
    parser.add_argument("--port", type=int, default=8000, help="Server port")
    args = parser.parse_args()

    orchestrator = PerformanceMediaOrchestrator(port=args.port)

    app = FastAPI(title="Performance Media Analytics Orchestrator")

    @app.get("/.well-known/agent-card.json")
    async def get_agent_card():
        return orchestrator.get_agent_card()

    @app.get("/health")
    async def health():
        health_status = await orchestrator.health_check()
        # Add sub-agent health
        health_status["sub_agents"] = list(orchestrator._agents.keys())
        return health_status

    @app.post("/invoke")
    async def invoke(request: dict):
        query = request.get("query", "")
        context = request.get("context", {})
        result = await orchestrator.analyze(query, context)
        return result.to_dict()

    @app.post("/analyze/comprehensive")
    async def analyze_comprehensive(request: dict):
        query = request.get("query", "")
        result = await orchestrator.analyze_comprehensive(query)
        return {
            "executive_summary": result.executive_summary,
            "key_findings": result.key_findings,
            "recommended_actions": result.recommended_actions,
            "confidence_score": result.confidence_score,
            "data_sources": result.data_sources,
            "conflicting_signals": result.conflicting_signals,
            "follow_up_suggestions": result.follow_up_suggestions,
            "timestamp": result.timestamp,
        }

    uvicorn.run(app, host="0.0.0.0", port=args.port)


if __name__ == "__main__":
    asyncio.run(main())
