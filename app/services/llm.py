import json
import logging

import httpx

from app.config import (
    AI_ENABLED,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    LLM_TIMEOUT
)

logger = logging.getLogger(__name__)


def call_gemini(prompt, system_instruction=""):
    """
    Send a request to Gemini.
    Return a JSON dictionary or None on failure.
    """

    # Rules mode or missing API key
    if not AI_ENABLED:
        return None

    url = (
        "https://generativelanguage.googleapis.com"
        f"/v1beta/models/{GEMINI_MODEL}:generateContent"
    )

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY
    }

    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 1024,
            "responseMimeType": "application/json"
        }
    }

    if system_instruction:
        payload["systemInstruction"] = {
            "parts": [
                {"text": system_instruction}
            ]
        }

    try:
        response = httpx.post(
            url,
            headers=headers,
            json=payload,
            timeout=LLM_TIMEOUT
        )

        response.raise_for_status()

        data = response.json()

        parts = data["candidates"][0]["content"]["parts"]

        result = "".join(
            part.get("text", "")
            for part in parts
            if not part.get("thought", False)
        )

        parsed = json.loads(result)

        if not isinstance(parsed, dict):
            return None

        return parsed

    except (
        httpx.HTTPError,
        ValueError,
        KeyError,
        IndexError,
        TypeError
    ) as error:

        logger.warning(
            "Gemini request failed: %s. Using rules fallback.",
            type(error).__name__
        )

        return None