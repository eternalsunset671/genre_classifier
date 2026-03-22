import csv
import json
import sys
import time
from pathlib import Path

import requests
from settings import settings

GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

GENRE_LIST = [
    "Action & Adventure",
    "Animation",
    "Comedy",
    "Crime",
    "Documentary",
    "Drama",
    "Family",
    "Fantasy",
    "Horror",
    "Musical",
    "Mystery",
    "Romance",
    "Sci-Fi",
    "Thriller",
    "War",
    "Western",
    "Reality TV",
    "Stand-Up Comedy",
    "Other",
]

SYSTEM_PROMPT = f"""You are a movie/TV show genre classifier.
Given a title, type (Movie or TV Show), and description, predict 1-3 genres from this list:
{json.dumps(GENRE_LIST)}

Respond ONLY with valid JSON in this exact format:
{{"genres": ["Genre1", "Genre2"], "confidence": 0.85, "reasoning": "brief explanation"}}

Rules:
- Pick 1 to 3 genres that best match the description.
- Confidence is a float from 0.0 to 1.0.
- Use only genres from the provided list.
- Keep reasoning under 30 words."""


def classify_genre(title: str, content_type: str, description: str) -> dict:
    """Отправляет запрос в Groq API и возвращает предсказание жанров."""
    user_message = f"Title: {title}\nType: {content_type}\nDescription: {description}"

    headers = {
        "Authorization": f"Bearer {settings.groq_api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": settings.model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        "temperature": 0.1,
        "max_tokens": 200,
        "response_format": {"type": "json_object"},
    }

    response = requests.post(GROQ_API_URL, headers=headers, json=payload, timeout=30)
    response.raise_for_status()

    data = response.json()
    content = data["choices"][0]["message"]["content"]
    return json.loads(content)


def read_input(filepath: str, max_rows: int) -> list[dict]:
    """Читает CSV и возвращает список записей."""
    rows = []
    with open(filepath, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            if i >= max_rows:
                break
            if row.get("description"):
                rows.append(row)
    return rows


def save_results(results: list[dict], csv_path: str, json_path: str):
    """Сохраняет результаты в CSV и JSON."""
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    fieldnames = [
        "show_id",
        "type",
        "title",
        "description",
        "original_genres",
        "predicted_genres",
        "confidence",
        "reasoning",
    ]
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            writer.writerow({
                "show_id": r["show_id"],
                "type": r["type"],
                "title": r["title"],
                "description": r["description"],
                "original_genres": r["original_genres"],
                "predicted_genres": "; ".join(r["predicted_genres"]),
                "confidence": r["confidence"],
                "reasoning": r["reasoning"],
            })


def main():
    if not settings.groq_api_key or settings.groq_api_key == "your_api_key_here":
        print("Ошибка: укажите GROQ_API_KEY в файле .env")
        print("  Получить ключ: https://console.groq.com/keys")
        sys.exit(1)

    script_dir = Path(__file__).parent
    input_path = script_dir / settings.input_file

    print(f"Чтение данных из {input_path}...")
    rows = read_input(str(input_path), settings.max_rows)
    print(f"Загружено {len(rows)} записей\n")

    results = []

    for i, row in enumerate(rows, 1):
        title = row["title"]
        content_type = row["type"]
        description = row["description"]
        original_genres = row.get("listed_in", "")

        print(f"[{i}/{len(rows)}] {title}...", end=" ", flush=True)

        try:
            prediction = classify_genre(title, content_type, description)
            result = {
                "show_id": row["show_id"],
                "type": content_type,
                "title": title,
                "description": description,
                "original_genres": original_genres,
                "predicted_genres": prediction.get("genres", []),
                "confidence": prediction.get("confidence", 0),
                "reasoning": prediction.get("reasoning", ""),
            }
            results.append(result)
            genres_str = ", ".join(result["predicted_genres"])
            print(f"→ {genres_str} (conf: {result['confidence']})")

        except requests.exceptions.HTTPError as e:
            print(f"Ошибка API: {e}")
            if e.response is not None and e.response.status_code == 429:
                print("  Превышен лимит запросов. Ожидание 10 секунд...")
                time.sleep(10)
        except (json.JSONDecodeError, KeyError) as e:
            print(f"Ошибка парсинга ответа: {e}")

        time.sleep(1)

    if results:
        csv_out = script_dir / settings.output_csv
        json_out = script_dir / settings.output_json
        save_results(results, str(csv_out), str(json_out))
        print(f"\nГотово! Обработано {len(results)} записей.")
        print(f"  CSV: {csv_out}")
        print(f"  JSON: {json_out}")
    else:
        print("\nНет результатов для сохранения.")


if __name__ == "__main__":
    main()
