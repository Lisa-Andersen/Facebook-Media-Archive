"""Typed representations of media records found in Facebook JSON."""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from typing import Any

from .exif import ExifData


@dataclass(frozen=True)
class JsonMedia:
    """Fields shared by image and video records in Facebook post JSON."""

    uri: str
    creation_timestamp: int | None = None
    title: str | None = None
    description: str | None = None
    upload_ip: str | None = None
    upload_timestamp: int | None = None
    exif: ExifData | None = None

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "JsonMedia":
        """Create shared media fields from a Facebook media dictionary."""
        metadata = value.get("media_metadata") or {}
        photo_metadata = metadata.get("photo_metadata") or {}
        video_metadata = metadata.get("video_metadata") or {}
        exif_data = (
            photo_metadata.get("exif_data")
            or video_metadata.get("exif_data")
            or []
        )
        upload_data = exif_data[0] if exif_data else {}
        return cls(
            uri=value["uri"],
            creation_timestamp=value.get("creation_timestamp"),
            title=value.get("title"),
            description=value.get("description"),
            upload_ip=upload_data.get("upload_ip"),
            upload_timestamp=upload_data.get("upload_timestamp"),
            exif=ExifData.from_dict(upload_data) if upload_data else None,
        )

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
