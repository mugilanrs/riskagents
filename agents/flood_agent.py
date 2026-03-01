import requests
from datetime import datetime, timedelta
from agents.base_agent import BaseAgent
from models import AgentOutput


class FloodAgent(BaseAgent):

    def __init__(self):
        self.agent_name = "FloodAgent"
        self.incident_type = "Flood"
        self.base_url = "https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries"

    def analyze(self, lat, lon, state=None):

        latest_data = self._get_latest(state)
        historical_trend = self._get_historical(state)

        return AgentOutput(
            agent_name=self.agent_name,
            latest_data=latest_data,
            historical_trend=historical_trend
        )

    # -----------------------------
    # Latest 30 Days
    # -----------------------------
    def _get_latest(self, state):

        end = datetime.utcnow()
        start = end - timedelta(days=30)

        start_str = start.strftime("%Y-%m-%dT00:00:00.000Z")

        params = {
            "$filter": f"state eq '{state}' and incidentType eq '{self.incident_type}' and declarationDate ge '{start_str}'",
            "$orderby": "declarationDate desc",
            "$top": 200   # ✅ CORRECT PARAMETER
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
        except:
            return self._empty()

        if response.status_code != 200:
            print(response.text)  # Debug
            return self._empty()

        disasters = response.json().get("DisasterDeclarationsSummaries") or []
        count = len(disasters)

        if count == 0:
            return self._empty()

        impacts = [self._impact_score(d.get("declarationType")) for d in disasters]

        return {
            "number_of_incidents": count,
            "average_impact": round(sum(impacts) / count, 2),
            "distance_score": 3
        }

    # -----------------------------
    # Historical (2 Years)
    # -----------------------------
    def _get_historical(self, state):

        end = datetime.utcnow()
        start = end - timedelta(days=730)

        start_str = start.strftime("%Y-%m-%dT00:00:00.000Z")

        params = {
            "$filter": f"state eq '{state}' and incidentType eq '{self.incident_type}' and declarationDate ge '{start_str}'",
            "$orderby": "declarationDate desc",
            "$top": 1000   # ✅ CORRECT PARAMETER
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
        except:
            return "Data unavailable"

        if response.status_code != 200:
            print(response.text)
            return "Data unavailable"

        disasters = response.json().get("DisasterDeclarationsSummaries") or []
        count = len(disasters)

        if count > 20:
            return "Highly flood prone"
        elif count > 7:
            return "Moderate flood activity"
        else:
            return "Low flood activity"

    def _impact_score(self, declaration_type):

        if declaration_type == "DR":
            return 4.5
        elif declaration_type == "EM":
            return 3.0
        elif declaration_type == "FM":
            return 2.5
        else:
            return 2.0

    def _empty(self):
        return {
            "number_of_incidents": 0,
            "average_impact": 0,
            "distance_score": 0
        }