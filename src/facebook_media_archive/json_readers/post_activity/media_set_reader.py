"""Read generic Facebook media-set records."""

from typing import Any

from ...entities import JsonMedia, MediaSet


def is_media_set(value: dict[str, Any]) -> bool:
    """Return whether a JSON record is a generic media set."""
    return "photos" not in value and any(
        isinstance(item, list)
        and any(isinstance(entry, dict) and "uri" in entry for entry in item)
        for item in value.values()
    )


def read_media_set(
    value: dict[str, Any],
    media: tuple[JsonMedia, ...],
) -> MediaSet:
    """Construct a MediaSet entity from a classified record."""
    title = next(
        (key for key, item in value.items() if isinstance(item, list)),
        None,
    )
    return MediaSet(title=title, media=media)
