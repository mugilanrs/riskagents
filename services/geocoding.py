import requests
from models import Location

def get_coordinates(street, city, state, zip_code):

    url = "https://geocoding.geo.census.gov/geocoder/locations/address"

    params = {
        "street": street,
        "city": city,
        "state": state,
        "zip": zip_code,
        "benchmark": "Public_AR_Current",
        "format": "json"
    }

    response = requests.get(url, params=params)
    data = response.json()

    matches = data["result"]["addressMatches"]

    if not matches:
        raise Exception("Address not found or not US-based")

    coordinates = matches[0]["coordinates"]

    return Location(
        latitude=coordinates["y"],
        longitude=coordinates["x"]
    )