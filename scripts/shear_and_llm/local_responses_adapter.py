"""Drop-in OpenAI Responses API adapter backed by a local Ollama server.

Implements the exact minimal client surface used by formalgen.composition,
formalgen.simulation, and formalgen.testing:
  - client.files.create(file=..., purpose=...) -> object with .id
  - client.with_options(...).responses.create(**call, extra_headers=...) -> object with .model_dump(mode="json")
  - client.with_options(...).responses.retrieve(response_id) -> object with .model_dump(mode="json")

This lets us execute the unmodified upstream FormalGen codebase against local
open-weights models (e.g., Qwen3-30B-A3B-Instruct via Ollama) with full call
logging, SHA-256 receipts, and deterministic seed control.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
import urllib.request
from dataclasses import dataclass
from typing import Any
from uuid import uuid4


@dataclass
class _UploadedFile:
    id: str


class _LocalFilesAPI:
    def create(self, file, purpose: str = "user_data") -> _UploadedFile:
        data = file.read()
        digest = hashlib.sha256(data).hexdigest()[:16]
        return _UploadedFile(id=f"local-file-{digest}")


@dataclass
class _ResponseObject:
    payload: dict[str, Any]

    def model_dump(self, mode: str = "json") -> dict[str, Any]:
        return self.payload


def _extract_json_text(raw: str) -> str:
    """Clean markdown fences if a local model wraps JSON despite format=json."""
    text = raw.strip()
    # Strip <think>...</think> blocks if any thinking model emits them
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    # Validate JSON; if invalid, attempt to extract outermost {...}
    try:
        json.loads(text)
        return text
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end > start:
            candidate = text[start : end + 1]
            json.loads(candidate)
            return candidate
        raise


class _LocalResponsesAPI:
    def __init__(self, adapter: "LocalOllamaResponsesAdapter"):
        self.adapter = adapter

    def create(
        self,
        *,
        model: str,
        instructions: str = "",
        input: list[dict[str, Any]] | str = "",
        max_output_tokens: int | None = None,
        extra_headers: dict[str, str] | None = None,
        **kwargs: Any,
    ) -> _ResponseObject:
        messages: list[dict[str, str]] = []
        if instructions:
            messages.append({"role": "system", "content": instructions})
        if isinstance(input, str):
            messages.append({"role": "user", "content": input})
        else:
            for item in input:
                role = item.get("role", "user")
                content = item.get("content", "")
                if isinstance(content, str):
                    messages.append({"role": role, "content": content})
                elif isinstance(content, list):
                    parts = []
                    for block in content:
                        btype = block.get("type")
                        if btype == "input_text":
                            parts.append(block.get("text", ""))
                        elif btype == "input_file":
                            # Omit binary file_id so the local model uses the exact source_id
                            # (e.g., "primary") shown in the adjacent input_text header.
                            continue
                    messages.append({"role": role, "content": "\n\n".join(p for p in parts if p)})

        target_model = self.adapter.model_override or model
        num_predict = min(int(max_output_tokens or self.adapter.max_tokens), self.adapter.max_tokens)
        body = {
            "model": target_model,
            "messages": messages,
            "stream": False,
            "format": "json",
            "options": {
                "num_ctx": self.adapter.num_ctx,
                "num_predict": num_predict,
                "temperature": self.adapter.temperature,
                "seed": self.adapter.seed,
            },
        }
        t0 = time.perf_counter()
        req = urllib.request.Request(
            f"{self.adapter.ollama_host.rstrip('/')}/api/chat",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        # Bypass any HTTP_PROXY for localhost Ollama
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=self.adapter.timeout_s) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        elapsed_s = time.perf_counter() - t0

        raw_text = data.get("message", {}).get("content", "")
        clean_text = _extract_json_text(raw_text)
        resp_id = f"local-resp-{uuid4().hex[:12]}"
        payload = {
            "id": resp_id,
            "object": "response",
            "status": "completed",
            "model": target_model,
            "output": [
                {
                    "type": "message",
                    "role": "assistant",
                    "content": [{"type": "output_text", "text": clean_text}],
                }
            ],
            "usage": {
                "input_tokens": data.get("prompt_eval_count"),
                "output_tokens": data.get("eval_count"),
                "elapsed_s": round(elapsed_s, 3),
            },
            "local_adapter": {
                "ollama_host": self.adapter.ollama_host,
                "num_ctx": self.adapter.num_ctx,
                "temperature": self.adapter.temperature,
                "seed": self.adapter.seed,
            },
        }
        self.adapter._store[resp_id] = payload
        return _ResponseObject(payload)

    def retrieve(self, response_id: str) -> _ResponseObject:
        return _ResponseObject(self.adapter._store[response_id])


class LocalOllamaResponsesAdapter:
    """Drop-in replacement for openai.OpenAI() targeting local Ollama."""

    def __init__(
        self,
        *,
        ollama_host: str = "http://127.0.0.1:11434",
        model_override: str | None = "dengcao/Qwen3-30B-A3B-Instruct-2507:latest",
        num_ctx: int = 32768,
        max_tokens: int = 12288,
        temperature: float = 0.1,
        seed: int = 42,
        timeout_s: int = 600,
    ):
        self.ollama_host = ollama_host
        self.model_override = model_override
        self.num_ctx = num_ctx
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.seed = seed
        self.timeout_s = timeout_s
        self.files = _LocalFilesAPI()
        self.responses = _LocalResponsesAPI(self)
        self._store: dict[str, dict[str, Any]] = {}

    def with_options(self, **kwargs: Any) -> "LocalOllamaResponsesAdapter":
        return self
