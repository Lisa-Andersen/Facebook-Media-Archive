"""Read and construct typed media records from Facebook JSON."""

from collections.abc import Iterable, Iterator
from typing import Any

from ..entities import JsonImage, JsonMedia, JsonVideo
from .export_reader import ExportReaderError

IMAGE_EXTENSIONS = frozenset({".jpg", ".jpeg", ".png", ".gif", ".webp"})
VIDEO_EXTENSIONS = frozenset({".mp4", ".mov", ".avi", ".m4v", ".3gp"})
MEDIA_URI_PREFIX = "posts/media/"


class UnsupportedMediaTypeError(ExportReaderError):
    """Raised when a referenced media file type is not supported."""


def iter_media_records(value: Any) -> Iterator[dict[str, Any]]:
    """Yield media dictionaries nested in a JSON value."""
    if isinstance(value, dict):
        if (
            isinstance(value.get("uri"), str)
            and MEDIA_URI_PREFIX in value["uri"]
        ):
            yield value
        for child in value.values():
            yield from iter_media_records(child)
    elif isinstance(value, list):
        for child in value:
            yield from iter_media_records(child)


def media_from_record(value: dict[str, Any]) -> JsonMedia:
    """Construct a typed media entity from one JSON record."""
    uri = value["uri"].lower()
    if uri.endswith(tuple(IMAGE_EXTENSIONS)):
        return JsonImage.from_dict(value)
    if uri.endswith(tuple(VIDEO_EXTENSIONS)):
        return JsonVideo.from_dict(value)
    raise UnsupportedMediaTypeError(
        f"Unsupported media type for URI: {value['uri']}"
    )


def media_from_records(
    values: Iterable[dict[str, Any]],
) -> tuple[JsonMedia, ...]:
    """Construct deduplicated typed media entities."""
    media: list[JsonMedia] = []
    seen: set[str] = set()
    for value in values:
        normalized_uri = value["uri"].split("your_facebook_activity/", 1)[-1]
        if normalized_uri in seen:
            continue
        seen.add(normalized_uri)
        media.append(media_from_record(value))
    return tuple(media)
