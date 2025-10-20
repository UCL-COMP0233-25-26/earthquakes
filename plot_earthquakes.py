from datetime import date
import requests
import json
import matplotlib
import matplotlib.pyplot as plt
matplotlib.use('Agg')  # Use a non-interactive backend
import numpy as np
from matplotlib.ticker import MaxNLocator
from earthquakes import get_data, get_magnitude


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
    magnitudes_per_year = {}
    for earthquake in earthquakes:
        year = get_year(earthquake)
        magnitude = get_magnitude(earthquake)
        if year not in magnitudes_per_year:
            magnitudes_per_year[year] = []
        magnitudes_per_year[year].append(magnitude)
    return magnitudes_per_year

def plot_average_magnitude_per_year(earthquakes):
    """Plot the average magnitude of earthquakes per year."""
    magnitudes_per_year = get_magnitudes_per_year(earthquakes)
    years = sorted(magnitudes_per_year.keys())
    average_magnitudes = []
    for year in years:
        avg_magnitude = np.mean(magnitudes_per_year[year])
        average_magnitudes.append(avg_magnitude)
    plt.bar(years, average_magnitudes)
    plt.xlabel("Year")
    plt.ylabel("Average Magnitude")
    plt.title("Average Magnitude of Earthquakes per Year")
    #plt.show()
    plt.savefig("average_magnitude_per_year.png")


def plot_number_per_year(earthquakes):
    """Plot the number of earthquakes per year."""
    magnitudes_per_year = get_magnitudes_per_year(earthquakes)
    years = sorted(magnitudes_per_year.keys())
    number_of_earthquakes = [len(magnitudes_per_year[year]) for year in years]
    plt.bar(years, number_of_earthquakes)
    # Ensure y-axis shows integer tick values (counts should be integers)
    ax = plt.gca()
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    # Make sure x-axis ticks are the integer years
    plt.xlabel("Year")
    plt.ylabel("Number of Earthquakes")
    plt.title("Number of Earthquakes per Year")
    plt.savefig("earthquakes_per_year.png")



if __name__ == "__main__":
    # Get the data we will work with
    quakes = get_data()['features']

    # Plot the results - this is not perfect since the x axis is shown as real
    # numbers rather than integers, which is what we would prefer!
    plot_number_per_year(quakes)
    plt.clf()  # This clears the figure, so that we don't overlay the two plots
    plot_average_magnitude_per_year(quakes)