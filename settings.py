from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    groq_api_key: str = "your_api_key_here"
    model: str = "llama-3.3-70b-versatile"
    input_file: str = "netflix_titles.csv"
    output_csv: str = "results.csv"
    output_json: str = "results.json"
    max_rows: int = 10

    model_config = {"env_file": ".env"}


settings = Settings()