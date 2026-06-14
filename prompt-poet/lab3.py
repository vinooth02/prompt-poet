import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

# Create simple time series data
df = pd.DataFrame({
    'Date': pd.date_range(start='2024-01-01', periods=6, freq='M'),
    'Sales': [100, 120, 140, 160, 180, 200],
    'Temperature': [25, 26, 28, 30, 32, 33]
})

print("=== Original Time Series Data ===")
print(df)

# GroupBy: Monthly Sales
df['Month'] = df['Date'].dt.month
grouped = df.groupby('Month')['Sales'].sum()
print("\n=== GroupBy: Total Sales per Month ===")
print(grouped)

# Data Vector
print("\n=== Data Vector (Sales Only) ===")
print(df['Sales'].values)

# Multivariate Vector
print("\n=== Multivariate Time Series (Sales & Temperature) ===")
print(df[['Sales', 'Temperature']].values)

# Linear Regression Forecasting
df['Time'] = np.arange(len(df))
X = df[['Time']]
y = df['Sales']

model = LinearRegression()
model.fit(X, y)

# Predict next 3 months
future_time = np.arange(len(df), len(df) + 3)
future_df = pd.DataFrame({'Time': future_time})  # FIX WARNING
forecast = model.predict(future_df)

print("\n=== Forecasted Sales for Next 3 Months ===")
print(forecast)
