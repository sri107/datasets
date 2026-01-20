"""
MCP Server for Analytics Data

Exposes website analytics data (Google Analytics / Adobe Analytics sample)
to agents via the Model Context Protocol.

This server provides:
- Session and user metrics
- Conversion and revenue data
- Product performance metrics
- Channel performance breakdowns
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Any, Optional
from dataclasses import dataclass
from loguru import logger

# MCP SDK imports (will be available when mcp package is installed)
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent, Resource
    MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False
    logger.warning("MCP SDK not installed. Server will use fallback mode.")


@dataclass
class AnalyticsQueryParams:
    """Parameters for analytics queries."""

    metrics: list[str]
    dimensions: Optional[list[str]] = None
    date_range: str = "last_30_days"
    filters: Optional[dict] = None
    segment: Optional[str] = None
    limit: int = 100


class AnalyticsMCPServer:
    """
    MCP Server for website analytics data.

    Provides tools for querying session, conversion, and product data.
    """

    def __init__(self, data_path: Optional[str] = None, port: int = 9001):
        """
        Initialize the Analytics MCP Server.

        Args:
            data_path: Path to analytics data file (CSV)
            port: Port to run the server on
        """
        self.data_path = data_path
        self.port = port
        self._data = self._load_sample_data()

        if MCP_AVAILABLE:
            self.server = Server("analytics-mcp-server")
            self._register_tools()
            self._register_resources()

    def _load_sample_data(self) -> dict:
        """Load or generate sample analytics data."""
        return {
            "sessions": self._generate_session_data(),
            "conversions": self._generate_conversion_data(),
            "products": self._generate_product_data(),
            "channels": self._generate_channel_data(),
        }

    def _generate_session_data(self) -> list[dict]:
        """Generate sample session data."""
        data = []
        channels = ["Organic Search", "Paid Search", "Social", "Direct", "Email", "Referral"]
        devices = ["mobile", "desktop", "tablet"]

        for i in range(30):
            date = (datetime.now() - timedelta(days=30 - i)).strftime("%Y-%m-%d")
            for channel in channels:
                for device in devices:
                    base_sessions = 1000 if channel in ["Organic Search", "Paid Search"] else 500
                    device_factor = 0.6 if device == "mobile" else 0.35 if device == "desktop" else 0.05

                    sessions = int(base_sessions * device_factor * (1 + (i % 7) * 0.1))
                    data.append({
                        "date": date,
                        "channel": channel,
                        "device": device,
                        "sessions": sessions,
                        "users": int(sessions * 0.85),
                        "new_users": int(sessions * 0.6),
                        "pageviews": int(sessions * 3.2),
                        "pages_per_session": 3.2,
                        "avg_session_duration": 180 + (i % 5) * 10,
                        "bounce_rate": 42 + (i % 3) * 2,
                    })
        return data

    def _generate_conversion_data(self) -> list[dict]:
        """Generate sample conversion data."""
        data = []
        channels = ["Organic Search", "Paid Search", "Social", "Direct", "Email"]

        for i in range(30):
            date = (datetime.now() - timedelta(days=30 - i)).strftime("%Y-%m-%d")
            for channel in channels:
                cvr = 0.035 if channel == "Paid Search" else 0.03 if channel == "Email" else 0.025
                sessions = 2000 if channel in ["Organic Search", "Paid Search"] else 1000

                transactions = int(sessions * cvr)
                data.append({
                    "date": date,
                    "channel": channel,
                    "sessions": sessions,
                    "transactions": transactions,
                    "revenue": transactions * 85.50,
                    "conversion_rate": cvr * 100,
                    "avg_order_value": 85.50,
                })
        return data

    def _generate_product_data(self) -> list[dict]:
        """Generate sample product data."""
        products = [
            {"id": "SKU1001", "name": "Premium Wireless Headphones", "category": "Electronics", "brand": "TechBrand"},
            {"id": "SKU1002", "name": "Classic Cotton T-Shirt", "category": "Apparel", "brand": "StyleCo"},
            {"id": "SKU1003", "name": "Smart Home Hub", "category": "Electronics", "brand": "TechBrand"},
            {"id": "SKU1004", "name": "Running Shoes Pro", "category": "Footwear", "brand": "SportMax"},
            {"id": "SKU1005", "name": "Organic Face Cream", "category": "Beauty", "brand": "NaturalGlow"},
            {"id": "SKU1006", "name": "Yoga Mat Premium", "category": "Fitness", "brand": "FitLife"},
            {"id": "SKU1007", "name": "Coffee Maker Deluxe", "category": "Home", "brand": "BrewMaster"},
            {"id": "SKU1008", "name": "Leather Wallet", "category": "Accessories", "brand": "ClassicLeather"},
            {"id": "SKU1009", "name": "Bluetooth Speaker", "category": "Electronics", "brand": "SoundWave"},
            {"id": "SKU1010", "name": "Winter Jacket", "category": "Apparel", "brand": "OutdoorPro"},
        ]

        data = []
        for i, product in enumerate(products):
            base_views = 5000 - (i * 400)
            cart_rate = 0.15 + (i % 3) * 0.02
            purchase_rate = 0.25 + (i % 2) * 0.05

            views = base_views
            cart_adds = int(views * cart_rate)
            purchases = int(cart_adds * purchase_rate)

            data.append({
                "product_id": product["id"],
                "product_name": product["name"],
                "product_category": product["category"],
                "product_brand": product["brand"],
                "product_views": views,
                "cart_adds": cart_adds,
                "cart_removals": int(cart_adds * 0.15),
                "purchases": purchases,
                "quantity": int(purchases * 1.2),
                "revenue": purchases * (50 + i * 10),
                "cart_rate": round(cart_rate * 100, 1),
                "purchase_rate": round(purchase_rate * 100, 1),
            })
        return data

    def _generate_channel_data(self) -> list[dict]:
        """Generate sample channel performance data."""
        return [
            {
                "channel": "Organic Search",
                "sessions": 45000,
                "users": 38000,
                "new_users": 28000,
                "transactions": 1350,
                "revenue": 115425.0,
                "conversion_rate": 3.0,
                "bounce_rate": 40.5,
            },
            {
                "channel": "Paid Search",
                "sessions": 35000,
                "users": 30000,
                "new_users": 25000,
                "transactions": 1225,
                "revenue": 104737.50,
                "conversion_rate": 3.5,
                "bounce_rate": 38.2,
            },
            {
                "channel": "Social",
                "sessions": 30000,
                "users": 25000,
                "new_users": 20000,
                "transactions": 750,
                "revenue": 64125.0,
                "conversion_rate": 2.5,
                "bounce_rate": 48.3,
            },
            {
                "channel": "Direct",
                "sessions": 25000,
                "users": 18000,
                "new_users": 8000,
                "transactions": 875,
                "revenue": 74812.50,
                "conversion_rate": 3.5,
                "bounce_rate": 35.1,
            },
            {
                "channel": "Email",
                "sessions": 15000,
                "users": 9000,
                "new_users": 2000,
                "transactions": 525,
                "revenue": 44887.50,
                "conversion_rate": 3.5,
                "bounce_rate": 32.8,
            },
        ]

    def _register_tools(self):
        """Register MCP tools."""
        if not MCP_AVAILABLE:
            return

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            return [
                Tool(
                    name="query_sessions",
                    description="Query session and traffic data with optional filters by channel, device, and date range",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "date_range": {
                                "type": "string",
                                "description": "Date range: last_7_days, last_30_days, last_90_days",
                                "default": "last_30_days"
                            },
                            "channel": {
                                "type": "string",
                                "description": "Filter by channel (Organic Search, Paid Search, Social, etc.)"
                            },
                            "device": {
                                "type": "string",
                                "description": "Filter by device (mobile, desktop, tablet)"
                            },
                            "metrics": {
                                "type": "array",
                                "items": {"type": "string"},
                                "description": "Metrics to include (sessions, users, pageviews, bounce_rate)"
                            }
                        }
                    }
                ),
                Tool(
                    name="query_conversions",
                    description="Query conversion and revenue data by channel and date",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "date_range": {
                                "type": "string",
                                "description": "Date range for query",
                                "default": "last_30_days"
                            },
                            "channel": {
                                "type": "string",
                                "description": "Filter by marketing channel"
                            },
                            "aggregate": {
                                "type": "boolean",
                                "description": "Whether to aggregate results",
                                "default": True
                            }
                        }
                    }
                ),
                Tool(
                    name="query_products",
                    description="Query product performance data including views, cart adds, and purchases",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "top_n": {
                                "type": "integer",
                                "description": "Number of top products to return",
                                "default": 10
                            },
                            "sort_by": {
                                "type": "string",
                                "description": "Metric to sort by: revenue, purchases, views, cart_rate",
                                "default": "revenue"
                            },
                            "category": {
                                "type": "string",
                                "description": "Filter by product category"
                            }
                        }
                    }
                ),
                Tool(
                    name="get_channel_performance",
                    description="Get performance summary by marketing channel",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "include_trends": {
                                "type": "boolean",
                                "description": "Include trend data",
                                "default": False
                            }
                        }
                    }
                ),
                Tool(
                    name="analyze_funnel",
                    description="Analyze conversion funnel from session to purchase",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "segment_by": {
                                "type": "string",
                                "description": "Dimension to segment funnel by (channel, device)"
                            }
                        }
                    }
                ),
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict) -> list[TextContent]:
            try:
                if name == "query_sessions":
                    result = self._query_sessions(**arguments)
                elif name == "query_conversions":
                    result = self._query_conversions(**arguments)
                elif name == "query_products":
                    result = self._query_products(**arguments)
                elif name == "get_channel_performance":
                    result = self._get_channel_performance(**arguments)
                elif name == "analyze_funnel":
                    result = self._analyze_funnel(**arguments)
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
                    uri="analytics://sessions/summary",
                    name="Session Summary",
                    description="Summary of website sessions and traffic",
                    mimeType="application/json"
                ),
                Resource(
                    uri="analytics://conversions/summary",
                    name="Conversion Summary",
                    description="Summary of conversions and revenue",
                    mimeType="application/json"
                ),
            ]

    def _query_sessions(
        self,
        date_range: str = "last_30_days",
        channel: Optional[str] = None,
        device: Optional[str] = None,
        metrics: Optional[list[str]] = None,
    ) -> dict:
        """Query session data."""
        data = self._data["sessions"]

        # Apply filters
        if channel:
            data = [d for d in data if d["channel"] == channel]
        if device:
            data = [d for d in data if d["device"] == device]

        # Aggregate
        total_sessions = sum(d["sessions"] for d in data)
        total_users = sum(d["users"] for d in data)
        total_pageviews = sum(d["pageviews"] for d in data)
        avg_bounce_rate = sum(d["bounce_rate"] for d in data) / len(data) if data else 0

        return {
            "date_range": date_range,
            "filters": {"channel": channel, "device": device},
            "metrics": {
                "sessions": total_sessions,
                "users": total_users,
                "pageviews": total_pageviews,
                "pages_per_session": round(total_pageviews / total_sessions, 2) if total_sessions > 0 else 0,
                "bounce_rate": round(avg_bounce_rate, 1),
            },
            "record_count": len(data),
        }

    def _query_conversions(
        self,
        date_range: str = "last_30_days",
        channel: Optional[str] = None,
        aggregate: bool = True,
    ) -> dict:
        """Query conversion data."""
        data = self._data["conversions"]

        if channel:
            data = [d for d in data if d["channel"] == channel]

        if aggregate:
            total_transactions = sum(d["transactions"] for d in data)
            total_revenue = sum(d["revenue"] for d in data)
            total_sessions = sum(d["sessions"] for d in data)

            return {
                "date_range": date_range,
                "filters": {"channel": channel},
                "metrics": {
                    "transactions": total_transactions,
                    "revenue": round(total_revenue, 2),
                    "conversion_rate": round((total_transactions / total_sessions) * 100, 2) if total_sessions > 0 else 0,
                    "avg_order_value": round(total_revenue / total_transactions, 2) if total_transactions > 0 else 0,
                    "revenue_per_session": round(total_revenue / total_sessions, 2) if total_sessions > 0 else 0,
                },
            }
        else:
            return {
                "date_range": date_range,
                "data": data[:30],  # Limit to 30 records
            }

    def _query_products(
        self,
        top_n: int = 10,
        sort_by: str = "revenue",
        category: Optional[str] = None,
    ) -> dict:
        """Query product data."""
        data = self._data["products"]

        if category:
            data = [d for d in data if d["product_category"] == category]

        # Sort
        data = sorted(data, key=lambda x: x.get(sort_by, 0), reverse=True)

        return {
            "sort_by": sort_by,
            "filters": {"category": category},
            "products": data[:top_n],
            "total_products": len(data),
        }

    def _get_channel_performance(
        self,
        include_trends: bool = False,
    ) -> dict:
        """Get channel performance summary."""
        return {
            "channels": self._data["channels"],
            "totals": {
                "sessions": sum(c["sessions"] for c in self._data["channels"]),
                "transactions": sum(c["transactions"] for c in self._data["channels"]),
                "revenue": sum(c["revenue"] for c in self._data["channels"]),
            },
        }

    def _analyze_funnel(
        self,
        segment_by: Optional[str] = None,
    ) -> dict:
        """Analyze conversion funnel."""
        # Sample funnel data
        funnel_data = {
            "steps": [
                {"step": "Sessions", "value": 150000, "rate": 100.0},
                {"step": "Product Views", "value": 75000, "rate": 50.0},
                {"step": "Add to Cart", "value": 22500, "rate": 30.0},
                {"step": "Checkout Started", "value": 11250, "rate": 50.0},
                {"step": "Purchase", "value": 4500, "rate": 40.0},
            ],
            "overall_conversion_rate": 3.0,
            "biggest_drop_off": {
                "step": "Sessions to Product Views",
                "drop_rate": 50.0,
            },
        }

        if segment_by == "channel":
            funnel_data["by_channel"] = {
                "Paid Search": {"conversion_rate": 3.5},
                "Organic Search": {"conversion_rate": 3.0},
                "Social": {"conversion_rate": 2.5},
                "Direct": {"conversion_rate": 3.5},
                "Email": {"conversion_rate": 3.5},
            }

        return funnel_data

    async def run(self):
        """Run the MCP server."""
        if not MCP_AVAILABLE:
            logger.error("MCP SDK not installed. Cannot start server.")
            return

        logger.info(f"Starting Analytics MCP Server on port {self.port}")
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

    parser = argparse.ArgumentParser(description="Analytics MCP Server")
    parser.add_argument("--port", type=int, default=9001, help="Server port")
    parser.add_argument("--data-path", type=str, help="Path to analytics data CSV")
    args = parser.parse_args()

    server = AnalyticsMCPServer(data_path=args.data_path, port=args.port)
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())
