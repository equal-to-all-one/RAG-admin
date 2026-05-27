from dataclasses import dataclass
from typing import Iterable

import requests
from django.conf import settings


class ChatProviderError(Exception):
    pass


@dataclass
class ChatCompletionResult:
    answer: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None


class BaseChatProvider:
    def complete(self, messages: Iterable[dict]) -> ChatCompletionResult:
        raise NotImplementedError


class FakeChatProvider(BaseChatProvider):
    def complete(self, messages: Iterable[dict]) -> ChatCompletionResult:
        user_message = next((message["content"] for message in reversed(list(messages)) if message["role"] == "user"), "")
        return ChatCompletionResult(answer=f"Fake Qwen answer: {user_message[:160]}", prompt_tokens=0, completion_tokens=0, total_tokens=0)


class OpenAICompatibleChatProvider(BaseChatProvider):
    def __init__(self, api_base_url: str, api_key: str, model: str, temperature: float, max_tokens: int, timeout: int):
        self.api_base_url = api_base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

    def complete(self, messages: Iterable[dict]) -> ChatCompletionResult:
        if not self.api_base_url or not self.api_key:
            raise ChatProviderError("Chat API base URL and API key are required.")

        try:
            response = requests.post(
                f"{self.api_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.model,
                    "messages": list(messages),
                    "temperature": self.temperature,
                    "max_tokens": self.max_tokens,
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            payload = response.json()
        except requests.RequestException as exc:
            raise ChatProviderError(str(exc)) from exc

        try:
            answer = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ChatProviderError("Chat provider returned an invalid response.") from exc

        usage = payload.get("usage") or {}
        return ChatCompletionResult(
            answer=answer,
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
            total_tokens=usage.get("total_tokens"),
        )


def get_chat_provider() -> BaseChatProvider:
    provider = settings.CHAT_PROVIDER.lower()
    if provider == "fake":
        return FakeChatProvider()
    if provider in {"dashscope", "aliyun", "bailian", "qwen"}:
        return OpenAICompatibleChatProvider(
            api_base_url=settings.CHAT_DASHSCOPE_BASE_URL,
            api_key=settings.CHAT_DASHSCOPE_API_KEY,
            model=settings.CHAT_MODEL,
            temperature=settings.CHAT_TEMPERATURE,
            max_tokens=settings.CHAT_MAX_TOKENS,
            timeout=settings.CHAT_TIMEOUT,
        )
    if provider in {"openai_compatible", "openai-compatible", "openai"}:
        return OpenAICompatibleChatProvider(
            api_base_url=settings.CHAT_API_BASE_URL,
            api_key=settings.CHAT_API_KEY,
            model=settings.CHAT_MODEL,
            temperature=settings.CHAT_TEMPERATURE,
            max_tokens=settings.CHAT_MAX_TOKENS,
            timeout=settings.CHAT_TIMEOUT,
        )
    raise ChatProviderError(f"Unsupported chat provider: {settings.CHAT_PROVIDER}")
