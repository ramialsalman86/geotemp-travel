"""
Demo Agent 3: Multi-City Trip Optimizer
=======================================
AI agent that plans optimal multi-city itineraries.

Features:
- Finds geographically logical routes (nearby cities)
- Optimizes by travel time/distance
- Balances variety (different experiences)
- Considers weather patterns across route
- Budget-aware route planning

Usage:
    python multi_city_optimizer.py
"""

from geotemp_client import GeoTempClient
from typing import List, Dict, Optional
import json
import math

class MultiCityOptimizer:
    def __init__(self, api_key: str = "your_api_key"):
        self.client = GeoTempClient(
            api_key=api_key,
            mode="hosted",
            base_url="https://mcp-travel-data.onrender.com/api",
        )

    def plan_multi_city_route(
        self,
        start_city: str,
        month: int,
        num_destinations: int = 3,
        max_radius_km: int = 800,
        total_budget_usd: Optional[int] = None,
        activities: List[str] = None,
        prioritize: str = "variety"  # "variety", "proximity", "budget"
    ) -> Dict:
        """
        Plan an optimal multi-city route.

        Args:
            start_city: Starting city
            month: Travel month
            num_destinations: Number of cities to visit (2-5)
            max_radius_km: Max distance from start city
            total_budget_usd: Total budget for entire trip
            activities: Desired activities
            prioritize: Optimization strategy

        Returns:
            {
                "route": [...],
                "total_distance_km": N,
                "total_budget_estimate": N,
                "route_analysis": {...}
            }
        """
        print(f"\n🗺️  Planning {num_destinations}-city route from {start_city}...")
        print(f"   Month: {month}, Max radius: {max_radius_km}km")

        # Get nearby destinations
        nearby = self.client.find_nearby_destinations(
            city_name=start_city,
            radius_km=max_radius_km,
            limit=30
        )

        if not nearby.get('nearby_destinations'):
            return {"error": f"No destinations found within {max_radius_km}km of {start_city}"}

        # Filter by budget if specified
        candidates = [
            c for c in nearby['nearby_destinations']
            if (c.get('city') or '').strip().lower() != start_city.strip().lower()
        ]
        if total_budget_usd:
            daily_budget_limit = total_budget_usd / (num_destinations * 3)  # Assume 3 days per city
            candidates = [c for c in candidates if c.get('daily_budget_usd', 999) <= daily_budget_limit]

        if len(candidates) < num_destinations - 1:
            return {"error": f"Not enough destinations within budget and radius"}

        # Get weather data for each candidate
        for candidate in candidates:
            weather = self.client.get_weather(
                city_name=candidate['city'],
                month=month
            )
            candidate['weather'] = weather['weather'][0] if weather.get('weather') else {}

        # Select optimal route
        if prioritize == "variety":
            route = self._optimize_for_variety(candidates, num_destinations - 1, activities)
        elif prioritize == "proximity":
            route = self._optimize_for_proximity(candidates, num_destinations - 1)
        else:  # budget
            route = self._optimize_for_budget(candidates, num_destinations - 1)

        # Build final route starting from start_city
        start_profile = self.client.get_city_profile(city_name=start_city)
        start_weather = self.client.get_weather(city_name=start_city, month=month)

        full_route = [{
            "order": 1,
            "city": start_city,
            "country": start_profile['city']['country'],
            "daily_budget_usd": start_profile['city']['daily_budget_usd'],
            "safety_score": start_profile['city']['safety_score'],
            "is_coastal": start_profile['city'].get('is_coastal', False),
            "weather": start_weather['weather'][0] if start_weather.get('weather') else {},
            "distance_from_previous": 0,
            "recommended_days": 3
        }]

        cumulative_distance = 0
        for i, city_data in enumerate(route, start=2):
            cumulative_distance += city_data['distance_km']
            full_route.append({
                "order": i,
                "city": city_data['city'],
                "country": city_data['country'],
                "daily_budget_usd": city_data.get('daily_budget_usd', 0),
                "safety_score": city_data.get('safety_score', 3),
                "is_coastal": city_data.get('is_coastal', False),
                "weather": city_data.get('weather', {}),
                "distance_from_previous": city_data['distance_km'],
                "cumulative_distance": cumulative_distance,
                "recommended_days": self._recommend_stay_days(city_data)
            })

        # Calculate totals
        total_days = sum(stop['recommended_days'] for stop in full_route)
        total_budget = sum(
            stop['daily_budget_usd'] * stop['recommended_days']
            for stop in full_route
        )

        return {
            "route": full_route,
            "total_cities": len(full_route),
            "total_distance_km": cumulative_distance,
            "total_days": total_days,
            "total_budget_estimate": round(total_budget, 2),
            "avg_daily_budget": round(total_budget / total_days, 2) if total_days > 0 else 0,
            "route_analysis": self._analyze_route(full_route),
            "travel_tips": self._generate_travel_tips(full_route)
        }

    def _optimize_for_variety(
        self,
        candidates: List[Dict],
        count: int,
        activities: List[str] = None
    ) -> List[Dict]:
        """Select cities with maximum variety."""
        # Score by variety: different climates, budgets, coastal vs inland
        selected = []
        remaining = candidates.copy()

        for _ in range(count):
            if not remaining:
                break

            best_score = -1
            best_city = None

            for candidate in remaining:
                variety_score = self._calculate_variety_score(candidate, selected)
                if variety_score > best_score:
                    best_score = variety_score
                    best_city = candidate

            if best_city:
                selected.append(best_city)
                remaining.remove(best_city)

        return selected

    def _calculate_variety_score(self, candidate: Dict, selected: List[Dict]) -> float:
        """Calculate how different a candidate is from selected cities."""
        if not selected:
            return 100

        score = 0

        # Different budget levels
        candidate_budget = candidate.get('daily_budget_usd', 50)
        budget_diffs = [abs(candidate_budget - s.get('daily_budget_usd', 50)) for s in selected]
        score += min(budget_diffs) * 2

        # Different distances (avoid too close)
        min_distance = candidate.get('distance_km', 100)
        if min_distance > 200:
            score += 30
        elif min_distance > 100:
            score += 15

        # Different coastal status
        is_coastal = candidate.get('is_coastal', False)
        if is_coastal != selected[0].get('is_coastal', False):
            score += 20

        return score

    def _optimize_for_proximity(self, candidates: List[Dict], count: int) -> List[Dict]:
        """Select closest cities in order."""
        return sorted(candidates, key=lambda x: x.get('distance_km', 999))[:count]

    def _optimize_for_budget(self, candidates: List[Dict], count: int) -> List[Dict]:
        """Select cheapest cities."""
        return sorted(candidates, key=lambda x: x.get('daily_budget_usd', 999))[:count]

    def _recommend_stay_days(self, city_data: Dict) -> int:
        """Recommend how many days to stay in a city."""
        # Base on activity count and city importance
        activity_count = city_data.get('activity_count', 10)

        if activity_count >= 20:
            return 4
        elif activity_count >= 15:
            return 3
        else:
            return 2

    def _analyze_route(self, route: List[Dict]) -> Dict:
        """Analyze the route characteristics."""
        budgets = [stop['daily_budget_usd'] for stop in route]
        temps = [stop['weather'].get('avg_temp', 20) for stop in route if stop.get('weather')]
        safety_scores = [stop['safety_score'] for stop in route]

        return {
            "budget_range": f"${min(budgets)}-${max(budgets)}/day",
            "avg_budget": round(sum(budgets) / len(budgets), 2),
            "temperature_range": f"{min(temps):.1f}-{max(temps):.1f}°C" if temps else "N/A",
            "avg_safety": round(sum(safety_scores) / len(safety_scores), 1),
            "coastal_cities": sum(1 for stop in route if stop.get('is_coastal', False)),
            "inland_cities": sum(1 for stop in route if not stop.get('is_coastal', False))
        }

    def _generate_travel_tips(self, route: List[Dict]) -> List[str]:
        """Generate practical travel tips for the route."""
        tips = []

        # Distance tip
        total_distance = route[-1].get('cumulative_distance', 0)
        if total_distance > 1500:
            tips.append(f"⚠️  Long distances ({total_distance}km total) — consider flights between cities")
        elif total_distance < 500:
            tips.append(f"✅ Compact route ({total_distance}km) — perfect for road trip or train travel")

        # Budget tip
        budgets = [stop['daily_budget_usd'] for stop in route]
        if max(budgets) - min(budgets) > 40:
            tips.append(f"💰 Budget varies significantly (${min(budgets)}-${max(budgets)}/day) — start with cheaper cities")

        # Weather tip
        temps = [stop['weather'].get('avg_temp', 20) for stop in route if stop.get('weather')]
        if temps and max(temps) - min(temps) > 10:
            tips.append(f"🌡️  Temperature varies ({min(temps):.0f}-{max(temps):.0f}°C) — pack layers")

        # Safety tip
        min_safety = min(stop['safety_score'] for stop in route)
        if min_safety < 3:
            tips.append(f"⚠️  Some cities have lower safety scores — research local safety guidelines")

        return tips

    def optimize_existing_route(
        self,
        city_names: List[str],
        month: int
    ) -> Dict:
        """Optimize an existing list of cities into best order."""
        print(f"\n🔄 Optimizing route order for {len(city_names)} cities...")

        # Get data for all cities
        city_data = []
        for city_name in city_names:
            profile = self.client.get_city_profile(city_name=city_name)
            weather = self.client.get_weather(city_name=city_name, month=month)

            city_data.append({
                "city": city_name,
                "country": profile['city']['country'],
                "latitude": profile['city']['latitude'],
                "longitude": profile['city']['longitude'],
                "daily_budget_usd": profile['city']['daily_budget_usd'],
                "safety_score": profile['city']['safety_score'],
                "weather": weather['weather'][0] if weather.get('weather') else {}
            })

        # Find optimal order (nearest neighbor algorithm)
        optimized = [city_data[0]]  # Start with first city
        remaining = city_data[1:]

        while remaining:
            last_city = optimized[-1]
            # Find nearest city
            nearest = min(
                remaining,
                key=lambda c: self._calculate_distance(
                    last_city['latitude'], last_city['longitude'],
                    c['latitude'], c['longitude']
                )
            )
            optimized.append(nearest)
            remaining.remove(nearest)

        # Calculate distances
        for i in range(1, len(optimized)):
            prev = optimized[i - 1]
            curr = optimized[i]
            curr['distance_from_previous'] = self._calculate_distance(
                prev['latitude'], prev['longitude'],
                curr['latitude'], curr['longitude']
            )

        optimized[0]['distance_from_previous'] = 0

        total_distance = sum(c.get('distance_from_previous', 0) for c in optimized)

        return {
            "original_order": city_names,
            "optimized_route": [c['city'] for c in optimized],
            "total_distance_km": round(total_distance, 2),
            "cities_data": optimized
        }

    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate distance between two coordinates (Haversine formula)."""
        R = 6371  # Earth radius in km

        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        delta_lat = math.radians(lat2 - lat1)
        delta_lon = math.radians(lon2 - lon1)

        a = (math.sin(delta_lat / 2) ** 2 +
             math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(delta_lon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return R * c


# ═══════════════════════════════════════════════════════════════
# Demo Usage
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("🗺️  Multi-City Trip Optimizer Demo")
    print("=" * 80)

    # Initialize agent
    agent = MultiCityOptimizer()

    # Demo 1: Plan route from Barcelona
    print("\n📍 Demo 1: Plan 4-city Mediterranean route from Barcelona (July)")
    print("-" * 80)

    route = agent.plan_multi_city_route(
        start_city="Barcelona",
        month=7,
        num_destinations=4,
        max_radius_km=800,
        prioritize="variety"
    )

    print(f"\n✅ Optimized {route['total_cities']}-city route:")
    print(f"   Total Distance: {route['total_distance_km']}km")
    print(f"   Total Days: {route['total_days']}")
    print(f"   Total Budget: ${route['total_budget_estimate']}")
    print(f"   Avg Daily Cost: ${route['avg_daily_budget']}/day")

    print(f"\n🛣️  Route Itinerary:")
    for stop in route['route']:
        print(f"\n  Stop {stop['order']}: {stop['city']}, {stop['country']}")
        print(f"     Stay: {stop['recommended_days']} days (${stop['daily_budget_usd']}/day)")
        if stop['distance_from_previous'] > 0:
            print(f"     Distance from previous: {stop['distance_from_previous']}km")
        weather = stop.get('weather', {})
        if weather:
            print(f"     Weather: {weather.get('avg_temp', weather.get('temperature_mean', 'N/A'))}°C, {weather.get('precipitation', weather.get('precipitation_mm', 'N/A'))}mm rain")
        print(f"     Safety: {stop['safety_score']}/5")

    print(f"\n📊 Route Analysis:")
    for key, value in route['route_analysis'].items():
        print(f"  • {key.replace('_', ' ').title()}: {value}")

    if route.get('travel_tips'):
        print(f"\n💡 Travel Tips:")
        for tip in route['travel_tips']:
            print(f"  {tip}")

    # Demo 2: Optimize existing route
    print("\n\n📍 Demo 2: Optimize existing route (Paris → Amsterdam → Berlin → Prague)")
    print("-" * 80)

    optimized = agent.optimize_existing_route(
        city_names=["Paris", "Amsterdam", "Berlin", "Prague"],
        month=5
    )

    print(f"\nOriginal Order: {' → '.join(optimized['original_order'])}")
    print(f"Optimized Order: {' → '.join(optimized['optimized_route'])}")
    print(f"Total Distance: {optimized['total_distance_km']}km")

    print(f"\n🛣️  Optimized Route Details:")
    for city in optimized['cities_data']:
        print(f"\n  {city['city']}, {city['country']}")
        if city.get('distance_from_previous', 0) > 0:
            print(f"    Distance: {city['distance_from_previous']:.0f}km from previous")
        print(f"    Budget: ${city['daily_budget_usd']}/day")
        print(f"    Weather: {city['weather'].get('avg_temp', city['weather'].get('temperature_mean', 'N/A'))}°C")

    print("\n" + "=" * 80)
    print("🎉 Multi-City Optimizer Demo Complete!")
    print("=" * 80)
