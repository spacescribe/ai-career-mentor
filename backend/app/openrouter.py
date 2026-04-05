from __future__ import annotations

import json
import os
from typing import Any

import httpx
from pydantic import BaseModel


OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


class OpenRouterClient:
    def __init__(self) -> None:
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.model = os.getenv("OPENROUTER_MODEL", "openai/gpt-4.1-mini")
        self.site_url = os.getenv("OPENROUTER_SITE_URL", "http://localhost:3000")
        self.app_name = os.getenv("OPENROUTER_APP_NAME", "AI Career Mentor MVP")

    def ensure_configured(self) -> None:
        if not self.api_key:
            raise RuntimeError(
                "Missing OPENROUTER_API_KEY. Configure the backend before starting a session."
            )

    async def complete_json(
        self,
        *,
        messages: list[dict[str, str]],
        schema_name: str,
        schema: dict[str, Any],
        response_model: type[BaseModel],
        temperature: float = 0.2,
        max_tokens: int = 1400,
    ) -> BaseModel:
        self.ensure_configured()

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": schema_name,
                    "strict": True,
                    "schema": schema,
                },
            },
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": self.site_url,
            "X-Title": self.app_name,
        }

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(OPENROUTER_URL, headers=headers, json=payload)

        if response.status_code >= 400:
            raise RuntimeError(
                f"OpenRouter request failed: {response.status_code} {response.text}"
            )

        data = response.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content")
        if not content:
            raise RuntimeError("OpenRouter returned an empty response.")

        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"OpenRouter returned invalid JSON: {content}") from exc

        return response_model.model_validate(parsed)
