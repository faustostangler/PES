"""File-based transcript loader and metadata parser for the synthesis pipeline."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

from cresmo.application.ports import ChannelTaxonomyPort, NoOpChannelTaxonomyPort
from cresmo.application.services.frontmatter import parse_frontmatter
from cresmo.domain.entities import StageTranscript
from cresmo.domain.exceptions import CresmoDomainError
from cresmo.domain.stage_registry import StageName
from cresmo.domain.value_objects import (
    MIN_CONTENT_ID_LENGTH,
    Channel,
    ChannelId,
    ChannelName,
    Content,
    ContentId,
    MediaProvenance,
    is_processable_transcript_file,
)
from cresmo.domain.value_objects.constants import MAX_CONTENT_ID_LENGTH

if TYPE_CHECKING:
    from cresmo.application.ports.storage import VaultRepositoryPort

_ALLOWED_STEM_PUNCTUATION: Final[tuple[str, ...]] = ("-", "_")
MIN_DERIVABLE_CONTENT_ID_LENGTH: Final[int] = 8
CONTENT_ID_STEM_PREFIX_MAX_LEN: Final[int] = 24
CONTENT_ID_HASH_SUFFIX_LEN: Final[int] = 16
DEFAULT_TEXT_FALLBACK_LABEL: Final[str] = "text"
DEFAULT_ENCODING: Final[str] = "utf-8"
DEFAULT_PRIORITY_CHANNEL_ID: Final[str] = "priority_text"
FILE_URI_SCHEME: Final[str] = "file://"

_META_KEY_VIDEO_TITLE: Final[str] = "video_title"
_META_KEY_TITLE: Final[str] = "title"
_META_KEY_CHANNEL_NAME: Final[str] = "channel_name"
_META_KEY_CHANNEL: Final[str] = "channel"
_META_KEY_CHANNEL_ID: Final[str] = "channel_id"
_META_KEY_CHANNEL_CATEGORY: Final[str] = "channel_category"
_META_KEY_DOMAIN: Final[str] = "domain"
_META_KEY_URL: Final[str] = "url"
_META_KEY_VIDEO_DESCRIPTION: Final[str] = "video_description"
_META_DATE_KEYS: Final[tuple[str, ...]] = ("video_date", "publication_date", "published_at")


def _derive_content_id(stem: str, raw_body: str) -> ContentId:
    """Derive deterministic and compliant ContentId string."""
    clean_stem = "".join(c for c in stem if c.isalnum() or c in _ALLOWED_STEM_PUNCTUATION)
    min_derivable = max(MIN_DERIVABLE_CONTENT_ID_LENGTH, MIN_CONTENT_ID_LENGTH)
    if min_derivable <= len(clean_stem) <= MAX_CONTENT_ID_LENGTH:
        content_id_str = clean_stem
    else:
        prefix = (
            clean_stem[:CONTENT_ID_STEM_PREFIX_MAX_LEN]
            if clean_stem
            else DEFAULT_TEXT_FALLBACK_LABEL
        )
        suffix = hashlib.sha256(raw_body.encode(DEFAULT_ENCODING)).hexdigest()[
            :CONTENT_ID_HASH_SUFFIX_LEN
        ]
        content_id_str = f"{prefix}_{suffix}"
    return ContentId(value=content_id_str)


def _resolve_metadata(
    meta: dict[str, Any],
    file_path: Path,
    stem: str,
    taxonomy_port: ChannelTaxonomyPort | None = None,
) -> tuple[str, ChannelName, ChannelId | None, str, str, str, str | None]:
    """Resolve entity attributes combining explicit frontmatter and path conventions."""
    title = str(
        meta.get(_META_KEY_VIDEO_TITLE)
        or meta.get(_META_KEY_TITLE)
        or stem.replace("_", " ").replace("-", " ").title()
    )
    channel_raw = str(
        meta.get(_META_KEY_CHANNEL_NAME)
        or meta.get(_META_KEY_CHANNEL)
        or (file_path.parent.name if file_path.parent.name else DEFAULT_TEXT_FALLBACK_LABEL)
    )
    channel_name = ChannelName(channel_raw)

    raw_channel_id = meta.get(_META_KEY_CHANNEL_ID)
    resolved_channel_id: ChannelId | None = (
        ChannelId.from_string(str(raw_channel_id))
        if raw_channel_id
        else ChannelId(DEFAULT_PRIORITY_CHANNEL_ID)
    )
    resolved_taxonomy = taxonomy_port or NoOpChannelTaxonomyPort()
    category = str(
        meta.get(_META_KEY_CHANNEL_CATEGORY)
        or meta.get(_META_KEY_DOMAIN)
        or resolved_taxonomy.classify(channel_name)[0]
    )
    source_url = str(meta.get(_META_KEY_URL) or f"{FILE_URI_SCHEME}{file_path.resolve()}")
    video_description = str(meta.get(_META_KEY_VIDEO_DESCRIPTION) or "")
    publication_date_raw = next(
        (meta[key] for key in _META_DATE_KEYS if meta.get(key)),
        None,
    )

    return (
        title,
        channel_name,
        resolved_channel_id,
        category,
        source_url,
        video_description,
        publication_date_raw,
    )


def load_transcript_from_file(
    file_path: Path,
    taxonomy_port: ChannelTaxonomyPort | None = None,
) -> StageTranscript:
    """Parse and construct StageTranscript domain entity from a local file.

    Handles YAML frontmatter metadata overrides and enforces security invariants:
    - Rejects internal Cresmo system files and index databases
    - Verifies file exists and contains non-empty body
    - Derives deterministic and compliant ContentId

    Args:
        file_path: Path to the transcript markdown or text file.
        taxonomy_port: Optional taxonomy classification port resolving channel category.

    Returns:
        Validated StageTranscript domain aggregate root.

    Raises:
        CresmoDomainError: If file is missing, empty, or a reserved system artifact.
    """
    if not is_processable_transcript_file(file_path):
        raise CresmoDomainError(
            f"File '{file_path.name}' is an internal Cresmo artifact or system index "
            "and cannot be processed as a transcript."
        )

    if not file_path.is_file():
        raise CresmoDomainError(f"Transcript file not found: {file_path}")

    raw_body = file_path.read_text(encoding=DEFAULT_ENCODING).strip()
    if not raw_body:
        raise CresmoDomainError(f"Transcript file is empty: {file_path}")

    content_id = _derive_content_id(file_path.stem, raw_body)
    body, meta = parse_frontmatter(raw_body)
    body = body.strip()
    (
        title,
        channel_name,
        channel_id,
        category,
        source_url,
        description,
        publication_date,
    ) = _resolve_metadata(meta, file_path, file_path.stem, taxonomy_port=taxonomy_port)

    channel = Channel(
        name=channel_name,
        id=channel_id,
        category=category,
    )
    provenance = MediaProvenance.create(
        url=source_url,
        description=description,
        publication_date=publication_date,
    )
    content = Content(
        id=content_id,
        title=title,
        text=body,
    )
    return StageTranscript(
        channel=channel,
        provenance=provenance,
        content=content,
    )


def is_subpath(target_path: Path, parent_dir: Path | None) -> bool:
    """Determine whether a target file path is located within a parent directory."""
    if parent_dir is None:
        return False
    try:
        return target_path.resolve().is_relative_to(parent_dir.resolve())
    except (ValueError, RuntimeError):
        return False


def ensure_transcript_saved(
    vault_port: VaultRepositoryPort,
    file_path: Path,
    transcript: StageTranscript,
    target_dir: Path | None = None,
) -> None:
    """Persist transcript via vault_port if not already located inside target_dir.

    Conforms to Hexagonal Architecture: physical file persistence is encapsulated
    by VaultRepositoryPort adapter, preventing direct disk I/O in the application layer.
    """
    effective_dir = (
        target_dir if target_dir is not None else vault_port.resolve_stage_dir(StageName.RAW)
    )
    if is_subpath(file_path, effective_dir):
        return
    vault_port.save_stage_transcript(StageName.RAW, transcript)
