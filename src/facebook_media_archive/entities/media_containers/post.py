"""Post entity."""

from dataclasses import dataclass, field

from ..media import JsonMedia
from ..media_container import MediaContainer


@dataclass(frozen=True)
class Post(MediaContainer):
    """A Facebook post with text, timestamp, and media."""

    timestamp: int | None = None
    message: str | None = None
    media: tuple[JsonMedia, ...] = field(default_factory=tuple)
