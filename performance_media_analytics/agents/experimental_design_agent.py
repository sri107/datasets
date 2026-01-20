"""
Experimental Design Agent

Specializes in Test & Learn strategy and experimental design:
- A/B test design and analysis
- Multi-armed bandit recommendations
- Media mix experiments
- Statistical significance calculations

Data Sources:
- All other agents for test ideation
- Publisher data for test opportunities
- Historical test results
"""

import asyncio
import math
from datetime import datetime, timedelta
from typing import Optional
from loguru import logger

from .base_agent import BaseAgent, AgentResponse, AgentCard


EXPERIMENTAL_DESIGN_INSTRUCTION = """
You are an Experimentation Specialist focused on Marketing Science test design.

## Your Expertise
- A/B and multivariate test design
- Statistical power analysis and sample size calculation
- Test prioritization and roadmap development
- Results analysis and statistical significance
- Incrementality testing methodologies

## Available Tools
1. design_ab_test - Design an A/B test with parameters
2. calculate_sample_size - Determine required sample size
3. analyze_test_results - Analyze completed test results
4. recommend_tests - Recommend tests based on data from other agents

## Test Types You Can Design

### Media Tests
- Creative A/B tests
- Audience targeting tests
- Bid strategy tests
- Budget allocation tests
- Channel incrementality tests

### Website Tests
- Landing page tests
- Checkout flow tests
- Product page tests
- Navigation tests

### Cross-Channel Tests
- Media mix modeling experiments
- Attribution model tests
- Cross-device tests

## Test Prioritization Framework (ICE)
- IMPACT: How much will this move the needle?
- CONFIDENCE: How confident are we in the hypothesis?
- EASE: How easy is it to implement?

## Analysis Framework
1. HYPOTHESIS: What are we testing and why?
2. DESIGN: How should we structure the test?
3. SAMPLE SIZE: How much data do we need?
4. DURATION: How long should the test run?
5. SUCCESS CRITERIA: What defines success?

## Output Format
- Test Design Summary
- Statistical Parameters
- Sample Size Requirements
- Expected Duration
- Success Criteria
- Risks and Mitigation
- Confidence: percentage
"""


class ExperimentalDesignAgent(BaseAgent):
    """
    Agent specialized in experimental design.

    Provides test design, sample size calculation,
    results analysis, and test recommendations.
    """

    def __init__(self, port: int = 8006):
        """
        Initialize the Experimental Design Agent.

        Args:
            port: Port for A2A server
        """
        super().__init__(
            name="experimental_design_agent",
            model="gemini-2.0-flash",
            instruction=EXPERIMENTAL_DESIGN_INSTRUCTION,
            port=port,
        )

    def _register_tools(self):
        """Register experimental design tools."""
        self.add_tool(self.design_ab_test)
        self.add_tool(self.calculate_sample_size)
        self.add_tool(self.analyze_test_results)
        self.add_tool(self.recommend_tests)
        self.add_tool(self.prioritize_test_roadmap)

    def _create_agent_card(self) -> AgentCard:
        """Create A2A agent card for experimental design."""
        return AgentCard(
            name="Experimental Design Agent",
            description="Specializes in A/B test design, sample size calculation, statistical analysis, and test recommendations.",
            capabilities={
                "ab_test_design": True,
                "sample_size_calculation": True,
                "statistical_analysis": True,
                "test_recommendations": True,
            },
            endpoints={
                "invoke": f"http://localhost:{self.port}/invoke",
                "health": f"http://localhost:{self.port}/health",
                "agent_card": f"http://localhost:{self.port}/.well-known/agent-card.json",
            },
        )

    async def design_ab_test(
        self,
        test_name: str,
        hypothesis: str,
        control_description: str,
        treatment_description: str,
        primary_metric: str,
        secondary_metrics: Optional[list[str]] = None,
        test_type: str = "ab_test",
    ) -> dict:
        """
        Design an A/B test with all required parameters.

        Args:
            test_name: Name of the test
            hypothesis: Test hypothesis
            control_description: Description of control experience
            treatment_description: Description of treatment experience
            primary_metric: Primary success metric
            secondary_metrics: Secondary metrics to track
            test_type: Type of test (ab_test, multivariate, bandit)

        Returns:
            Dict containing complete test design
        """
        secondary_metrics = secondary_metrics or []

        # Calculate sample size based on typical parameters
        sample_size_result = await self.calculate_sample_size(
            baseline_rate=0.03,  # 3% conversion rate
            minimum_detectable_effect=0.1,  # 10% MDE
        )

        # Estimate duration based on typical traffic
        daily_visitors = 5000  # Assumption
        total_sample = sample_size_result["total_sample_size"]
        estimated_days = math.ceil(total_sample / daily_visitors)

        return {
            "test_name": test_name,
            "test_type": test_type,
            "hypothesis": hypothesis,
            "design": {
                "control": {
                    "name": "Control (A)",
                    "description": control_description,
                    "traffic_allocation": 50,
                },
                "treatment": {
                    "name": "Treatment (B)",
                    "description": treatment_description,
                    "traffic_allocation": 50,
                },
            },
            "metrics": {
                "primary": primary_metric,
                "secondary": secondary_metrics,
            },
            "statistical_parameters": {
                "confidence_level": 0.95,
                "statistical_power": 0.80,
                "minimum_detectable_effect": "10%",
                "test_type": "two-sided",
            },
            "sample_size": sample_size_result,
            "duration": {
                "estimated_days": estimated_days,
                "minimum_days": max(7, estimated_days),  # At least 1 week for weekly patterns
                "daily_visitors_assumption": daily_visitors,
            },
            "success_criteria": {
                "primary": f"{primary_metric} improvement >= 10% with p < 0.05",
                "guardrails": ["No degradation in secondary metrics > 5%"],
            },
            "risks": [
                {
                    "risk": "Novelty effect",
                    "mitigation": "Run test for at least 2 weeks",
                },
                {
                    "risk": "Sample ratio mismatch",
                    "mitigation": "Monitor daily traffic split",
                },
            ],
            "status": "READY_FOR_LAUNCH",
        }

    async def calculate_sample_size(
        self,
        baseline_rate: float,
        minimum_detectable_effect: float,
        statistical_power: float = 0.8,
        significance_level: float = 0.05,
        test_type: str = "two_sided",
    ) -> dict:
        """
        Calculate required sample size for statistical significance.

        Args:
            baseline_rate: Current conversion rate (e.g., 0.03 for 3%)
            minimum_detectable_effect: Minimum % change to detect (e.g., 0.1 for 10%)
            statistical_power: Desired power (typically 0.8)
            significance_level: Alpha level (typically 0.05)
            test_type: one_sided or two_sided

        Returns:
            Dict containing sample size per variant and expected duration
        """
        # Calculate effect size
        p1 = baseline_rate
        p2 = baseline_rate * (1 + minimum_detectable_effect)
        pooled_p = (p1 + p2) / 2

        # Z-scores for power and significance
        if test_type == "two_sided":
            z_alpha = 1.96  # 95% confidence
        else:
            z_alpha = 1.645  # 95% confidence, one-sided
        z_beta = 0.84  # 80% power

        # Sample size formula
        if pooled_p > 0 and pooled_p < 1:
            n = (2 * pooled_p * (1 - pooled_p) * (z_alpha + z_beta) ** 2) / ((p2 - p1) ** 2)
            sample_per_variant = int(math.ceil(n))
        else:
            sample_per_variant = 10000  # Default

        return {
            "sample_per_variant": sample_per_variant,
            "total_sample_size": sample_per_variant * 2,
            "parameters": {
                "baseline_rate": f"{baseline_rate * 100:.1f}%",
                "minimum_detectable_effect": f"{minimum_detectable_effect * 100:.0f}%",
                "expected_treatment_rate": f"{p2 * 100:.1f}%",
                "statistical_power": f"{statistical_power * 100:.0f}%",
                "significance_level": f"{significance_level * 100:.0f}%",
                "test_type": test_type,
            },
        }

    async def analyze_test_results(
        self,
        control_conversions: int,
        control_visitors: int,
        treatment_conversions: int,
        treatment_visitors: int,
        confidence_level: float = 0.95,
    ) -> dict:
        """
        Analyze completed A/B test results.

        Args:
            control_conversions: Number of conversions in control
            control_visitors: Number of visitors in control
            treatment_conversions: Number of conversions in treatment
            treatment_visitors: Number of visitors in treatment
            confidence_level: Confidence level for analysis

        Returns:
            Dict containing statistical analysis and recommendation
        """
        # Calculate conversion rates
        control_rate = control_conversions / control_visitors if control_visitors > 0 else 0
        treatment_rate = treatment_conversions / treatment_visitors if treatment_visitors > 0 else 0

        # Relative uplift
        relative_uplift = ((treatment_rate - control_rate) / control_rate) * 100 if control_rate > 0 else 0

        # Pooled standard error
        pooled_rate = (control_conversions + treatment_conversions) / (control_visitors + treatment_visitors)
        se = math.sqrt(pooled_rate * (1 - pooled_rate) * (1 / control_visitors + 1 / treatment_visitors))

        # Z-statistic
        if se > 0:
            z_stat = (treatment_rate - control_rate) / se
        else:
            z_stat = 0

        # P-value (two-sided)
        # Using approximation for simplicity
        p_value = 2 * (1 - 0.5 * (1 + math.erf(abs(z_stat) / math.sqrt(2))))

        # Determine significance
        is_significant = p_value < (1 - confidence_level)

        # Calculate confidence interval
        z_critical = 1.96  # 95% CI
        ci_lower = (treatment_rate - control_rate) - z_critical * se
        ci_upper = (treatment_rate - control_rate) + z_critical * se

        # Recommendation
        if is_significant and relative_uplift > 0:
            recommendation = "IMPLEMENT"
            rationale = f"Treatment shows significant improvement of {relative_uplift:.1f}%"
        elif is_significant and relative_uplift < 0:
            recommendation = "DO_NOT_IMPLEMENT"
            rationale = f"Treatment shows significant decline of {relative_uplift:.1f}%"
        else:
            recommendation = "CONTINUE_TEST"
            rationale = "Results not yet statistically significant"

        return {
            "results": {
                "control": {
                    "visitors": control_visitors,
                    "conversions": control_conversions,
                    "conversion_rate": f"{control_rate * 100:.2f}%",
                },
                "treatment": {
                    "visitors": treatment_visitors,
                    "conversions": treatment_conversions,
                    "conversion_rate": f"{treatment_rate * 100:.2f}%",
                },
            },
            "analysis": {
                "relative_uplift": f"{relative_uplift:+.1f}%",
                "absolute_uplift": f"{(treatment_rate - control_rate) * 100:+.2f}%",
                "z_statistic": round(z_stat, 2),
                "p_value": round(p_value, 4),
                "is_significant": is_significant,
                "confidence_interval": [
                    f"{ci_lower * 100:.2f}%",
                    f"{ci_upper * 100:.2f}%",
                ],
            },
            "recommendation": recommendation,
            "rationale": rationale,
            "sample_ratio": {
                "control_pct": round(control_visitors / (control_visitors + treatment_visitors) * 100, 1),
                "treatment_pct": round(treatment_visitors / (control_visitors + treatment_visitors) * 100, 1),
                "is_balanced": abs(control_visitors - treatment_visitors) / (control_visitors + treatment_visitors) < 0.02,
            },
        }

    async def recommend_tests(
        self,
        data_sources: list[str] = None,
        focus_area: str = "all",
        max_recommendations: int = 5,
    ) -> dict:
        """
        Recommend tests based on insights from other agents.

        Args:
            data_sources: Which agent data to use for recommendations
            focus_area: Area to focus on (media, website, creative, audience)
            max_recommendations: Maximum number of recommendations

        Returns:
            Dict containing prioritized test recommendations
        """
        data_sources = data_sources or ["competitive", "website", "media"]

        # Generate test recommendations based on focus area
        all_recommendations = []

        if focus_area in ["all", "creative"]:
            all_recommendations.extend([
                {
                    "test_name": "Video vs Static Creative",
                    "hypothesis": "Video creatives will generate higher engagement and CVR than static images",
                    "focus_area": "creative",
                    "ice_score": {"impact": 8, "confidence": 7, "ease": 9},
                    "expected_impact": "+15% CVR",
                },
                {
                    "test_name": "UGC vs Brand Content",
                    "hypothesis": "User-generated content will outperform polished brand content",
                    "focus_area": "creative",
                    "ice_score": {"impact": 7, "confidence": 8, "ease": 7},
                    "expected_impact": "+20% engagement",
                },
            ])

        if focus_area in ["all", "audience"]:
            all_recommendations.extend([
                {
                    "test_name": "Lookalike Seed Optimization",
                    "hypothesis": "High-value customer seed will generate better performing lookalike",
                    "focus_area": "audience",
                    "ice_score": {"impact": 8, "confidence": 6, "ease": 8},
                    "expected_impact": "+10% ROAS",
                },
                {
                    "test_name": "Audience Exclusion Test",
                    "hypothesis": "Excluding past purchasers will improve prospecting efficiency",
                    "focus_area": "audience",
                    "ice_score": {"impact": 6, "confidence": 8, "ease": 9},
                    "expected_impact": "-15% CPA",
                },
            ])

        if focus_area in ["all", "website"]:
            all_recommendations.extend([
                {
                    "test_name": "Landing Page Optimization",
                    "hypothesis": "Simplified landing page will improve conversion rate",
                    "focus_area": "website",
                    "ice_score": {"impact": 9, "confidence": 7, "ease": 6},
                    "expected_impact": "+12% CVR",
                },
                {
                    "test_name": "Checkout Flow Simplification",
                    "hypothesis": "Reducing checkout steps will decrease cart abandonment",
                    "focus_area": "website",
                    "ice_score": {"impact": 9, "confidence": 8, "ease": 5},
                    "expected_impact": "+8% purchase completion",
                },
            ])

        if focus_area in ["all", "media"]:
            all_recommendations.extend([
                {
                    "test_name": "Bid Strategy Comparison",
                    "hypothesis": "Target CPA bidding will outperform maximize conversions",
                    "focus_area": "media",
                    "ice_score": {"impact": 7, "confidence": 6, "ease": 9},
                    "expected_impact": "-10% CPA",
                },
                {
                    "test_name": "Budget Allocation Test",
                    "hypothesis": "Shifting budget to top-performing channels will improve overall ROAS",
                    "focus_area": "media",
                    "ice_score": {"impact": 8, "confidence": 7, "ease": 8},
                    "expected_impact": "+8% ROAS",
                },
            ])

        # Calculate total ICE score and sort
        for rec in all_recommendations:
            ice = rec["ice_score"]
            rec["total_ice"] = (ice["impact"] + ice["confidence"] + ice["ease"]) / 3

        all_recommendations.sort(key=lambda x: x["total_ice"], reverse=True)

        return {
            "focus_area": focus_area,
            "data_sources_used": data_sources,
            "recommendations": all_recommendations[:max_recommendations],
            "total_tests_recommended": min(len(all_recommendations), max_recommendations),
        }

    async def prioritize_test_roadmap(
        self,
        test_ideas: list[dict],
        scoring_weights: dict = None,
    ) -> dict:
        """
        Prioritize a list of test ideas using ICE framework.

        Args:
            test_ideas: List of test ideas with ICE scores
            scoring_weights: Weights for ICE components

        Returns:
            Dict containing prioritized test roadmap
        """
        scoring_weights = scoring_weights or {"impact": 0.4, "confidence": 0.3, "ease": 0.3}

        # Calculate weighted scores
        for test in test_ideas:
            ice = test.get("ice_score", {"impact": 5, "confidence": 5, "ease": 5})
            weighted_score = (
                ice.get("impact", 5) * scoring_weights["impact"] +
                ice.get("confidence", 5) * scoring_weights["confidence"] +
                ice.get("ease", 5) * scoring_weights["ease"]
            )
            test["weighted_score"] = round(weighted_score, 2)

        # Sort by weighted score
        prioritized = sorted(test_ideas, key=lambda x: x["weighted_score"], reverse=True)

        # Assign to quarters/phases
        roadmap = {
            "immediate": [],  # Top priority
            "short_term": [],  # 1-2 months
            "medium_term": [],  # 3-6 months
        }

        for i, test in enumerate(prioritized):
            if i < 2:
                roadmap["immediate"].append(test)
            elif i < 5:
                roadmap["short_term"].append(test)
            else:
                roadmap["medium_term"].append(test)

        return {
            "scoring_weights": scoring_weights,
            "prioritized_tests": prioritized,
            "roadmap": roadmap,
            "total_tests": len(test_ideas),
        }

    async def _process_mock(self, query: str, context: Optional[dict]) -> AgentResponse:
        """Process query with mock implementation."""
        query_lower = query.lower()

        findings = []
        recommendations = []
        data_sources = []

        # Recommend tests
        test_recommendations = await self.recommend_tests(focus_area="all")
        findings.append({
            "type": "test_recommendations",
            "count": test_recommendations["total_tests_recommended"],
            "top_test": test_recommendations["recommendations"][0]["test_name"] if test_recommendations["recommendations"] else "None",
        })
        data_sources.append("Historical Performance Data")
        data_sources.append("Competitive Intelligence")

        # If design requested, create a test design
        if "design" in query_lower or "create" in query_lower:
            test_design = await self.design_ab_test(
                test_name="Creative Format Test",
                hypothesis="Video creatives will generate higher CVR than static images",
                control_description="Static image creative with product focus",
                treatment_description="15-second video creative with product demo",
                primary_metric="conversion_rate",
                secondary_metrics=["ctr", "engagement_rate", "cpa"],
            )
            findings.append({
                "type": "test_design",
                "test_name": test_design["test_name"],
                "sample_size": test_design["sample_size"]["total_sample_size"],
                "duration_days": test_design["duration"]["estimated_days"],
            })
            recommendations.append(f"Recommended test duration: {test_design['duration']['estimated_days']} days")

        # If analysis requested
        if "analyze" in query_lower or "results" in query_lower:
            analysis = await self.analyze_test_results(
                control_conversions=context.get("control_conv", 135) if context else 135,
                control_visitors=context.get("control_visitors", 4500) if context else 4500,
                treatment_conversions=context.get("treatment_conv", 162) if context else 162,
                treatment_visitors=context.get("treatment_visitors", 4500) if context else 4500,
            )
            findings.append({
                "type": "test_analysis",
                "recommendation": analysis["recommendation"],
                "uplift": analysis["analysis"]["relative_uplift"],
                "p_value": analysis["analysis"]["p_value"],
                "is_significant": analysis["analysis"]["is_significant"],
            })

            if analysis["recommendation"] == "IMPLEMENT":
                recommendations.append(f"Implement treatment - {analysis['rationale']}")
            elif analysis["recommendation"] == "CONTINUE_TEST":
                recommendations.append("Continue test to reach statistical significance")

        # If roadmap requested
        if "roadmap" in query_lower or "prioritize" in query_lower:
            roadmap = await self.prioritize_test_roadmap(test_recommendations["recommendations"])
            findings.append({
                "type": "test_roadmap",
                "immediate_tests": len(roadmap["roadmap"]["immediate"]),
                "short_term_tests": len(roadmap["roadmap"]["short_term"]),
                "medium_term_tests": len(roadmap["roadmap"]["medium_term"]),
            })
            if roadmap["roadmap"]["immediate"]:
                recommendations.append(f"Start immediately: {roadmap['roadmap']['immediate'][0]['test_name']}")

        # Add general recommendations
        for test in test_recommendations["recommendations"][:3]:
            recommendations.append(f"Test opportunity: {test['test_name']} (Expected: {test['expected_impact']})")

        # Determine signal
        if test_recommendations["total_tests_recommended"] >= 3:
            signal = "HIGH_OPPORTUNITY"
            confidence = 80.0
        else:
            signal = "MODERATE_OPPORTUNITY"
            confidence = 70.0

        summary = f"Experimental design analysis complete. "
        summary += f"Identified {test_recommendations['total_tests_recommended']} high-priority test opportunities. "
        if test_recommendations["recommendations"]:
            top_test = test_recommendations["recommendations"][0]
            summary += f"Top recommendation: {top_test['test_name']} with expected impact of {top_test['expected_impact']}."

        return self.format_response(
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            signal=signal,
            confidence=confidence,
            data_sources=data_sources,
            analysis_type="experimental_design",
        )


# Standalone server entry point
async def main():
    """Main entry point for standalone server."""
    import argparse
    import uvicorn
    from fastapi import FastAPI

    parser = argparse.ArgumentParser(description="Experimental Design Agent")
    parser.add_argument("--port", type=int, default=8006, help="Server port")
    args = parser.parse_args()

    agent = ExperimentalDesignAgent(port=args.port)

    app = FastAPI(title="Experimental Design Agent")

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
