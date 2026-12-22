# Identifying weather stations in NO2 that has the parameters that is needed for weather data
import requests
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

client_id = os.environ['FROST_CLIENT_ID']
client_secret = os.environ['FROST_CLIENT_SECRET']
url = "https://frost.met.no/sources/v0.jsonld"

# Counties that make up most part of NO2 price area
counties = ['Telemark','Vestfold','Agder','Rogaland']
stations = pd.DataFrame()
for county in counties:
    params = {
        "types": "SensorSystem",
        "county": county,
        "elements": "max(air_temperature PT1H),max(wind_speed PT1H),sum(precipitation_amount PT1H)"
    }

    response = requests.get(
        url,
        params=params,
        auth=(client_id, "")
    )
    data = response.json()

    if response.status_code == 200:
        station = pd.DataFrame(data["data"])
        stations = pd.concat([stations, station])

    else:
        print(data)
print(stations[[
        "name",
        "municipality"
    ]])
stations.to_csv('met.csv', index=False)
