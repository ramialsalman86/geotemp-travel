# GeoTemp Travel — Quick Start

> All examples below are **tested and verified** against the live GeoTemp dataset.
> LLM examples use Cloudflare Workers AI (Llama 4 Scout) — our production LLM.

This quick start is for users who do NOT run a local server.
You will consume the hosted GeoTemp MCP server with your API key.

Three usage modes:

| Mode | What | LLM required? |
|------|------|---------------|
| 1 | Native MCP tool calls over SSE | No |
| 2 | `pip install geotemp-travel` + optional LLM | Optional |
| 3 | LLM + MCP SSE (LLM picks & executes tools) | Yes |

---

## 1) Native MCP tool calls (SSE)

Connect to the hosted MCP server and call tools directly — no LLM needed.

**Endpoint:** `https://mcp-travel-data.onrender.com/sse`

```python
import asyncio
import json
from mcp import ClientSession
from mcp.client.sse import sse_client

SSE_URL = "https://mcp-travel-data.onrender.com/sse"
API_KEY = "gt_live_replace_me"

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

---

## 2) `pip install geotemp-travel` — standalone + LLM tool calling

### Install

```bash
pip install geotemp-travel
```

### Direct usage (no LLM)

```python
from geotemp_client import GeoTempClient

client = GeoTempClient(
    api_key="gt_live_replace_me",
    mode="hosted",
    base_url="https://mcp-travel-data.onrender.com/api"
)

result = client.plan_trip(
    month=8,
    activities=["swimming", "nightlife"],
    continent="Europe",
    max_budget_usd=100,
    limit=3,
)
for d in result["destinations"]:
    print(f"  {d['city']}, {d['country']} — score {d['total_score']}")
```

### LLM tool calling with `GeoTempClient` (tested ✅)

The LLM receives tool schemas in its `tools` parameter, decides which to call,
and you execute them via `GeoTempClient` methods:

```python
import json
import httpx
from geotemp_client import GeoTempClient

# ── GeoTemp client ──
client = GeoTempClient(
    api_key="gt_live_replace_me",
    mode="hosted",
    base_url="https://mcp-travel-data.onrender.com/api"
)

# ── LLM config (Cloudflare Workers AI — our production LLM) ──
CF_ACCT    = "YOUR_CF_ACCOUNT_ID"
LLM_BASE   = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCT}/ai/v1"
LLM_KEY    = "YOUR_CF_API_KEY"
LLM_MODEL  = "@cf/meta/llama-4-scout-17b-16e-instruct"

# ── Tool schemas (tell the LLM what it can call) ──
tools = [
    {"type": "function", "function": {
        "name": "search_destinations",
        "description": "Search cities by continent, budget, coastal, month.",
        "parameters": {"type": "object", "properties": {
            "continent": {"type": "string"},
            "is_coastal": {"type": "boolean"},
            "max_daily_budget_usd": {"type": "number"},
            "limit": {"type": "integer"},
        }},
    }},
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

# ── Map tool names → client methods ──
dispatch = {
    "search_destinations": client.search_destinations,
    "plan_trip":           client.plan_trip,
    "get_city_profile":    client.get_city_profile,
}

# ── Conversation ──
messages = [
    {"role": "system", "content": "You are a travel planner. Use the provided tools to answer questions."},
    {"role": "user", "content": "Find warm coastal cities in Europe in August under $100/day"},
]

# Step 1 — LLM picks tools
with httpx.Client(timeout=120) as http:
    r1 = http.post(
        f"{LLM_BASE}/chat/completions",
        headers={"Authorization": f"Bearer {LLM_KEY}", "Content-Type": "application/json"},
        json={"model": LLM_MODEL, "messages": messages, "tools": tools, "tool_choice": "auto"},
    )
    msg = r1.json()["choices"][0]["message"]
    messages.append(msg)

    # Step 2 — Execute each tool call the LLM requested
    for tc in msg.get("tool_calls") or []:
        fn   = tc["function"]["name"]
        args = json.loads(tc["function"]["arguments"] or "{}")
        print(f"LLM called: {fn}({args})")

        result = dispatch[fn](**args)

        messages.append({
            "role": "tool",
            "tool_call_id": tc["id"],
            "content": json.dumps(result, default=str),
        })

    # Step 3 — LLM generates final answer from tool results
    r2 = http.post(
        f"{LLM_BASE}/chat/completions",
        headers={"Authorization": f"Bearer {LLM_KEY}", "Content-Type": "application/json"},
        json={"model": LLM_MODEL, "messages": messages, "max_tokens": 1024},
    )
    print(r2.json()["choices"][0]["message"]["content"])
```

**Tested output:**
```
LLM called: search_destinations({'continent': 'Europe', 'is_coastal': 'true', 'max_daily_budget_usd': 100, 'limit': 10})

Based on your search, here are warm coastal cities in Europe in August under $100/day:
1. Athens, Greece - daily budget: $80
2. Lisbon, Portugal - daily budget: $80
3. Istanbul, Turkey - daily budget: $50
4. Sochi, Russia - daily budget: $60
5. Riga, Latvia - daily budget: $55
6. Tallinn, Estonia - daily budget: $55
...
```

> **Any OpenAI-compatible LLM works** — just change `LLM_BASE`, `LLM_KEY`, and `LLM_MODEL`.
> Examples: OpenAI (`https://api.openai.com/v1`), Ollama (`http://localhost:11434/v1`).

---

## 3) LLM + MCP SSE (LLM picks tools, execute on MCP session) (tested ✅)

The LLM receives the full MCP tool catalog, calls tools, and you execute
them directly on the MCP SSE session via `session.call_tool()`:

```python
import asyncio
import json
import httpx

# ── LLM config (Cloudflare Workers AI — same as our production frontend) ──
CF_ACCT    = "YOUR_CF_ACCOUNT_ID"
LLM_BASE   = f"https://api.cloudflare.com/client/v4/accounts/{CF_ACCT}/ai/v1"
LLM_KEY    = "YOUR_CF_API_KEY"
LLM_MODEL  = "@cf/meta/llama-4-scout-17b-16e-instruct"

SSE_URL    = "https://mcp-travel-data.onrender.com/sse"
MCP_KEY    = "gt_live_replace_me"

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
    from mcp import ClientSession
    from mcp.client.sse import sse_client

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

**Tested output:**
```
LLM called: plan_trip({'month': 8, 'activities': ['swimming', 'nightlife'], 'max_budget_usd': 100, 'continent': 'Europe', 'is_coastal': True})

Based on your preferences, here are top recommendations for swimming and
nightlife in Europe in August under $100/day:
1. **Barcelona, Spain** — swimming score 89, nightlife 92, budget $100/day
2. **Istanbul, Turkey** — swimming score 82, nightlife 90, budget $50/day
3. **Antalya, Turkey** — swimming score 85, nightlife 80, budget $60/day
```

> **Tip:** For the full 24-tool catalog, call `session.list_tools()` and convert
> to OpenAI tool format with a helper like `to_openai_tools()`.

---

## Available tools (24)

| # | Tool | Description |
|---|------|-------------|
| 1 | `search_destinations` | Filter by continent, budget, coastal, climate |
| 2 | `search_by_activity` | Find cities for a specific activity |
| 3 | `multi_activity_search` | Cities matching ALL listed activities |
| 4 | `find_nearby_destinations` | Cities within radius of a reference city |
| 5 | `find_similar_cities` | Cities similar in climate and activities |
| 6 | `plan_trip` | Primary planner: month + activities + budget |
| 7 | `get_city_profile` | Full city profile |
| 8 | `get_weather` | Weather data (monthly or daily) |
| 9 | `get_attractions` | Tourist attractions by category |
| 10 | `get_seasonal_calendar` | 12-month calendar with top activities |
| 11 | `find_best_month` | Rank all months for visiting a city |
| 12 | `compare_cities` | Compare 2-5 cities side by side |
| 13 | `get_dataset_stats` | Dataset overview stats |
| 14 | `get_weather_predictions` | Future weather predictions |
| 15 | `get_climate_normals` | 10-year climate averages |
| 16 | `get_climate_risk` | Climate hazard risk by month |
| 17 | `get_air_quality` | Monthly AQI, PM2.5, ozone |
| 18 | `get_golden_hours` | Sunrise/sunset + golden hour times |
| 19 | `get_terrain` | Elevation, slope, ruggedness |
| 20 | `get_crowd_calendar` | Monthly crowd index + hotel prices |
| 21 | `get_water_bodies` | Lakes, rivers, hot springs nearby |
| 22 | `search_by_phenomenon` | Northern lights, cherry blossoms, etc. |
| 23 | `get_travel_intelligence` | Full intelligence report (all data layers) |
| 24 | `rank_destinations_smart` | Multi-criteria weighted ranking |

---

## Next Steps (untested — requires API keys we don't have in CI)

The examples above use Cloudflare Workers AI. The same pattern works with
any OpenAI-compatible LLM. Below are the adaptations for OpenAI and Claude
(not tested — we don't have these API keys):

### OpenAI

Replace the LLM config and HTTP calls with the OpenAI SDK:

```python
from openai import OpenAI

openai_client = OpenAI(api_key="sk-...")

# Step 1: LLM picks tools
r1 = openai_client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    tools=tools,         # same tool schemas as above
    tool_choice="auto",
)
msg = r1.choices[0].message
messages.append(msg)

# Step 2: Execute tool calls (same dispatch pattern)
for tc in msg.tool_calls or []:
    args = json.loads(tc.function.arguments or "{}")
    result = dispatch[tc.function.name](**args)  # or session.call_tool() for Mode 3
    messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(result, default=str)})

# Step 3: Final answer
r2 = openai_client.chat.completions.create(model="gpt-4o-mini", messages=messages)
print(r2.choices[0].message.content)
```

### Claude (Anthropic)

Claude uses a different tool schema format:

```python
import anthropic

client = anthropic.Anthropic(api_key="sk-ant-...")

# Convert tool schemas for Claude format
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
        result = dispatch[block.name](**block.input)  # or session.call_tool()
        # Send tool_result back to Claude for final answer
```

### Ollama (local)

Ollama exposes an OpenAI-compatible endpoint — use the exact same code as
Mode 2/3 above with:

```python
LLM_BASE  = "http://localhost:11434/v1"
LLM_KEY   = "ollama"
LLM_MODEL = "llama3.1"
```

---

## Notes

- All hosted usage requires `Authorization: Bearer <api_key>`.
- Mode 1 = call MCP tools over SSE directly (no LLM).
- Mode 2 = `GeoTempClient` wraps REST calls; optionally feed results to an LLM.
- Mode 3 = LLM decides tool calls; execute on MCP SSE session.
- Any OpenAI-compatible LLM works (Cloudflare, OpenAI, Ollama, vLLM, Together AI).
