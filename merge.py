import pandas as pd

# Load the CSV files
file1 = pd.read_csv('net_export.csv')
file2 = pd.read_csv('el_prices.csv')
file3 = pd.read_csv('reslvl.csv')
file4 = pd.read_csv('weather_NO2.csv')

# Merge export and price data on the "date" column
merged_data = pd.merge(file1, file2, on='date', how='inner')
merged_data['date']=pd.to_datetime(merged_data['date'], utc=True)
merged_data['date'] = merged_data['date'].dt.tz_convert('Europe/Oslo')

# Merge reservoir levels into same dataframe on isoYear and isoWeek columns
merged_data2 = pd.merge(merged_data, file3, on=['Year','Week'] , how='inner')

# Merge with weather data
file4['date'] = pd.to_datetime(file4['date'], utc=True)
merged_data3 = pd.merge(merged_data2, file4, on='date', how='inner')

#Save merged data to file
merged_data3.to_csv('merged_data3.csv', index=False)
