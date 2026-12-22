import requests
import pandas as pd

# Importing price data from https://hvakosterstrommen.no
# API returns one json-file with hourly prices each day

# Making a list to import data from January 1., 2022 until present (August 25., 2026)
start_date = '2022-01-01'
end_date = '2026-08-25'
dates = pd.date_range(start=start_date, end=end_date)

# Empty list to collect data
all_data = []

# Loop to collect dayly time and price
for date in dates:

    year = date.strftime('%Y')
    month = date.strftime('%m')
    day = date.strftime('%d')
    url = f'https://www.hvakosterstrommen.no/api/v1/prices/{year}/{month}-{day}_NO2.json'
    response = requests.get(url)
    data = response.json()
    for rad in data:
        all_data.append({
            'date': rad['time_start'],
            'NOK_per_kWh': rad['NOK_per_kWh']
        })

# Converting to dataframe
df = pd.DataFrame(all_data)

# Converting date and adding time-based parameters
df['date'] = pd.to_datetime(df['date'], utc=True)
df['date'] = df['date'].dt.tz_convert('Europe/Oslo')
df['Weekday'] = df['date'].dt.isocalendar().day
df['Weekend'] = df['Weekday'].isin([6, 7])
df['Week'] = df['date'].dt.isocalendar().week
df['Year'] = df['date'].dt.isocalendar().year

# Save price data to file
df.to_csv('el_prices.csv', index=False)

# Importing net export values from year-based csv-files.
# Downloaded from https://www.statnett.no/for-aktorer-i-kraftbransjen/tall-og-data-fra-kraftsystemet/last-ned-grunndata/
# Features include time, import, export, flow from NO

# Load the CSV files
file1 = pd.read_csv('Physicalflow-2022.csv')
file2 = pd.read_csv('Physicalflow-2023.csv')
file3 = pd.read_csv('Physicalflow-2024.csv')
file4 = pd.read_csv('Physicalflow-2025.csv') # Fixed first row manually, was an error in the dataset.
file5 = pd.read_csv('Physicalflow-2026.csv')

# Concatenate the five downloaded files
net_export = pd.concat([
    file1,
    file2,
    file3,
    file4,
    file5
], ignore_index=True)

# Fix the date column
net_export.rename(columns={'Time(Local)': 'date'}, inplace=True)
net_export['date']=pd.to_datetime(net_export['date'], utc=True, format='%d.%m.%Y %H:%M:%S %z')
net_export['date'] = net_export['date'].dt.tz_convert('Europe/Oslo')

# Sort the rows chronologically
net_export = net_export.sort_values('date')
net_export = net_export.reset_index(drop=True)

# Dropping Import/Export columns
net_export.drop(columns=['Import', 'Export'], inplace=True)

# Saving net_export to file
net_export.to_csv('net_export.csv', index=False)

# Importing water reservoir level from https://biapi.nve.no/magasinstatistikk/api/Magasinstatistikk/HentOffentligData
# The API gives json format data from 1995 until present for every week and price area

# Empty list to collect data in
res_data = []

# Loop to collect year, week and reservoir level in decimal
url2 = f'https://biapi.nve.no/magasinstatistikk/api/Magasinstatistikk/HentOffentligData'
response = requests.get(url2)

data = response.json()

# Excluding everything before 2022 and other price areas
for rad in data:
    if rad['omrType']=='EL' and rad['omrnr']==2 and rad['iso_aar']>2021:
        res_data.append({
            'Year': rad['iso_aar'],
            'Week': rad['iso_uke'],
            'Reslvl': rad['fyllingsgrad'],
        })
    # Adding reslvl for the first two days of 2022
    if rad['omrType']=='EL' and rad['omrnr']==2 and rad['iso_aar']==2021 and rad['iso_uke']==52:
        res_data.append({
            'Year': rad['iso_aar'],
            'Week': rad['iso_uke'],
            'Reslvl': rad['fyllingsgrad'],
        })

# Converting to dataframe and sorting chronologically
df2 = pd.DataFrame(res_data)
df2.sort_values(by=['Year', 'Week'], inplace=True)

# Saving water reservoir levels to file
df2.to_csv('reslvl.csv', index=False)

# Importing metrological data was complex and is done in another python-file
