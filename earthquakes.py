import requests
import json
import os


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
            "endtime": "2025-10-17",
            "orderby": "time-asc"}
    )
    data = response.json()

    with open("response.json","w") as f:
        json.dump(data,f, indent=4)
    return data

def count_earthquakes(data):
    """Get the total number of earthquakes in the response."""
    with open("response.json","r") as f:
        data_json = json.load(f)
        count = data_json["metadata"]["count"]
        return count  

def get_magnitude(data):
    mags = []
    features = data["features"]
    for feat in features:
        mag = feat["properties"].get("mag") 
        mags.append(mag)
    return mags

def get_location(data):
    # There are three coordinates, but we don't care about the third (altitude)
    locations = []
    features = data["features"]
    for feat in features:
        location = feat["properties"].get("place")
        locations.append(location)
    return locations

def get_maximum(data):
    """Get the magnitude and location of the strongest earthquake in the data."""
    mags = get_magnitude(data)
    locations = get_location(data)
    max_magnitude = max(mags)
    key_max = mags.index(max_magnitude)
    max_location = locations[key_max]

    return max_magnitude, max_location


# With all the above functions defined, we can now call them and get the result
data = get_data()
print(f"Loaded {count_earthquakes(data)} earthquakes")
get_magnitude(data)
#print(f"The magnitudes are: {get_magnitude(data)}")
#print(f"The locations are: {get_location(data)}").
max_magnitude, max_location = get_maximum(data)
print(f"The strongest earthquake was at {max_location} with magnitude {max_magnitude}")