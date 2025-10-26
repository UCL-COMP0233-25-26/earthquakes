from datetime import date
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import json
import requests
import pandas as pd
import seaborn as sns

# retrieve data
url = "http://earthquake.usgs.gov/fdsnws/event/1/query.geojson"
response = requests.get(url,
    params={
            'starttime': "2000-01-01",
            "maxlatitude": "58.723",
            "minlatitude": "50.008",
            "maxlongitude": "1.67",
            "minlongitude": "-9.756",
            "minmagnitude": "1",
            "endtime": "2024-12-31",
            "orderby": "time-asc"}
    )
data = response.json()

# initial assessment
print(data.keys())
print(data['features'][0])

# convert to DataFrame
earthquakes = data['features']
earthquakes_properties = [eq['properties'] for eq in earthquakes]
df = pd.DataFrame(earthquakes_properties)
df['time'] = pd.to_datetime(df['time'], unit='ms')
print(df.head())
print(df.columns)


# yearly stats
df['year']= df['time'].dt.year
yearly_stats = df.groupby('year').agg({'mag':['count','mean']}).reset_index()
yearly_stats.columns = ['year', 'frequency', 'average']
print(yearly_stats)

sns.set(style="whitegrid")

fig,axes = plt.subplots(1,2, figsize=(15,5))
# frequency of earthquakes per year
sns.barplot(data=yearly_stats, x='year', y='frequency', ax=axes[0], color='tab:blue')
axes[0].set_title('Number of Earthquakes per Year')
axes[0].set_xlabel('Year')
axes[0].set_ylabel('Number of Earthquakes')
axes[0].tick_params(axis='x', rotation=45)


# average magnitude per year
sns.lineplot(data=yearly_stats, x='year', y='average', ax=axes[1], color='tab:red', marker='o')
axes[1].set_title('Average Magnitude of Earthquakes per Year')
axes[1].set_xlabel('Year')
axes[1].set_ylabel('Average Magnitude')
axes[1].tick_params(axis='x', rotation=45)
axes[1].xaxis.set_major_locator(ticker.MaxNLocator(integer=True))

fig.tight_layout()
plt.savefig('earthquake_stats.png', dpi=300, bbox_inches='tight')
#plt.show()