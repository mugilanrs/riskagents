from fastapi import FastAPI
from models import BuildingRequest
from services.geocoding import get_coordinates
from services.vulnerability import calculate_vulnerability

from agents.earthquake_agent import EarthquakeAgent
from agents.flood_agent import FloodAgent
from agents.snowfall_agent import SnowfallAgent
from agents.heavy_rain_agent import HeavyRainAgent
from agents.storm_agent import HeavyRainAgent


# Create FastAPI app FIRST
app = FastAPI(title="US Risk Engine")


# Initialize agents
earthquake_agent = EarthquakeAgent()
flood_agent = FloodAgent()
snow_agent = SnowfallAgent()
rain_agent = HeavyRainAgent()
storm_agent = HeavyRainAgent()


@app.post("/analyze")
def analyze_building(request: BuildingRequest):

    location = get_coordinates(
        request.street,
        request.city,
        request.state,
        request.zip
    )

    vulnerability_score = calculate_vulnerability(
        request.building_type,
        request.floors,
        request.square_footage
    )

    agents = [
        earthquake_agent,
        flood_agent,
        snow_agent,
        rain_agent,
        storm_agent
    ]

    results = []

    for agent in agents:
        output = agent.analyze(
            location.latitude,
            location.longitude,
            request.state
        )

        # Apply vulnerability multiplier
        output.latest_data["average_impact"] = round(
            output.latest_data["average_impact"] * vulnerability_score,
            2
        )

        results.append(output)

    return {"agents": results}