from pathlib import Path
import numpy as np
import pandas as pd


url = 'titanic.csv' if Path('titanic.csv').exists() else 'https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv'
# url = 'https://raw.githubusercontent.com/datasciencedojo/datasets/master/titanic.csv'
df = pd.read_csv(url)
print("Размер датасета:", df.shape)
print("Первые 5 строк:\n", df.head())
print("\nИнформация о данных:")
df.info()

missing = df.isna().sum()
missing_percent = (missing / len(df)) * 100
print("\nПропуски в столбцах:\n", missing[missing > 0])
print("Процент пропусков:\n", missing_percent[missing_percent > 0])

df.drop(columns = ['Cabin'], inplace = True)

# Age
df['Age'] = df.groupby(['Sex', 'Pclass'])['Age'].transform(lambda x: x.fillna(x.median()))
print("\nСтолбец Age после заполнения (первые 5):", df["Age"].head().values)

# Embarked
mode_embarked = df['Embarked'].mode()[0]
df['Embarked'] = df['Embarked'].fillna(mode_embarked)
print("\nПропуски после обработки:\n", df.isna().sum()[df.isna().sum() > 0])

duplicates = df.duplicated().sum()
print(f"\nКоличество дубликатов строк: {duplicates}")
if duplicates > 0:
    df.drop_duplicates(inplace = True)

df.rename(columns = {
    'Survived':'Survival',
    'Pclass':'Ticket_Class',
    'SibSp':'Siblings_Spouse',
    'Parch':'Parents_Children'
}, inplace = True)
print("\nСтолбцы после переименования:", df.columns.tolist())

df.to_csv('titanic_cleaned.csv', index = False)
print("\nОчищенные данные сохранены в titanic_cleaned.csv")
