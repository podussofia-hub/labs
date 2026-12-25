import re
from decimal import Decimal, InvalidOperation
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
FILE_1 = FOLDER / "TF14_1.txt"
FILE_2 = FOLDER / "TF14_2.txt"
NUMBER = re.compile(
    r"(?<![\d.,+-])"
    r"[+-]?(?:\d+(?:[.,]\d+)?|[.,]\d+)"
    r"(?:[eE][+-]?\d+)?"
    r"(?![\dEe]|[.,]\d)"
)


def create_source_file(file_name):
    print("Введіть текст. Порожній рядок завершує введення.")
    lines = []
    while True:
        line = input(f"Рядок {len(lines) + 1}: ")
        if line.strip():
            lines.append(line)
        elif lines:
            break
        else:
            print("Введіть хоча б один непорожній рядок.")
    file_name.write_text("\n".join(lines) + "\n", encoding="utf-8")


def process_file(source_file, target_file):
    text = source_file.read_text(encoding="utf-8")
    numbers = NUMBER.findall(text)
    target_file.write_text(" ".join(numbers), encoding="utf-8")


def show_maximum(file_name):
    numbers = file_name.read_text(encoding="utf-8").split()
    if not numbers:
        print("У тексті не знайдено чисел.")
        return
    print("Знайдені числа:", *numbers)
    largest = max(numbers, key=lambda x: Decimal(x.replace(",", ".")))
    print("Найбільше значення:", largest)


def main():
    try:
        create_source_file(FILE_1)
        process_file(FILE_1, FILE_2)
        show_maximum(FILE_2)
    except OSError as error:
        name = Path(error.filename or "файл").name
        print("Помилка доступу до файлу:", name)
    except UnicodeError:
        print("Помилка кодування тексту. Використовуйте UTF-8.")
    except InvalidOperation:
        print("Не вдалося обробити число. Перевірте його запис.")
    except (EOFError, KeyboardInterrupt):
        print("\nВведення перервано.")


if __name__ == "__main__":
    main()
