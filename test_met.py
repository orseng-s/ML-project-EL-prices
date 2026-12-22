# Identifying weather stations in NO2 that has the parameters that is needed for weather data
import requests
import pandas as pd

client_id = 'f3f6a255-e9aa-4446-9708-8794c2083b98'
client_secret = '27436c26-7a8d-4457-9246-a240974e1472'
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