"""
Configuration settings for Performance Media Analytics Agent Suite.

This module provides centralized configuration management for all agents,
API keys, server URLs, and operational parameters.
"""

import os
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
KAGGLE_DATA_DIR = DATA_DIR / "kaggle"
SCHEMAS_DIR = DATA_DIR / "schemas"


@dataclass
class APIKeys:
    """API key configuration for external services."""

    fred_api_key: str = field(default_factory=lambda: os.getenv("FRED_API_KEY", ""))
    news_api_key: str = field(default_factory=lambda: os.getenv("NEWS_API_KEY", ""))
    google_api_key: str = field(default_factory=lambda: os.getenv("GOOGLE_API_KEY", ""))
    meta_access_token: str = field(default_factory=lambda: os.getenv("META_ACCESS_TOKEN", ""))

    def validate(self) -> dict[str, bool]:
        """Validate which API keys are configured."""
        return {
            "fred": bool(self.fred_api_key),
            "news": bool(self.news_api_key),
            "google": bool(self.google_api_key),
            "meta": bool(self.meta_access_token),
        }


@dataclass
class AgentConfig:
    """Configuration for individual agents."""

    name: str
    port: int
    model: str = "gemini-2.0-flash"
    max_retries: int = 3
    timeout_seconds: int = 60
    enable_memory: bool = True

    @property
    def url(self) -> str:
        return f"http://localhost:{self.port}"

    @property
    def agent_card_url(self) -> str:
        return f"{self.url}/.well-known/agent-card.json"


@dataclass
class MCPServerConfig:
    """Configuration for MCP servers."""

    name: str
    port: int
    data_path: Optional[str] = None

    @property
    def url(self) -> str:
        return f"http://localhost:{self.port}"


# Agent configurations
ORCHESTRATOR_CONFIG = AgentConfig(
    name="performance_media_orchestrator",
    port=8000,
    model="gemini-2.0-flash",
)

AGENT_CONFIGS = {
    "competitive": AgentConfig(
        name="competitive_research_agent",
        port=8001,
    ),
    "macroeconomic": AgentConfig(
        name="macroeconomic_research_agent",
        port=8002,
    ),
    "website_analytics": AgentConfig(
        name="website_analytics_agent",
        port=8003,
    ),
    "media_performance": AgentConfig(
        name="media_performance_agent",
        port=8004,
    ),
    "forecasting": AgentConfig(
        name="forecasting_agent",
        port=8005,
    ),
    "experimental_design": AgentConfig(
        name="experimental_design_agent",
        port=8006,
    ),
}

# MCP Server configurations
MCP_CONFIGS = {
    "analytics": MCPServerConfig(
        name="analytics-mcp-server",
        port=9001,
        data_path=str(KAGGLE_DATA_DIR / "google_analytics_sample.csv"),
    ),
    "media": MCPServerConfig(
        name="media-mcp-server",
        port=9002,
        data_path=str(KAGGLE_DATA_DIR / "facebook_ads_sample.csv"),
    ),
}


@dataclass
class SystemConfig:
    """Overall system configuration."""

    api_keys: APIKeys = field(default_factory=APIKeys)
    orchestrator: AgentConfig = field(default_factory=lambda: ORCHESTRATOR_CONFIG)
    agents: dict = field(default_factory=lambda: AGENT_CONFIGS)
    mcp_servers: dict = field(default_factory=lambda: MCP_CONFIGS)

    # Operational settings
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    enable_telemetry: bool = field(default_factory=lambda: os.getenv("ENABLE_TELEMETRY", "true").lower() == "true")
    max_parallel_agents: int = 4
    session_ttl_minutes: int = 60

    @classmethod
    def load(cls) -> "SystemConfig":
        """Load configuration from environment."""
        return cls()


# Global configuration instance
config = SystemConfig.load()
