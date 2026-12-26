import os
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("LLM_BASE_URL", "").rstrip("/")
API_KEY = os.getenv("LLM_API_KEY", "")
MODEL = os.getenv("LLM_MODEL", "qwen3.6-27b")


def ask_qwen(message: str, habits: list) -> str:
    if not BASE_URL or not API_KEY:
        raise RuntimeError("Не настроены параметры Qwen API")

    system_prompt = """
Ты — HabitMind AI, дружелюбный персональный AI Coach.

Твоя задача:
- помогать пользователю формировать полезные привычки;
- анализировать список его привычек;
- давать конкретные и реалистичные рекомендации;
- поддерживать пользователя без осуждения;
- отвечать на русском языке.

Учитывай реальные данные о привычках.
Не придумывай статистику и историю выполнения.
Если данных недостаточно, честно скажи об этом.
"""

    session = requests.Session()
    session.trust_env = False

    response = session.post(
        f"{BASE_URL}/chat/completions",
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        f"Мои привычки: {habits}\n\n"
                        f"Мой вопрос: {message}"
                    ),
                },
            ],
            "temperature": 0.7,
        },
        timeout=90,
    )

    response.raise_for_status()
    data = response.json()

    return data["choices"][0]["message"]["content"]
