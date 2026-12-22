#!/usr/bin/env python3
"""Quota control (wait-until-reset, model fallback, exponential backoff) and stage `.cache/` for narration pipeline."""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import random
import re
import subprocess
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

JsonDict = dict[str, Any]

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
USAGE_LINE_RE = re.compile(
    r"^(Gemini Models|Claude and GPT models)\s+"
    r"(Weekly Limit Remaining|Five Hour Limit Remaining)\s+"
    r"(\d+(?:\.\d+)?)%"
    r"(?:\s+(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}\s+[+-]\d{2}(?::?\d{2})?))?",
    re.IGNORECASE,
)
QUOTA_EXHAUSTED_RE = re.compile(
    r"(quota|exhausted|usage limit|limit (?:was )?reached|weekly limit|five.?hour limit|"
    r"out of (?:quota|credits)|resource_exhausted|insufficient_quota|credit balance)",
    re.IGNORECASE,
)
TRANSIENT_ERR_RE = re.compile(
    r"(429|too many requests|rate.?limit|overloaded|capacity|temporarily unavailable|"
    r"service unavailable|503|502|504|timed?\s*out|deadline exceeded|connection reset|"
    r"try again later|internal server error|econnreset|broken pipe)",
    re.IGNORECASE,
)
RETRY_AFTER_RE = re.compile(r"retry[- ]after[:\s]+(\d+(?:\.\d+)?)\s*(s|sec|seconds|m|min|minutes|h|hours)?", re.I)

DEFAULT_FALLBACK_CHAINS: dict[str, tuple[str, ...]] = {
    "gemini-4-neon-high": ("gemini-4-neon-medium", "gemini-helium-medium"),
    "gemini-4-neon-medium": ("gemini-helium-medium",),
    "gemini-helium-medium": (),
}


def model_bucket(model: str) -> str:
    """Map an `agy` model ID to its `agy usage` quota bucket."""
    m = model.strip().lower()
    if m.startswith(("claude", "gpt", "o1", "o3", "o4")):
        return "claude_gpt"
    return "gemini"


def _parse_reset_epoch(ts_str: str | None) -> float | None:
    if not ts_str:
        return None
    s = ts_str.strip()
    # Normalize 2-digit timezone offset like "-03" -> "-0300"
    if re.search(r"[+-]\d{2}$", s):
        s = s + "00"
    elif re.search(r"[+-]\d{2}:\d{2}$", s):
        s = s[:-3] + s[-2:]
    try:
        dt = datetime.strptime(s, "%Y-%m-%d %H:%M %z")
        return dt.timestamp()
    except ValueError:
        return None


@dataclass(frozen=True)
class UsageWindow:
    bucket: str
    window_name: str
    percent_remaining: float
    resets_epoch: float | None


def parse_agy_usage_output(raw_text: str) -> list[UsageWindow]:
    """Parse `agy usage` stdout into structured UsageWindow records."""
    cleaned = ANSI_RE.sub("", raw_text)
    windows: list[UsageWindow] = []
    for raw_line in cleaned.splitlines():
        # Strip spinner carriage-return prefixes if present
        line = raw_line.split("\r")[-1].strip()
        if not line:
            continue
        m = USAGE_LINE_RE.match(line)
        if not m:
            continue
        raw_bucket = m.group(1).lower()
        bucket = "claude_gpt" if "claude" in raw_bucket or "gpt" in raw_bucket else "gemini"
        window_name = m.group(2).strip()
        pct = float(m.group(3))
        reset_ep = _parse_reset_epoch(m.group(4))
        windows.append(UsageWindow(bucket=bucket, window_name=window_name, percent_remaining=pct, resets_epoch=reset_ep))
    return windows


def fetch_agy_usage(agy_bin: str, timeout_sec: int = 30) -> list[UsageWindow]:
    """Run `agy usage` synchronously and return parsed quota windows (empty list on error)."""
    try:
        r = subprocess.run([agy_bin, "usage"], capture_output=True, text=True, timeout=timeout_sec)
    except (OSError, subprocess.SubprocessError):
        return []
    combined = (r.stdout or "") + "\n" + (r.stderr or "")
    return parse_agy_usage_output(combined)


def classify_agy_error(error_text: str) -> str:
    """Classify an `agy` failure into 'quota', 'transient', or 'fatal'."""
    if not error_text:
        return "fatal"
    if QUOTA_EXHAUSTED_RE.search(error_text):
        return "quota"
    if TRANSIENT_ERR_RE.search(error_text):
        return "transient"
    return "fatal"


def parse_retry_after_seconds(error_text: str) -> float | None:
    m = RETRY_AFTER_RE.search(error_text or "")
    if not m:
        return None
    val = float(m.group(1))
    unit = (m.group(2) or "s").lower()
    if unit.startswith("m"):
        return val * 60.0
    if unit.startswith("h"):
        return val * 3600.0
    return val


def fmt_duration(seconds: float) -> str:
    sec = max(0, int(seconds))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}h {m:02d}m {s:02d}s"
    if m:
        return f"{m}m {s:02d}s"
    return f"{s}s"


@dataclass
class QuotaPolicyConfig:
    policy: str = "fallback-then-wait"  # fallback-then-wait | wait-only | backoff-only | fallback-then-backoff
    fallback_models: tuple[str, ...] | None = None  # None = auto per-model chain; () = disabled
    max_retries: int = 4
    backoff_base_sec: float = 15.0
    backoff_max_sec: float = 180.0
    quota_min_pct: float = 2.0
    reset_buffer_sec: int = 60
    default_quota_wait_sec: int = 300


@dataclass
class QuotaManager:
    agy_bin: str
    policy_cfg: QuotaPolicyConfig = field(default_factory=QuotaPolicyConfig)
    log_fn: Callable[[str], None] = print
    _bucket_exhausted_until: dict[str, float] = field(default_factory=dict)
    _global_cooldown_until: float = 0.0
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    _baseline_pct: dict[tuple[str, str], float] = field(default_factory=dict)
    _last_pct: dict[tuple[str, str], float] = field(default_factory=dict)
    _last_usage_ts: float = 0.0
    _completed_llm_calls: int = 0
    _completed_stages: int = 0
    _cached_stages: int = 0
    _total_stages: int = 0
    _total_tokens: int = 0

    def set_total_stages(self, total: int) -> None:
        self._total_stages = max(0, total)

    def _record_windows(self, windows: list[UsageWindow], *, set_baseline: bool = False) -> None:
        for w in windows:
            key = (w.bucket, "weekly" if "weekly" in w.window_name.lower() else "5h")
            self._last_pct[key] = w.percent_remaining
            if set_baseline or key not in self._baseline_pct:
                self._baseline_pct[key] = w.percent_remaining
        self._last_usage_ts = time.time()

    async def report_stage_progress(
        self,
        stage_label: str,
        *,
        tokens: int = 0,
        from_cache: bool = False,
        model: str = "gemini-helium-medium",
        refresh_usage: bool = True,
    ) -> None:
        """Log progress, tokens, live quota delta, and projected total quota usage after a stage."""
        async with self._lock:
            self._completed_stages += 1
            if from_cache:
                self._cached_stages += 1
            else:
                self._completed_llm_calls += 1
            self._total_tokens += max(0, tokens)
            done = self._completed_stages
            llm_done = self._completed_llm_calls
            cached = self._cached_stages
            total = self._total_stages
            tot_tok = self._total_tokens

        bucket = model_bucket(model)
        if refresh_usage and not from_cache and (time.time() - self._last_usage_ts) >= 5.0:
            wins = await asyncio.to_thread(fetch_agy_usage, self.agy_bin)
            if wins:
                async with self._lock:
                    self._record_windows(wins)

        pct_prog = (done / total * 100.0) if total else 0.0
        parts = [
            f"prog={done}/{total} ({pct_prog:.1f}%, cache={cached})",
            f"tok=+{tokens:,} (acum={tot_tok:,})",
        ]

        remaining_est_calls = max(0, (total - done)) if total else 0
        for win_key, short in (("5h", "5h"), ("weekly", "sem")):
            cur = self._last_pct.get((bucket, win_key))
            base = self._baseline_pct.get((bucket, win_key))
            if cur is None:
                continue
            delta = (base - cur) if base is not None else 0.0
            if delta > 0 and llm_done > 0:
                per_call = delta / llm_done
                est_total = delta + (per_call * remaining_est_calls)
                parts.append(f"{short}={cur:.0f}% (-{delta:.1f}%, est_total~{est_total:.1f}%)")
            else:
                parts.append(f"{short}={cur:.0f}% (-{delta:.1f}%)")

        self.log_fn(f"[QUOTA-STATUS] {stage_label} | " + " | ".join(parts))

    def candidate_models(self, primary: str) -> list[str]:
        """Build ordered list [primary, fallback1, ...] respecting policy & CLI overrides."""
        if self.policy_cfg.policy == "wait-only":
            return [primary]
        if self.policy_cfg.fallback_models is not None:
            raw = list(self.policy_cfg.fallback_models)
        else:
            raw = list(DEFAULT_FALLBACK_CHAINS.get(primary, ()))
        seen = {primary}
        out = [primary]
        for m in raw:
            m_clean = m.strip()
            if m_clean and m_clean not in seen:
                seen.add(m_clean)
                out.append(m_clean)
        return out

    def precheck_usage(self) -> list[UsageWindow]:
        """Inspect `agy usage` at startup and mark any bucket at/below `quota_min_pct`."""
        windows = fetch_agy_usage(self.agy_bin)
        if not windows:
            self.log_fn("[QUOTA] Could not parse `agy usage` at startup; reactive quota handling stays active.")
            return []
        self._record_windows(windows, set_baseline=True)
        now = time.time()
        by_bucket: dict[str, list[UsageWindow]] = {}
        for w in windows:
            by_bucket.setdefault(w.bucket, []).append(w)

        for bucket, bwins in by_bucket.items():
            summary = ", ".join(
                f"{w.window_name.split()[0]}={w.percent_remaining:.0f}%"
                + (f" (reset {datetime.fromtimestamp(w.resets_epoch).astimezone().strftime('%d/%m %H:%M')})" if w.resets_epoch else "")
                for w in bwins
            )
            self.log_fn(f"[QUOTA] Bucket '{bucket}': {summary}")
            blocked = [
                w.resets_epoch
                for w in bwins
                if w.percent_remaining <= self.policy_cfg.quota_min_pct and w.resets_epoch and w.resets_epoch > now
            ]
            if blocked:
                until = max(blocked)
                self._bucket_exhausted_until[bucket] = until
                when = datetime.fromtimestamp(until).astimezone().strftime("%d/%m %H:%M")
                self.log_fn(f"[QUOTA] Bucket '{bucket}' <= {self.policy_cfg.quota_min_pct:g}% remaining -> marked exhausted until {when}.")
        return windows

    async def wait_global_cooldown(self) -> None:
        """Pause worker if another concurrent worker triggered a transient 429 cooldown."""
        while True:
            remaining = self._global_cooldown_until - time.time()
            if remaining <= 0:
                return
            await asyncio.sleep(min(remaining, 15.0))

    async def trigger_global_cooldown(self, seconds: float, reason: str = "") -> None:
        async with self._lock:
            target = time.time() + max(1.0, seconds)
            if target > self._global_cooldown_until:
                self._global_cooldown_until = target
                if reason:
                    self.log_fn(f"[COOLDOWN] Global pause {seconds:.0f}s ({reason})")

    def compute_backoff(self, attempt: int, error_text: str = "") -> float:
        """Exponential backoff with jitter, respecting Retry-After header if present."""
        ra = parse_retry_after_seconds(error_text)
        if ra is not None and ra > 0:
            return min(self.policy_cfg.backoff_max_sec, ra + random.uniform(1.0, 4.0))
        base = self.policy_cfg.backoff_base_sec * (2**attempt)
        jitter = random.uniform(1.5, 6.0)
        return min(self.policy_cfg.backoff_max_sec, base + jitter)

    async def mark_bucket_exhausted(self, model: str, error_text: str = "") -> float:
        """Query `agy usage` for exact reset time of `model`'s bucket and record exhaustion."""
        bucket = model_bucket(model)
        now = time.time()
        windows = await asyncio.to_thread(fetch_agy_usage, self.agy_bin)
        blocked = [
            w.resets_epoch
            for w in windows
            if w.bucket == bucket
            and w.resets_epoch
            and w.resets_epoch > now
            and w.percent_remaining <= max(self.policy_cfg.quota_min_pct, 5.0)
        ]
        if blocked:
            until = max(blocked)
        else:
            # Fallback: earliest future reset in that bucket if any window reports one, else default wait
            ra = parse_retry_after_seconds(error_text)
            if ra is not None and ra > 0:
                until = now + ra
            else:
                future_resets = [w.resets_epoch for w in windows if w.bucket == bucket and w.resets_epoch and w.resets_epoch > now]
                until = min(future_resets) if future_resets else now + self.policy_cfg.default_quota_wait_sec

        async with self._lock:
            prev = self._bucket_exhausted_until.get(bucket, 0.0)
            if until > prev:
                self._bucket_exhausted_until[bucket] = until
        when = datetime.fromtimestamp(until).astimezone().strftime("%d/%m %H:%M")
        self.log_fn(f"[QUOTA] Model '{model}' (bucket '{bucket}') exhausted -> blocked until {when} local.")
        return until

    def pick_available_model(self, candidates: list[str]) -> str | None:
        now = time.time()
        for m in candidates:
            if self._bucket_exhausted_until.get(model_bucket(m), 0.0) <= now:
                return m
        return None

    async def wait_for_earliest_reset(self, candidates: list[str], label: str) -> str:
        """Sleep asynchronously until the earliest exhausted candidate bucket resets."""
        buckets = sorted({model_bucket(m) for m in candidates})
        now = time.time()
        targets = [self._bucket_exhausted_until.get(b, now + self.policy_cfg.default_quota_wait_sec) for b in buckets]
        target = min(targets)
        wait_sec = max(30.0, (target - now) + self.policy_cfg.reset_buffer_sec)
        when = datetime.fromtimestamp(time.time() + wait_sec).astimezone().strftime("%d/%m %H:%M")
        self.log_fn(
            f"[QUOTA-WAIT] {label}: all candidate buckets {buckets} exhausted. "
            f"Sleeping {fmt_duration(wait_sec)} until {when} local..."
        )
        deadline = time.time() + wait_sec
        while True:
            rem = deadline - time.time()
            if rem <= 0:
                break
            chunk = min(rem, 300.0)
            await asyncio.sleep(chunk)
            rem_after = deadline - time.time()
            if rem_after > 30:
                self.log_fn(f"[QUOTA-WAIT] {label}: still waiting for reset ({fmt_duration(rem_after)} remaining)...")

        # Clear expired buckets
        async with self._lock:
            now2 = time.time()
            for b in buckets:
                if self._bucket_exhausted_until.get(b, 0.0) <= now2:
                    self._bucket_exhausted_until.pop(b, None)
        return self.pick_available_model(candidates) or candidates[0]


# =============================================================================
# CONTENT-HASHED STAGE `.cache/` (TOKEN-SAVING RESUME & SKIP)
# =============================================================================
def sha256_file(path: str | Path) -> str:
    p = Path(path)
    if not p.exists():
        return "MISSING"
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_input_hash(stage: str, input_paths: list[str | Path], extra_salt: str = "") -> str:
    """Compute deterministic SHA-256 fingerprint of a stage's inputs."""
    h = hashlib.sha256()
    h.update(f"stage={stage}|v=1|salt={extra_salt}\n".encode("utf-8"))
    for p in input_paths:
        pp = Path(p)
        h.update(f"{pp.name}:{sha256_file(pp)}\n".encode("utf-8"))
    return h.hexdigest()


class StageCache:
    """Persistent JSON cache under `narration_pipeline/.cache/` to avoid redundant LLM calls."""

    def __init__(self, cache_dir: Path, mode: str = "strict") -> None:
        self.cache_dir = cache_dir
        self.mode = mode  # strict | relaxed | off
        if self.mode != "off":
            self.cache_dir.mkdir(parents=True, exist_ok=True)

    def entry_path(self, unit_id: str, stage: str) -> Path:
        return self.cache_dir / f"{unit_id}__{stage}.json"

    def read_entry(self, unit_id: str, stage: str) -> JsonDict | None:
        if self.mode == "off":
            return None
        p = self.entry_path(unit_id, stage)
        if not p.exists():
            return None
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            return data if isinstance(data, dict) else None
        except (OSError, ValueError):
            return None

    def write_entry(
        self,
        unit_id: str,
        stage: str,
        *,
        input_hash: str,
        output_path: str | Path,
        model_used: str = "",
        conversation_id: str | None = None,
        tokens: int = 0,
        words: int = 0,
        quality_ok: bool = True,
        metrics: JsonDict | None = None,
    ) -> JsonDict:
        out_p = Path(output_path)
        entry: JsonDict = {
            "unit_id": unit_id,
            "stage": stage,
            "input_hash": input_hash,
            "output_path": str(out_p),
            "output_hash": sha256_file(out_p),
            "output_bytes": out_p.stat().st_size if out_p.exists() else 0,
            "words": words,
            "model_used": model_used,
            "conversation_id": conversation_id,
            "tokens": tokens,
            "quality_ok": quality_ok,
            "metrics": metrics or {},
            "updated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        }
        if self.mode != "off":
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            dst = self.entry_path(unit_id, stage)
            tmp = dst.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(entry, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(tmp, dst)
        return entry

    def check_hit(
        self,
        unit_id: str,
        stage: str,
        *,
        input_hash: str,
        output_path: str | Path,
        min_bytes: int = 0,
        min_words: int = 0,
        force: bool = False,
    ) -> JsonDict | None:
        """Return cached entry if output is valid and up-to-date; adopts legacy disk outputs automatically."""
        if force or self.mode == "off":
            return None
        out_p = Path(output_path)
        if not out_p.exists():
            return None

        size = out_p.stat().st_size
        if min_bytes and size < min_bytes:
            return None
        words = len(out_p.read_text(encoding="utf-8").split()) if min_words else 0
        if min_words and words < min_words:
            return None

        entry = self.read_entry(unit_id, stage)
        if entry is not None:
            if not entry.get("quality_ok", True):
                return None
            if self.mode == "strict":
                if entry.get("input_hash") != input_hash:
                    return None
                if entry.get("output_hash") and entry.get("output_hash") != sha256_file(out_p):
                    # Output file was edited on disk; adopt updated output hash if valid
                    return self.write_entry(
                        unit_id,
                        stage,
                        input_hash=input_hash,
                        output_path=out_p,
                        model_used=str(entry.get("model_used") or "manual-edit"),
                        words=words or int(entry.get("words") or 0),
                        quality_ok=True,
                        metrics=entry.get("metrics") if isinstance(entry.get("metrics"), dict) else {},
                    )
            return entry

        # Backward-compatible adoption: valid output already on disk before `.cache/` existed
        return self.write_entry(
            unit_id,
            stage,
            input_hash=input_hash,
            output_path=out_p,
            model_used="adopted-from-disk",
            words=words or len(out_p.read_text(encoding="utf-8").split()),
            quality_ok=True,
            metrics={"adopted": True},
        )
