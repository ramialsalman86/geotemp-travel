# GeoTemp Travel — Climate-Aware Travel Intelligence for AI Agents

[![PyPI](https://img.shields.io/pypi/v/geotemp-travel)](https://pypi.org/project/geotemp-travel/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://python.org)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-blue)](https://modelcontextprotocol.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## The Problem

Every AI travel agent today faces the same limitation: **they don't actually understand destinations.**

Ask an LLM _"Where should I go for hiking and wine tasting in October under $70/day?"_ and you'll get a hallucinated list of popular cities with no real data behind it. The LLM doesn't know that Tbilisi scores 92/100 for wine tasting in October, that its average daily budget is $35, or that Cape Town's air quality drops significantly in winter months.

**Travel decisions are fundamentally data problems** — they depend on weather, seasonal activity suitability, budget, safety, air quality, crowd levels, terrain, and dozens of other factors that change by month. No LLM has this information in its weights.

## The Solution

GeoTemp Travel is a **structured intelligence layer** that gives AI agents real-time access to climate, activity, and destination data across **1,278 cities in 166 countries**. Instead of guessing, your agent queries actual data:

```python
from geotemp_client import GeoTempClient

client = GeoTempClient(api_key="your_key")

# The LLM asks: "Where to go diving in Southeast Asia in March?"
# Your agent calls:
result = client.plan_trip(
    month=3,
    activities=["diving", "snorkeling"],
    continent="Asia",
    is_coastal=True,
    max_budget_usd=60,
    limit=5,
)
# → Returns ranked destinations with scores, weather data, budget, safety
```

Every response is **grounded in structured data** — no hallucination, no fabrication.

---

## Why This Matters for the AI Travel Industry

The travel industry generates $9.5 trillion annually, and AI agents are rapidly becoming the primary interface for travel planning. But there's a critical gap:

| What Exists Today | What's Missing |
|-------------------|----------------|
| Flight/hotel booking APIs (Amadeus, Skyscanner) | **Destination intelligence** — _which_ city to visit |
| Generic LLM knowledge (often outdated) | **Seasonal data** — activity scores that change by month |
| Static recommendation lists | **Multi-factor optimization** — weather + budget + safety + activities |
| Single-city lookups | **Comparative intelligence** — "cities like Barcelona but cheaper" |

**GeoTemp fills this gap.** It's not a booking API — it's the intelligence layer that answers _"where should I go?"_ before the booking even starts.

### What Makes This Different

**1. Activity-Driven, Weather-Aware Scoring**

29 activities scored 0–100 per city per month, driven by actual climate data. Skiing scores high in Innsbruck in January (cold, snowy) and zero in July. Diving peaks in the Maldives in March (calm seas, visibility) and drops during monsoon season. These aren't static ratings — they're computed from weather patterns.

**2. Environmental Intelligence**

Air quality indices, climate risk assessments, terrain profiles, water body proximity, crowd calendars, golden hour data. The kind of information that transforms a generic recommendation into an informed one.

**3. Comparative + Spatial Reasoning**

_"Find cities similar to Lisbon"_ returns places that match on climate, coastal proximity, budget range, and activity profile. _"Find destinations within 300km of Barcelona"_ uses actual geographic distance. This enables multi-city itinerary planning that's geographically coherent.

**4. Built for Agent Architectures**

24 tools designed for LLM tool-calling patterns — OpenAI function calling, Anthropic tool use, LangChain, or native MCP protocol. The LLM decides which tool to call based on the user's question; your code executes it and feeds the result back. Zero prompt engineering required.

---

## The Data

| Metric | Count |
|--------|-------|
| Cities | 1,278 |
| Countries | 166 |
| Continents | 8 |
| Coastal cities | 177 |
| Weather records | 426,413 |
| Attractions | 32,678 |
| Activities scored | 29 types × 12 months × 1,278 cities |
| Climate normals | 15,336 rows |
| Air quality records | 15,300 rows |
| Terrain profiles | 1,278 |
| Tourism seasonality | 15,336 rows |
| Water bodies | 25,486 |
| Monthly predictions | 15,336 rows |

Data is updated annually. Weather records span historical daily observations and monthly aggregates.

---

## 24 Tools

### Discovery & Search
| Tool | What it does |
|------|-------------|
| `search_destinations` | Filter cities by continent, budget, coastal, climate, safety |
| `search_by_activity` | Find cities for a specific activity in a specific month |
| `multi_activity_search` | Cities matching ALL listed activities simultaneously |
| `find_nearby_destinations` | Spatial search — cities within N km of a reference city |
| `find_similar_cities` | Cities similar in climate, budget, and activity profile |
| `search_by_phenomenon` | Northern lights, cherry blossoms, midnight sun, stargazing |

### Trip Planning
| Tool | What it does |
|------|-------------|
| `plan_trip` | The primary planner: month + activities + budget → ranked destinations |
| `rank_destinations_smart` | Multi-criteria weighted ranking (crowd, AQI, budget, weather) |

### City Intelligence
| Tool | What it does |
|------|-------------|
| `get_city_profile` | Full city dossier: climate, budget, safety, top activities |
| `get_weather` | Monthly or daily weather data for any city |
| `get_weather_predictions` | Future weather predictions by month |
| `get_attractions` | Tourist POIs with categories, ratings, coordinates |
| `get_seasonal_calendar` | 12-month calendar with weather + top activities per month |
| `find_best_month` | Rank all 12 months for visiting a specific city |
| `compare_cities` | Side-by-side comparison of 2–5 cities |
| `get_travel_intelligence` | Full intelligence report combining all data layers |

### Environmental & Geo
| Tool | What it does |
|------|-------------|
| `get_climate_normals` | 10-year climate averages (temperature, rain, humidity) |
| `get_climate_risk` | Climate hazard risk assessment by month |
| `get_air_quality` | Monthly AQI, PM2.5, ozone levels |
| `get_golden_hours` | Sunrise/sunset times + golden hour windows |
| `get_terrain` | Elevation, slope, ruggedness profile |
| `get_crowd_calendar` | Monthly crowd index + average hotel prices |
| `get_water_bodies` | Lakes, rivers, hot springs near the city |

### Meta
| Tool | What it does |
|------|-------------|
| `get_dataset_stats` | Full dataset overview and available tool list |

---

## Install

```bash
pip install geotemp-travel
```

Single dependency: `requests`. Python 3.10+.

---

## Three Ways to Use It

### 1. Direct Python calls (no LLM needed)

```python
from geotemp_client import GeoTempClient

client = GeoTempClient(
    api_key="your_api_key",
    mode="hosted",
    base_url="https://mcp-travel-data.onrender.com/api"
)

# Plan a trip
trip = client.plan_trip(
    month=8,
    activities=["swimming", "nightlife"],
    continent="Europe",
    max_budget_usd=100,
    limit=3,
)
for d in trip["destinations"]:
    print(f"{d['city']}, {d['country']} — score {d['total_score']}")
# Barcelona, Spain — score 181
# Istanbul, Turkey — score 172
# Antalya, Turkey — score 165

# Get full city intelligence
profile = client.get_city_profile(city_name="Barcelona")

# Find similar but cheaper alternatives
similar = client.find_similar_cities(city_name="Barcelona", limit=5)

# Environmental data
air = client.get_air_quality("Bangkok")
risk = client.get_climate_risk("Miami", month=9)  # Hurricane season
```

### 2. LLM Tool Calling (any OpenAI-compatible LLM)

The LLM receives tool schemas, decides which tool to call based on the user's question, and your code executes it:

```python
import json
import httpx
from geotemp_client import GeoTempClient

client = GeoTempClient(api_key="your_key", mode="hosted",
                       base_url="https://mcp-travel-data.onrender.com/api")

# Tool schemas (tell the LLM what it can call)
tools = [
    {"type": "function", "function": {
        "name": "plan_trip",
        "description": "Plan a trip: month + activities + budget → ranked destinations.",
        "parameters": {"type": "object", "properties": {
            "month": {"type": "integer"},
            "activities": {"type": "array", "items": {"type": "string"}},
            "continent": {"type": "string"},
            "max_budget_usd": {"type": "number"},
            "limit": {"type": "integer"},
        }},
    }},
    {"type": "function", "function": {
        "name": "get_city_profile",
        "description": "Full profile for a city: weather, attractions, budget, safety.",
        "parameters": {"type": "object", "properties": {
            "city_name": {"type": "string"},
        }, "required": ["city_name"]},
    }},
]

# Map tool names → client methods
dispatch = {
    "plan_trip":       client.plan_trip,
    "get_city_profile": client.get_city_profile,
}

messages = [
    {"role": "system", "content": "You are a travel planner. Use the provided tools."},
    {"role": "user", "content": "Find warm coastal cities in Europe in August under $100/day"},
]

# Works with any OpenAI-compatible endpoint:
# - OpenAI:      https://api.openai.com/v1
# - Cloudflare:  https://api.cloudflare.com/client/v4/accounts/{id}/ai/v1
# - Ollama:      http://localhost:11434/v1
# - Together AI, vLLM, LiteLLM, etc.
LLM_BASE = "https://api.openai.com/v1"
LLM_KEY  = "your_llm_key"
LLM_MODEL = "gpt-4o-mini"

with httpx.Client(timeout=120) as http:
    # Step 1 — LLM picks tools
    r1 = http.post(f"{LLM_BASE}/chat/completions",
        headers={"Authorization": f"Bearer {LLM_KEY}"},
        json={"model": LLM_MODEL, "messages": messages, "tools": tools, "tool_choice": "auto"})
    msg = r1.json()["choices"][0]["message"]
    messages.append(msg)

    # Step 2 — Execute each tool call
    for tc in msg.get("tool_calls") or []:
        args = json.loads(tc["function"]["arguments"] or "{}")
        result = dispatch[tc["function"]["name"]](**args)
        messages.append({"role": "tool", "tool_call_id": tc["id"],
                         "content": json.dumps(result, default=str)})

    # Step 3 — LLM generates final answer from real data
    r2 = http.post(f"{LLM_BASE}/chat/completions",
        headers={"Authorization": f"Bearer {LLM_KEY}"},
        json={"model": LLM_MODEL, "messages": messages, "max_tokens": 1024})
    print(r2.json()["choices"][0]["message"]["content"])
```

### 3. Native MCP Protocol (SSE)

Connect directly to the MCP server — the LLM gets the full 24-tool catalog automatically:

```python
import asyncio, json
from mcp import ClientSession
from mcp.client.sse import sse_client

SSE_URL = "https://mcp-travel-data.onrender.com/sse"
API_KEY = "your_api_key"

async def main():
    headers = {"Authorization": f"Bearer {API_KEY}"}
    async with sse_client(SSE_URL, headers=headers) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # All 24 tools are available
            tools = await session.list_tools()
            print(f"Available tools: {len(tools.tools)}")

            # Call any tool
            result = await session.call_tool("plan_trip", {
                "month": 8,
                "activities": ["swimming", "nightlife"],
                "continent": "Europe",
                "max_budget_usd": 100,
                "limit": 3,
            })
            data = json.loads(result.content[0].text)
            for d in data["destinations"]:
                print(f"  {d['city']}, {d['country']} — score {d['total_score']}")

asyncio.run(main())
```

```
Available tools: 24
  Barcelona, Spain — score 181
  Istanbul, Turkey — score 172
  Antalya, Turkey — score 165
```

---

## Demo Agents

Three production-ready agent implementations you can use as starting points:

### [Budget Travel Optimizer](demo_agents/budget_travel_agent.py)
Finds the best value destinations — maximizes activities and weather quality per dollar. Suggests cheaper alternatives to popular cities while maintaining experience quality.

### [Climate-Aware Planner](demo_agents/climate_aware_planner.py)
Optimizes travel around environmental conditions. Avoids high-pollution cities, recommends optimal travel months based on climate preferences, warns about extreme weather risks. Showcases GeoTemp's unique environmental intelligence layer.

### [Multi-City Trip Optimizer](demo_agents/multi_city_optimizer.py)
Plans geographically coherent multi-city itineraries. Uses spatial search to find nearby destinations, balances variety across the route, considers weather patterns and budget across all stops.

---

## Framework Integration

GeoTemp works with any AI agent framework. The pattern is always the same: expose tool schemas → LLM decides which to call → execute via `GeoTempClient` → feed results back.

### OpenAI Agents SDK
```python
from openai import OpenAI
client = OpenAI()
geotemp = GeoTempClient(api_key="your_key", mode="hosted",
                        base_url="https://mcp-travel-data.onrender.com/api")

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    tools=tools,          # GeoTemp tool schemas
    tool_choice="auto",
)
# Execute tool calls via geotemp.plan_trip(), geotemp.get_city_profile(), etc.
```

### Anthropic Claude
```python
import anthropic
client = anthropic.Anthropic()

# Claude uses a different tool schema format
claude_tools = [{
    "name": "plan_trip",
    "description": "Plan a trip: month + activities + budget → ranked destinations.",
    "input_schema": {"type": "object", "properties": {
        "month": {"type": "integer"},
        "activities": {"type": "array", "items": {"type": "string"}},
    }, "required": ["month"]},
}]

response = client.messages.create(
    model="claude-sonnet-4-20250514",
    tools=claude_tools,
    messages=[{"role": "user", "content": "Best diving spots in March under $50/day"}],
)
# Execute tool_use blocks via geotemp client
```

### LangChain / LangGraph
```python
from langchain_core.tools import tool

@tool
def plan_trip(month: int, activities: list[str], continent: str = None) -> dict:
    """Plan a trip: month + activities + budget → ranked destinations."""
    return geotemp.plan_trip(month=month, activities=activities, continent=continent)

# Add to your LangChain agent's tool list
```

### Ollama (Local LLM)
Use the exact same code as the LLM tool-calling example above with:
```python
LLM_BASE  = "http://localhost:11434/v1"
LLM_KEY   = "ollama"
LLM_MODEL = "llama3.1"
```

---

## Architecture

```
┌──────────────┐     ┌──────────────────┐     ┌──────────────┐
│   Your App   │────▶│  GeoTempClient   │────▶│  GeoTemp MCP │
│  or AI Agent │     │  (pip package)   │     │    Server    │
└──────────────┘     └──────────────────┘     └──────┬───────┘
                                                      │
                      REST API (POST /api/tools/*)    │
                      or MCP SSE Protocol             │
                                                      ▼
                                              ┌──────────────┐
                                              │   Supabase   │
                                              │  (Postgres)  │
                                              │  1,278 cities│
                                              │  426K weather│
                                              │  32K attract.│
                                              └──────────────┘
```

- **GeoTempClient** — lightweight Python wrapper (`pip install geotemp-travel`)
- **MCP Server** — hosted on Render, exposes both REST and MCP SSE endpoints
- **Database** — Supabase PostgreSQL with PostGIS for spatial queries

---

## Authentication

All API access requires a Bearer token:

```python
client = GeoTempClient(api_key="gt_live_xxxxx", mode="hosted",
                       base_url="https://mcp-travel-data.onrender.com/api")
```

Or via HTTP header for direct REST/SSE calls:
```
Authorization: Bearer gt_live_xxxxx
```

---

## Example Queries

| User Question | Tool(s) Called | What It Returns |
|---------------|----------------|-----------------|
| _"Where to swim in Europe in August?"_ | `plan_trip` | Ranked cities with swimming scores, weather, budget |
| _"Tell me about Barcelona"_ | `get_city_profile` | Full dossier: climate, budget, safety, activities |
| _"Cities like Lisbon but cheaper"_ | `find_similar_cities` | Climate/activity-matched cities at lower cost |
| _"Best month to visit Tokyo"_ | `find_best_month` | 12 months ranked by weather suitability |
| _"Compare Barcelona vs Istanbul vs Athens"_ | `compare_cities` | Side-by-side weather, budget, safety, activities |
| _"Where can I see northern lights?"_ | `search_by_phenomenon` | Cities + best months for aurora viewing |
| _"Air quality in Bangkok"_ | `get_air_quality` | Monthly AQI, PM2.5, ozone levels |
| _"Hiking + wine tasting in October"_ | `multi_activity_search` | Cities scoring high for both activities |
| _"Climate risks in Miami in September"_ | `get_climate_risk` | Hurricane, flooding, heat risk scores |
| _"Destinations near Barcelona within 300km"_ | `find_nearby_destinations` | Nearby cities with distances |

---

## Links

- **PyPI:** [pypi.org/project/geotemp-travel](https://pypi.org/project/geotemp-travel/)
- **MCP Server:** `https://mcp-travel-data.onrender.com`
- **Quick Start:** [QUICKSTART.md](QUICKSTART.md)

---

## License

MIT — see [LICENSE](LICENSE).
