from pathlib import Path
from xml.sax.saxutils import escape
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, Image, PageBreak
)


class Звіт:
    def __init__(self, таблиця, ім_я, поріг, папка):
        self._таблиця = таблиця
        self._ім_я = ім_я
        self._поріг = поріг
        self._папка = папка
        бали = таблиця['Бал']
        self.середній = бали.mean()
        self.мінімум = бали.min()
        self.максимум = бали.max()
        self.складено = int(бали.ge(поріг).sum())

    # Побудова та збереження двох діаграм
    def графіки(self):
        t = self._таблиця
        plt.rcParams['font.family'] = 'DejaVu Sans'
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.barh(t['Дисципліна'], t['Бал'], label='Бал')
        ax.axvline(self._поріг, color='red',
                   linestyle='--', label='Прохідний бал')
        ax.invert_yaxis()
        ax.set(xlim=(0, 100), xlabel='Бал',
               ylabel='Дисципліна', title='Успішність')
        ax.grid(axis='x', alpha=0.3)
        ax.legend(loc='upper center',
                  bbox_to_anchor=(0.5, -0.13), ncol=2)
        fig.tight_layout()
        fig.savefig(self._папка / 'бали.png', dpi=150)
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(6, 4))
        кількості = [self.складено,
                     len(t) - self.складено]
        ax.pie(кількості, autopct=lambda p: (
            f'{p:.1f}%' if p > 0 else ''
        ), startangle=90)
        ax.legend(['Складено', 'Не складено'],
                  loc='center left',
                  bbox_to_anchor=(1, 0.5))
        ax.set_title('Розподіл результатів')
        fig.tight_layout()
        fig.savefig(self._папка / 'розподіл.png', dpi=150)
        plt.close(fig)

    # Формування PDF з підтримкою українських літер
    def pdf(self):
        шрифт = Path(matplotlib.get_data_path())
        шрифт = шрифт / 'fonts' / 'ttf' / 'DejaVuSans.ttf'
        pdfmetrics.registerFont(TTFont('UA', str(шрифт)))
        стиль = ParagraphStyle('Текст', fontName='UA',
                               fontSize=11, leading=15)
        заголовок = ParagraphStyle(
            'Назва', fontName='UA', fontSize=18,
            leading=23, alignment=1, spaceAfter=14
        )
        документ = SimpleDocTemplate(
            str(self._папка / 'звіт.pdf'), pagesize=A4,
            leftMargin=42, rightMargin=42,
            topMargin=42, bottomMargin=42
        )
        елементи = [Paragraph('Звіт про успішність',
                              заголовок)]
        відомості = [f'Студент: {escape(self._ім_я)}',
                     f'Прохідний бал: {self._поріг}',
                     f'Середній бал: {self.середній:.2f}',
                     f'Мінімальний бал: {self.мінімум}',
                     f'Максимальний бал: {self.максимум}',
                     f'Складено: {self.складено} із '
                     f'{len(self._таблиця)}']
        for рядок in відомості:
            елементи.append(Paragraph(рядок, стиль))
        елементи.append(Spacer(1, 12))
        рядки = [['Дисципліна', 'Бал', 'Статус']]
        записи = self._таблиця.itertuples(
            index=False, name=None
        )
        for назва, бал, статус in записи:
            рядки.append([Paragraph(escape(назва), стиль),
                          str(бал), статус])
        таблиця = Table(рядки, colWidths=[290, 55, 145],
                        repeatRows=1)
        таблиця.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'UA'),
            ('BACKGROUND', (0, 0), (-1, 0),
             colors.lightgrey),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN', (1, 0), (1, -1), 'CENTER')
        ]))
        елементи.extend([таблиця, PageBreak()])
        елементи.append(Paragraph('Діаграми', заголовок))
        for файл, ширина, висота in [
            ('бали.png', 468, 260),
            ('розподіл.png', 330, 220)
        ]:
            елементи.append(Image(
                str(self._папка / файл),
                width=ширина, height=висота
            ))
        документ.build(елементи)

    def зберегти(self):
        self._папка.mkdir(parents=True, exist_ok=False)
        self._таблиця.to_csv(
            self._папка / 'результати.csv', sep=';',
            index=False, encoding='utf-8-sig'
        )
        self._таблиця.to_json(
            self._папка / 'результати.json',
            orient='records', force_ascii=False, indent=2
        )
        self.графіки()
        self.pdf()
