from agents.fema_base_agent import FEMAHazardAgent


class HeavyRainAgent(FEMAHazardAgent):

    def __init__(self):
        super().__init__(
            agent_name="HeavyRainAgent",
            incident_type="Severe Storm"
        )