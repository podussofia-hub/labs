import nltk
import string
from nltk.corpus import gutenberg, stopwords
from nltk.probability import FreqDist
from nltk.stem import PorterStemmer
import matplotlib.pyplot as plt

try:
    for package in ['gutenberg', 'stopwords']:
        try:
            nltk.data.find(f'corpora/{package}')
        except LookupError:
            if not nltk.download(package, quiet=True):
                raise LookupError(f'Немає {package}.')
    filename = 'chesterton-thursday.txt'
    if filename not in gutenberg.fileids():
        raise ValueError('Текст не знайдено у Gutenberg.')
    tokens = gutenberg.words(filename)
    words = [w.lower() for w in tokens
             if any(c.isalpha() for c in w)]
    if not words:
        raise ValueError('Текст не містить слів.')
    unique = len(set(words))
    print('ЗАВДАННЯ 3.')
    print('Текст:', filename)
    print('Кількість слів:', len(words))
    print('Кількість унікальних слів:', unique)
    print('Різниця:', len(words) - unique)
    print(f'Частка унікальних: {unique / len(words):.2%}')
except (LookupError, OSError, ValueError) as error:
    print(f'Помилка завантаження тексту: {error}')
    raise SystemExit(1)

print('\nЗАВДАННЯ 4.')
top_ten = FreqDist(words).most_common(10)
print('10 найбільш уживаних слів:')
for word, count in top_ten:
    print(word, count)
labels, counts = zip(*top_ten)
plt.figure(figsize=(8, 5))
plt.bar(labels, counts)
plt.title('10 найбільш уживаних слів')
plt.xlabel('Слово')
plt.ylabel('Кількість повторень')
plt.tight_layout()
plt.show()

print('\nЗАВДАННЯ 5.')
stop_words = set(stopwords.words('english'))
table = str.maketrans('', '', string.punctuation)
stripped = [w.translate(table).lower() for w in tokens]
stripped = [w for w in stripped
            if w.isalpha() and w not in stop_words]
if not stripped:
    print('Помилка: після очищення не залишилося слів.')
    raise SystemExit(1)
top_ten = FreqDist(stripped).most_common(10)
print('10 слів після очищення:')
for word, count in top_ten:
    print(word, count)
labels, counts = zip(*top_ten)
plt.figure(figsize=(8, 5))
plt.bar(labels, counts)
plt.title('10 слів після видалення '
          'стоп-слів і пунктуації')
plt.xlabel('Слово')
plt.ylabel('Кількість повторень')
plt.tight_layout()
plt.show()

print('\nЗАВДАННЯ 6.')
stemmer = PorterStemmer()
stems = [stemmer.stem(word) for word in stripped]
top_ten = FreqDist(stems).most_common(10)
print('10 найбільш уживаних основ слів після стемінгу:')
for word, count in top_ten:
    print(word, count)
