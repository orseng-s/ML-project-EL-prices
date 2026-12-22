import pandas as pd
import matplotlib.pyplot as plt
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)
df = pd.read_csv('master_data.csv')

# Create a table with descriptive information about the variables
variables = [
    'NOK_per_kWh',
    'temperature',
    'wind_speed',
    'precipitation',
    'Flow from NO',
    'Reslvl'
]

summary = df[variables].describe().round(3)
print(summary)


hourly_price = df.groupby('Time')['NOK_per_kWh'].mean()
hour_weekend = df.groupby(['Time', 'Weekend'])['NOK_per_kWh'].mean().unstack()
# Create a subplot: average prices across all the hours of the day
# Create another subplot with hourly prices divided into weekend/non-weekend
fig, ax = plt.subplots(2, 1, figsize=(10, 10))
# Plot 1
ax[0].plot(hourly_price.index, hourly_price.values, 'o-b')
ax[0].set_title('Average price by hour of day across the whole data set')
ax[0].set_xlabel('Hour of day')
ax[0].set_ylabel('Average price (NOK per kWh)')
ax[0].set_xticks(range(0, 24))
ax[0].grid()

# Plot 2:
ax[1].plot(hour_weekend.index, hour_weekend[False], 'o-b', label='Weekday')
ax[1].plot(hour_weekend.index, hour_weekend[True], 'o-r', label='Weekend')
ax[1].set_title('Average price by hour of day divided into weekend/weekday')
ax[1].set_xlabel('Hour of day')
ax[1].set_ylabel('Average price (NOK per kWh)')
ax[1].set_xticks(range(0, 24))
ax[1].legend()
ax[1].grid()

plt.tight_layout()
plt.show()

# Average prices divided into months and in month AND year with subplots
monthly_price = df.groupby('Month')['NOK_per_kWh'].mean()
year_month = df.groupby(['Month', 'Year'])['NOK_per_kWh'].mean().unstack()
fig2, ax2 = plt.subplots(2, 1, figsize=(10, 10))
# Plot 1
ax2[0].plot(monthly_price.index, monthly_price.values, 'o-b')
ax2[0].set_title('Average price by month of the year across the whole data set')
ax2[0].set_xlabel('Month')
ax2[0].set_ylabel('Average price (NOK per kWh)')
ax2[0].set_xticks(range(1, 12))
ax2[0].grid()
# Plot 2
for year in year_month.columns:
    ax2[1].plot(year_month.index, year_month[year], 'o-', label=str(year))
ax2[1].set_title('Average price by month of the year separated by each year')
ax2[1].set_xlabel('Month')
ax2[1].set_ylabel('Average price (NOK per kWh)')
ax2[1].set_xticks(range(1, 12))
ax2[1].legend(title='Year')
ax2[1].grid()

plt.tight_layout()
plt.show()

# Making plot for temperature against price, making bins for readability
df['temp_bins'] = pd.cut(
    df['temperature'],
    bins=[-20,-15,-10,-5,0,5,10,15,20,25,30],
    labels=['-20 to -15','-15 to -10', '-10 to -5', '-5 to 0','0 to 5','5 to 10', '10 to 15','15 to 20', '20 to 25','25 to 30']
)
temp_price = df.groupby('temp_bins')['NOK_per_kWh'].mean()
temp_price.plot(figsize=(10, 5), kind='barh')
plt.ylabel('Temperature')
plt.xlabel('Average price (NOK per kWh)')
plt.title('Average price by temperature')
plt.show()

# Making plot for wind against price, making bins for readability
df['wind_bins'] = pd.cut(
    df['wind_speed'],
    bins=[0,2,4,6,8,10,15],
    labels=['0-2','2-4', '4-6', '6-8','8-10','10-15']
)
wind_price = df.groupby('wind_bins')['NOK_per_kWh'].mean()
wind_price.plot(figsize=(10, 5), kind='barh')
plt.ylabel('Wind speed')
plt.xlabel('Average price (NOK per kWh)')
plt.title('Average price by wind speed')
plt.show()

# Making plot for precipitation against price, making bins for readability
df['precip_bins'] = pd.cut(
    df['precipitation'],
    bins=[0,2,4,6,8,10,13,15],
    labels=['0-2','2-4', '4-6', '6-8','8-10','10-13','13-15']
)
precip_price = df.groupby('precip_bins')['NOK_per_kWh'].mean()
precip_price.plot(figsize=(10, 5), kind='barh')
plt.ylabel('Precipitation')
plt.xlabel('Average price (NOK per kWh)')
plt.title('Average price by precipitation')
plt.show()
# Bar chart showed very high average price on 13-15, so it was needed to look at numbers
print(df['precip_bins'].value_counts())

# Making plot for net export against price, making bins for readability
df['flow_bins'] = pd.cut(
    df['Flow from NO'],
    bins=[-8000,-6000,-4000,-2000,0,2000,4000,6000,8000],
    labels=['I: 8k to 6k','I: 6k to 4k', 'I: 4k to 2k', 'I: 2k to 0','E: 0k to 2k','E: 2k to 4k', 'E: 4k to 6k', 'E: 6k to 8k']
)
flow_price = df.groupby('flow_bins')['NOK_per_kWh'].mean()
flow_price.plot(figsize=(10, 5), kind='barh')
plt.ylabel('Net export')
plt.xlabel('Average price (NOK per kWh)')
plt.title('Average price by net export')
plt.show()

# Making plot for water reservoir level against price, making bins for readability
df['res_bins'] = pd.cut(
    df['Reslvl'],
    bins=[0,0.2,0.4,0.6,0.8,1],
    labels=['0 to 20%','20 to 40%', '40 to 60%', '60 to 80%','80 to 100%']
)
flow_price = df.groupby('res_bins')['NOK_per_kWh'].mean()
flow_price.plot(figsize=(10, 5), kind='barh')
plt.ylabel('Water reservoir level')
plt.xlabel('Average price (NOK per kWh)')
plt.title('Average price by reservoir level')
plt.show()