from datetime import date

import matplotlib.pyplot as plt
import requests
import pandas as pd 

def get_data():
    """Retrieve the data we will be working with."""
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
    
    
    return response.json()


def plot_average_magnitude_per_year(earthquakes):
    # Extract year from timestamp
    earthquakes['year'] = pd.to_datetime(earthquakes['time'], unit='ms').dt.year
    # Group by year and calculate average magnitude
    yearly_avg = earthquakes.groupby('year')['mag'].mean().reset_index() 
    # Plotting
    yearly_avg.plot(x='year', y='mag', kind='bar', title='Average Magnitude per Year')
    
    


def plot_number_per_year(earthquakes):
    # Extract year from timestamp
    earthquakes['year'] = pd.to_datetime(earthquakes['time'], unit='ms').dt.year
    # Group by year and count number of earthquakes
    yearly_counts = earthquakes.groupby('year').size().reset_index(name='counts')
    # Plotting
    yearly_counts.plot(x='year', y='counts', kind='bar', title='Number of Earthquakes per Year')
    



# Get the data we will work with
quakes = get_data()
# convert to pandas df 
features = quakes['features']
records = [f['properties'] for f in features]
df = pd.DataFrame(records)

plot_number_per_year(df)
plt.show()
plt.clf()  # This clears the figure, so that we don't overlay the two plots
plot_average_magnitude_per_year(df)
plt.show()