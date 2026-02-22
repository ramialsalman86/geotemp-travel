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

## Quick Start

### Install

```bash
pip install geotemp-travel
```

Single dependency: `requests`. Python 3.10+.

### Basic Usage (no LLM needed)

```python
from geotemp_client import GeoTempClient

client = GeoTempClient(api_key="your_api_key")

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
```

**Tested output:**
```
Barcelona, Spain — score 181
Istanbul, Turkey — score 172
Antalya, Turkey — score 165
```

### More Examples

```python
# Full city intelligence
profile = client.get_city_profile(city_name="Barcelona")

# Find similar but cheaper alternatives
similar = client.find_similar_cities(city_name="Barcelona", limit=5)

# Environmental data
air = client.get_air_quality("Bangkok")
risk = client.get_climate_risk("Miami", month=9)  # Hurricane season

# Search by natural phenomenon
lights = client.search_by_phenomenon("northern_lights", limit=5)

# Compare cities side by side
comparison = client.compare_cities(["Barcelona", "Lisbon", "Athens"], month=8)

# Multi-criteria smart ranking
ranked = client.rank_destinations_smart(month=8, max_crowd=80, max_aqi=120, limit=5)

# Best month to visit
months = client.find_best_month(city_name="Tokyo", prefer_warm=True)

# Nearby destinations
nearby = client.find_nearby_destinations(city_name="Barcelona", radius_km=300, limit=5)

# Full travel intelligence report
intel = client.get_travel_intelligence("Barcelona", 8)

# Dataset overview
stats = client.get_dataset_stats()
print(f"{stats['total_cities']} cities, {stats['total_countries']} countries, {len(stats['available_tools'])} tools")
```

**Tested output (get_dataset_stats):**
```
1278 cities, 166 countries, 24 tools
```

---

## LLM Tool Calling (any OpenAI-compatible LLM)

The LLM receives tool schemas in its `tools` parameter, decides which to call, and you execute them via `GeoTempClient`. Works with **any OpenAI-compatible endpoint** — OpenAI, Cloudflare Workers AI, Ollama, vLLM, Together AI, LiteLLM, etc.

```python
import json
import httpx
from geotemp_client import GeoTempClient

client = GeoTempClient(api_key="your_api_key")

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
    "plan_trip":        client.plan_trip,
    "get_city_profile": client.get_city_profile,
}

messages = [
    {"role": "system", "content": "You are a travel planner. Use the provided tools."},
    {"role": "user", "content": "Find warm coastal cities in Europe in August under $100/day"},
]

# Any OpenAI-compatible endpoint works:
#   OpenAI:      https://api.openai.com/v1
#   Cloudflare:  https://api.cloudflare.com/client/v4/accounts/{id}/ai/v1
#   Ollama:      http://localhost:11434/v1
#   Together AI, vLLM, LiteLLM, etc.
LLM_BASE  = "https://api.openai.com/v1"
LLM_KEY   = "your_llm_key"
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
        fn   = tc["function"]["name"]
        args = json.loads(tc["function"]["arguments"] or "{}")
        print(f"LLM called: {fn}({args})")
        result = dispatch[fn](**args)
        messages.append({"role": "tool", "tool_call_id": tc["id"],
                         "content": json.dumps(result, default=str)})

    # Step 3 — LLM generates final answer from real data
    r2 = http.post(f"{LLM_BASE}/chat/completions",
        headers={"Authorization": f"Bearer {LLM_KEY}"},
        json={"model": LLM_MODEL, "messages": messages, "max_tokens": 1024})
    print(r2.json()["choices"][0]["message"]["content"])
```

**Tested output (Cloudflare Workers AI):**
```
LLM called: search_destinations({'continent': 'Europe', 'is_coastal': 'true', 'max_daily_budget_usd': 100, 'limit': 10})

Based on your search, here are warm coastal cities in Europe in August under $100/day:
1. Athens, Greece — daily budget: $80
2. Lisbon, Portugal — daily budget: $80
3. Istanbul, Turkey — daily budget: $50
4. Sochi, Russia — daily budget: $60
5. Riga, Latvia — daily budget: $55
6. Tallinn, Estonia — daily budget: $55
...
```

---

## Native MCP Protocol (SSE)

Connect directly to the MCP server and call tools over the SSE transport. The LLM gets the full 24-tool catalog automatically.

**Endpoint:** `https://mcp-travel-data.onrender.com/sse`

```bash
pip install mcp
```

### Direct Tool Calls (no LLM)

```python
import asyncio
import json
from mcp import ClientSession
from mcp.client.sse import sse_client

SSE_URL = "https://mcp-travel-data.onrender.com/sse"
API_KEY = "your_api_key"

async def main():
    headers = {"Authorization": f"Bearer {API_KEY}"}
    async with sse_client(SSE_URL, headers=headers) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # List all 24 tools
            tools = await session.list_tools()
            print("tools:", len(tools.tools))

            # Call a tool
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

**Tested output:**
```
tools: 24
  Barcelona, Spain — score 181
  Istanbul, Turkey — score 172
  Antalya, Turkey — score 165
```

### LLM + MCP SSE (LLM picks tools, execute on MCP session)

The most powerful pattern — the LLM decides which tools to call and you execute them directly on the MCP SSE session via `session.call_tool()`:

```python
import asyncio
import json
import httpx
from mcp import ClientSession
from mcp.client.sse import sse_client

# LLM config (any OpenAI-compatible endpoint)
LLM_BASE  = "https://api.openai.com/v1"
LLM_KEY   = "your_llm_key"
LLM_MODEL = "gpt-4o-mini"

SSE_URL = "https://mcp-travel-data.onrender.com/sse"
MCP_KEY = "your_api_key"

# Tool schemas (subset — full catalog has 24 tools)
TOOLS = [
    {"type": "function", "function": {
        "name": "plan_trip",
        "description": "Primary planner: month + activities + budget → ranked destinations.",
        "parameters": {"type": "object", "properties": {
            "month": {"type": "integer"},
            "activities": {"type": "array", "items": {"type": "string"}},
            "max_budget_usd": {"type": "integer"},
            "continent": {"type": "string"},
            "is_coastal": {"type": "boolean"},
            "limit": {"type": "integer", "default": 10},
        }, "required": ["month"]},
    }},
    {"type": "function", "function": {
        "name": "get_city_profile",
        "description": "Full profile: climate, budget, safety, activities.",
        "parameters": {"type": "object", "properties": {
            "city_name": {"type": "string"},
        }, "required": ["city_name"]},
    }},
]

async def main():
    headers = {"Authorization": f"Bearer {MCP_KEY}"}
    async with sse_client(SSE_URL, headers=headers) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            messages = [
                {"role": "system", "content": "You are a travel planner. Use tools to answer."},
                {"role": "user", "content": "Where should I go for swimming and nightlife in Europe in August under $100/day?"},
            ]

            async with httpx.AsyncClient(timeout=120) as http:
                # Step 1 — LLM picks tools
                r1 = await http.post(
                    f"{LLM_BASE}/chat/completions",
                    headers={"Authorization": f"Bearer {LLM_KEY}", "Content-Type": "application/json"},
                    json={"model": LLM_MODEL, "messages": messages, "tools": TOOLS, "tool_choice": "auto"},
                )
                msg = r1.json()["choices"][0]["message"]
                messages.append(msg)

                # Step 2 — Execute tool calls on MCP session
                for tc in msg.get("tool_calls") or []:
                    fn   = tc["function"]["name"]
                    args = json.loads(tc["function"]["arguments"] or "{}")
                    print(f"LLM called: {fn}({args})")

                    result = await session.call_tool(fn, args)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc["id"],
                        "content": result.content[0].text,
                    })

                # Step 3 — Final answer
                r2 = await http.post(
                    f"{LLM_BASE}/chat/completions",
                    headers={"Authorization": f"Bearer {LLM_KEY}", "Content-Type": "application/json"},
                    json={"model": LLM_MODEL, "messages": messages, "max_tokens": 1024},
                )
                print(r2.json()["choices"][0]["message"]["content"])

asyncio.run(main())
```

**Tested output (Cloudflare Workers AI):**
```
LLM called: plan_trip({'month': 8, 'activities': ['swimming', 'nightlife'],
    'max_budget_usd': 100, 'continent': 'Europe', 'is_coastal': True})

Based on your preferences, here are top recommendations for swimming and
nightlife in Europe in August under $100/day:
1. Barcelona, Spain — swimming score 89, nightlife 92, budget $100/day
2. Istanbul, Turkey — swimming score 82, nightlife 90, budget $50/day
3. Antalya, Turkey — swimming score 85, nightlife 80, budget $60/day
```

> **Tip:** Call `session.list_tools()` at startup to get the full 24-tool catalog,
> then convert to OpenAI tool format with a helper function.

---

## Framework Integration

GeoTemp works with any AI agent framework. The pattern is always the same: expose tool schemas → LLM decides which to call → execute via `GeoTempClient` → feed results back.

### OpenAI Agents SDK

```python
from openai import OpenAI
from geotemp_client import GeoTempClient

openai_client = OpenAI(api_key="sk-...")
geotemp = GeoTempClient(api_key="your_key")

# Step 1: LLM picks tools
r1 = openai_client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    tools=tools,         # GeoTemp tool schemas
    tool_choice="auto",
)
msg = r1.choices[0].message
messages.append(msg)

# Step 2: Execute tool calls
for tc in msg.tool_calls or []:
    args = json.loads(tc.function.arguments or "{}")
    result = dispatch[tc.function.name](**args)
    messages.append({"role": "tool", "tool_call_id": tc.id,
                     "content": json.dumps(result, default=str)})

# Step 3: Final answer
r2 = openai_client.chat.completions.create(model="gpt-4o-mini", messages=messages)
print(r2.choices[0].message.content)
```

### Anthropic Claude

Claude uses a different tool schema format:

```python
import anthropic
from geotemp_client import GeoTempClient

client = anthropic.Anthropic(api_key="sk-ant-...")
geotemp = GeoTempClient(api_key="your_key")

claude_tools = [
    {"name": "plan_trip",
     "description": "Primary planner: month + activities + budget → ranked destinations.",
     "input_schema": {"type": "object", "properties": {
         "month": {"type": "integer"},
         "activities": {"type": "array", "items": {"type": "string"}},
         "continent": {"type": "string"},
         "max_budget_usd": {"type": "number"},
         "limit": {"type": "integer"},
     }, "required": ["month"]}},
]

r1 = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=1024,
    tools=claude_tools,
    messages=[{"role": "user", "content": "Swimming in Europe in August under $100/day"}],
)

# Execute tool_use blocks
for block in r1.content:
    if block.type == "tool_use":
        result = dispatch[block.name](**block.input)
        # Send tool_result back to Claude for final answer
```

### LangChain / LangGraph

```python
from langchain_core.tools import tool
from geotemp_client import GeoTempClient

geotemp = GeoTempClient(api_key="your_key")

@tool
def plan_trip(month: int, activities: list[str], continent: str = None) -> dict:
    """Plan a trip: month + activities + budget → ranked destinations."""
    return geotemp.plan_trip(month=month, activities=activities, continent=continent)

# Add to your LangChain agent's tool list
```

### Ollama (Local LLM)

Use the exact same code as the LLM Tool Calling section above with:

```python
LLM_BASE  = "http://localhost:11434/v1"
LLM_KEY   = "ollama"
LLM_MODEL = "llama3.1"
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
                                              │  PostgreSQL   │
                                              │  + PostGIS    │
                                              │  1,278 cities │
                                              │  426K weather │
                                              │  32K attract. │
                                              └──────────────┘
```

- **GeoTempClient** — lightweight Python wrapper (`pip install geotemp-travel`)
- **MCP Server** — hosted, exposes both REST and MCP SSE endpoints
- **Database** — PostgreSQL with PostGIS for spatial queries

---

## Authentication

All API access requires a Bearer token:

```python
client = GeoTempClient(api_key="gt_live_xxxxx")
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

## Notes

- All usage requires `Authorization: Bearer <api_key>`.
- **pip package** (`geotemp-travel`) wraps the REST API — simplest path for most users.
- **MCP SSE** protocol is available for direct integration at `https://mcp-travel-data.onrender.com/sse`.
- Any OpenAI-compatible LLM works (OpenAI, Cloudflare Workers AI, Ollama, vLLM, Together AI, LiteLLM).
- All three usage patterns (direct calls, LLM tool calling, MCP SSE) return the same data.

---

## Links

- **PyPI:** [pypi.org/project/geotemp-travel](https://pypi.org/project/geotemp-travel/)
- **MCP Server:** `https://mcp-travel-data.onrender.com`

---

## Contact

**Rami Al-Salman** — [ramialsalman9@gmail.com](mailto:ramialsalman9@gmail.com)

---

## License

MIT — see [LICENSE](LICENSE).
