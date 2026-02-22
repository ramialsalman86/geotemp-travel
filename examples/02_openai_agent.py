"""
Example 2: OpenAI Agent with GeoTemp
====================================
Build an AI travel agent using OpenAI's function calling with GeoTemp tools.

Requirements:
    pip install openai geotemp-travel

Set environment variables:
    GEOTEMP_API_KEY=gt_live_xxxxx
    OPENAI_API_KEY=sk-xxxxx
"""

import json
import os
from openai import OpenAI
from geotemp_client import GeoTempClient

# Initialize clients
openai_client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY", "your_openai_key"))
geotemp = GeoTempClient(
    api_key=os.environ.get("GEOTEMP_API_KEY", "your_geotemp_key"),
    mode="hosted",
    base_url="https://mcp-travel-data.onrender.com/api",
)

# Define GeoTemp tools for OpenAI
tools = [
    {
        "type": "function",
        "function": {
            "name": "plan_trip",
            "description": "Find travel destinations by month, activities, budget, and region. Returns cities with weather data and activity scores.",
            "parameters": {
                "type": "object",
                "properties": {
                    "month": {
                        "type": "integer",
                        "description": "Travel month (1=Jan, 12=Dec)",
                        "minimum": 1,
                        "maximum": 12
                    },
                    "activities": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Desired activities: swimming, skiing, nightlife, cultural_sightseeing, etc."
                    },
                    "max_budget_usd": {
                        "type": "integer",
                        "description": "Maximum daily budget in USD"
                    },
                    "continent": {
                        "type": "string",
                        "enum": ["Europe", "Asia", "North America", "South America", "Africa", "Oceania", "Middle East"]
                    }
                },
                "required": ["month"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_profile",
            "description": "Get detailed information about a specific city including climate, budget, safety, activities, and features.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city_name": {
                        "type": "string",
                        "description": "Name of the city (e.g., 'Barcelona', 'Tokyo')"
                    }
                },
                "required": ["city_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_cities",
            "description": "Compare 2-5 cities side by side for weather, budget, safety, and activities.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city_names": {
                        "type": "array",
                        "items": {"type": "string"},
                        "minItems": 2,
                        "maxItems": 5,
                        "description": "2-5 city names to compare"
                    },
                    "month": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 12,
                        "description": "Month to compare weather (1-12)"
                    }
                },
                "required": ["city_names"]
            }
        }
    }
]

def execute_tool(tool_name: str, arguments: dict):
    """Execute a GeoTemp tool based on OpenAI function call."""
    if tool_name == "plan_trip":
        return geotemp.plan_trip(**arguments)
    elif tool_name == "get_city_profile":
        return geotemp.get_city_profile(**arguments)
    elif tool_name == "compare_cities":
        return geotemp.compare_cities(**arguments)
    else:
        return {"error": f"Unknown tool: {tool_name}"}

def chat(user_message: str):
    """Send a message to the AI agent and handle tool calls."""
    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful travel assistant with access to climate, weather, and travel data "
                "for 384 cities worldwide. You can help users find destinations based on their "
                "preferences, budget, desired activities, and travel dates. Always provide specific "
                "recommendations with reasoning based on the data."
            )
        },
        {
            "role": "user",
            "content": user_message
        }
    ]

    print(f"\n🤖 User: {user_message}\n")

    # First API call
    response = openai_client.chat.completions.create(
        model="gpt-4",
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    # If the model wants to call tools
    if tool_calls:
        messages.append(response_message)  # Add assistant response to messages

        # Execute each tool call
        for tool_call in tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"🔧 Calling {function_name} with {function_args}...")

            # Call GeoTemp
            function_response = execute_tool(function_name, function_args)

            # Add tool response to messages
            messages.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": function_name,
                "content": json.dumps(function_response)
            })

        # Second API call to get final response
        second_response = openai_client.chat.completions.create(
            model="gpt-4",
            messages=messages
        )

        final_answer = second_response.choices[0].message.content
        print(f"\n✨ Assistant:\n{final_answer}\n")
        return final_answer

    else:
        # No tool calls, just return the response
        print(f"\n✨ Assistant:\n{response_message.content}\n")
        return response_message.content


# ═══════════════════════════════════════════════════════════════
# Example Conversations
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 70)
    print("GeoTemp Travel Agent (OpenAI + Function Calling)")
    print("=" * 70)

    # Example 1: Budget beach destination
    chat("I want to go to a beach in Europe in August, somewhere affordable with good nightlife, under $80/day")

    # Example 2: Compare cities
    chat("Compare Barcelona, Athens, and Lisbon for May. Which has the best weather?")

    # Example 3: Activity-based planning
    chat("I love diving and want to go somewhere warm in February. What do you suggest?")

    print("=" * 70)
    print("Done! Modify the user messages above to test your own queries.")
    print("=" * 70)
