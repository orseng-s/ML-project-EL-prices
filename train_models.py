import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
import numpy as np
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

# Creating an evaluation function to be used for all the ML algorithms
def eval(y_test, y_pred):
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)

    #print('MAE:', round(mae, 4))
    #print('RMSE:', round(rmse, 4))
    #print('R2:', round(r2, 4))

    return mae, rmse, r2

df = pd.read_csv('master_data.csv')
df['date'] = pd.to_datetime(df['date'], utc=True)

# Testing without extreme prices in 2022
# df = df[df['date'].dt.year != 2022].reset_index(drop=True)

# Creating time shifted parameters
df['price_t_minus_day'] = df['NOK_per_kWh'].shift(24)
df['price_t_minus_week'] = df['NOK_per_kWh'].shift(24*7)
df = df.dropna(subset=['price_t_minus_day']).reset_index(drop=True)

# All the features to be used in the model
features = [
    'temperature',
    'wind_speed',
    'precipitation',
    'Flow from NO',
    'Time',
    'Month',
    'Day',
    'Weekday',
    'Weekend',
    'Week',
    'Reslvl',
    'price_t_minus_day'
]


X = df[features]
y = df['NOK_per_kWh']

# Chronological split of the first 80 percent into training data
# Slicing data set at the "split" location for features and target variable

c_split = int(len(df) * 0.8)

print('Training data from first datapoint: ',df['date'].iloc[0], 'to split point: ', df['date'].iloc[c_split - 1])
print('Test data from split point: ',df['date'].iloc[c_split], 'to last datapoint: ', df['date'].iloc[-1])
X_train = X.iloc[:c_split]
X_test = X.iloc[c_split:]
y_train = y.iloc[:c_split]
y_test = y.iloc[c_split:]
print('Number of data point in train/test:',X_train.shape[0], X_test.shape[0])

print('Training target:')
print(y_train.describe())
print('Test target:')
print(y_test.describe())
print('Mean training price:', y_train.mean())
print('Mean test price:', y_test.mean())

# Time shifted price baselines
day_pred = df['price_t_minus_day'].iloc[c_split:]
day_results = eval(y_test, day_pred)

week_pred = df['price_t_minus_week'].iloc[c_split:]
week_results = eval(y_test, week_pred)


# Linear ML model
lr = LinearRegression()
lr.fit(X_train, y_train)
lr_pred = lr.predict(X_test)
lr_results = eval(y_test, lr_pred)

# Random forest regression model
rf = RandomForestRegressor(n_estimators=100, random_state=1, n_jobs=-1)
rf.fit(X_train, y_train)
rf_pred = rf.predict(X_test)
rf_results = eval(y_test, rf_pred)
rf200 = RandomForestRegressor(n_estimators=200, random_state=1, n_jobs=-1)
rf200.fit(X_train, y_train)
rf200_pred = rf200.predict(X_test)
rf_depth = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=1, n_jobs=-1)
rf_depth.fit(X_train, y_train)
rf_depth_pred = rf_depth.predict(X_test)
print('RF 100 trees, no depth:',eval(y_test, rf_pred))
print('RF 200 trees, no depth:', eval(y_test, rf200_pred))
print('RF 100 trees, 10 depth:', eval(y_test, rf_depth_pred))


# Gradient boosting model
gb = GradientBoostingRegressor(random_state=1)
gb.fit(X_train, y_train)
gb_pred = gb.predict(X_test)
gb_results = eval(y_test, gb_pred)
gb200 = GradientBoostingRegressor(n_estimators=200, random_state=1)
gb200.fit(X_train, y_train)
gb200_pred = gb200.predict(X_test)
gb_slow = GradientBoostingRegressor(n_estimators=200, learning_rate=0.05, random_state=1)
gb_slow.fit(X_train, y_train)
gb_slow_pred = gb_slow.predict(X_test)
print('GB 100 estimators, standard:',eval(y_test, gb_pred))
print('GB 200 estimators, standard:', eval(y_test, gb200_pred))
print('GB 200 estimators, l_rate 0.05:', eval(y_test, gb_slow_pred))

# Comparison
baseline_pred = np.full(len(y_test), y_train.mean())
baseline_results = eval(y_test, baseline_pred)
results = pd.DataFrame(
    [lr_results, rf_results, gb_results, baseline_results, day_results, week_results],
    columns=['MAE', 'RMSE', 'R2'],
    index=[
        'Linear Regression',
        'Random Forest',
        'Gradient Boosting',
        'Baseline mean',
        'Previous day',
        'Previous week',
    ]
)
print(results.round(4))

# Plotting predicted price vs actual price
test_dates = df['date'].iloc[c_split:]
fig, ax = plt.subplots(2, 1, figsize=(10, 10))
# Plot 1
ax[0].plot(test_dates, y_test, '-b', label='Actual price')
ax[0].plot(test_dates, lr_pred, '-r', label='Predicted price')
ax[0].set_title('Actual and predicted electricity prices over the full test period')
ax[0].set_xlabel('Date')
ax[0].set_ylabel('Hourly price (NOK per kWh)')
ax[0].legend()
ax[0].grid()

# Plot 2:
ax[1].plot(test_dates[:24*7*4], y_test[:24*7*4], '-b', label='Actual price')
ax[1].plot(test_dates[:24*7*4], lr_pred[:24*7*4], '-r', label='Predicted price')
ax[1].set_title('PActual and predicted electricity prices – first four weeks of test period')
ax[1].set_xlabel('Date')
ax[1].set_ylabel('Hourly price (NOK per kWh)')
ax[1].legend()
ax[1].grid()

plt.tight_layout()
plt.show()
