"""
Base Agent Infrastructure

Provides common functionality for all specialized agents including:
- A2A Protocol support
- Session management
- Memory management
- Structured response formatting
"""

import asyncio
import json
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Optional, Callable
from dataclasses import dataclass, field
from loguru import logger

try:
    from google.adk.agents import LlmAgent
    from google.adk.tools import FunctionTool
    from google.adk.sessions import InMemorySessionService
    ADK_AVAILABLE = True
except ImportError:
    ADK_AVAILABLE = False
    logger.warning("Google ADK not installed. Using mock implementation.")


@dataclass
class AgentResponse:
    """Standardized response format for all agents."""

    agent_name: str
    analysis_type: str
    summary: str
    findings: list[dict]
    recommendations: list[str]
    signal: str  # POSITIVE, NEGATIVE, NEUTRAL, BULLISH, BEARISH, etc.
    confidence: float  # 0-100
    data_sources: list[str]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "agent_name": self.agent_name,
            "analysis_type": self.analysis_type,
            "summary": self.summary,
            "findings": self.findings,
            "recommendations": self.recommendations,
            "signal": self.signal,
            "confidence": self.confidence,
            "data_sources": self.data_sources,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }

    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=2)


@dataclass
class AgentCard:
    """A2A Protocol Agent Card definition."""

    name: str
    description: str
    version: str = "1.0.0"
    protocol_version: str = "0.3.0"
    capabilities: dict = field(default_factory=dict)
    supported_input_types: list[str] = field(default_factory=lambda: ["text", "structured_query"])
    supported_output_types: list[str] = field(default_factory=lambda: ["text", "structured_response", "json"])
    endpoints: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "name": self.name,
            "description": self.description,
            "version": self.version,
            "protocol_version": self.protocol_version,
            "capabilities": self.capabilities,
            "supported_input_types": self.supported_input_types,
            "supported_output_types": self.supported_output_types,
            "endpoints": self.endpoints,
        }


class BaseAgent(ABC):
    """
    Base class for all specialized agents.

    Provides common infrastructure for:
    - Agent initialization
    - Tool registration
    - Session management
    - A2A Protocol compliance
    - Structured response formatting
    """

    def __init__(
        self,
        name: str,
        model: str = "gemini-2.0-flash",
        instruction: str = "",
        port: int = 8000,
    ):
        """
        Initialize the base agent.

        Args:
            name: Agent name
            model: LLM model to use
            instruction: System instruction for the agent
            port: Port for A2A server
        """
        self.name = name
        self.model = model
        self.instruction = instruction
        self.port = port
        self._tools: list[Callable] = []
        self._memory: dict = {}

        # Initialize session service
        if ADK_AVAILABLE:
            self.session_service = InMemorySessionService()
        else:
            self.session_service = MockSessionService()

        # Initialize agent card
        self.agent_card = self._create_agent_card()

        # Register tools
        self._register_tools()

        # Initialize LLM agent
        self._agent = self._create_agent()

    @abstractmethod
    def _register_tools(self):
        """Register agent-specific tools. Override in subclass."""
        pass

    @abstractmethod
    def _create_agent_card(self) -> AgentCard:
        """Create A2A agent card. Override in subclass."""
        pass

    def _create_agent(self):
        """Create the LLM agent."""
        if not ADK_AVAILABLE:
            return MockLlmAgent(name=self.name, instruction=self.instruction)

        # Convert methods to FunctionTools
        tools = [FunctionTool(tool) for tool in self._tools]

        return LlmAgent(
            name=self.name,
            model=self.model,
            instruction=self.instruction,
            tools=tools,
        )

    def add_tool(self, tool: Callable):
        """Add a tool to the agent."""
        self._tools.append(tool)

    def get_memory(self, key: str, default: Any = None) -> Any:
        """Get value from agent memory."""
        return self._memory.get(key, default)

    def set_memory(self, key: str, value: Any):
        """Set value in agent memory."""
        self._memory[key] = value

    async def analyze(self, query: str, context: Optional[dict] = None) -> AgentResponse:
        """
        Perform analysis based on query.

        Args:
            query: User query to analyze
            context: Optional context from orchestrator

        Returns:
            AgentResponse with analysis results
        """
        try:
            # Process query through LLM agent
            if ADK_AVAILABLE:
                result = await self._process_with_adk(query, context)
            else:
                result = await self._process_mock(query, context)

            return result

        except Exception as e:
            logger.error(f"Error in {self.name} analysis: {e}")
            return AgentResponse(
                agent_name=self.name,
                analysis_type="error",
                summary=f"Error processing query: {str(e)}",
                findings=[],
                recommendations=[],
                signal="ERROR",
                confidence=0,
                data_sources=[],
            )

    async def _process_with_adk(self, query: str, context: Optional[dict]) -> AgentResponse:
        """Process query using Google ADK."""
        # This would be implemented using the ADK runner
        # For now, return a placeholder
        return await self._process_mock(query, context)

    @abstractmethod
    async def _process_mock(self, query: str, context: Optional[dict]) -> AgentResponse:
        """Process query with mock implementation. Override in subclass."""
        pass

    def format_response(
        self,
        summary: str,
        findings: list[dict],
        recommendations: list[str],
        signal: str,
        confidence: float,
        data_sources: list[str],
        analysis_type: str = "general",
        metadata: Optional[dict] = None,
    ) -> AgentResponse:
        """Format a standardized agent response."""
        return AgentResponse(
            agent_name=self.name,
            analysis_type=analysis_type,
            summary=summary,
            findings=findings,
            recommendations=recommendations,
            signal=signal,
            confidence=confidence,
            data_sources=data_sources,
            metadata=metadata or {},
        )

    async def health_check(self) -> dict:
        """Return health status of the agent."""
        return {
            "agent": self.name,
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "tools_count": len(self._tools),
            "memory_keys": list(self._memory.keys()),
        }

    def get_agent_card(self) -> dict:
        """Return A2A agent card."""
        return self.agent_card.to_dict()


class MockSessionService:
    """Mock session service when ADK is not available."""

    def __init__(self):
        self._sessions = {}

    def get_session(self, session_id: str) -> dict:
        return self._sessions.get(session_id, {})

    def set_session(self, session_id: str, data: dict):
        self._sessions[session_id] = data


class MockLlmAgent:
    """Mock LLM agent when ADK is not available."""

    def __init__(self, name: str, instruction: str):
        self.name = name
        self.instruction = instruction

    async def run(self, query: str) -> str:
        return f"Mock response from {self.name} for query: {query}"
