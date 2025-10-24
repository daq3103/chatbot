import time
from typing import Any, Dict, List

from openai import OpenAI, APIConnectionError, RateLimitError
from config import settings


openai_client = OpenAI(
    base_url=settings.openai_base_url,
    api_key=settings.openai_api_key,
)


def chat_with_retry(
    messages: List[Dict[str, str]],
    model: str,
    temperature: float = 0.3,
    top_p: float = 1.0,
    timeout_seconds: float = 30,
    max_retries: int = 3,
) -> str:

    last_error: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            response = openai_client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                top_p=top_p,
                timeout=timeout_seconds,
            )
            return response.choices[0].message.content or ""
        except (APIConnectionError, RateLimitError) as e:
            last_error = e
            # Exponential backoff with jitter
            sleep_s = min(2 ** (attempt - 1), 8) + (0.1 * attempt)
            time.sleep(sleep_s)
        except Exception as e:  # Unknown/other server errors
            last_error = e
            break
    raise RuntimeError(f"OpenAI chat failed after {max_retries} attempts: {last_error}")
