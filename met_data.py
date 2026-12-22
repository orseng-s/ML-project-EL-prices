import requests
import pandas as pd
import os
from dotenv import load_dotenv
# Importing metrological data from https://frost.met.no
load_dotenv()

client_id = os.environ['FROST_CLIENT_ID']
client_secret = os.environ['FROST_CLIENT_SECRET']

# Setting up the parameters
stations = [
    'SN27450',  # MELSOM
    'SN39040',  # KJEVIK
    'SN45870',  # FISTER
    'SN40880'   # HOVDEN
]

start_date = pd.Timestamp('2022-01-01')
end_date = pd.Timestamp('2026-08-25')
elements = (
    'max(air_temperature PT1H),'
    'max(wind_speed PT1H),'
    'sum(precipitation_amount PT1H)'
)
url = 'https://frost.met.no/observations/v0.jsonld'

# Empty list to collect data in
all_data = []

# Frost API has a maximum number of 100k values per request.
# The data is therefore downloaded in intervals of 8 months (tested munually).
current_start = start_date

while current_start < end_date:

    current_end = current_start + pd.DateOffset(months=8)

    # Do not go beyond the final end date
    if current_end > end_date:
        current_end = end_date

    params = {
        'sources': ','.join(stations),
        'referencetime': (
            f'{current_start.strftime('%Y-%m-%d')}/'
            f'{current_end.strftime('%Y-%m-%d')}'
        ),
        'elements': elements,
        'levels': 'default',
        'timeoffsets': 'default',
        'qualities': '0,1,2,3,4'
    }

    response = requests.get(url,params=params,auth=(client_id, ''))

    # Stop if Frost returns an error
    response.raise_for_status()
    # Extract weather data in json format. All the relevant data is in the 'data'-column.
    data = response.json()['data']

    for observation in data:

        source = observation['sourceId']
        reference_time = observation['referenceTime']

        for measurement in observation['observations']:

            all_data.append({
                'station': source,
                'date': reference_time,
                'element': measurement['elementId'],
                'value': measurement['value'],
                'unit': measurement['unit']
            })
    # Stop after final interval
    if current_end == end_date:
        break
    # Start next interval on the following day
    current_start = current_end

# Converting to dataframe
weather = pd.DataFrame(all_data)

# Fixing date/time
weather['date'] = pd.to_datetime(weather['date'],utc=True)
weather['date'] = weather['date'].dt.tz_convert('Europe/Oslo')

# Change the three 'elements' into own columns and sort
weather = weather.pivot_table(index=['date', 'station'],columns='element',values='value',aggfunc='mean').reset_index()
weather = weather.sort_values(['date', 'station']).reset_index(drop=True)

# Rename columns
weather = weather.rename(columns={
    'max(air_temperature PT1H)': 'temperature',
    'max(wind_speed PT1H)': 'wind_speed',
    'sum(precipitation_amount PT1H)': 'precipitation'
})

# Combine the four weather stations into one mean "NO2"-value
weather = weather.groupby('date')[
    ['temperature',
        'wind_speed',
        'precipitation'
    ]].mean().round(3).reset_index()

# Save to file(s)
weather.to_csv('weather_NO2.csv',index=False)
