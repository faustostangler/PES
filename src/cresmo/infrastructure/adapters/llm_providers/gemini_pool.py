"""Gemini Credential Pool and Quota-Aware Failover Rotation.

Implements Strategy A1 + B2:
- Primary key (index 0) is always prioritized.
- Subsequent keys serve as successive fallbacks when earlier keys are in cooldown.
- Key rotation happens ONLY on HTTP 429 (RESOURCE_EXHAUSTED / quota exhaustion).
- HTTP 503 (UNAVAILABLE / high demand) does NOT rotate credentials.
- Recovery timer uses the server's provided retryDelay; as soon as a higher-priority
  key's cooldown expires, it immediately regains priority.
- If all keys are in cooldown, raises CredentialPoolExhaustedError (fail-fast).
- Secret keys are never exposed in log output (obfuscated sha256 alias format).

Conforms to:
    - ADR-041: Gemini Credential Pool and Quota-Aware Failover Rotation
    - SPEC-041: Gemini Credential Pool Specifications
"""

from __future__ import annotations

import hashlib
import re
import threading
import time
from collections.abc import Callable
from http import HTTPStatus
from typing import Any, Final

import structlog
from google import genai
from google.genai import errors, types

from cresmo.domain.exceptions import QuotaPoolExhaustedError
from cresmo.infrastructure.config import DEFAULT_GEMINI_TIMEOUT_SECONDS

__all__ = [
    "CredentialPoolExhaustedError",
    "GeminiApiCredentialPool",
    "is_quota_exhausted_error",
    "parse_retry_delay_from_error",
]

logger = structlog.get_logger(__name__)

DEFAULT_RETRY_DELAY_SECONDS: Final[float] = 60.0
_MIN_COOLDOWN_FLOOR_SECONDS: Final[float] = 0.0
_MIN_REMAINING_WAIT_SECONDS: Final[float] = 0.1
_MS_PER_SECOND: Final[int] = 1000
_KEY_HASH_HEX_LENGTH: Final[int] = 4
_UTF8_ENCODING: Final[str] = "utf-8"
_KEY_ALIAS_PREFIX: Final[str] = "key#"
_UNKNOWN_KEY_INDEX: Final[str] = "?"
_KEY_ALIAS_SEPARATOR: Final[str] = ":"
_NON_QUOTA_SERVER_STATUS_CODES: Final[frozenset[int]] = frozenset(
    {
        HTTPStatus.INTERNAL_SERVER_ERROR,
        HTTPStatus.BAD_GATEWAY,
        HTTPStatus.SERVICE_UNAVAILABLE,
        HTTPStatus.GATEWAY_TIMEOUT,
    }
)
_EXCLUDED_503_MARKERS: Final[tuple[str, ...]] = (
    "503",
    "UNAVAILABLE",
    "high demand",
    "Service Unavailable",
)
_QUOTA_429_MARKERS: Final[tuple[str, ...]] = (
    "429",
    "ResourceExhausted",
    "RESOURCE_EXHAUSTED",
    "Too Many Requests",
    "Quota exceeded",
    "quota exhausted",
    "Exceeded rate limit",
)
_RETRY_DELAY_PATTERNS: Final[tuple[re.Pattern[str], ...]] = (
    re.compile(r"[Pp]lease retry in\s+([0-9]+(?:\.[0-9]+)?)\s*s"),
    re.compile(r"retry_?[Dd]elay['\"]?\s*:\s*['\"]?([0-9]+(?:\.[0-9]+)?)\s*s?['\"]?"),
    re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*s\s*backoff"),
)


class CredentialPoolExhaustedError(QuotaPoolExhaustedError, RuntimeError):
    """Raised when all credentials in the pool are temporarily in cooldown."""

    def __init__(self, retry_after_seconds: float, message: str | None = None) -> None:
        normalized_retry = max(_MIN_COOLDOWN_FLOOR_SECONDS, retry_after_seconds)
        formatted_message = message or (
            f"All Gemini API credentials are currently exhausted in cooldown. "
            f"Earliest credential will recover in {normalized_retry:.1f}s."
        )
        super().__init__(formatted_message, retry_after_seconds=normalized_retry)


def parse_retry_delay_from_error(
    exc: BaseException,
    default_delay: float = DEFAULT_RETRY_DELAY_SECONDS,
) -> float:
    """Extract retry delay in seconds from Google GenAI error messages or details.

    Supports patterns like:
    - "Please retry in 45s" / "Please retry in 45.2s"
    - 'retryDelay': '33968s' / 'retry_delay': '33968s'
    - 'retryDelay: "33968s"'
    - violation descriptions with seconds.

    Args:
        exc: Exception raised by Google GenAI.
        default_delay: Fallback cooldown seconds if no retryDelay is extracted.

    Returns:
        Extracted or default cooldown delay in seconds.
    """
    msg = str(exc)
    for pattern in _RETRY_DELAY_PATTERNS:
        match = pattern.search(msg)
        if match:
            try:
                return float(match.group(1))
            except (ValueError, TypeError):
                logger.debug("gemini_retry_delay_parse_failed", raw_value=match.group(1))

    return default_delay


def is_quota_exhausted_error(exc: BaseException) -> bool:
    """Determine if an exception represents an HTTP 429 quota exhaustion.

    CRITICAL INVARIANT (ADR-041 §2.3):
    - Rotation occurs ONLY on HTTP 429 (RESOURCE_EXHAUSTED).
    - HTTP 503 (UNAVAILABLE / server overloaded / high demand) is NOT quota exhaustion
      and must NOT trigger credential rotation.

    Args:
        exc: Raised exception to classify.

    Returns:
        True if the error is specifically HTTP 429 / quota exhaustion; False otherwise.
    """
    if isinstance(exc, errors.APIError):
        code = getattr(exc, "code", None)
        if code == HTTPStatus.TOO_MANY_REQUESTS:
            return True
        if code in _NON_QUOTA_SERVER_STATUS_CODES:
            return False

    msg = str(exc)

    # Explicitly exclude 503 and high demand first
    if any(marker in msg for marker in _EXCLUDED_503_MARKERS):
        return False

    # Match 429 / ResourceExhausted indicators
    return any(marker in msg for marker in _QUOTA_429_MARKERS)


class GeminiApiCredentialPool:
    """Thread-safe credential pool managing prioritized failover and cooldown recovery.

    Prioritization:
    - Primary key (index 0) is always preferred.
    - If index 0 is in cooldown, falls back to index 1, index 2, etc.
    - As soon as index 0's cooldown expires, the next lease() immediately picks index 0.
    """

    DEFAULT_TIMEOUT: float = DEFAULT_GEMINI_TIMEOUT_SECONDS

    def __init__(
        self,
        keys: list[str],
        client_factory: Callable[[str], Any] | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        """Initialize the credential pool with an ordered list of API keys.

        Args:
            keys: Ordered list of Gemini API keys (index 0 has highest priority).
            client_factory: Optional factory callable to instantiate GenAI clients.
            timeout: Socket and request timeout in seconds for GenAI HTTP clients.
        """
        cleaned_keys = [api_key.strip() for api_key in keys if api_key and api_key.strip()]
        if not cleaned_keys:
            raise ValueError("GeminiApiCredentialPool requires at least one API key.")

        self._keys = cleaned_keys
        self._timeout = timeout
        timeout_ms = int(timeout * _MS_PER_SECOND)
        self._client_factory = client_factory or (
            lambda k: genai.Client(api_key=k, http_options=types.HttpOptions(timeout=timeout_ms))
        )
        self._lock = threading.Lock()

        # Cooldown map: key_str -> monotonic timestamp when cooldown expires
        self._cooldown_until: dict[str, float] = {
            k: _MIN_COOLDOWN_FLOOR_SECONDS for k in self._keys
        }

        # Client cache: key_str -> genai.Client instance
        self._clients: dict[str, Any] = {}
        # Pre-instantiate primary client for fail-fast verification
        self._clients[self._keys[0]] = self._client_factory(self._keys[0])

        # Pre-generate masked aliases: "key#idx:hash4"
        self._aliases: dict[str, str] = {}
        for idx, key in enumerate(self._keys):
            masked_hash = hashlib.sha256(key.encode(_UTF8_ENCODING)).hexdigest()[
                :_KEY_HASH_HEX_LENGTH
            ]
            self._aliases[key] = f"{_KEY_ALIAS_PREFIX}{idx}{_KEY_ALIAS_SEPARATOR}{masked_hash}"

    @property
    def key_count(self) -> int:
        """Total number of credentials managed by the pool."""
        return len(self._keys)

    @property
    def timeout(self) -> float:
        """Configured socket/request timeout in seconds."""
        return self._timeout

    def get_alias(self, key_str: str) -> str:
        """Return the obfuscated identifier for a given key string."""
        return self._aliases.get(
            key_str,
            (
                f"{_KEY_ALIAS_PREFIX}{_UNKNOWN_KEY_INDEX}{_KEY_ALIAS_SEPARATOR}"
                f"{hashlib.sha256(key_str.encode(_UTF8_ENCODING)).hexdigest()[:_KEY_HASH_HEX_LENGTH]}"
            ),
        )

    def lease(self) -> tuple[str, Any, str]:
        """Lease the highest-priority non-cooldown credential.

        Returns:
            Tuple of (raw_key, client_instance, masked_alias).

        Raises:
            CredentialPoolExhaustedError: If all credentials in the pool are in cooldown.
        """
        now = time.monotonic()
        with self._lock:
            # 1. Search sequentially from primary (index 0) to fallbacks
            for key in self._keys:
                cooldown_exp = self._cooldown_until.get(key, _MIN_COOLDOWN_FLOOR_SECONDS)
                if now >= cooldown_exp:
                    # Key is active
                    client = self._get_or_create_client(key)
                    return key, client, self._aliases[key]

            # 2. All keys are currently in cooldown: calculate minimal wait time
            min_wait = min(self._cooldown_until[k] for k in self._keys) - now
            clamped_wait = max(_MIN_REMAINING_WAIT_SECONDS, min_wait)
            raise CredentialPoolExhaustedError(
                retry_after_seconds=clamped_wait,
                message=(
                    f"All {len(self._keys)} Gemini credentials in pool are in cooldown. "
                    f"Earliest key will recover in {clamped_wait:.1f}s."
                ),
            )

    def report_quota_exhausted(self, key_str: str, retry_delay_seconds: float) -> None:
        """Mark a specific key in cooldown for the requested duration.

        Args:
            key_str: The raw key that hit 429.
            retry_delay_seconds: Duration in seconds to keep this key in cooldown.
        """
        alias = self.get_alias(key_str)
        delay = max(_MIN_COOLDOWN_FLOOR_SECONDS, float(retry_delay_seconds))
        now = time.monotonic()
        cooldown_target = now + delay

        with self._lock:
            self._cooldown_until[key_str] = cooldown_target

        logger.warning(
            "[GeminiApiCredentialPool] Quota exhausted (429) for credential %s. "
            "Marked in cooldown for %.1fs. Failing over to next key in pool.",
            alias,
            delay,
        )

    def execute_with_failover[T](
        self,
        operation: Callable[[Any], T],
    ) -> T:
        """Execute an operation with client leasing and automatic 429 failover.

        Iterates through available keys if HTTP 429 is encountered, respecting
        cooldowns and raising immediately if all keys are exhausted or on non-429 errors.

        Args:
            operation: Callable accepting a `genai.Client` and returning a result.

        Returns:
            Result of successful operation execution.
        """
        attempted_keys: set[str] = set()

        while True:
            key, client, _alias = self.lease()

            if key in attempted_keys and len(attempted_keys) >= len(self._keys):
                # We already attempted all keys in this single operation attempt
                now = time.monotonic()
                min_wait = min(self._cooldown_until[api_key] for api_key in self._keys) - now
                raise CredentialPoolExhaustedError(
                    retry_after_seconds=max(_MIN_REMAINING_WAIT_SECONDS, min_wait)
                )

            attempted_keys.add(key)

            try:
                return operation(client)
            except Exception as exc:
                # Intentional generic exception boundary for HTTP 429/503 classification.
                if is_quota_exhausted_error(exc):
                    delay = parse_retry_delay_from_error(exc)
                    self.report_quota_exhausted(key, delay)
                    continue  # Try next available key
                # 503 or any other non-429 error is re-raised immediately
                raise

    def _get_or_create_client(self, key_str: str) -> Any:
        """Retrieve cached client or instantiate a new one via factory."""
        if key_str not in self._clients:
            self._clients[key_str] = self._client_factory(key_str)
        return self._clients[key_str]
