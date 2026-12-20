from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

folder = Path(__file__).resolve().parent
path = folder / 'comptage_velo_2018.csv'

try:
    try:
        df = pd.read_csv(path, sep=None, engine='python',
                         encoding='utf-8-sig')
    except UnicodeDecodeError:
        df = pd.read_csv(path, sep=None, engine='python',
                         encoding='latin1')
    df.columns = df.columns.str.strip()
    if 'Date' not in df or df.empty:
        raise ValueError('Некоректний формат CSV-файлу.')
    dates = df['Date'].astype(str).str.strip()
    iso = dates.str.match(r'^\d{4}[-/]').all()
    df['Date'] = pd.to_datetime(dates, dayfirst=not iso,
                                errors='coerce')
    if df['Date'].isna().any():
        raise ValueError('Некоректні дати у файлі.')
    df = df[df['Date'].dt.year == 2018].copy()
    if df.empty:
        raise ValueError('Дані за 2018 рік відсутні.')
    df = df.set_index('Date').sort_index()
    df = df.loc[:, ~df.columns.str.startswith('Unnamed')]
    if df.index.normalize().duplicated().any():
        raise ValueError('Потрібні щоденні дані 2018 року.')
    for name in df.columns:
        df[name] = pd.to_numeric(df[name],
                                 errors='coerce')
    df = df.dropna(axis=1, how='all')
    if len(df.columns) < 3 or (df < 0).any().any():
        raise ValueError('Некоректні дані лічильників.')

    print('ЗАВДАННЯ 2. Велодоріжки, 2018 рік')
    print(df.head())
    df.info()
    print(df.describe().round(2))
    print('\nКількість за рік для кожної велодоріжки:')
    totals = df.sum(min_count=1)
    print(totals.to_string())
    print('Загальна кількість зафіксованих проїздів:',
          int(totals.sum()))
    print('Кількість пропусків у даних:',
          int(df.isna().sum().sum()))

    names = list(df.columns)
    for i, name in enumerate(names, 1):
        print(f'{i}. {name}')
    while True:
        try:
            selected = list(map(int, input(
                'Введіть 3 номери через пробіл: '
            ).split()))
            if (len(selected) != 3
                    or len(set(selected)) != 3
                    or not all(1 <= n <= len(names)
                               for n in selected)):
                raise ValueError
            break
        except ValueError:
            print('Помилка: потрібні 3 різні номери.')

    monthly = df.groupby(df.index.month).sum(min_count=1)
    monthly = monthly.reindex(range(1, 13))
    months = ['Січень', 'Лютий', 'Березень', 'Квітень',
              'Травень', 'Червень', 'Липень', 'Серпень',
              'Вересень', 'Жовтень',
              'Листопад', 'Грудень']
    print('\nНайпопулярніші місяці:')
    for n in selected:
        name = names[n - 1]
        month = int(monthly[name].idxmax())
        print(f'{name}: {months[month - 1]}, '
              f'{monthly.loc[month, name]:.0f} проїздів')
    name = names[selected[0] - 1]
    print(f'\nДинаміка: {name}')
    print(monthly[name].to_string())

    plt.figure(figsize=(10, 5))
    plt.plot(monthly.index, monthly[name], 'o-')
    plt.title(f'Використання велодоріжки {name}, 2018')
    plt.xlabel('Місяць')
    plt.ylabel('Кількість проїздів')
    plt.xticks(range(1, 13), months, rotation=45)
    plt.grid(alpha=0.4)
    plt.tight_layout()
    plt.show()
except (OSError, ValueError,
        pd.errors.ParserError) as error:
    print(f'Помилка оброблення даних: {error}')
    raise SystemExit(1)
