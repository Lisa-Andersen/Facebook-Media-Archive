"""Generic media set entity."""

from dataclasses import dataclass, field

from ..media import JsonMedia
from ..media_container import MediaContainer


@dataclass(frozen=True)
class MediaSet(MediaContainer):
    """A titled or described set of media."""

    title: str | None = None
    description: str | None = None
    media: tuple[JsonMedia, ...] = field(default_factory=tuple)
