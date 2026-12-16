"""Typed image records found in Facebook JSON."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .media import JsonMedia


@dataclass(frozen=True)
class JsonImage(JsonMedia):
    """Image media with photo EXIF data."""

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "JsonImage":
        common = JsonMedia.from_dict(value)
        return cls(
            uri=common.uri,
            creation_timestamp=common.creation_timestamp,
            title=common.title,
            description=common.description,
            upload_ip=common.upload_ip,
            upload_timestamp=common.upload_timestamp,
            exif=common.exif,
        )
