from datetime import date
import matplotlib.pyplot as plt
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


def get_year(earthquake):
    """Extract the year in which an earthquake happened."""
    timestamp = earthquake['properties']['time']
    year = date.fromtimestamp(timestamp/1000).year
    return year


def get_magnitude(earthquake):
    """Retrive the magnitude of an earthquake item."""
    mag = earthquake['properties']['mag']
    return mag


def get_magnitudes_per_year(earthquakes):
    quake_date = np.zeros(len(earthquakes))
    quake_mag = np.zeros(len(earthquakes))
    for i in range(len(earthquakes)):
        quake_date[i] = get_year(earthquakes[i])
        quake_mag[i] = get_magnitude(earthquakes[i])
    return quake_mag, quake_date


def plot_average_magnitude_per_year(earthquakes):
    quake_mag, quake_date = get_magnitudes_per_year(earthquakes)
    plt.figure() 
    year_val = np.unique(quake_date)
    averages = []
    for year in year_val:
        avg_mag = np.mean(quake_mag[quake_date == year])
        averages.append(avg_mag)
    plt.plot(year_val,averages)
    plt.xlabel('Years')
    plt.ylabel('mag')
    return plt.show()


def plot_number_per_year(earthquakes):
    quake_mag, quake_date = get_magnitudes_per_year(earthquakes)
    plt.figure() 
    year_val = np.unique(quake_date)
    lengths = []
    for year in year_val:
        len_mag = len(quake_mag[quake_date == year])
        lengths.append(len_mag)
    plt.plot(year_val, lengths)
    plt.xlabel('Years')
    plt.ylabel('number')
    return plt.show()


quakes = get_data()['features']

plot_number_per_year(quakes)
plot_average_magnitude_per_year(quakes)
