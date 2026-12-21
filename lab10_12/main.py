from pathlib import Path
from datetime import datetime
import pandas as pd
from data import Дані, ціле, текст
from report import Звіт


def main():
    основа = Path(__file__).resolve().parent
    print('ФОРМУВАННЯ PDF-ЗВІТУ ПРО УСПІШНІСТЬ')
    # Вибір джерела даних та оброблення помилок
    while True:
        print('\n1 - Введення з клавіатури')
        print('2 - Завантаження CSV')
        print('0 - Вихід')
        вибір = ціле('Ваш вибір: ', 0, 2)
        if вибір == 0:
            return
        try:
            if вибір == 1:
                дані = Дані.з_клавіатури()
            else:
                назва = текст('Назва або шлях CSV: ', 300)
                дані = Дані.з_файлу(основа / назва)
            break
        except FileNotFoundError:
            print('Помилка: файл не знайдено.')
        except (OSError, ValueError,
                pd.errors.ParserError) as помилка:
            print(f'Помилка читання: {помилка}')

    ім_я = текст('Ім’я студента: ', 60)
    поріг = ціле('Прохідний бал (1-100): ', 1, 100)
    таблиця = дані.аналіз(поріг)
    print('\nРезультати аналізу:')
    print(таблиця.to_string(index=False))
    час = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    папка = основа / 'results' / час
    звіт = Звіт(таблиця, ім_я, поріг, папка)
    print(f'Середній бал: {звіт.середній:.2f}')
    print(f'Складено: {звіт.складено} із {len(таблиця)}')
    print('Формування файлів...')
    звіт.зберегти()
    print('Створено PDF, CSV, JSON та два PNG.')
    print(f'Результати збережено: {папка}')


if __name__ == '__main__':
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print('\nРоботу перервано.')
    except Exception as помилка:
        print(f'Помилка виконання: {помилка}')
        raise SystemExit(1)
