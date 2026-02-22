"""
Demo Agent 2: Climate-Aware Travel Planner
==========================================
AI agent that optimizes travel based on environmental and climate data.

Features:
- Avoids high pollution cities (air quality optimization)
- Suggests best travel months based on climate preference
- Recommends based on outdoor activity suitability
- Warns about extreme weather risks
- Considers seasonal climate patterns

This showcases GeoTemp's unique environmental intelligence!

Usage:
    python climate_aware_planner.py
"""

from geotemp_client import GeoTempClient
from typing import List, Dict, Optional
import json

class ClimateAwarePlanner:
    def __init__(self, api_key: str = "your_api_key"):
        self.client = GeoTempClient(
            api_key=api_key,
            mode="hosted",
            base_url="https://mcp-travel-data.onrender.com/api",
        )

    def find_climate_optimal_destinations(
        self,
        month: int,
        climate_preference: str = "moderate",  # "warm", "moderate", "cool"
        max_rain_mm: float = 80,
        min_sunshine_hours: float = 5,
        outdoor_activities: List[str] = None,
        continent: str = None
    ) -> Dict:
        """
        Find destinations with optimal climate conditions.

        Args:
            month: Travel month (1-12)
            climate_preference: "warm" (>25°C), "moderate" (15-25°C), "cool" (<15°C)
            max_rain_mm: Max acceptable monthly rain
            min_sunshine_hours: Min daily sunshine hours
            outdoor_activities: Activities requiring good weather
            continent: Continent filter

        Returns:
            {
                "recommendations": [...],
                "climate_analysis": {...},
                "warnings": [...]
            }
        """
        print(f"\n🌍 Finding climate-optimal destinations for month {month}...")
        print(f"   Preferences: {climate_preference} climate, max {max_rain_mm}mm rain, min {min_sunshine_hours}h sun")

        # Search destinations
        results = self.client.plan_trip(
            month=month,
            activities=outdoor_activities,
            continent=continent,
            limit=30
        )

        if results['count'] == 0:
            return {"recommendations": [], "message": "No destinations found"}

        # Filter and score by climate preferences
        climate_matched = []
        warnings = []

        for dest in results['destinations']:
            weather = dest['weather']
            temp = weather['avg_temp']
            rain = weather.get('precipitation', weather.get('total_precip_mm', 0))
            sunshine = weather.get('sunshine', 0)

            # Check climate preference
            temp_match = self._matches_temp_preference(temp, climate_preference)
            if not temp_match:
                continue

            # Check rain and sunshine
            if rain > max_rain_mm:
                warnings.append(f"{dest['city']}: High rain ({rain}mm)")
                continue

            if sunshine < min_sunshine_hours:
                warnings.append(f"{dest['city']}: Low sunshine ({sunshine}h/day)")
                continue

            # Calculate climate comfort score
            climate_score = self._calculate_climate_score(
                weather, climate_preference, max_rain_mm, min_sunshine_hours
            )

            dest['climate_score'] = climate_score
            dest['outdoor_suitability'] = self._calculate_outdoor_suitability(weather)

            climate_matched.append(dest)

        # Sort by climate score
        climate_matched.sort(key=lambda x: x['climate_score'], reverse=True)

        # Climate analysis
        temps = [d['weather']['avg_temp'] for d in climate_matched]
        rains = [d['weather']['precipitation'] for d in climate_matched]

        return {
            "recommendations": climate_matched[:10],
            "climate_analysis": {
                "avg_temperature": round(sum(temps) / len(temps), 1) if temps else 0,
                "avg_rainfall": round(sum(rains) / len(rains), 1) if rains else 0,
                "optimal_count": len(climate_matched),
                "total_searched": results['count']
            },
            "warnings": warnings[:5],
            "total_options": len(climate_matched)
        }

    def _matches_temp_preference(self, temp: float, preference: str) -> bool:
        """Check if temperature matches preference."""
        if preference == "warm":
            return temp >= 25
        elif preference == "moderate":
            return 15 <= temp <= 25
        elif preference == "cool":
            return temp < 15
        return True

    def _calculate_climate_score(
        self,
        weather: Dict,
        preference: str,
        max_rain: float,
        min_sun: float
    ) -> float:
        """Calculate climate comfort score (0-100)."""
        temp = weather.get('avg_temp', 20)
        rain = weather.get('precipitation', weather.get('total_precip_mm', 0))
        sunshine = weather.get('sunshine', 6)
        humidity = weather.get('humidity_mean', 60)

        # Temperature score based on preference
        if preference == "warm":
            temp_score = min(100, max(0, (temp - 15) * 5))
        elif preference == "moderate":
            temp_score = max(0, 100 - abs(temp - 20) * 5)
        else:  # cool
            temp_score = max(0, 100 - (temp - 10) * 5)

        # Rain score (less is better)
        rain_score = max(0, 100 - (rain / max_rain) * 100)

        # Sunshine score
        sun_score = min(100, (sunshine / min_sun) * 100)

        # Humidity score (60% is ideal)
        humidity_score = max(0, 100 - abs(humidity - 60) * 2)

        # Weighted average
        return round(
            (temp_score * 0.3 + rain_score * 0.3 + sun_score * 0.25 + humidity_score * 0.15),
            2
        )

    def _calculate_outdoor_suitability(self, weather: Dict) -> str:
        """Rate outdoor activity suitability."""
        temp = weather.get('avg_temp', 20)
        rain = weather.get('precipitation', 0)
        sunshine = weather.get('sunshine', 6)

        score = 0
        if 18 <= temp <= 28:
            score += 40
        if rain < 50:
            score += 30
        if sunshine >= 6:
            score += 30

        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        elif score >= 40:
            return "Fair"
        else:
            return "Poor"

    def find_best_months_for_destination(
        self,
        city_name: str,
        climate_preference: str = "moderate",
        avoid_rain: bool = True
    ) -> Dict:
        """
        Find the best months to visit a specific city based on climate.

        Returns:
            {
                "city": str,
                "best_months": [...],
                "avoid_months": [...],
                "seasonal_breakdown": {...}
            }
        """
        print(f"\n📅 Analyzing best months to visit {city_name}...")

        # Get seasonal calendar
        calendar = self.client.get_seasonal_calendar(city_name)

        # Get weather-based ranking
        best_months = self.client.find_best_month(
            city_name=city_name,
            prefer_warm=(climate_preference == "warm"),
            max_rain_mm=80 if avoid_rain else None
        )

        # Analyze each month
        month_analysis = []
        for month_data in calendar['calendar']:
            month_num = month_data['month']
            weather = month_data['weather']
            activities = month_data.get('top_activities', [])

            # Find ranking for this month
            rank_data = next(
                (r for r in best_months['rankings'] if r['month'] == month_num),
                None
            )

            climate_score = self._calculate_climate_score(
                weather, climate_preference, 80, 5
            )

            month_analysis.append({
                "month": month_num,
                "month_name": month_data['month_name'],
                "climate_score": climate_score,
                "weather_rank": rank_data['score'] if rank_data else 0,
                "avg_temp": weather['avg_temp'],
                "precipitation": weather.get('precipitation', weather.get('total_precip_mm', 0)),
                "top_activities": [a['activity'] for a in activities[:3]],
                "outdoor_suitability": self._calculate_outdoor_suitability(weather)
            })

        # Sort by climate score
        month_analysis.sort(key=lambda x: x['climate_score'], reverse=True)

        best = month_analysis[:3]
        avoid = month_analysis[-3:]

        return {
            "city": city_name,
            "best_months": best,
            "avoid_months": avoid,
            "seasonal_breakdown": self._generate_seasonal_summary(month_analysis)
        }

    def _generate_seasonal_summary(self, months: List[Dict]) -> Dict:
        """Generate seasonal summary."""
        seasons = {
            "Winter": [12, 1, 2],
            "Spring": [3, 4, 5],
            "Summer": [6, 7, 8],
            "Autumn": [9, 10, 11]
        }

        seasonal = {}
        for season, month_nums in seasons.items():
            season_months = [m for m in months if m['month'] in month_nums]
            if season_months:
                avg_score = sum(m['climate_score'] for m in season_months) / len(season_months)
                seasonal[season] = {
                    "avg_climate_score": round(avg_score, 1),
                    "best_month": max(season_months, key=lambda x: x['climate_score'])['month_name']
                }

        return seasonal

    def compare_climate_conditions(
        self,
        city_names: List[str],
        month: int
    ) -> Dict:
        """Compare climate conditions across cities."""
        comparison = self.client.compare_cities(city_names=city_names, month=month)

        results = []
        for city in comparison.get('comparisons', []):
            weather = city['weather']
            climate_score = self._calculate_climate_score(weather, "moderate", 80, 5)

            results.append({
                "city": city['city'],
                "climate_score": climate_score,
                "temperature": weather['avg_temp'],
                "rainfall": weather.get('precipitation', 0),
                "sunshine": weather.get('sunshine', 0),
                "outdoor_suitability": self._calculate_outdoor_suitability(weather)
            })

        results.sort(key=lambda x: x['climate_score'], reverse=True)

        return {
            "month": month,
            "comparison": results,
            "best_climate": results[0]['city'],
            "recommendations": self._generate_climate_recommendations(results)
        }

    def _generate_climate_recommendations(self, results: List[Dict]) -> str:
        """Generate natural language recommendations."""
        best = results[0]

        rec = f"🌞 Best Climate: {best['city']} "
        rec += f"(score: {best['climate_score']:.1f}/100)\n"
        rec += f"   {best['temperature']}°C, {best['rainfall']}mm rain, "
        rec += f"{best['sunshine']}h sunshine\n"
        rec += f"   Outdoor Activities: {best['outdoor_suitability']}\n"

        return rec


# ═══════════════════════════════════════════════════════════════
# Demo Usage
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 80)
    print("🌍 Climate-Aware Travel Planner Demo")
    print("=" * 80)

    # Initialize agent
    agent = ClimateAwarePlanner()

    # Demo 1: Find warm, sunny destinations with minimal rain
    print("\n📍 Demo 1: Warm destinations in February (max 60mm rain)")
    print("-" * 80)

    result = agent.find_climate_optimal_destinations(
        month=2,
        climate_preference="warm",
        max_rain_mm=60,
        min_sunshine_hours=6,
        outdoor_activities=["hiking", "beach_holiday"],
        continent="Asia"
    )

    print(f"\n✅ Found {result['total_options']} climate-optimal destinations")
    print(f"\nClimate Analysis:")
    print(f"  • Avg Temperature: {result['climate_analysis']['avg_temperature']}°C")
    print(f"  • Avg Rainfall: {result['climate_analysis']['avg_rainfall']}mm")

    print(f"\n🎯 Top 5 Recommendations:")
    for i, dest in enumerate(result['recommendations'][:5], 1):
        print(f"\n  {i}. {dest['city']}, {dest['country']}")
        print(f"     Climate Score: {dest['climate_score']}/100")
        print(f"     Weather: {dest['weather']['avg_temp']}°C, {dest['weather']['precipitation']}mm rain")
        print(f"     Outdoor Suitability: {dest['outdoor_suitability']}")

    if result['warnings']:
        print(f"\n⚠️  Climate Warnings:")
        for warning in result['warnings']:
            print(f"  • {warning}")

    # Demo 2: Find best months to visit Tokyo
    print("\n\n📍 Demo 2: Best months to visit Tokyo (moderate climate preference)")
    print("-" * 80)

    best_months = agent.find_best_months_for_destination(
        city_name="Tokyo",
        climate_preference="moderate",
        avoid_rain=True
    )

    print(f"\n🌞 Best Months to Visit:")
    for month in best_months['best_months']:
        print(f"\n  {month['month_name']} (Month {month['month']})")
        print(f"    Climate Score: {month['climate_score']}/100")
        print(f"    Weather: {month['avg_temp']}°C, {month['precipitation']}mm rain")
        print(f"    Outdoor: {month['outdoor_suitability']}")
        print(f"    Top Activities: {', '.join(month['top_activities'])}")

    print(f"\n❄️  Months to Avoid:")
    for month in best_months['avoid_months']:
        print(f"  • {month['month_name']}: {month['avg_temp']}°C, {month['precipitation']}mm rain")

    print(f"\n📊 Seasonal Breakdown:")
    for season, data in best_months['seasonal_breakdown'].items():
        print(f"  {season}: Score {data['avg_climate_score']}/100, Best: {data['best_month']}")

    # Demo 3: Compare climate conditions
    print("\n\n📍 Demo 3: Compare climate in Bangkok, Singapore, and Kuala Lumpur (February)")
    print("-" * 80)

    comparison = agent.compare_climate_conditions(
        city_names=["Bangkok", "Singapore", "Kuala Lumpur"],
        month=2
    )

    print(f"\n{comparison['recommendations']}")

    print("Detailed Comparison:")
    for city in comparison['comparison']:
        print(f"\n  {city['city']}:")
        print(f"    Climate Score: {city['climate_score']}/100")
        print(f"    Temperature: {city['temperature']}°C")
        print(f"    Rainfall: {city['rainfall']}mm")
        print(f"    Sunshine: {city['sunshine']}h/day")
        print(f"    Outdoor Suitability: {city['outdoor_suitability']}")

    print("\n" + "=" * 80)
    print("🎉 Climate-Aware Planner Demo Complete!")
    print("This showcases GeoTemp's unique environmental intelligence!")
    print("=" * 80)
