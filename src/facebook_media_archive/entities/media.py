"""Application media entities parsed from Facebook exports."""

from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from typing import Any

from .exif import ExifData
from .helper_methods import validate_timestamp, validate_empty_string


@dataclass(frozen=True)
class JsonMedia(ABC):
    """Fields shared by image and video records in Facebook post JSON."""

    uri: str
    creation_timestamp: int | None = None
    title: str | None = None
    description: str | None = None
    upload_ip: str | None = None
    upload_timestamp: int | None = None
    exif: ExifData | None = None

    @property
    @abstractmethod
    def media_type(self) -> str:
        """Return the recognized media type."""
        raise NotImplementedError

    @staticmethod
    def _common_fields(value: Mapping[str, Any]) -> dict[str, Any]:
        """Read fields shared by concrete Facebook media entities."""
        metadata = value.get("media_metadata") or {}
        photo_metadata = metadata.get("photo_metadata") or {}
        video_metadata = metadata.get("video_metadata") or {}
        exif_data = (
            photo_metadata.get("exif_data")
            or video_metadata.get("exif_data")
            or []
        )
        upload_data = exif_data[0] if exif_data else {}
        return {
            "uri": value["uri"],
            "creation_timestamp": validate_timestamp(
                value.get("creation_timestamp"),
                field_name="creation",
            ),
            "title": validate_empty_string(value.get("title")),
            "description": validate_empty_string(value.get("description")),
            "upload_ip": upload_data.get("upload_ip"),
            "upload_timestamp": validate_timestamp(
                upload_data.get("upload_timestamp"),
                field_name="upload",
            ),
            "exif": ExifData.from_dict(upload_data) if upload_data else None,
        }

    def enrich_exif(self) -> "JsonMedia":
        """Fill derivable missing EXIF fields from this media record."""
        existing = self.exif or ExifData()
        enriched = existing._enrich_dates(
            taken_timestamp=existing.taken_timestamp,
            creation_timestamp=self.creation_timestamp,
        )._enrich_description(
            title=self.title,
            description=self.description,
        )
        return replace(self, exif=enriched)

"""Concrete media types."""

@dataclass(frozen=True)
class JsonImage(JsonMedia):
    """Image media with photo EXIF data."""

    @property
    def media_type(self) -> str:
        return "image"

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "JsonImage":
        return cls(**JsonMedia._common_fields(value))


@dataclass(frozen=True)
class JsonVideo(JsonMedia):
    """Video media with video metadata."""

    dubbing_info: tuple[Any, ...] = field(default_factory=tuple)
    media_variants: tuple[Any, ...] = field(default_factory=tuple)

    @property
    def media_type(self) -> str:
        return "video"

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "JsonVideo":
        common = JsonMedia._common_fields(value)
        return cls(
            **common,
            dubbing_info=tuple(value.get("dubbing_info") or ()),
            media_variants=tuple(value.get("media_variants") or ()),
        )
