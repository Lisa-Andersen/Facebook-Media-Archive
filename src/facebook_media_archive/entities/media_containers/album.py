"""Album entity."""

from dataclasses import dataclass, field

from ..media import JsonMedia
from ..media_container import MediaContainer


@dataclass(frozen=True)
class Album(MediaContainer):
    """A Facebook album with album-level context and media."""

    name: str | None = None
    description: str | None = None
    last_modified_timestamp: int | None = None
    cover_photo: JsonMedia | None = None
    media: tuple[JsonMedia, ...] = field(default_factory=tuple)
