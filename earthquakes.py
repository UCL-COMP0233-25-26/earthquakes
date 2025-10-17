import requests
import json
import numpy as np

def get_data():
    response = requests.get(
        "http://earthquake.usgs.gov/fdsnws/event/1/query.geojson",
        params={
            'starttime': "2000-01-01",
            "maxlatitude": "58.723",
            "minlatitude": "50.008",
            "maxlongitude": "1.67",
            "minlongitude": "-9.756",
            "minmagnitude": "1",
            "endtime": "2018-10-11",
            "orderby": "time-asc"}
    )

    assert response.status_code == 200
    response_json = json.loads(response.text)
    return response_json


def count_earthquakes(data):
    """Get the total number of earthquakes in the response."""
    return len(data["features"])


def get_magnitude(earthquake):
    """Retrive the magnitude of an earthquake item."""
    mag = earthquake['properties']['mag']
    return mag


def get_location(earthquake):
    """Retrieve the latitude and longitude of an earthquake item."""
    # There are three coordinates, but we don't care about the third (altitude)
    longitude, latitude, altitude = earthquake['geometry']['coordinates']
    return longitude, latitude


def get_maximum(data):
    """Get the magnitude and location of the strongest earthquake in the data."""
    earthquakes = data['features']
    magnitude = np.zeros(len(earthquakes))
    location = np.zeros((len(earthquakes), 2))
    for i in range(len(earthquakes)):
        magnitude[i] = get_magnitude(earthquakes[i])
        location[i] = get_location(earthquakes[i])
    return magnitude[magnitude == max(magnitude)], location[magnitude == max(magnitude)]


data = get_data()
print(f"Loaded {count_earthquakes(data)}")
max_magnitude, max_location = get_maximum(data)
print(f"The strongest earthquake was at {max_location} with magnitude {max_magnitude}")