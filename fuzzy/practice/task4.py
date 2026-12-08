from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import matplotlib.pyplot as plt
import numpy as np

months = np.arange(1, 13)
product_A = np.array([120, 135, 148, 162, 175, 190, 210, 225, 240, 260, 275, 300])
product_B = np.array([80, 88, 95, 100, 110, 115, 130, 140, 155, 160, 170, 185])

# 1. Линейный график (plot) с несколькими линиями
plt.figure(figsize=(10, 5))   # Размер фигуры в дюймах
plt.plot(months, product_A, marker='o', linestyle= '-', color='blue', label='Продукт А')
plt.plot(months, product_B, marker='s', linestyle= '--', color='red', label='Продукт Б')
plt.xlabel('Месяц', fontsize = 12)
plt.ylabel('Выручка, тыс. руб.', fontsize = 14)
plt.xticks(months) # Все месяца по оси Х
plt.title('Продажи по месяцам')
plt.legend()
plt.grid(True, linestyle=':', alpha=0.7)
plt.tight_layout() # Улучшает размещение элементов
plt.savefig('sales_line.png', dpi=150) # Сохраняет в файл
plt.close()

x = np.arange(len(months))
width = 0.35  # ширина столбца
 
fig, ax = plt.subplots(figsize=(10, 5))
bars1 = ax.bar(x - width/2, product_A, width, label='Продукт А', color='blue')
bars2 = ax.bar(x + width/2, product_B, width, label='Продукт Б', color='red')
ax.set_xlabel('Месяц')
ax.set_ylabel('Выручка, тыс. руб.')
ax.set_title('Сравнение выручки по продуктам')
ax.set_xticks(x)
ax.set_xticklabels(months)
ax.legend()
ax.grid(axis='y', alpha=.3)

for bar in bars1:
    height = bar.get_height()
    ax.annotate(f'{height}',
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3), textcoords="offset points",
                ha='center', va='bottom', fontsize=8)
for bar in bars2:
    height = bar.get_height()
    ax.annotate(f'{height}',
                xy=(bar.get_x() + bar.get_width() / 2, height),
                xytext=(0, 3), textcoords="offset points",
                ha='center', va='bottom', fontsize=8)
plt.tight_layout()
plt.savefig('sales_bar.png', dpi=150)
plt.close()

plt.figure(figsize=(8, 6))
sizes_A = product_A / 2  # масштабируем размер точек
scatter = plt.scatter(months, product_A, s=sizes_A, c=months, cmap='viridis', alpha=0.7)
plt.colorbar(scatter, label='Месяц')
plt.xlabel('Месяц')
plt.ylabel('Выручка (А), тыс. руб.')
plt.title('Пузырьковая диаграмма: выручка продукта А')
plt.grid(True)
plt.tight_layout()
plt.savefig('sales_scatter.png', dpi=150)
plt.close()
