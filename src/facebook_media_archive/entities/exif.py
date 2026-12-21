"""EXIF data and enrichment helpers for Facebook media."""

from collections.abc import Mapping
from dataclasses import dataclass, fields
from datetime import UTC, datetime
from typing import Any

from .helper_methods import validate_empty_string, validate_timestamp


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
    gps_latitude: float | None = None
    gps_longitude: float | None = None
    gps_altitude: float | None = None
    image_width: int | None = None
    image_height: int | None = None
    artist: str | None = None
    copyright: str | None = None
    thumbnail_data: bytes | None = None

    @classmethod
    def from_dict(cls, value: Mapping[str, Any]) -> "ExifData":
        """Create EXIF data from one Facebook ``exif_data`` object."""
        return cls(
            taken_timestamp=validate_timestamp(
                value.get("taken_timestamp"),
                field_name="taken",
            ),
            datetime_original=value.get("datetime_original"),
            datetime=value.get("datetime"),
            modified_timestamp=validate_timestamp(
                value.get("modified_timestamp"),
                field_name="modified",
            ),
            camera_make=value.get("camera_make"),
            camera_model=value.get("camera_model"),
            iso=value.get("iso"),
            focal_length=value.get("focal_length"),
            exposure=value.get("exposure"),
            f_stop=value.get("f_stop"),
            orientation=value.get("orientation"),
            image_description=validate_empty_string(value.get("image_description")),
            title=validate_empty_string(value.get("title")),
            gps_latitude=value.get("gps_latitude"),
            gps_longitude=value.get("gps_longitude"),
            gps_altitude=value.get("gps_altitude"),
            image_width=value.get("image_width"),
            image_height=value.get("image_height"),
            artist=validate_empty_string(value.get("artist")),
            copyright=validate_empty_string(value.get("copyright")),
            thumbnail_data=value.get("thumbnail_data"),
        )

    def _merge_missing(self, new_data: "ExifData") -> "ExifData":
        """Fill only fields absent from this EXIF value."""
        values = {
            item.name: (
                getattr(self, item.name)
                if getattr(self, item.name) not in (None, "")
                else getattr(new_data, item.name)
            )
            for item in fields(self)
        }
        return type(self)(**values)

    @staticmethod
    def _format_exif_datetime(timestamp: int) -> str:
        """Format a Unix timestamp using the EXIF date-time representation."""
        return datetime.fromtimestamp(timestamp, UTC).strftime(
            "%Y:%m:%d %H:%M:%S"
        )

    def _enrich_dates(
        self,
        *,
        taken_timestamp: int | None = None,
        creation_timestamp: int | None = None,
    ) -> "ExifData":
        """Fill missing EXIF date fields from Facebook timestamps."""
        return self._merge_missing(
            type(self)(
                datetime_original=(
                    self._format_exif_datetime(taken_timestamp)
                    if taken_timestamp is not None
                    else None
                ),
                datetime=(
                    self._format_exif_datetime(creation_timestamp)
                    if creation_timestamp is not None
                    else None
                ),
            )
        )

    def _enrich_description(
        self,
        *,
        title: str | None = None,
        description: str | None = None,
    ) -> "ExifData":
        """Fill missing EXIF descriptive fields from media metadata."""
        return self._merge_missing(
            type(self)(
                title=title,
                image_description=description,
            )
        )
