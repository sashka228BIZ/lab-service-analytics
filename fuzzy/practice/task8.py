from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

dates = pd.date_range(start = '2022-01-01', end = '2023-12-31', freq = 'D')
np.random.seed(777)
sales = np.random.poisson(lam = 80, size = len(dates)) + np.linspace(0, 30, len(dates))

df = pd.DataFrame({'Date': dates, 'Sales': sales})
df.set_index('Date', inplace=True)
print('Первые пять дней:\n', df.head())
print("\nВсего записей:", len(df))

monthly_sales = df['Sales'].resample(pd.offsets.MonthEnd()).sum()
print("\nМесячные продажи (первые 7):\n", monthly_sales.head(7))

df['Rolling_7'] = df['Sales'].rolling(window = 7).mean()
df['Rolling_30'] = df['Sales'].rolling(window = 30).mean()
df.info()

quarterly = df['Sales'].resample(pd.offsets.QuarterEnd(startingMonth=12)).sum()
quarterly.index = quarterly.index.to_period('Q')
print("\nКвартальные продажи:\n", quarterly)

df['Previous_Day'] = df['Sales'].shift(1)
df['Daily_Change'] = df['Sales'] - df['Previous_Day']
print("\nПродажи с дневным изменением:\n", df[['Sales', 'Previous_Day', 'Daily_Change']].head())

fig, axes = plt.subplots(2, 1, figsize = (12, 8), sharex = True)

# График дневной со скользящими средними
axes[0].plot(df.index, df['Sales'], color = 'gray', alpha = 0.4, label = 'Дневные')
axes[0].plot(df.index, df['Rolling_7'], label = 'Скользящее среднее (7)', color = 'blue')
axes[0].plot(df.index, df['Rolling_30'], label = 'Скользящее среднее (30)', color = 'red')
axes[0].set_ylabel('Продажи, шт.')
axes[0].legend()
axes[0].grid(True)
axes[0].set_title('Дневные продажи и скользящие средние')

# Визуализация - месячные продажи
axes[1].bar(monthly_sales.index, monthly_sales.values, width = 20, color = 'orange', edgecolor = 'black')
axes[1].set_ylabel('Продажи за месяц, шт.')
axes[1].set_xlabel('Дата')
axes[1].grid(axis = 'y', linestyle = ':')
axes[1].set_title('Суммарные продажи по месяцам')

plt.tight_layout()
plt.savefig('time_series_analysis.png')
plt.close()
