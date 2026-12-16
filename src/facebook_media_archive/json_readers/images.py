"""Typed image records found in Facebook JSON."""

from dataclasses import dataclass
from typing import Any, Mapping

from .media import ExifData, JsonMedia


@dataclass(frozen=True)
class JsonImage(JsonMedia):
    """Image media with photo EXIF data."""

    exif: ExifData | None = None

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
            upload_ip=common.upload_ip,
            upload_timestamp=common.upload_timestamp,
            exif=ExifData.from_dict(exif_data[0]) if exif_data else None,
        )
