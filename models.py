from pydantic import BaseModel
from typing import Dict

class BuildingRequest(BaseModel):
    street: str
    city: str
    state: str
    zip: str

    building_type: str
    floors: int
    square_footage: float


class Location(BaseModel):
    latitude: float
    longitude: float


class AgentOutput(BaseModel):
    agent_name: str
    latest_data: Dict
    historical_trend: str