"""Typed video records found in Facebook JSON."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from .media import JsonMedia


@dataclass(frozen=True)
class JsonVideo(JsonMedia):
    """Video media with video metadata."""

    dubbing_info: tuple[Any, ...] = field(default_factory=tuple)
    media_variants: tuple[Any, ...] = field(default_factory=tuple)

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "JsonVideo":
        common = JsonMedia.from_dict(value)
        return cls(
            uri=common.uri,
            creation_timestamp=common.creation_timestamp,
            title=common.title,
            description=common.description,
            upload_ip=common.upload_ip,
            upload_timestamp=common.upload_timestamp,
            exif=common.exif,
            dubbing_info=tuple(value.get("dubbing_info") or ()),
            media_variants=tuple(value.get("media_variants") or ()),
        )
