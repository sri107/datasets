#!/bin/bash

# Performance Media Analytics Agent Suite - Startup Script
# This script starts all agents and MCP servers

set -e

# Create PID directory
mkdir -p .pids

echo "=========================================="
echo "Starting Performance Media Analytics Suite"
echo "=========================================="

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down all services..."
    for pid_file in .pids/*.pid; do
        if [ -f "$pid_file" ]; then
            pid=$(cat "$pid_file")
            kill "$pid" 2>/dev/null || true
            rm "$pid_file"
        fi
    done
    echo "All services stopped."
}

trap cleanup EXIT

# Start MCP Servers
echo ""
echo "Starting MCP Servers..."
echo "------------------------"

echo "Starting Analytics MCP Server on port 9001..."
python -m mcp_servers.analytics_mcp_server --port 9001 &
echo $! > .pids/analytics_mcp.pid
sleep 1

echo "Starting Media MCP Server on port 9002..."
python -m mcp_servers.media_mcp_server --port 9002 &
echo $! > .pids/media_mcp.pid
sleep 1

# Wait for MCP servers to initialize
echo "Waiting for MCP servers to initialize..."
sleep 3

# Start Specialized Agents
echo ""
echo "Starting Specialized Agents..."
echo "-------------------------------"

echo "Starting Competitive Research Agent on port 8001..."
python -m agents.competitive_research_agent --port 8001 &
echo $! > .pids/competitive_agent.pid
sleep 1

echo "Starting Macroeconomic Research Agent on port 8002..."
python -m agents.macroeconomic_agent --port 8002 &
echo $! > .pids/macroeconomic_agent.pid
sleep 1

echo "Starting Website Analytics Agent on port 8003..."
python -m agents.website_analytics_agent --port 8003 &
echo $! > .pids/website_agent.pid
sleep 1

echo "Starting Media Performance Agent on port 8004..."
python -m agents.media_performance_agent --port 8004 &
echo $! > .pids/media_agent.pid
sleep 1

echo "Starting Forecasting Agent on port 8005..."
python -m agents.forecasting_agent --port 8005 &
echo $! > .pids/forecasting_agent.pid
sleep 1

echo "Starting Experimental Design Agent on port 8006..."
python -m agents.experimental_design_agent --port 8006 &
echo $! > .pids/experimental_agent.pid
sleep 1

# Wait for agents to initialize
echo "Waiting for agents to initialize..."
sleep 5

# Start Orchestrator
echo ""
echo "Starting Orchestrator..."
echo "-------------------------"

echo "Starting Performance Media Analytics Orchestrator on port 8000..."
python -m agents.orchestrator --port 8000 &
echo $! > .pids/orchestrator.pid

echo ""
echo "=========================================="
echo "All services started successfully!"
echo "=========================================="
echo ""
echo "Service Endpoints:"
echo "  Orchestrator:       http://localhost:8000"
echo "  Competitive Agent:  http://localhost:8001"
echo "  Macroeconomic:      http://localhost:8002"
echo "  Website Analytics:  http://localhost:8003"
echo "  Media Performance:  http://localhost:8004"
echo "  Forecasting:        http://localhost:8005"
echo "  Experimental:       http://localhost:8006"
echo ""
echo "MCP Servers:"
echo "  Analytics MCP:      http://localhost:9001"
echo "  Media MCP:          http://localhost:9002"
echo ""
echo "Agent Cards available at:"
echo "  http://localhost:800X/.well-known/agent-card.json"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for any process to exit
wait
