import requests
from datetime import datetime, timedelta
import math
from agents.base_agent import BaseAgent
from models import AgentOutput

print("EARTHQUAKE AGENT FILE LOADED")
class EarthquakeAgent(BaseAgent):

    def __init__(self):
        self.agent_name = "EarthquakeAgent"

    def analyze(self, latitude: float, longitude: float, state=None):

        latest_data = self._get_latest_incidents(latitude, longitude)
        historical_trend = self._get_historical_trend(latitude, longitude)

        return AgentOutput(
            agent_name=self.agent_name,
            latest_data=latest_data,
            historical_trend=historical_trend
        )

    def _get_latest_incidents(self, lat, lon):

        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=30)

        url = "https://earthquake.usgs.gov/fdsnws/event/1/query"

        params = {
            "format": "geojson",
            "starttime": start_date.strftime("%Y-%m-%d"),
            "endtime": end_date.strftime("%Y-%m-%d"),
            "latitude": lat,
            "longitude": lon,
            "maxradiuskm": 200
        }

        response = requests.get(url, params=params)
        data = response.json()

        incidents = data.get("features", [])
        number_of_incidents = len(incidents)

        if number_of_incidents == 0:
            return {
                "number_of_incidents": 0,
                "average_impact": 0,
                "distance_score": 0
            }

        magnitudes = []
        distance_scores = []

        for event in incidents:

            mag = event["properties"]["mag"] or 0
            magnitudes.append(min(mag, 5))  # cap to 5

            event_lat = event["geometry"]["coordinates"][1]
            event_lon = event["geometry"]["coordinates"][0]

            distance = self._calculate_distance(lat, lon, event_lat, event_lon)

            distance_score = self._distance_to_score(distance)
            distance_scores.append(distance_score)

        average_impact = round(sum(magnitudes) / number_of_incidents, 2)
        avg_distance_score = round(sum(distance_scores) / number_of_incidents, 2)

        return {
            "number_of_incidents": number_of_incidents,
            "average_impact": average_impact,
            "distance_score": avg_distance_score
        }

    def _get_historical_trend(self, lat, lon):

        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=730)

        url = "https://earthquake.usgs.gov/fdsnws/event/1/query"

        params = {
            "format": "geojson",
            "starttime": start_date.strftime("%Y-%m-%d"),
            "endtime": end_date.strftime("%Y-%m-%d"),
            "latitude": lat,
            "longitude": lon,
            "maxradiuskm": 10
        }

        response = requests.get(url, params=params)
        data = response.json()

        incidents = data.get("features", [])

        if len(incidents) > 50:
            return "Frequent earthquake activity"
        elif len(incidents) > 10:
            return "Moderate earthquake activity"
        else:
            return "Low earthquake activity"

    def _calculate_distance(self, lat1, lon1, lat2, lon2):

        R = 6371  # km
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)

        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat1)) *
             math.cos(math.radians(lat2)) *
             math.sin(dlon / 2) ** 2)

        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

        return R * c

    def _distance_to_score(self, distance_km):

        if distance_km < 20:
            return 5
        elif distance_km < 50:
            return 4
        elif distance_km < 100:
            return 3
        elif distance_km < 150:
            return 2
        else:
            return 1