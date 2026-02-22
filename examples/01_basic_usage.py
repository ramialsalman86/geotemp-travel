"""
Example 1: Basic Usage
======================
Simple examples showing the most common GeoTemp operations.

Requirements:
    pip install geotemp-travel
"""

import os
from geotemp_client import GeoTempClient

# Initialize client — set GEOTEMP_API_KEY env var or pass api_key directly
client = GeoTempClient(
    api_key=os.environ.get("GEOTEMP_API_KEY", "your_api_key"),
    mode="hosted",
    base_url="https://mcp-travel-data.onrender.com/api",
)

print("=" * 60)
print("GeoTemp Travel — Basic Examples")
print("=" * 60)

# Example 1: Find cheap beach cities in Europe
print("\n1. Find affordable beach cities in Europe:")
results = client.search_destinations(
    continent="Europe",
    is_coastal=True,
    max_daily_budget_usd=70,
    min_safety_score=4,
    limit=5
)

for city in results.get('destinations', []):
    print(f"  • {city.get('name')}, {city.get('country')} — ${city.get('daily_budget_usd')}/day")

# Example 2: Plan a summer trip
print("\n2. Plan a summer trip (August) with swimming and nightlife:")
trip = client.plan_trip(
    month=8,
    activities=["swimming", "nightlife"],
    max_budget_usd=100,
    continent="Europe",
    limit=5
)

for dest in trip.get('destinations', []):
    weather = dest.get('weather', {})
    print(f"  • {dest.get('city')}, {dest.get('country')}")
    print(f"    Budget: ${dest.get('daily_budget_usd')}/day, Safety: {dest.get('safety_score')}/5")
    print(f"    Weather: {weather.get('avg_temp')}°C, {weather.get('precipitation')}mm rain")

# Example 3: Find best month to visit Tokyo
print("\n3. Best months to visit Tokyo:")
best_months = client.find_best_month(
    city_name="Tokyo",
    prefer_warm=True,
    max_rain_mm=100
)

for rank in best_months.get('rankings', [])[:3]:
    print(f"  {rank.get('month')}. {rank.get('month_name')} — Score: {rank.get('score')}, Temp: {rank.get('avg_temp')}°C")

# Example 4: Compare cities
print("\n4. Compare Lisbon, Athens, and Valencia in May:")
comparison = client.compare_cities(
    city_names=["Lisbon", "Athens", "Valencia"],
    month=5
)

for city in comparison.get('comparisons', []):
    weather = city.get('weather', {})
    print(f"  • {city.get('city')}: {weather.get('avg_temp')}°C, ${city.get('daily_budget_usd')}/day, Safety: {city.get('safety_score')}/5")

# Example 5: Find cities near Barcelona
print("\n5. Cities within 400km of Barcelona:")
nearby = client.find_nearby_destinations(
    city_name="Barcelona",
    radius_km=400,
    limit=5
)

for dest in nearby.get('nearby_destinations', []):
    print(f"  • {dest.get('city')}, {dest.get('country')} — {dest.get('distance_km')}km away")

print("\n" + "=" * 60)
print("Done! Explore more at https://docs.geotemp.travel")
print("=" * 60)
