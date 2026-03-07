from __future__ import annotations

import os

import requests
from openai import OpenAI
from anthropic import Anthropic


class LLMClient:
    def __init__(self) -> None:
        self.provider = os.getenv("LLM_PROVIDER", "openai").lower()
        self.debug = os.getenv("AGENT_DEBUG", "0") == "1"

        if self.provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                raise ValueError("OPENAI_API_KEY is missing")
            self.client = OpenAI(api_key=api_key)
            self.model = os.getenv("OPENAI_MODEL", "gpt-4.1")
            return

        if self.provider == "openrouter":
            api_key = os.getenv("OPENROUTER_API_KEY")
            if not api_key:
                raise ValueError("OPENROUTER_API_KEY is missing")

            # Defaults tuned for inexpensive, general coding work via OpenRouter
            self.base_url = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api")
            self.model = os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-haiku")
            self._openrouter_api_key = api_key

            # Optional headers recommended by OpenRouter for attribution/rate limits
            self._openrouter_referer = os.getenv("OPENROUTER_REFERER") or None
            self._openrouter_title = os.getenv("OPENROUTER_TITLE") or "mini-coding-agent"
            return

        if self.provider == "anthropic":
            api_key = os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("ANTHROPIC_API_KEY is missing")
            self.client = Anthropic(api_key=api_key)
            # Explicit default model; can be overridden via ANTHROPIC_MODEL
            # Use Haiku for cheaper, high-iteration POC runs
            self.model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest")
            return

        if self.provider == "ollama":
            self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            self.model = os.getenv("OLLAMA_MODEL", "mistral")
            return

        raise ValueError(
            "Unsupported LLM_PROVIDER. Use 'openai', 'openrouter', 'anthropic', or 'ollama'."
        )

    def complete(self, prompt: str) -> str:
        if self.debug:
            print(f"[LLM] provider={self.provider} model={self.model}")
            print(f"[LLM] prompt_chars={len(prompt)}")
            print("[LLM] prompt_preview_start")
            print(prompt[:2000])
            print("[LLM] prompt_preview_end")

        if self.provider == "openai":
            response = self.client.responses.create(
                model=self.model,
                input=prompt,
            )
            text = response.output_text
            if self.debug:
                print(f"[LLM] response_chars={len(text)}")
                print("[LLM] response_preview_start")
                print(text[:2000])
                print("[LLM] response_preview_end")
            return text

        if self.provider == "openrouter":
            headers = {
                "Authorization": f"Bearer {self._openrouter_api_key}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
            if self._openrouter_referer:
                headers["HTTP-Referer"] = self._openrouter_referer
            if self._openrouter_title:
                headers["X-Title"] = self._openrouter_title

            response = requests.post(
                f"{self.base_url}/v1/chat/completions",
                headers=headers,
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "user", "content": prompt},
                    ],
                },
                timeout=120,
            )
            response.raise_for_status()
            data = response.json()

            # OpenAI-compatible response shape:
            # choices[0].message.content can be a string or list of content parts
            content = data["choices"][0]["message"]["content"]
            if isinstance(content, list):
                parts = []
                for part in content:
                    if isinstance(part, dict):
                        parts.append(part.get("text", ""))
                    else:
                        parts.append(str(part))
                text = "".join(parts)
            else:
                text = content

            if self.debug:
                print(f"[LLM] response_chars={len(text)}")
                print("[LLM] response_preview_start")
                print(text[:2000])
                print("[LLM] response_preview_end")
            return text

        if self.provider == "anthropic":
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                messages=[
                    {"role": "user", "content": prompt},
                ],
            )
            text_parts = []
            for block in response.content:
                # Only collect text blocks; ignore tools or other structured content
                if getattr(block, "type", None) == "text":
                    text_parts.append(block.text)
            text = "".join(text_parts)
            if self.debug:
                print(f"[LLM] response_chars={len(text)}")
                print("[LLM] response_preview_start")
                print(text[:2000])
                print("[LLM] response_preview_end")
            return text

        response = requests.post(
            f"{self.base_url}/api/generate",
            json={
                "model": self.model,
                "prompt": prompt,
                "stream": False,
            },
            timeout=120,
        )
        response.raise_for_status()
        data = response.json()
        text = data["response"]

        if self.debug:
            print(f"[LLM] response_chars={len(text)}")
            print("[LLM] response_preview_start")
            print(text[:2000])
            print("[LLM] response_preview_end")

        return text