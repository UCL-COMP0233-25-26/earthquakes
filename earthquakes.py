# time was 9.13pm

# The Python standard library includes some functionality for communicating
# over the Internet.
# However, we will use a more powerful and simpler library called requests.
# This is external library that you may need to install first.
import requests
import json
from datetime import date
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

PARAMS={
            'starttime': "2000-01-01",
            "maxlatitude": "58.723",
            "minlatitude": "50.008",
            "maxlongitude": "1.67",
            "minlongitude": "-9.756",
            "minmagnitude": "1",
            "endtime": "2018-10-11",
            "orderby": "time-asc"}

def get_data():
    # With requests, we can ask the web service for the data.
    # Can you understand the parameters we are passing here?
    response = requests.get(
        "http://earthquake.usgs.gov/fdsnws/event/1/query.geojson",
        params=PARAMS
    )

    # The response we get back is an object with several fields.
    # The actual contents we care about are in its text field:
    text = response.text
    # To understand the structure of this text, you may want to save it
    # to a file and open it in VS Code or a browser.
    # See the README file for more information.
    with open('textfile.json', 'w') as file:
        file.write(text)

    # We need to interpret the text to get values that we can work with.
    # What format is the text in? How can we load the values?
    with open('textfile.json', 'r') as file:
        data_string = file.read()
        data = json.loads(data_string)

    return data

def count_earthquakes(data):
    """Get the total number of earthquakes in the response."""
    return len(data['features'])


def get_magnitude(earthquake):
    """Retrive the magnitude of an earthquake item."""
    return earthquake['properties']['mag']


def get_location(earthquake):
    """Retrieve the latitude and longitude of an earthquake item."""
    # There are three coordinates, but we don't care about the third (altitude)
    x_coords, y_coords = earthquake['geometry']['coordinates'][0], earthquake['geometry']['coordinates'][1]
    return (x_coords, y_coords)


def get_maximum(data):
    """Get the magnitude and location of the strongest earthquake in the data."""
    max_magnitude = 0
    for earthquake in data['features']:
        if get_magnitude(earthquake) > max_magnitude:
            strongest_earthquake = earthquake
            max_magnitude = get_magnitude(earthquake)
    max_location = get_location(strongest_earthquake)

    return max_magnitude, max_location

def get_year(earthquake):
    """Extract the year in which an earthquake happened."""
    timestamp = earthquake['properties']['time']
    # The time is given in a strange-looking but commonly-used format.
    # To understand it, we can look at the documentation of the source data:
    # https://earthquake.usgs.gov/data/comcat/index.php#time
    # Fortunately, Python provides a way of interpreting this timestamp:
    # (Question for discussion: Why do we divide by 1000?)
    year = date.fromtimestamp(timestamp/1000).year
    return year

# This is function you may want to create to break down the computations,
# although it is not necessary. You may also change it to something different.
def get_magnitudes_per_year(earthquakes):
    """Retrieve the magnitudes of all the earthquakes in a given year.
    
    Returns a dictionary with years as keys, and lists of magnitudes as values.
    """
    start_year = int(PARAMS['starttime'][:4])
    end_year = int(PARAMS['endtime'][:4])

    years = np.linspace(start_year,end_year,end_year-start_year+1)
    
    magnitudes_per_year = dict.fromkeys(years)

    for key in magnitudes_per_year:
        magnitudes_per_year[key] = []

    for earthquake in earthquakes:
        magnitudes_per_year[get_year(earthquake)].append(get_magnitude(earthquake))

    return magnitudes_per_year

def plot_average_magnitude_per_year(earthquakes):

    magnitudes_per_year = get_magnitudes_per_year(earthquakes)
    avg_magnitudes_per_year = dict.fromkeys(magnitudes_per_year.keys())

    for year in magnitudes_per_year:
        if magnitudes_per_year[year]:
            avg_magnitudes_per_year[year] = np.mean(magnitudes_per_year[year])
        else:
            avg_magnitudes_per_year[year] = 0

    avg_magnitudes_per_year_df = pd.DataFrame(avg_magnitudes_per_year.items())

    print(avg_magnitudes_per_year_df)
    plt.plot(avg_magnitudes_per_year_df[0], avg_magnitudes_per_year_df[1])
    plt.xlabel('year')
    plt.ylabel('average magnitude of earthquakes')
    plt.title('plot of average of earthquakes each year')
    plt.show()


def plot_number_per_year(earthquakes):
    years = []
    for earthquake in earthquakes:
        year = get_year(earthquake)
        years.append(year)
    # plot
    years_table = pd.Series(years).value_counts().sort_index()
    years_table_new = pd.Series(index=np.linspace(min(years_table.index),
                                                  max(years_table.index),
                                                  max(years_table.index)-min(years_table.index)+1))
    years_table = years_table.reindex(years_table_new.index, fill_value=0)

    """plt.plot(years_table)
    plt.xlabel('year')
    plt.ylabel('number of earthquakes')
    plt.title('plot of number of earthquakes each year')
    plt.xticks(np.round(np.linspace(min(years_table.index),
                           max(years_table.index),
                           len(years_table.index)+1)))
    plt.show()"""






# Get the data we will work with
quakes = get_data()['features']

# Plot the results - this is not perfect since the x axis is shown as real
# numbers rather than integers, which is what we would prefer!
plot_number_per_year(quakes)
plt.clf()  # This clears the figure, so that we don't overlay the two plots
plot_average_magnitude_per_year(quakes)