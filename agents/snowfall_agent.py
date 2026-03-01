from agents.fema_base_agent import FEMAHazardAgent


class SnowfallAgent(FEMAHazardAgent):
    def __init__(self):
        super().__init__("SnowfallAgent", "Snowstorm")