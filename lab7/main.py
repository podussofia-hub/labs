import csv
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

# Завдання 1. Зчитування та оброблення даних
path = Path(__file__).with_name('population.csv')
try:
    with open(path, encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        countries = reader.fieldnames
        if not countries or countries[0] != 'Рік':
            raise ValueError('Формат CSV невірний.')
        countries = countries[1:]
        rows = sorted(
            reader, key=lambda r: int(r['Рік'])
        )
        years = np.array([
            int(r['Рік']) for r in rows
        ])
        data = {}
        for country in countries:
            data[country] = np.array([
                int(r[country]) for r in rows
            ]) / 1000000
        if not rows or len(set(years)) != years.size:
            raise ValueError('Некоректні роки.')
        if any(min(v) <= 0 for v in data.values()):
            raise ValueError('Невірні значення.')
        ukraine = data['Україна']
        poland = data['Польща']
except (OSError, ValueError, KeyError, TypeError,
        csv.Error) as error:
    print(f'Помилка читання файлу: {error}')
    raise SystemExit(1)

print('ЗАВДАННЯ 1. Населення, млн осіб')
print('Рік     Україна     Польща')
for i in range(len(years)):
    print(f'{years[i]}    {ukraine[i]:.2f}'
          f'       {poland[i]:.2f}')
for country in ['Україна', 'Польща']:
    values = data[country]
    change = (values[-1] / values[0] - 1) * 100
    print(f'{country}: зміна {change:.2f}%')

# Завдання 2. Лінійний графік
print('\nЗАВДАННЯ 2.')
plt.figure(figsize=(8, 5))
plt.plot(years, ukraine, 'o-', label='Україна')
plt.plot(years, poland, 'o-', label='Польща')
plt.title('Динаміка чисельності населення')
plt.xlabel('Рік')
plt.ylabel('Чисельність населення, млн осіб')
plt.xticks(years)
plt.legend()
plt.grid(True, alpha=0.4)
plt.tight_layout()
plt.show()

# Завдання 3. Стовпчаста діаграма
print('\nЗАВДАННЯ 3.')
print('Доступні країни:', ', '.join(countries))
while True:
    country = input('Назва країни: ').strip()
    country = country.capitalize()
    if country in data:
        break
    print('Помилка: країни немає у файлі.')

plt.figure(figsize=(8, 5))
bars = plt.bar(years, data[country])
plt.bar_label(bars, fmt='%.1f', fontsize=9)
plt.title(f'Чисельність населення: {country}')
plt.xlabel('Рік')
plt.ylabel('Чисельність населення, млн осіб')
plt.xticks(years)
plt.ylim(0, max(data[country]) * 1.15)
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()

# Завдання 4. Кругова діаграма
print('\nЗАВДАННЯ 4.')
others = [c for c in countries if c != 'Україна']
print('Країни для порівняння:', ', '.join(others))
while True:
    country = input('Назва країни: ').strip()
    country = country.capitalize()
    if country in others:
        break
    print('Помилка: оберіть країну зі списку.')

while True:
    try:
        year = int(input('Введіть рік: '))
        if year in years:
            break
        print('Помилка: року немає у файлі.')
    except ValueError:
        print('Помилка: введіть ціле число.')

index = np.where(years == year)[0][0]
values = np.array([
    ukraine[index], data[country][index]
])


def func(pct, allvals):
    absolute = pct / 100 * np.sum(allvals)
    return f'{pct:.1f}%\n({absolute:.2f} млн)'


plt.figure(figsize=(6, 6))
wedges, texts, autotexts = plt.pie(
    values, labels=['Україна', country],
    autopct=lambda pct: func(pct, values),
    startangle=90
)
plt.title(f'Чисельність населення за {year} рік')
plt.setp(autotexts, size=10, weight='bold')
plt.axis('equal')
plt.tight_layout()
plt.show()