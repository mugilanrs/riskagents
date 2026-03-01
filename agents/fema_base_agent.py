import requests
from datetime import datetime, timedelta
from agents.base_agent import BaseAgent
from models import AgentOutput


class FEMAHazardAgent(BaseAgent):

    def __init__(self, agent_name, incident_type):
        self.agent_name = agent_name
        self.incident_type = incident_type
        self.base_url = "https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries"

    def analyze(self, lat, lon, state=None):

        if not state:
            return AgentOutput(
                agent_name=self.agent_name,
                latest_data=self._empty(),
                historical_trend="State not provided"
            )

        latest = self._get_latest(state)
        historical = self._get_historical(state)

        return AgentOutput(
            agent_name=self.agent_name,
            latest_data=latest,
            historical_trend=historical
        )

    # -----------------------------------
    # Latest (Last 30 Days)
    # -----------------------------------
    def _get_latest(self, state):

        end = datetime.utcnow()
        start = end - timedelta(days=30)
        start_str = start.strftime("%Y-%m-%dT00:00:00.000Z")

        params = {
            "$filter": (
                f"state eq '{state}' "
                f"and incidentType eq '{self.incident_type}' "
                f"and declarationDate ge '{start_str}'"
            ),
            "$orderby": "declarationDate desc",
            "$top": 200
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
        except Exception:
            return self._empty()

        if response.status_code != 200:
            print("FEMA ERROR:", response.text)
            return self._empty()

        disasters = response.json().get("DisasterDeclarationsSummaries") or []
        count = len(disasters)

        if count == 0:
            return self._empty()

        impacts = [
            self._impact_score(d.get("declarationType"))
            for d in disasters
        ]

        return {
            "number_of_incidents": count,
            "average_impact": round(sum(impacts) / count, 2),
            "distance_score": 3
        }

    # -----------------------------------
    # Historical (Last 2 Years)
    # -----------------------------------
    def _get_historical(self, state):

        end = datetime.utcnow()
        start = end - timedelta(days=730)
        start_str = start.strftime("%Y-%m-%dT00:00:00.000Z")

        params = {
            "$filter": (
                f"state eq '{state}' "
                f"and incidentType eq '{self.incident_type}' "
                f"and declarationDate ge '{start_str}'"
            ),
            "$orderby": "declarationDate desc",
            "$top": 1000
        }

        try:
            response = requests.get(self.base_url, params=params, timeout=10)
        except Exception:
            return "Data unavailable"

        if response.status_code != 200:
            print("FEMA ERROR:", response.text)
            return "Data unavailable"

        disasters = response.json().get("DisasterDeclarationsSummaries") or []
        count = len(disasters)

        if count > 20:
            return "High activity area"
        elif count > 7:
            return "Moderate activity area"
        else:
            return "Low activity area"

    # -----------------------------------
    # Impact Mapping
    # -----------------------------------
    def _impact_score(self, declaration_type):

        if declaration_type == "DR":   # Major Disaster
            return 4.5
        elif declaration_type == "EM": # Emergency
            return 3.0
        elif declaration_type == "FM": # Fire Management
            return 2.5
        else:
            return 2.0

    def _empty(self):
        return {
            "number_of_incidents": 0,
            "average_impact": 0,
            "distance_score": 0
        }