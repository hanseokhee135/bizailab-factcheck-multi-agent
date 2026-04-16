from __future__ import annotations

import json
import os
from typing import Any, TypeVar

from openai import OpenAI
from pydantic import BaseModel
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential_jitter

from factcheck_mas.models import json_schema_dict

T = TypeVar("T", bound=BaseModel)


class LLMClient:
    def complete_json(self, *, prompt: str, schema_model: type[T], system_prompt: str) -> T:
        raise NotImplementedError


class OpenAIResponsesClient(LLMClient):
    def __init__(self, model_name: str) -> None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is required")
        self.client = OpenAI(api_key=api_key)
        self.model_name = model_name

    @retry(
        wait=wait_exponential_jitter(initial=1, max=20),
        stop=stop_after_attempt(5),
        retry=retry_if_exception_type(Exception),
        reraise=True,
    )
    def complete_json(self, *, prompt: str, schema_model: type[T], system_prompt: str) -> T:
        schema = json_schema_dict(schema_model)
        response = self.client.responses.create(
            model=self.model_name,
            input=[
                {"role": "system", "content": [{"type": "input_text", "text": system_prompt}]},
                {"role": "user", "content": [{"type": "input_text", "text": prompt}]},
            ],
            text={
                "format": {
                    "type": "json_schema",
                    "name": schema_model.__name__,
                    "schema": schema,
                    "strict": True,
                }
            },
        )
        if not response.output_text:
            raise ValueError("Responses API returned empty output_text")
        raw: dict[str, Any] = json.loads(response.output_text)
        return schema_model.model_validate(raw)
