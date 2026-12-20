from pathlib import Path
import pandas as pd

folder = Path(__file__).resolve().parent
path = folder / 'life_expectancy.csv'

try:
    df = pd.read_csv(path, sep=';', encoding='utf-8-sig')
    expected = ['Country', 'Year',
                'Life expectancy (years)']
    if list(df.columns) != expected or df.empty:
        raise ValueError('Некоректна структура CSV.')
    print('ЗАВДАННЯ 1.')
    print('\nПочаткові дані:')
    print(df.to_string(index=False))
    print('\nПерші 3 рядки:')
    print(df.head(3))
    print('\nТипи даних:')
    print(df.dtypes)
    print('\nРозмір DataFrame:', df.shape)
    print('\nОписова статистика:')
    print(df.describe())

    df = df.rename(columns={
        'Country': 'Країна', 'Year': 'Рік',
        'Life expectancy (years)': 'Тривалість життя'
    })
    col = 'Тривалість життя'
    df['Рік'] = pd.to_numeric(df['Рік'], errors='coerce')
    df[col] = pd.to_numeric(df[col], errors='coerce')
    df = df.dropna(subset=['Країна', 'Рік', col])
    df = df[df['Рік'].eq(2019) & df[col].gt(0)
            & df[col].le(120)].drop_duplicates()
    if df.empty or df['Країна'].duplicated().any():
        raise ValueError('Відсутні або дубльовані дані.')
    df['Рік'] = df['Рік'].astype(int)
    df['Відхилення від середнього'] = (
        df[col] - df[col].mean()
    )
    df['Група'] = pd.cut(
        df[col], bins=[0, 60, 70, 80, 120],
        labels=['До 60', '60-70', '70-80', '80-120'],
        right=False, include_lowest=True
    )
    df.loc[df[col].eq(120), 'Група'] = '80-120'
    print('\nДані з новим показником:')
    print(df.head(10).to_string(index=False))

    while True:
        try:
            limit = float(input(
                'Введіть мінімальну тривалість життя: '
            ).replace(',', '.'))
            if not 0 < limit <= 120:
                raise ValueError
            filtered_df = df[df[col] >= limit].copy()
            if filtered_df.empty:
                print('Немає країн із таким показником.')
                continue
            break
        except ValueError:
            print('Помилка: введіть число від 0 до 120.')

    print('\nРезультат фільтрації:')
    print(filtered_df.to_string(index=False))
    sorted_df = df.sort_values(col, ascending=False)
    print('\nРезультат сортування:')
    print(sorted_df.head(10).to_string(index=False))
    grouped_df = df.groupby('Група', observed=True).agg(
        Середнє=(col, 'mean'), Максимум=(col, 'max'),
        Мінімум=(col, 'min'), Кількість=(col, 'count')
    )
    print('\nГрупування за тривалістю життя:')
    print(grouped_df.round(2))
    print('Кількість унікальних країн:',
          df['Країна'].nunique())

    result = sorted_df.copy()
    result['Відповідає фільтру'] = result[col] >= limit
    result = result.merge(
        grouped_df.reset_index(), on='Група', how='left'
    )
    result.to_csv(folder / 'analysis_results.csv',
                  sep=';', index=False,
                  encoding='utf-8-sig')
    print('\nРезультати збережено: analysis_results.csv')
except (OSError, ValueError,
        pd.errors.ParserError) as error:
    print(f'Помилка оброблення даних: {error}')
    raise SystemExit(1)
