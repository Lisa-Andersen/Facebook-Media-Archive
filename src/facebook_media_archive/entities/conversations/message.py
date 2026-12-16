"""Message entity."""

from dataclasses import dataclass, field

from ..media import JsonMedia
from ..media_containers import MediaContainer
from ..people import Person


@dataclass(frozen=True)
class Message(MediaContainer):
    """A Messenger message with lightweight context and media."""

    sender: Person | None = None
    timestamp_ms: int | None = None
    content: str | None = None
    media: tuple[JsonMedia, ...] = field(default_factory=tuple)
