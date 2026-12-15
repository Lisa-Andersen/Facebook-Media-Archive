"""Typed representations of media records found in Facebook JSON."""

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class ExifData:
    """EXIF fields observed in Facebook photo and video metadata."""

    upload_ip: str | None = None
    upload_timestamp: int | None = None
    taken_timestamp: int | None = None
    modified_timestamp: int | None = None
    camera_make: str | None = None
    camera_model: str | None = None
    iso: int | None = None
    focal_length: str | None = None
    exposure: str | None = None
    f_stop: str | None = None
    orientation: int | None = None

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "ExifData":
        """Create EXIF data from one Facebook ``exif_data`` object."""
        return cls(
            upload_ip=value.get("upload_ip"),
            upload_timestamp=value.get("upload_timestamp"),
            taken_timestamp=value.get("taken_timestamp"),
            modified_timestamp=value.get("modified_timestamp"),
            camera_make=value.get("camera_make"),
            camera_model=value.get("camera_model"),
            iso=value.get("iso"),
            focal_length=value.get("focal_length"),
            exposure=value.get("exposure"),
            f_stop=value.get("f_stop"),
            orientation=value.get("orientation"),
        )


@dataclass(frozen=True)
class JsonMedia:
    """Fields shared by image and video records in Facebook post JSON."""

    uri: str
    creation_timestamp: int | None = None
    title: str | None = None
    description: str | None = None

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "JsonMedia":
        """Create shared media fields from a Facebook media dictionary."""
        return cls(
            uri=value["uri"],
            creation_timestamp=value.get("creation_timestamp"),
            title=value.get("title"),
            description=value.get("description"),
        )
