"""Infrastructure-only lifecycle protocol and primary-provider warmup dispatch (ADR-081)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Final, Protocol, runtime_checkable

_ATTR_PROVIDERS: Final[str] = "providers"
_WRAPPER_ATTRS: Final[tuple[str, ...]] = ("_inner", "_inner_judge")

__all__ = [
    "Warmable",
    "unwrap_primary_adapter",
    "warmup_primary_adapter",
]


@runtime_checkable
class Warmable(Protocol):
    """Infrastructure protocol for adapters supporting asynchronous local model preloading."""

    def warmup(self) -> None:
        """Asynchronously warm up backing model weights without blocking callers."""


def unwrap_primary_adapter(adapter: object) -> object:
    """Peel decorator layers and composite fallback chains to reach primary provider[0]."""
    seen: set[int] = set()
    current: object = adapter
    while id(current) not in seen:
        seen.add(id(current))

        providers = getattr(current, _ATTR_PROVIDERS, None)
        if isinstance(providers, Sequence) and not isinstance(providers, (str, bytes)):
            if providers:
                current = providers[0]
                continue
            break

        for attr in _WRAPPER_ATTRS:
            nested = getattr(current, attr, None)
            if nested is not None:
                current = nested
                break
        else:
            break

    return current


def warmup_primary_adapter(adapter: object) -> bool:
    """Trigger warmup() strictly on the unwrapped primary provider when Warmable."""
    primary = unwrap_primary_adapter(adapter)
    if isinstance(primary, Warmable):
        primary.warmup()
        return True
    return False
