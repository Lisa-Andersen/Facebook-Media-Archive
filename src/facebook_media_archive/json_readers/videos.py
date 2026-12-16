"""Typed video records found in Facebook JSON."""

from dataclasses import dataclass, field
from typing import Any, Mapping

from .media import ExifData, JsonMedia


@dataclass(frozen=True)
class JsonVideo(JsonMedia):
    """Video media with video metadata."""

    exif: ExifData | None = None
    dubbing_info: tuple[Any, ...] = field(default_factory=tuple)
    media_variants: tuple[Any, ...] = field(default_factory=tuple)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "JsonVideo":
        common = JsonMedia.from_dict(value)
        metadata = value.get("media_metadata") or {}
        video_metadata = metadata.get("video_metadata") or {}
        exif_data = video_metadata.get("exif_data") or []
        return cls(
            uri=common.uri,
            creation_timestamp=common.creation_timestamp,
            title=common.title,
            description=common.description,
            upload_ip=common.upload_ip,
            upload_timestamp=common.upload_timestamp,
            exif=ExifData.from_dict(exif_data[0]) if exif_data else None,
            dubbing_info=tuple(value.get("dubbing_info") or ()),
            media_variants=tuple(value.get("media_variants") or ()),
        )
