"""OS-agnostic Chromium profile inspection, lock hygiene, and native bootstrap package."""

from __future__ import annotations

from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.inspector import (
    bootstrap_gemini_web_profile,
    cleanup_stale_profile_locks,
    inspect_gemini_web_profile,
    resolve_native_browser_binary,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.models import (
    AUTH_COOKIE_NAMES,
    GEMINI_WEB_LOGIN_COMMAND,
    GeminiWebProfileStatus,
    HostPlatform,
    PlatformProfileStrategy,
    ProfileLockState,
)
from cresmo.infrastructure.adapters.llm_providers.gemini_web_profile.strategies import (
    AndroidProfileStrategy,
    LinuxProfileStrategy,
    MacOSProfileStrategy,
    UnknownProfileStrategy,
    WindowsProfileStrategy,
    detect_host_platform,
    get_platform_profile_strategy,
)

__all__ = [
    "AUTH_COOKIE_NAMES",
    "GEMINI_WEB_LOGIN_COMMAND",
    "AndroidProfileStrategy",
    "GeminiWebProfileStatus",
    "HostPlatform",
    "LinuxProfileStrategy",
    "MacOSProfileStrategy",
    "PlatformProfileStrategy",
    "ProfileLockState",
    "UnknownProfileStrategy",
    "WindowsProfileStrategy",
    "bootstrap_gemini_web_profile",
    "cleanup_stale_profile_locks",
    "detect_host_platform",
    "get_platform_profile_strategy",
    "inspect_gemini_web_profile",
    "resolve_native_browser_binary",
]
