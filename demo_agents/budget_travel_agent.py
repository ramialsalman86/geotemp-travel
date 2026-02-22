"""
Demo Agent 1: Budget Travel Optimizer
======================================
AI agent that finds the best value destinations based on budget constraints.

Features:
- Optimizes for cost-effectiveness
- Compares value (activities/weather per dollar)
- Suggests budget alternatives to popular destinations
- Considers safety and quality of experience

Requirements:
    pip install geotemp-travel

Usage:
    python budget_travel_agent.py
"""

from geotemp_client import GeoTempClient
from typing import List, Dict
import json

class BudgetTravelAgent:
    def __init__(self, api_key: str = "your_api_key"):
        self.client = GeoTempClient(
            api_key=api_key,
            mode="hosted",
            base_url="https://mcp-travel-data.onrender.com/api",
        )

    def find_budget_destinations(
        self,
        month: int,
        max_budget_usd: int,
        continent: str = None,
        activities: List[str] = None,
        min_safety: int = 3
    ) -> Dict:
        """
        Find best value destinations within budget.

        Returns:
            {
                "recommendations": [...],
                "budget_analysis": {...},
                "alternatives": [...]
            }
        """
        print(f"\n💰 Searching for destinations under ${max_budget_usd}/day in month {month}...")

        # Search for destinations within budget
        results = self.client.plan_trip(
            month=month,
            max_budget_usd=max_budget_usd,
            continent=continent,
            activities=activities,
            min_safety=min_safety,
            limit=20
        )

        if results['count'] == 0:
            return {
                "recommendations": [],
                "message": f"No destinations found under ${max_budget_usd}/day. Try increasing your budget."
            }

        # Calculate value score (activities + weather quality per dollar)
        destinations = results['destinations']
        for dest in destinations:
            budget = dest['daily_budget_usd']
            if budget == 0:
                continue

            # Value = (total activity score + weather comfort) / cost
            activity_score = dest.get('total_score', 50)
            weather_comfort = self._calculate_weather_comfort(dest['weather'])

            dest['value_score'] = round((activity_score + weather_comfort) / budget, 2)
            dest['savings_vs_budget'] = max_budget_usd - budget

        # Sort by value score
        sorted_dests = sorted(destinations, key=lambda x: x.get('value_score', 0), reverse=True)

        # Get top recommendations
        top_5 = sorted_dests[:5]

        # Find budget alternatives to expensive destinations
        alternatives = self._find_budget_alternatives(top_5[0] if top_5 else None)

        return {
            "recommendations": top_5,
            "budget_analysis": {
                "max_budget": max_budget_usd,
                "cheapest": min(d['daily_budget_usd'] for d in destinations),
                "average": round(sum(d['daily_budget_usd'] for d in destinations) / len(destinations), 2),
                "best_value": top_5[0]['city'] if top_5 else None
            },
            "alternatives": alternatives,
            "total_options": results['count']
        }

    def _calculate_weather_comfort(self, weather: Dict) -> float:
        """Calculate weather comfort score (0-100)."""
        temp = weather.get('avg_temp', 20)
        rain = weather.get('precipitation', 0)
        sunshine = weather.get('sunshine', 6)

        # Ideal: 20-25°C, low rain, high sunshine
        temp_score = max(0, 100 - abs(temp - 22.5) * 4)
        rain_score = max(0, 100 - rain * 2)
        sun_score = min(100, sunshine * 10)

        return (temp_score + rain_score + sun_score) / 3

    def _find_budget_alternatives(self, reference_city: Dict) -> List[Dict]:
        """Find similar but cheaper alternatives."""
        if not reference_city:
            return []

        city_name = reference_city['city']
        similar = self.client.find_similar_cities(city_name, limit=10)

        alternatives = []
        ref_budget = reference_city['daily_budget_usd']

        for city in similar.get('similar_destinations', []):
            # Get city profile to check budget
            profile = self.client.get_city_profile(city_name=city['city'])
            city_budget = profile['city'].get('daily_budget_usd', 999)

            if city_budget < ref_budget:
                alternatives.append({
                    "city": city['city'],
                    "country": city['country'],
                    "budget": city_budget,
                    "savings": ref_budget - city_budget,
                    "similarity": city['similarity_score']
                })

        return sorted(alternatives, key=lambda x: x['savings'], reverse=True)[:3]

    def compare_budget_options(self, city_names: List[str], month: int) -> Dict:
        """Compare multiple cities to find best budget option."""
        comparison = self.client.compare_cities(city_names=city_names, month=month)

        results = []
        for city in comparison.get('comparisons', []):
            budget = city['daily_budget_usd']
            weather = city['weather']

            results.append({
                "city": city['city'],
                "budget": budget,
                "safety": city['safety_score'],
                "weather_score": self._calculate_weather_comfort(weather),
                "value_rating": self._calculate_value_rating(city)
            })

        # Sort by value
        results.sort(key=lambda x: x['value_rating'], reverse=True)

        return {
            "comparison": results,
            "best_value": results[0]['city'],
            "cheapest": min(results, key=lambda x: x['budget'])['city'],
            "recommendations": self._generate_recommendations(results)
        }

    def _calculate_value_rating(self, city: Dict) -> float:
        """Calculate overall value rating."""
        budget = city['daily_budget_usd']
        safety = city['safety_score']
        weather = self._calculate_weather_comfort(city['weather'])

        # Lower budget is better, higher safety and weather is better
        if budget == 0:
            return 0

        return ((safety * 20) + weather) / budget

    def _generate_recommendations(self, comparison_results: List[Dict]) -> str:
        """Generate natural language recommendations."""
        best = comparison_results[0]
        cheapest = min(comparison_results, key=lambda x: x['budget'])

        rec = f"🏆 Best Value: {best['city']} (${best['budget']}/day) "
        rec += f"with excellent value rating of {best['value_rating']:.2f}.\n\n"

        if best['city'] != cheapest['city']:
            rec += f"💰 Cheapest Option: {cheapest['city']} (${cheapest['budget']}/day) "
            rec += f"if budget is your top priority.\n\n"

        return rec


# ═══════════════════════════════════════════════════════════════
# Demo Usage
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("💰 Budget Travel Agent Demo")
    print("=" * 80)

    # Initialize agent
    agent = BudgetTravelAgent()

    # Demo 1: Find budget beach destinations in Europe for August
    print("\n📍 Demo 1: Budget beach destinations in Europe (August, max $70/day)")
    print("-" * 80)

    result = agent.find_budget_destinations(
        month=8,
        max_budget_usd=70,
        continent="Europe",
        activities=["swimming", "beach_holiday"],
        min_safety=3
    )

    print(f"\n✅ Found {result['total_options']} options")
    print(f"\nBudget Analysis:")
    print(f"  • Cheapest: ${result['budget_analysis']['cheapest']}/day")
    print(f"  • Average: ${result['budget_analysis']['average']}/day")
    print(f"  • Best Value: {result['budget_analysis']['best_value']}")

    print(f"\n🎯 Top 5 Recommendations (by value):")
    for i, dest in enumerate(result['recommendations'], 1):
        print(f"\n  {i}. {dest['city']}, {dest['country']}")
        print(f"     Budget: ${dest['daily_budget_usd']}/day (save ${dest['savings_vs_budget']})")
        print(f"     Value Score: {dest['value_score']}")
        print(f"     Safety: {dest['safety_score']}/5")
        print(f"     Weather: {dest['weather']['avg_temp']}°C, {dest['weather']['precipitation']}mm rain")

    if result.get('alternatives'):
        print(f"\n💡 Budget Alternatives to {result['recommendations'][0]['city']}:")
        for alt in result['alternatives']:
            print(f"  • {alt['city']}, {alt['country']} — ${alt['budget']}/day (save ${alt['savings']})")

    # Demo 2: Compare budget options
    print("\n\n📍 Demo 2: Compare Athens, Lisbon, and Sofia")
    print("-" * 80)

    comparison = agent.compare_budget_options(
        city_names=["Athens", "Lisbon", "Sofia"],
        month=5
    )

    print(f"\n{comparison['recommendations']}")

    print("Detailed Comparison:")
    for city in comparison['comparison']:
        print(f"\n  {city['city']}:")
        print(f"    Budget: ${city['budget']}/day")
        print(f"    Safety: {city['safety']}/5")
        print(f"    Weather Score: {city['weather_score']:.1f}/100")
        print(f"    Value Rating: {city['value_rating']:.2f}")

    print("\n" + "=" * 80)
    print("🎉 Budget Travel Agent Demo Complete!")
    print("=" * 80)
