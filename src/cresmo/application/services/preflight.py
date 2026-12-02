"""Preflight Health Diagnostic Application Service for Cresmo.

Executes fail-fast configuration, binary, and filesystem checks via PreflightProbePort
before launching the synthesis pipeline.

Conforms to:
- ADR-003: PES Production Architecture & Telemetry
- ADR-014: Active Preflight Probes & Fail-Fast Observability
- SPEC-002: §3 (Preflight Diagnostics & Exit Code 2 Invariants)
- ADR-062: Structural Consolidation, Evals SSOT & Bootstrap Separation
- ADR-077: Strict Local Preflight Boundary (Zero Pydantic SecretStr Leakage)
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Final

from cresmo.application.ports.preflight import PreflightProbePort
from cresmo.domain.exceptions import PreflightError

__all__ = ["PreflightConfig", "PreflightHealthChecker", "PreflightResult"]

PREFLIGHT_ERROR_SEPARATOR: Final[str] = "; "
REQUIRED_FFMPEG_BINARY: Final[str] = "ffmpeg"


@dataclass(frozen=True, slots=True)
class PreflightConfig:
    """Configuration parameter object for ``PreflightHealthChecker``."""

    gemini_api_key: str | None
    vault_dir: Path
    sqlite_ledger_path: Path
    check_ffmpeg: bool = True
    require_gemini_api_key: bool = True
    gemini_web_user_data_dir: Path | None = None
    require_gemini_web_profile: bool = False
    service_health_urls: Mapping[str, str] | None = None
    probe_timeout_seconds: float = 1.0


@dataclass(frozen=True, slots=True)
class PreflightResult:
    """Immutable value object representing preflight system health status."""

    is_healthy: bool
    errors: tuple[str, ...]

    def assert_healthy(self) -> None:
        """Raise PreflightError if environment checks failed."""
        if not self.is_healthy:
            reasons = PREFLIGHT_ERROR_SEPARATOR.join(self.errors)
            raise PreflightError(f"Preflight health check failed: {reasons}")


class PreflightHealthChecker:
    """Application service executing runtime environment diagnostics via PreflightProbePort."""

    def __init__(
        self,
        *,
        config: PreflightConfig,
        probe_port: PreflightProbePort,
    ) -> None:
        """Initialize preflight health checker with target coordinates and probe port."""
        self._config = config
        self._gemini_api_key = config.gemini_api_key
        self._vault_dir = Path(config.vault_dir)
        self._sqlite_ledger_path = Path(config.sqlite_ledger_path)
        self._probe_port = probe_port
        self._check_ffmpeg = config.check_ffmpeg
        self._require_gemini_api_key = config.require_gemini_api_key
        self._gemini_web_user_data_dir = (
            Path(config.gemini_web_user_data_dir)
            if config.gemini_web_user_data_dir is not None
            else None
        )
        self._require_gemini_web_profile = config.require_gemini_web_profile
        self._service_health_urls = (
            dict(config.service_health_urls) if config.service_health_urls else {}
        )
        self._probe_timeout_seconds = config.probe_timeout_seconds

    def check_all(self) -> PreflightResult:
        """Execute all local diagnostics and return a comprehensive PreflightResult."""
        errors: list[str] = []

        # 1. API credential verification (only when Gemini is present in active provider chains)
        if self._require_gemini_api_key and not (self._gemini_api_key or "").strip():
            errors.append("Missing required GEMINI_API_KEY credential")

        # 1b. Gemini Web profile verification (sole-provider mode only; multi-provider fails over)
        if self._require_gemini_web_profile and self._gemini_web_user_data_dir is not None:
            web_error = self._probe_port.probe_gemini_web_profile(self._gemini_web_user_data_dir)
            if web_error:
                errors.append(web_error)

        # 2. Vault directory existence and write permissions
        try:
            self._probe_port.ensure_directory(self._vault_dir)
            if not self._probe_port.is_writable(self._vault_dir):
                errors.append(f"Vault directory is not writable: '{self._vault_dir}'")
        except OSError as exc:
            errors.append(f"Cannot access vault directory '{self._vault_dir}': {exc}")

        # 3. SQLite ledger directory existence and write permissions
        ledger_dir = self._sqlite_ledger_path.parent
        try:
            self._probe_port.ensure_directory(ledger_dir)
            if not self._probe_port.is_writable(ledger_dir):
                errors.append(f"SQLite ledger directory is not writable: '{ledger_dir}'")
        except OSError as exc:
            errors.append(f"Cannot access SQLite ledger directory '{ledger_dir}': {exc}")

        # 4. System binary dependencies
        if self._check_ffmpeg and not self._probe_port.executable_exists(REQUIRED_FFMPEG_BINARY):
            errors.append(f"System binary '{REQUIRED_FFMPEG_BINARY}' not found in PATH")

        # 5. Active backing service health probes (fail-fast with 'make up' guidance)
        for service_name, health_url in self._service_health_urls.items():
            if not self._probe_port.probe_http(
                health_url, timeout_seconds=self._probe_timeout_seconds
            ):
                errors.append(
                    f"Service '{service_name}' is unreachable at '{health_url}' "
                    "(run 'make up' to start required containers)"
                )

        return PreflightResult(
            is_healthy=len(errors) == 0,
            errors=tuple(errors),
        )
