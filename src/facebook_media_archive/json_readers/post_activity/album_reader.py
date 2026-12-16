"""Read Facebook album records."""

from typing import Any

from ...entities import Album, JsonMedia
from ...entities.helper_methods import validate_timestamp
from ..media_reader import media_from_record


def is_album(value: dict[str, Any]) -> bool:
    """Return whether a JSON record has the album shape."""
    return all(
        field in value
        for field in (
            "name",
            "photos",
            "cover_photo",
            "last_modified_timestamp",
            "description",
        )
    )


def read_album(
    value: dict[str, Any],
    media: tuple[JsonMedia, ...],
) -> Album:
    """Construct an Album entity from a classified record."""
    cover_photo = value.get("cover_photo")
    return Album(
        name=value.get("name"),
        description=value.get("description"),
        last_modified_timestamp=validate_timestamp(
            value.get("last_modified_timestamp"),
            field_name="album last-modified",
        ),
        cover_photo=(
            media_from_record(cover_photo)
            if isinstance(cover_photo, dict) and "uri" in cover_photo
            else None
        ),
        media=media,
    )
