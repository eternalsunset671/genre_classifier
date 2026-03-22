# Классификация жанров Netflix по описанию

Скрипт читает данные о фильмах и сериалах Netflix из CSV-файла, отправляет описание каждого тайтла в LLM (Groq API, модель Llama 3.3 70B) и получает предсказанные жанры в формате JSON. Результаты сохраняются в CSV и JSON файлы.

## Требования

- Python 3.10+
- Бесплатный API-ключ Groq — получить на https://console.groq.com/keys
- Данные от Netflix: https://www.kaggle.com/datasets/shivamb/netflix-shows

## Установка

```bash
poetry install
```

## Настройка

```
cp .env.example .env
```

Укажите API-ключ в файле `.env`:

```
GROQ_API_KEY=gsk_ваш_ключ
```

Остальные параметры в `.env` (опционально):

| Переменная   | По умолчанию              | Описание                          |
|--------------|---------------------------|-----------------------------------|
| `MODEL`      | `llama-3.3-70b-versatile` | Модель LLM                        |
| `INPUT_FILE` | `netflix_titles.csv`      | Входной CSV-файл                  |
| `OUTPUT_CSV` | `results.csv`             | Выходной CSV-файл                 |
| `OUTPUT_JSON`| `results.json`            | Выходной JSON-файл                |
| `MAX_ROWS`   | `10`                      | Количество записей для обработки  |

## Запуск

```bash
poetry run python genre_classifier.py
```

## Пример входных данных

Файл `netflix_titles.csv` (фрагмент):

| show_id | type    | title              | description                                                                 | listed_in                                    |
|---------|---------|--------------------|-----------------------------------------------------------------------------|----------------------------------------------|
| s1      | Movie   | Dick Johnson Is Dead | As her father nears the end of his life, filmmaker Kirsten Johnson stages his death in inventive and comical ways... | Documentaries |
| s3      | TV Show | Ganglands          | To protect his family from a powerful drug lord, skilled thief Mehdi and his expert team of robbers are pulled into a violent and deadly turf war. | Crime TV Shows, International TV Shows, TV Action & Adventure |



## Пример выходных данных

### results.json

```json
[
  {
    "show_id": "s1",
    "type": "Movie",
    "title": "Dick Johnson Is Dead",
    "description": "As her father nears the end of his life, filmmaker Kirsten Johnson stages his death in inventive and comical ways to help them both face the inevitable.",
    "original_genres": "Documentaries",
    "predicted_genres": [
      "Comedy",
      "Documentary"
    ],
    "confidence": 0.9,
    "reasoning": "Comical death scenes"
  },
]
```

### results.csv

| show_id | type  | title                | original_genres | predicted_genres          | confidence | reasoning         |
|---------|-------|----------------------|-----------------|---------------------------|------------|-------------------|
| s1      | Movie | Dick Johnson Is Dead | Documentaries   | Comedy; Documentary | 0.9       | Comical death scenes |

## Как это работает

1. Скрипт читает `netflix_titles.csv` (первые `MAX_ROWS` записей).
2. Для каждой записи формирует промпт с названием, типом и описанием.
3. Отправляет запрос в Groq API с включённым JSON-режимом (`response_format: json_object`).
4. LLM возвращает 1–3 предсказанных жанра, уверенность и краткое обоснование.
5. Результаты сохраняются в `results.csv` и `results.json`.
