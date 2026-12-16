"""Typed representations of media records found in Facebook JSON."""

from dataclasses import dataclass, fields
from typing import Any, Mapping


@dataclass(frozen=True)
class ExifData:
    """EXIF fields observed in Facebook photo and video metadata."""

    taken_timestamp: int | None = None
    datetime_original: str | None = None
    datetime: str | None = None
    modified_timestamp: int | None = None
    camera_make: str | None = None
    camera_model: str | None = None
    iso: int | None = None
    focal_length: str | None = None
    exposure: str | None = None
    f_stop: str | None = None
    orientation: int | None = None
    image_description: str | None = None
    title: str | None = None

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "ExifData":
        """Create EXIF data from one Facebook ``exif_data`` object."""
        return cls(
            taken_timestamp=value.get("taken_timestamp"),
            datetime_original=value.get("datetime_original"),
            datetime=value.get("datetime"),
            modified_timestamp=value.get("modified_timestamp"),
            camera_make=value.get("camera_make"),
            camera_model=value.get("camera_model"),
            iso=value.get("iso"),
            focal_length=value.get("focal_length"),
            exposure=value.get("exposure"),
            f_stop=value.get("f_stop"),
            orientation=value.get("orientation"),
            image_description=value.get("image_description"),
            title=value.get("title"),
        )

    def merge_missing(self, new_data: "ExifData") -> "ExifData":
        """Fill only fields absent from this EXIF value."""
        values = {
            item.name: (
                getattr(self, item.name)
                if getattr(self, item.name) is not None
                else getattr(new_data, item.name)
            )
            for item in fields(self)
        }
        return type(self)(**values)


@dataclass(frozen=True)
class JsonMedia:
    """Fields shared by image and video records in Facebook post JSON."""

    uri: str
    creation_timestamp: int | None = None
    title: str | None = None
    description: str | None = None
    upload_ip: str | None = None
    upload_timestamp: int | None = None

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
        )
