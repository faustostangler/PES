"""Ollama Local LLM-as-a-Judge Adapter for Offline Fallback Quality Evaluation.

Conforms to:
    - ADR-029: Unified LlmJudgePort, Decision-Model Evaluators, and Resilient Multi-Provider Adapters
    - SPEC-012: LLM Judge Evaluators, Multi-Provider Adapters, and Langfuse Telemetry
"""

from __future__ import annotations

import threading
from typing import Any, Final

import httpx
import structlog

from cresmo.application.ports import PromptProviderPort
from cresmo.application.ports.llm_judge_port import LlmJudgePort
from cresmo.domain.value_objects import (
    ChatPrompt,
    EvaluationContext,
    JudgeEvaluation,
)
from cresmo.infrastructure.adapters.llm_judge.prompt_judge_runner import evaluate_prompt_judge
from cresmo.infrastructure.adapters.prompts.json_provider import JsonPromptProvider
from cresmo.infrastructure.config import DEFAULT_JUDGE_OLLAMA_MODEL, DEFAULT_JUDGE_PASS_THRESHOLD
from cresmo.infrastructure.config.llm_providers import (
    DEFAULT_OLLAMA_KEEP_ALIVE,
    DEFAULT_OLLAMA_WARMUP_TIMEOUT_SECONDS,
)

logger = structlog.get_logger(__name__)

DEFAULT_OLLAMA_BASE_URL: Final[str] = "http://localhost:11434"
DEFAULT_OLLAMA_JUDGE_MODEL: Final[str] = DEFAULT_JUDGE_OLLAMA_MODEL
DEFAULT_OLLAMA_JUDGE_TIMEOUT_SECONDS: Final[float] = 120.0
OLLAMA_PROVIDER_NAME: Final[str] = "ollama"
_URL_TRAILING_SLASH: Final[str] = "/"
_OLLAMA_CHAT_PATH: Final[str] = "/api/chat"
_OLLAMA_GENERATE_PATH: Final[str] = "/api/generate"
_OLLAMA_FORMAT_JSON: Final[str] = "json"
_KEY_MODEL: Final[str] = "model"
_KEY_MESSAGES: Final[str] = "messages"
_KEY_FORMAT: Final[str] = "format"
_KEY_STREAM: Final[str] = "stream"
_KEY_KEEP_ALIVE: Final[str] = "keep_alive"
_KEY_MESSAGE: Final[str] = "message"
_KEY_CONTENT: Final[str] = "content"
_EMPTY_JSON_OBJECT_STR: Final[str] = "{}"
_WARMUP_THREAD_NAME_PREFIX: Final[str] = "ollama-judge-warmup-"


class OllamaLlmJudgeAdapter(LlmJudgePort):
    """Quality judge adapter utilizing local Ollama instance for offline fallback evaluation."""

    def __init__(
        self,
        http_client: Any | None = None,
        base_url: str = DEFAULT_OLLAMA_BASE_URL,
        model: str = DEFAULT_OLLAMA_JUDGE_MODEL,
        timeout_seconds: float = DEFAULT_OLLAMA_JUDGE_TIMEOUT_SECONDS,
        pass_threshold: float = DEFAULT_JUDGE_PASS_THRESHOLD,
        prompt_provider: PromptProviderPort | None = None,
        keep_alive: str = DEFAULT_OLLAMA_KEEP_ALIVE,
        warmup_timeout_seconds: float = DEFAULT_OLLAMA_WARMUP_TIMEOUT_SECONDS,
    ) -> None:
        """Initialize Ollama judge adapter.

        Args:
            http_client: HTTP client instance (defaults to httpx.Client).
            base_url: Ollama API server base URL.
            model: Model variant running on Ollama.
            timeout_seconds: HTTP request timeout duration.
            pass_threshold: Minimum score threshold for passing criteria and overall evaluation.
            prompt_provider: Optional PromptProviderPort for externalized prompt templates.
            keep_alive: Duration to keep model weights resident in Ollama memory.
            warmup_timeout_seconds: Extended HTTP timeout for background model preload.
        """
        self._base_url = base_url.rstrip(_URL_TRAILING_SLASH)
        self._model = model
        self._pass_threshold = pass_threshold
        self._client = http_client or httpx.Client(timeout=timeout_seconds)
        self._prompt_provider = prompt_provider or JsonPromptProvider()
        self._keep_alive = keep_alive
        self._warmup_timeout_seconds = warmup_timeout_seconds
        self._warmup_lock = threading.RLock()
        self._warmup_thread: threading.Thread | None = None
        self._is_warmed_up = False

    def warmup(self) -> None:
        """Asynchronously preload Ollama judge model weights in a single daemon thread (ADR-081)."""
        with self._warmup_lock:
            if self._is_warmed_up:
                return
            if self._warmup_thread is not None and self._warmup_thread.is_alive():
                return

            endpoint = f"{self._base_url}{_OLLAMA_GENERATE_PATH}"
            payload = {
                _KEY_MODEL: self._model,
                _KEY_KEEP_ALIVE: self._keep_alive,
            }

            def _worker() -> None:
                try:
                    resp = self._client.post(
                        endpoint,
                        json=payload,
                        timeout=self._warmup_timeout_seconds,
                    )
                    resp.raise_for_status()
                    with self._warmup_lock:
                        self._is_warmed_up = True
                except Exception as exc:  # noqa: BLE001 - Background judge warmup must stay non-fatal
                    logger.warning(
                        "[OllamaLlmJudgeAdapter] Background warmup failed for model '%s': %s",
                        self._model,
                        exc,
                    )

            self._warmup_thread = threading.Thread(
                target=_worker,
                name=f"{_WARMUP_THREAD_NAME_PREFIX}{self._model}",
                daemon=True,
            )
            self._warmup_thread.start()

    def _invoke_ollama(self, chat_prompt: ChatPrompt) -> str:
        payload = {
            _KEY_MODEL: self._model,
            _KEY_MESSAGES: chat_prompt.to_dict_list(),
            _KEY_FORMAT: _OLLAMA_FORMAT_JSON,
            _KEY_STREAM: False,
        }
        resp = self._client.post(f"{self._base_url}{_OLLAMA_CHAT_PATH}", json=payload)
        resp.raise_for_status()
        data = resp.json()
        msg_obj = data.get(_KEY_MESSAGE)
        return (
            str(msg_obj.get(_KEY_CONTENT, _EMPTY_JSON_OBJECT_STR))
            if isinstance(msg_obj, dict)
            else _EMPTY_JSON_OBJECT_STR
        )

    def evaluate(self, context: EvaluationContext) -> JudgeEvaluation:
        """Evaluate candidate text against raw text using local Ollama model."""
        return evaluate_prompt_judge(
            context=context,
            prompt_provider=self._prompt_provider,
            pass_threshold=self._pass_threshold,
            provider_name=OLLAMA_PROVIDER_NAME,
            invoke_llm=self._invoke_ollama,
        )

    @property
    def pass_threshold(self) -> float:
        """Return the minimum score threshold required to pass."""
        return self._pass_threshold


__all__ = [
    "OllamaLlmJudgeAdapter",
]
