from pathlib import Path
from urllib.request import urlopen
from urllib.error import URLError
import pandas as pd

folder = Path(__file__).resolve().parent
sources = {
    'life_expectancy.csv': [
        'https://raw.githubusercontent.com/podussofia-hub/'
        'labs/main/lab5_6/life_expectancy.csv'
    ],
    'comptage_velo_2018.csv': [
        'https://donnees.montreal.ca/dataset/'
        'f170fecc-18db-44bc-b4fe-5b0b6d2c7297/resource/'
        'eea2434f-32b3-4dc5-9035-f1642509f0e7/download/'
        'comptage_velo_2018.csv',
        'https://donnees.montreal.ca/dataset/'
        '142ff2e9-7d0a-47d6-b4f6-dfeb97041daf/resource/'
        'c4079991-84d6-4644-8703-0320ee02305b/download/'
        'comptage_velo_2018.csv'
    ]
}

for name, urls in sources.items():
    path = folder / name
    if path.exists():
        print(f'Файл уже є: {name}')
        continue
    temp = path.with_suffix('.tmp')
    for url in urls:
        try:
            with urlopen(url, timeout=30) as response:
                temp.write_bytes(response.read())
            frame = pd.read_csv(temp, sep=None,
                                engine='python', nrows=3,
                                encoding='utf-8-sig')
            required = ('Country' if name.startswith('life')
                        else 'Date')
            if required not in frame or frame.empty:
                raise ValueError('Невірний формат даних.')
            temp.replace(path)
            print(f'Завантажено: {name}')
            break
        except (OSError, URLError, ValueError,
                pd.errors.ParserError) as error:
            print(f'Помилка завантаження: {error}')
            temp.unlink(missing_ok=True)
    else:
        print(f'Додайте файл вручну: {name}')
