from pathlib import Path
import numpy as np
import pandas as pd


grades = pd.Series([4.5, 3.8, 4.9, 4.2], index = ['Иванов', 'Петров', 'Сидоров', 'Козлов'], name = 'Средний балл')
print("Series - оценки:\n", grades)
print("Средний балл по группе:", grades.mean())
print("Студенты с баллом выше 4.0:\n", grades[grades > 4.0])

data = {
    'Name' : ['Анна', "Борис", 'Виктор', 'Галина', 'Дмитрий'],
    'Age' : [25, 32, 28, 35, 29],
    'Department' : ['IT', 'HR', 'IT', 'Finance', 'HR'],
    'Salary' : [60000, 50000, 75000, 80000, 52000],
    'Experience' : [3, 8, 5, 12, 4]
}

df = pd.DataFrame(data)
print("\nDataFrame сотрудников: \n", df)
print("\nИнформация о данных:")
df.info()

print("\nОписательная статистика числовых столбцов:\n", df.describe())
print("\nСредняя зарплата по отделам:\n", df.groupby('Department')['Salary'].mean())

filtered = df[(df['Age'] > 28) & (df['Salary'] > 55000)]
print('\nСотрудники Age > 28 и Salary > 55000:\n', filtered)

df['Salary_with_bonus'] = (df['Salary'] * 1.10).round(2)
print("\nБаза с бонусом:\n", df)

sorted_df = df.sort_values('Experience', ascending=False).reset_index(drop = True)
print("\nСортировка по стажу (убывание):\n", sorted_df)

print("\nИспользование .iloc[0, 2]:", sorted_df.iloc[0, 2])
print("Использование .loc[1, 'Salary]:", sorted_df.loc[1, 'Salary'])
