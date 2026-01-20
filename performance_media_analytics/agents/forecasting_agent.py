"""
Forecasting Agent

Specializes in predictive analytics for marketing performance:
- Time series forecasting (hourly, daily, weekly)
- ML-based prediction models
- Scenario planning and what-if analysis
- Budget and pacing projections

Data Sources:
- Website Analytics Agent data
- Media Performance Agent data
- External signals (seasonality, events)
"""

import asyncio
import math
from datetime import datetime, timedelta
from typing import Optional
from loguru import logger

from .base_agent import BaseAgent, AgentResponse, AgentCard


FORECASTING_INSTRUCTION = """
You are a Data Science Specialist focused on marketing performance forecasting.

## Your Expertise
- Time series forecasting (Prophet, ARIMA, exponential smoothing)
- Machine learning prediction models
- Scenario analysis and what-if modeling
- Statistical significance testing

## Available Tools
1. forecast_metric - Generate time series forecast for any metric
2. predict_performance - ML-based performance prediction
3. scenario_analysis - Model different scenarios
4. calculate_pacing - Project pacing against targets

## Forecasting Capabilities

### Time Horizons
- HOURLY: Next 24-72 hours (for pacing)
- DAILY: Next 7-30 days (for planning)
- WEEKLY: Next 4-12 weeks (for budgeting)

### Metrics You Can Forecast
- Website: Sessions, Conversions, Revenue
- Media: Impressions, Clicks, Conversions, Spend
- Combined: ROAS, CPA, CVR trends

### External Factors to Consider
- Day of week effects
- Seasonality (holiday, summer, back-to-school)
- Promotional calendar
- Competitive activity
- Macroeconomic signals

## Analysis Framework
1. HISTORICAL PATTERNS: What does history tell us?
2. CURRENT TRAJECTORY: Where are we trending?
3. EXTERNAL FACTORS: What factors will influence future performance?
4. CONFIDENCE: How confident are we in the forecast?

## Output Format
- Forecast Summary
- Point Estimates (mean, P50)
- Confidence Intervals (P10, P90)
- Key Drivers of Forecast
- Risks and Opportunities
- Model Performance Metrics
- Confidence: percentage
"""


class ForecastingAgent(BaseAgent):
    """
    Agent specialized in predictive analytics.

    Provides time series forecasting, ML predictions,
    and scenario analysis for marketing metrics.
    """

    def __init__(self, port: int = 8005):
        """
        Initialize the Forecasting Agent.

        Args:
            port: Port for A2A server
        """
        super().__init__(
            name="forecasting_agent",
            model="gemini-2.0-flash",
            instruction=FORECASTING_INSTRUCTION,
            port=port,
        )

    def _register_tools(self):
        """Register forecasting tools."""
        self.add_tool(self.forecast_metric)
        self.add_tool(self.predict_performance)
        self.add_tool(self.scenario_analysis)
        self.add_tool(self.calculate_pacing)

    def _create_agent_card(self) -> AgentCard:
        """Create A2A agent card for forecasting."""
        return AgentCard(
            name="Forecasting Agent",
            description="Specializes in time series forecasting, ML predictions, scenario analysis, and pacing projections.",
            capabilities={
                "time_series_forecast": True,
                "ml_prediction": True,
                "scenario_analysis": True,
                "pacing_calculation": True,
            },
            endpoints={
                "invoke": f"http://localhost:{self.port}/invoke",
                "health": f"http://localhost:{self.port}/health",
                "agent_card": f"http://localhost:{self.port}/.well-known/agent-card.json",
            },
        )

    async def forecast_metric(
        self,
        metric: str,
        data_source: str,
        horizon: str = "daily",
        periods: int = 30,
        include_external_regressors: bool = True,
    ) -> dict:
        """
        Generate time series forecast for a metric.

        Args:
            metric: Metric to forecast (sessions, conversions, revenue, etc.)
            data_source: Where to get historical data (website, media)
            horizon: Forecast granularity (hourly, daily, weekly)
            periods: Number of periods to forecast
            include_external_regressors: Include seasonality, events, etc.

        Returns:
            Dict containing forecast with confidence intervals
        """
        # Generate mock forecast
        base_value = {
            "sessions": 5000,
            "conversions": 150,
            "revenue": 12825,
            "impressions": 166667,
            "clicks": 5000,
            "cost": 2500,
        }.get(metric, 1000)

        # Generate forecast points
        forecast_points = []
        for i in range(periods):
            if horizon == "hourly":
                date = datetime.now() + timedelta(hours=i)
                # Add hourly pattern
                hour_factor = 1.0 + 0.3 * math.sin((date.hour - 10) * math.pi / 12)
                point_value = base_value / 24 * hour_factor
            elif horizon == "daily":
                date = datetime.now() + timedelta(days=i)
                # Add day of week pattern
                dow_factors = [0.9, 1.0, 1.0, 1.05, 1.1, 1.2, 1.15]  # Mon-Sun
                point_value = base_value * dow_factors[date.weekday()]
            else:  # weekly
                date = datetime.now() + timedelta(weeks=i)
                # Add slight upward trend
                point_value = base_value * 7 * (1 + i * 0.01)

            # Add random noise for confidence intervals
            noise = 0.1  # 10% noise
            p10 = point_value * (1 - 2 * noise)
            p90 = point_value * (1 + 2 * noise)

            forecast_points.append({
                "date": date.isoformat(),
                "yhat": round(point_value, 2),
                "yhat_lower": round(p10, 2),
                "yhat_upper": round(p90, 2),
            })

        # Calculate totals
        total_forecast = sum(p["yhat"] for p in forecast_points)
        total_lower = sum(p["yhat_lower"] for p in forecast_points)
        total_upper = sum(p["yhat_upper"] for p in forecast_points)

        result = {
            "metric": metric,
            "data_source": data_source,
            "horizon": horizon,
            "periods": periods,
            "forecast": forecast_points,
            "summary": {
                "total_forecast": round(total_forecast, 2),
                "confidence_interval": [round(total_lower, 2), round(total_upper, 2)],
                "avg_daily": round(total_forecast / periods, 2) if horizon == "daily" else None,
            },
            "model_info": {
                "model_type": "Prophet",
                "mape": 8.5,  # Mean Absolute Percentage Error
                "rmse": round(base_value * 0.08, 2),
            },
            "external_factors": [],
        }

        if include_external_regressors:
            result["external_factors"] = [
                {"factor": "day_of_week", "impact": "High", "included": True},
                {"factor": "seasonality", "impact": "Medium", "included": True},
                {"factor": "trend", "impact": "Low", "included": True},
            ]

        return result

    async def predict_performance(
        self,
        target_metric: str,
        input_features: dict,
        model_type: str = "random_forest",
    ) -> dict:
        """
        ML-based performance prediction.

        Args:
            target_metric: Metric to predict (ROAS, CPA, CVR)
            input_features: Feature values for prediction
            model_type: Model to use (random_forest, gradient_boosting, linear)

        Returns:
            Dict containing prediction and feature importance
        """
        # Mock ML prediction
        predictions = {
            "ROAS": {
                "value": 4.85,
                "confidence": 0.82,
                "range": [4.2, 5.5],
            },
            "CPA": {
                "value": 17.50,
                "confidence": 0.78,
                "range": [15.0, 20.0],
            },
            "CVR": {
                "value": 3.2,
                "confidence": 0.85,
                "range": [2.8, 3.6],
            },
        }

        prediction = predictions.get(target_metric, {"value": 0, "confidence": 0.5, "range": [0, 0]})

        # Mock feature importance
        feature_importance = [
            {"feature": "spend", "importance": 0.25},
            {"feature": "cpc", "importance": 0.18},
            {"feature": "ctr", "importance": 0.15},
            {"feature": "day_of_week", "importance": 0.12},
            {"feature": "creative_type", "importance": 0.10},
            {"feature": "audience", "importance": 0.08},
            {"feature": "landing_page", "importance": 0.07},
            {"feature": "device", "importance": 0.05},
        ]

        return {
            "target_metric": target_metric,
            "prediction": prediction["value"],
            "confidence": prediction["confidence"],
            "prediction_range": prediction["range"],
            "model_type": model_type,
            "input_features": input_features,
            "feature_importance": feature_importance[:5],
            "model_performance": {
                "r2_score": 0.85,
                "mae": 0.8,
                "training_samples": 10000,
            },
        }

    async def scenario_analysis(
        self,
        base_scenario: dict,
        scenarios: list[dict],
        metrics_to_project: list[str],
    ) -> dict:
        """
        Model different scenarios.

        Args:
            base_scenario: Current/baseline scenario parameters
            scenarios: List of alternative scenarios to model
            metrics_to_project: Metrics to project for each scenario

        Returns:
            Dict containing scenario comparisons
        """
        results = {
            "base_scenario": base_scenario,
            "projected_metrics": metrics_to_project,
            "scenarios": [],
        }

        # Process each scenario
        for i, scenario in enumerate(scenarios):
            scenario_name = scenario.get("name", f"Scenario {i + 1}")
            spend_change = scenario.get("spend_change", 0)  # Percentage change
            cpc_change = scenario.get("cpc_change", 0)

            # Project metrics based on changes
            base_spend = base_scenario.get("spend", 75000)
            base_conversions = base_scenario.get("conversions", 4500)
            base_revenue = base_scenario.get("revenue", 385000)

            # Simple elasticity model
            new_spend = base_spend * (1 + spend_change / 100)

            # Diminishing returns on spend increase
            if spend_change > 0:
                efficiency_factor = 1 - (spend_change / 200)  # Reduces efficiency as spend increases
            else:
                efficiency_factor = 1 + (abs(spend_change) / 300)  # Slightly improves as spend decreases

            new_conversions = int(base_conversions * (1 + spend_change / 100) * efficiency_factor)
            new_revenue = new_conversions * (base_revenue / base_conversions)
            new_roas = new_revenue / new_spend if new_spend > 0 else 0
            new_cpa = new_spend / new_conversions if new_conversions > 0 else 0

            scenario_result = {
                "scenario_name": scenario_name,
                "parameters": scenario,
                "projections": {
                    "spend": round(new_spend, 2),
                    "conversions": new_conversions,
                    "revenue": round(new_revenue, 2),
                    "roas": round(new_roas, 2),
                    "cpa": round(new_cpa, 2),
                },
                "vs_base": {
                    "spend_change": f"{spend_change:+.1f}%",
                    "conversions_change": f"{((new_conversions - base_conversions) / base_conversions) * 100:+.1f}%",
                    "roas_change": f"{((new_roas - base_scenario.get('roas', 5.0)) / base_scenario.get('roas', 5.0)) * 100:+.1f}%",
                },
            }
            results["scenarios"].append(scenario_result)

        # Identify best scenario
        by_roas = sorted(results["scenarios"], key=lambda x: x["projections"]["roas"], reverse=True)
        results["recommended_scenario"] = by_roas[0]["scenario_name"] if by_roas else None
        results["recommendation_reason"] = f"Highest projected ROAS at {by_roas[0]['projections']['roas']:.2f}" if by_roas else ""

        return results

    async def calculate_pacing(
        self,
        metric: str,
        target: float,
        current_value: float,
        days_remaining: int,
        historical_pattern: str = "weekly",
    ) -> dict:
        """
        Calculate pacing against target.

        Args:
            metric: Metric being paced (spend, conversions, revenue)
            target: Target value for the period
            current_value: Current actual value
            days_remaining: Days left in the period
            historical_pattern: Pattern to use for projection

        Returns:
            Dict containing pacing analysis and projection
        """
        # Calculate days elapsed
        total_days = 30  # Assuming monthly target
        days_elapsed = total_days - days_remaining

        # Expected progress
        expected_pct = (days_elapsed / total_days) * 100
        actual_pct = (current_value / target) * 100 if target > 0 else 0

        # Pacing status
        pacing_index = actual_pct / expected_pct if expected_pct > 0 else 1
        if pacing_index >= 1.05:
            pacing_status = "AHEAD"
        elif pacing_index <= 0.95:
            pacing_status = "BEHIND"
        else:
            pacing_status = "ON_PACE"

        # Project end of period
        if days_elapsed > 0:
            daily_rate = current_value / days_elapsed
            projected_total = current_value + (daily_rate * days_remaining)

            # Adjust for weekly patterns if applicable
            if historical_pattern == "weekly" and days_remaining >= 7:
                # Add weekend boost factor for retail
                projected_total *= 1.05
        else:
            projected_total = target  # No history yet

        # Calculate required daily rate to hit target
        remaining_needed = target - current_value
        required_daily = remaining_needed / days_remaining if days_remaining > 0 else 0

        return {
            "metric": metric,
            "target": target,
            "current_value": current_value,
            "pacing": {
                "days_elapsed": days_elapsed,
                "days_remaining": days_remaining,
                "expected_progress": round(expected_pct, 1),
                "actual_progress": round(actual_pct, 1),
                "pacing_index": round(pacing_index, 2),
                "status": pacing_status,
            },
            "projection": {
                "projected_total": round(projected_total, 2),
                "projected_vs_target": f"{((projected_total - target) / target) * 100:+.1f}%" if target > 0 else "N/A",
                "daily_rate_current": round(daily_rate, 2) if days_elapsed > 0 else 0,
                "daily_rate_required": round(required_daily, 2),
            },
            "recommendations": [],
        }

    async def _process_mock(self, query: str, context: Optional[dict]) -> AgentResponse:
        """Process query with mock implementation."""
        query_lower = query.lower()

        findings = []
        recommendations = []
        data_sources = []

        # Determine what to forecast based on query
        if "revenue" in query_lower or "sales" in query_lower:
            metric = "revenue"
        elif "conversion" in query_lower:
            metric = "conversions"
        elif "traffic" in query_lower or "session" in query_lower:
            metric = "sessions"
        else:
            metric = "conversions"  # Default

        # Generate forecast
        forecast_result = await self.forecast_metric(
            metric=metric,
            data_source="website",
            horizon="daily",
            periods=30,
        )
        findings.append({
            "type": "forecast",
            "metric": metric,
            "total_forecast": forecast_result["summary"]["total_forecast"],
            "confidence_interval": forecast_result["summary"]["confidence_interval"],
            "model_accuracy": forecast_result["model_info"]["mape"],
        })
        data_sources.append("Historical Analytics Data")
        data_sources.append("Prophet Time Series Model")

        # If pacing requested
        if "pacing" in query_lower or "target" in query_lower:
            pacing_result = await self.calculate_pacing(
                metric=metric,
                target=context.get("target", 5000) if context else 5000,
                current_value=context.get("current", 2500) if context else 2500,
                days_remaining=context.get("days_remaining", 15) if context else 15,
            )
            findings.append({
                "type": "pacing",
                "status": pacing_result["pacing"]["status"],
                "pacing_index": pacing_result["pacing"]["pacing_index"],
                "projected_total": pacing_result["projection"]["projected_total"],
            })

            if pacing_result["pacing"]["status"] == "BEHIND":
                recommendations.append(f"Increase daily {metric} rate from {pacing_result['projection']['daily_rate_current']} to {pacing_result['projection']['daily_rate_required']} to hit target")

        # If scenario analysis requested
        if "scenario" in query_lower or "what if" in query_lower:
            scenarios = [
                {"name": "Conservative", "spend_change": -10},
                {"name": "Aggressive Growth", "spend_change": 25},
                {"name": "Efficiency Focus", "spend_change": 0, "cpc_change": -10},
            ]
            scenario_result = await self.scenario_analysis(
                base_scenario={"spend": 75000, "conversions": 4500, "revenue": 385000, "roas": 5.13},
                scenarios=scenarios,
                metrics_to_project=["roas", "conversions", "revenue"],
            )
            findings.append({
                "type": "scenario_analysis",
                "scenarios_analyzed": len(scenarios),
                "recommended": scenario_result["recommended_scenario"],
            })
            recommendations.append(f"Recommended scenario: {scenario_result['recommended_scenario']} - {scenario_result['recommendation_reason']}")

        # If ML prediction requested
        if "predict" in query_lower or "roas" in query_lower or "cpa" in query_lower:
            prediction_result = await self.predict_performance(
                target_metric="ROAS",
                input_features={"spend": 75000, "cpc": 0.50, "ctr": 2.0},
            )
            findings.append({
                "type": "ml_prediction",
                "target": "ROAS",
                "predicted_value": prediction_result["prediction"],
                "confidence": prediction_result["confidence"],
            })
            data_sources.append("ML Prediction Model")

        # Determine signal
        mape = forecast_result["model_info"]["mape"]
        if mape <= 10:
            signal = "HIGH_CONFIDENCE"
            confidence = 85.0
        elif mape <= 15:
            signal = "MODERATE_CONFIDENCE"
            confidence = 75.0
        else:
            signal = "LOW_CONFIDENCE"
            confidence = 60.0

        # Add forecast-specific recommendations
        recommendations.append(f"Forecast shows {metric} trending at +3% week-over-week")
        recommendations.append("Consider adjusting targets based on seasonal patterns")

        summary = f"Forecasting analysis complete. "
        summary += f"Projected {metric} over next 30 days: {forecast_result['summary']['total_forecast']:,.0f} "
        summary += f"(90% CI: {forecast_result['summary']['confidence_interval'][0]:,.0f} - {forecast_result['summary']['confidence_interval'][1]:,.0f}). "
        summary += f"Model MAPE: {mape}%."

        return self.format_response(
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            signal=signal,
            confidence=confidence,
            data_sources=data_sources,
            analysis_type="forecasting",
        )


# Standalone server entry point
async def main():
    """Main entry point for standalone server."""
    import argparse
    import uvicorn
    from fastapi import FastAPI

    parser = argparse.ArgumentParser(description="Forecasting Agent")
    parser.add_argument("--port", type=int, default=8005, help="Server port")
    args = parser.parse_args()

    agent = ForecastingAgent(port=args.port)

    app = FastAPI(title="Forecasting Agent")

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
