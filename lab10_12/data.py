import pandas as pd


def ціле(запит, мінімум, максимум):
    while True:
        try:
            число = int(input(запит))
            if мінімум <= число <= максимум:
                return число
        except ValueError:
            pass
        print(f'Помилка: число {мінімум}-{максимум}.')


def текст(запит, довжина):
    while True:
        рядок = input(запит).strip()
        if (0 < len(рядок) <= довжина
                and рядок.isprintable()):
            return рядок
        print(f'Помилка: введіть 1-{довжина} символів.')


class Дані:
    # Перевірка та підготовка оцінок
    def __init__(self, таблиця):
        if (list(таблиця.columns) != ['Дисципліна', 'Бал']
                or not isinstance(таблиця.index,
                                  pd.RangeIndex)):
            raise ValueError('Неправильні стовпці CSV.')
        if not 1 <= len(таблиця) <= 12:
            raise ValueError('Потрібно 1-12 записів.')
        назви = таблиця['Дисципліна'].fillna('')
        назви = назви.astype(str).str.strip()
        бали = pd.to_numeric(
            таблиця['Бал'], errors='coerce'
        )
        if (not назви.str.len().between(1, 45).all()
                or not назви.map(str.isprintable).all()
                or назви.str.casefold().duplicated().any()):
            raise ValueError('Помилкові назви дисциплін.')
        if (not бали.between(0, 100).all()
                or not бали.mod(1).eq(0).all()):
            raise ValueError('Потрібні цілі бали 0-100.')
        self._таблиця = pd.DataFrame({
            'Дисципліна': назви, 'Бал': бали.astype(int)
        })

    @classmethod
    def з_файлу(cls, шлях):
        таблиця = pd.read_csv(
            шлях, sep=';', encoding='utf-8-sig'
        )
        return cls(таблиця)

    @classmethod
    def з_клавіатури(cls):
        кількість = ціле('Кількість дисциплін: ', 1, 12)
        записи = []
        while len(записи) < кількість:
            назва = текст('Назва дисципліни: ', 45)
            if any(н.casefold() == назва.casefold()
                   for н, б in записи):
                print('Помилка: дисципліна вже є.')
                continue
            бал = ціле('Бал (0-100): ', 0, 100)
            записи.append((назва, бал))
        return cls(pd.DataFrame(
            записи, columns=['Дисципліна', 'Бал']
        ))

    # Розрахунок статусу та сортування
    def аналіз(self, поріг):
        таблиця = self._таблиця.copy()
        таблиця['Статус'] = таблиця['Бал'].apply(
            lambda б: 'Складено' if б >= поріг
            else 'Не складено'
        )
        return таблиця.sort_values(
            'Бал', ascending=False, kind='stable'
        ).reset_index(drop=True)
