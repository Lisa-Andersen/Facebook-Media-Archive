"""Typed image records found in Facebook JSON."""

from dataclasses import dataclass, field
from typing import Any, Mapping

from .media import ExifData, JsonMedia


@dataclass(frozen=True)
class JsonImage(JsonMedia):
    """Image media with photo EXIF data."""

    exif: tuple[ExifData, ...] = field(default_factory=tuple)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "JsonImage":
        common = JsonMedia.from_dict(value)
        metadata = value.get("media_metadata") or {}
        photo_metadata = metadata.get("photo_metadata") or {}
        exif_data = photo_metadata.get("exif_data") or []
        return cls(
            uri=common.uri,
            creation_timestamp=common.creation_timestamp,
            title=common.title,
            description=common.description,
            exif=tuple(ExifData.from_dict(item) for item in exif_data),
        )
