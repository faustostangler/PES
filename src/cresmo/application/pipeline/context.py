"""Pipeline execution context value object encapsulating user, channel, content, and prompt_set provenance."""

from __future__ import annotations

from dataclasses import dataclass

from cresmo.domain.entities import UserIdentity
from cresmo.domain.entities.identity import SESSION_ID_DELIMITER
from cresmo.domain.value_objects import DEFAULT_PROMPT_SET_ID, Channel, Content, PromptSetId


@dataclass(frozen=True, slots=True)
class PipelineExecutionContext:
    """Execution context binding user identity, channel, content, and prompt_set provenance.

    Encapsulates the foundational pillars of pipeline execution:
    1. user_identity: authenticated or anonymous operator
    2. channel: composite creator and channel identity (Channel VO)
    3. content: composite media item, video, transcript, and session identity (Content VO)
    4. prompt_set: resolved PromptSetId scoping sparse prompt overlays (ADR-085)

    Conforms to ADR-031, ADR-032, ADR-033, and ADR-085.
    """

    user_identity: UserIdentity
    channel: Channel
    content: Content
    prompt_set: PromptSetId = DEFAULT_PROMPT_SET_ID

    def __post_init__(self) -> None:
        if not isinstance(self.user_identity, UserIdentity):
            raise TypeError(f"user_identity must be UserIdentity, got {type(self.user_identity)}")
        if not isinstance(self.channel, Channel):
            raise TypeError(f"channel must be Channel, got {type(self.channel)}")
        if not isinstance(self.content, Content):
            raise TypeError(f"content must be Content, got {type(self.content)}")
        if not isinstance(self.prompt_set, PromptSetId):
            raise TypeError(f"prompt_set must be PromptSetId, got {type(self.prompt_set)}")
        if not self.content.session_id:
            ch_token = self.channel.id.value if self.channel.id else self.channel.name
            object.__setattr__(
                self,
                "content",
                Content(
                    id=self.content.id,
                    title=self.content.title,
                    text=self.content.text,
                    session_id=f"{ch_token}{SESSION_ID_DELIMITER}{self.content.id.value}",
                ),
            )
