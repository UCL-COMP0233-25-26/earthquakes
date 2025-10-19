# The Python standard library includes some functionality for communicating
# over the Internet.
# However, we will use a more powerful and simpler library called requests.
# This is external library that you may need to install first.
import requests


def get_data():
    # With requests, we can ask the web service for the data.
    # Can you understand the parameters we are passing here?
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

    # The response we get back is an object with several fields.
    # The actual contents we care about are in its text field:
    text = response.text
    # To understand the structure of this text, you may want to save it
    # to a file and open it in VS Code or a browser.
    # See the README file for more information.
    with open ('earthquake.json','w') as f:
     f.write(text) 
     print("数据已经保存到 my_earthquake_data.json 文件中！")

    with open('earthquake.json', 'r') as f:
     loaded_json_string = f.read()
     print(loaded_json_string)

    # We need to interpret the text to get values that we can work with.
    # What format is the text in? How can we load the values?
    data = response.json()
    return data

get_data()

def count_earthquakes(data):
    """Get the total number of earthquakes in the response."""
    return len(data['features'])
    

def get_magnitude(earthquake):
    """Retrive the magnitude of an earthquake item."""
    return earthquake['properties']['mag']


def get_location(earthquake):
    """Retrieve the latitude and longitude of an earthquake item."""
    # There are three coordinates, but we don't care about the third (altitude)
    coordinates = earthquake['geometry']['coordinates']
    return (coordinates[1], coordinates[0])


def get_maximum(data):
    """Get the magnitude and location of the strongest earthquake in the data."""
    
    earthquakes = data['features']
    if not earthquakes:
        return None, None

    strongest_earthquake = earthquakes[0]
    max_mag = get_magnitude(strongest_earthquake)
    max_loc = get_location(strongest_earthquake)

    for eq in earthquakes[1:]:
        current_mag = get_magnitude(eq)
        if current_mag > max_mag:
            max_mag = current_mag
            max_loc = get_location(eq)
            
    return max_mag, max_loc

data = get_data()
print(f"Loaded {count_earthquakes(data)}")
max_magnitude, max_location = get_maximum(data) 
print(f"The strongest earthquake was at {max_location} with magnitude {max_magnitude}")