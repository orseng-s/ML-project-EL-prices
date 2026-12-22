import pandas as pd
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
weather = pd.read_csv('weather_NO2.csv')

print(weather.isna().sum())

print('Number of NaN values in the weather data set divided into stations:')
print(weather[
    ['station',
     'max(air_temperature PT1H)',
     'max(wind_speed PT1H)',
     'sum(precipitation_amount PT1H)']
].isna().groupby(weather['station']).sum())

print(weather.shape)
print(weather.groupby('station').size())