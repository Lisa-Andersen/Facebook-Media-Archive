"""Read post JSON and discover media referenced by post records."""

from pathlib import Path
from typing import Any

from ..entities.media import JsonImage, JsonMedia, JsonVideo
from .export_reader import (
    ExportReaderError,
    find_activity_root,
    find_json_files,
    iter_media_records,
    load_json,
)

POSTS_DIR = Path("posts")
PostsReaderError = ExportReaderError


class UnsupportedMediaTypeError(PostsReaderError):
    """Raised when a referenced media file type is not supported."""


def find_posts_json_files(source: Path) -> list[Path]:
    """Return every JSON file beneath the export's posts directory."""
    return find_json_files(source, POSTS_DIR)


def load_post_media(source: Path) -> dict[str, dict[str, Any]]:
    """Load media records from every JSON file under ``posts``."""
    records: dict[str, dict[str, Any]] = {}
    for path in find_posts_json_files(source):
        for media in iter_media_records(load_json(path), "posts/media/"):
            uri = media["uri"]
            normalized_uri = uri.split("your_facebook_activity/", 1)[-1]
            records.setdefault(normalized_uri, media)
    return records


def load_post_media_objects(
    media_records: dict[str, dict[str, Any]],
) -> list[JsonMedia]:
    """Convert deduplicated post media records into typed objects."""
    objects: list[JsonMedia] = []
    for media in media_records.values():
        uri = media["uri"].lower()
        if uri.endswith((".jpg", ".jpeg", ".png", ".gif", ".webp")):
            objects.append(JsonImage.from_dict(media))
        elif uri.endswith((".mp4", ".mov", ".avi", ".m4v", ".3gp")):
            objects.append(JsonVideo.from_dict(media))
        else:
            raise UnsupportedMediaTypeError(
                f"Unsupported media type for URI: {media['uri']}"
            )
    return objects


def find_post_media(
    source: Path,
    media_records: dict[str, dict[str, Any]],
) -> list[Path]:
    """Find files under ``posts/media`` absent from the JSON media records."""
    activity_root = find_activity_root(source)
    media_root = activity_root / POSTS_DIR / "media"
    referenced = set(media_records)
    return sorted(
        path.relative_to(activity_root)
        for path in media_root.glob("**/*")
        if path.is_file() and str(path.relative_to(activity_root)) not in referenced
    )
