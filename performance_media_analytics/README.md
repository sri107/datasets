# Performance Media Analytics Agent Suite

A production-ready, multi-agent system for Marketing Science teams using Google's Agent Development Kit (ADK) with A2A Protocol v0.3.0 communication.

## Overview

This system serves as an intelligent orchestrator providing comprehensive analysis across:
- **Competitive Intelligence** - Market and competitor analysis
- **Macroeconomic Research** - Economic indicators and consumer sentiment
- **Website Analytics** - Digital experience and conversion metrics
- **Media Performance** - Advertising delivery and efficiency
- **Forecasting** - Predictive analytics and projections
- **Experimental Design** - Test & Learn recommendations

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    PERFORMANCE MEDIA ANALYTICS ORCHESTRATOR                  │
│                         (Root Agent - Coordinator Pattern)                   │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                    A2A Protocol v0.3.0 (JSONRPC Transport)
                                      │
     ┌────────────┬─────────────┬─────────────┬──────────────┬───────────────┐
     │            │             │             │              │               │
┌────▼────┐ ┌────▼────┐  ┌─────▼─────┐ ┌────▼────┐  ┌──────▼──────┐ ┌──────▼──────┐
│Competi- │ │  Macro  │  │  Website  │ │  Media  │  │ Forecasting │ │Experimental │
│  tive   │ │Economic │  │Performance│ │Perform- │  │    Agent    │ │   Design    │
│Research │ │Research │  │ Analytics │ │  ance   │  │             │ │    Agent    │
│  Agent  │ │  Agent  │  │   Agent   │ │  Agent  │  │             │ │             │
└─────────┘ └─────────┘  └───────────┘ └────┬────┘  └─────────────┘ └─────────────┘
                                            │
                                      ┌─────┴─────┐
                                      │           │
                                  ┌───▼───┐  ┌───▼───┐
                                  │Search │  │Social │
                                  │ Sub-  │  │ Sub-  │
                                  │Agent  │  │Agent  │
                                  └───────┘  └───────┘
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Keys (Optional)

Create a `.env` file:

```env
FRED_API_KEY=your_fred_api_key
NEWS_API_KEY=your_news_api_key
META_ACCESS_TOKEN=your_meta_token
GOOGLE_API_KEY=your_google_api_key
```

### 3. Download Sample Data

```bash
python scripts/download_kaggle_data.py
```

### 4. Run the Demo

```bash
python main.py --demo
```

### 5. Interactive Mode

```bash
python main.py --interactive
```

## Project Structure

```
performance_media_analytics/
├── agents/                          # AI Agents
│   ├── orchestrator.py              # Main orchestrator
│   ├── competitive_research_agent.py
│   ├── macroeconomic_agent.py
│   ├── website_analytics_agent.py
│   ├── media_performance_agent/     # With sub-agents
│   ├── forecasting_agent.py
│   └── experimental_design_agent.py
├── tools/                           # External API wrappers
│   ├── meta_ad_library.py
│   ├── google_trends.py
│   ├── fred_api.py
│   └── ...
├── mcp_servers/                     # MCP Toolbox servers
├── config/                          # Configuration files
├── data/                            # Sample data
├── scripts/                         # Utility scripts
└── main.py                          # Entry point
```

## Agent Capabilities

### Competitive Research Agent
- Meta Ad Library monitoring
- Google Trends analysis
- Competitor website scraping
- Market positioning analysis

### Macroeconomic Research Agent
- FRED API economic indicators
- Consumer sentiment tracking
- Retail trends analysis
- Economic news monitoring

### Website Analytics Agent
- Traffic and session analysis
- Conversion funnel optimization
- Product performance metrics
- User engagement insights

### Media Performance Agent
- Cross-channel performance
- Search campaign analysis (Brand, Non-Brand, PLAs)
- Social creative analysis
- Media mix optimization

### Forecasting Agent
- Time series predictions
- ML-based performance forecasting
- Scenario planning
- Pacing calculations

### Experimental Design Agent
- A/B test design
- Sample size calculation
- Statistical analysis
- Test recommendations

## API Endpoints

When running as a server:

- `GET /.well-known/agent-card.json` - A2A agent card
- `GET /health` - Health check
- `POST /invoke` - Process a query
- `POST /analyze/comprehensive` - Full analysis

## Example Queries

```python
# Single query
python main.py --query "How are our paid search campaigns performing?"

# With brand context
python main.py --query "Analyze competitor activity" --ticker "ACME"

# Interactive mode
python main.py --interactive
```

## Key Features

- **Multi-Agent Coordination**: 6 specialized agents + orchestrator
- **A2A Protocol v0.3.0**: Full implementation with JSONRPC transport
- **Custom Tools**: 10+ API integrations
- **MCP Integration**: 2 MCP servers for data access
- **Sessions & Memory**: InMemorySessionService for context
- **Parallel Execution**: Concurrent agent processing
- **Confidence Scoring**: All responses include confidence metrics

## License

MIT License
