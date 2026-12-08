from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# 1. Графики функций
x = np.linspace(-2*np.pi, 2*np.pi, 400)  # 400 точек от -2п до 2п
y_sin = np.sin(x)
y_cos = np.cos(x)
y_tan = np.tan(x)

# Ограничим тангенс, чтобы избежать ухода в бесконечность
y_tan_limited = np.where(np.abs(y_tan) > 10, np.nan, y_tan)

plt.figure(figsize=(10, 5))
plt.plot(x, y_sin, label='sin(x)', color='blue')
plt.plot(x, y_cos, label='cos(x)', linestyle='--', color='red')
plt.plot(x, y_tan_limited, label='tan(x)', linestyle=':', color='green', linewidth=1)
plt.axhline(0, color='black', linewidth=0.5) # Ось Х
plt.axvline(0, color='black', linewidth=0.5) # Ось У
plt.xlabel('x')
plt.ylabel('f(x)')
plt.title('Тригонометрические функции')
plt.ylim(-2, 2) # Ограничиваем Ось У, чтобы тангенс не растягивал
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig('trig_functions.png')
plt.close()

# 2. Гистограмма
# Генерируем выборки из разных распределений
np.random.seed(2023)
normal_data = np.random.normal(loc=0, scale=1, size=1000) # Нормально
uniform_data = np.random.uniform(-3, 3, size=1000) # Равномерно
exp_data = np.random.exponential(scale=1.5,size=1000) # Экспоненционально

fig, axes = plt.subplots(1, 3, figsize=(14, 4)) # 3 строки и 3 столбца

axes[0].hist(normal_data, bins=30, color='skyblue', edgecolor='black', alpha=0.7)
axes[0].set_title('Нормальное распределение')
axes[0].set_xlabel('Значение')
axes[0].set_ylabel('Частота')

axes[1].hist(uniform_data, bins=30, color='salmon', edgecolor='black', alpha=0.7)
axes[1].set_title('Равномерное распределение')
axes[1].set_xlabel('Значение')

axes[2].hist(exp_data, bins=30, color='salmon', edgecolor='black', alpha=0.7)
axes[2].set_title('Экспоненциальное распределение')
axes[2].set_xlabel('Значение')

for ax in axes:
    ax.grid(axis='y', linestyle='-', alpha=0.6)

plt.suptitle('Сравнение распределений', fontsize=16)
plt.tight_layout(rect=[0, 0, 1, 0.93])
plt.savefig('histograms.png')
plt.close()
