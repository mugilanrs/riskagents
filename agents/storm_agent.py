from agents.fema_base_agent import FEMAHazardAgent

class HeavyRainAgent(FEMAHazardAgent):
    def __init__(self):
        super().__init__("HeavyRainAgent", "Severe Storm(s)")