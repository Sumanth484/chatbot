import os
from typing import List

from openai import OpenAI
from loguru import logger

from backend.app.config import settings
from backend.app.schemas import ChatMessage


class LLMClient:
    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key, base_url=settings.base_url)
        self.model = settings.openai_model

    def chat_completion(self, messages: List[ChatMessage], temperature: float = 0.2, max_tokens: int = 800):
        payload = [m.dict() for m in messages]
        logger.debug("Sending messages to OpenAI", model=self.model, messages=payload)

        response = self.client.chat.completions.create(
            model=self.model,
            messages=payload,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        assistant_text = response.choices[0].message.content.strip()
        logger.debug("OpenAI response", reply=assistant_text)
        return assistant_text
