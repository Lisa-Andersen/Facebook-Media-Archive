"""Collectively read Facebook post activity JSON."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

from ...entities import MediaContainer
from ..export_reader import find_json_files, load_json
from ..media_reader import iter_media_records, media_from_records
from .album_reader import is_album, read_album
from .media_set_reader import is_media_set, read_media_set
from .post_reader import is_post, read_post

POSTS_DIRECTORY = Path("posts")


def read(source: Path) -> tuple[MediaContainer, ...]:
    """Read all recognized post activity containers."""
    containers: list[MediaContainer] = []
    for record in _iter_activity_records(source):
        if is_album(record):
            album_media = list(record.get("photos") or ())
            cover_photo = record.get("cover_photo")
            
            """Add cover photo to album media if it exists."""
            if isinstance(cover_photo, dict) and "uri" in cover_photo:
                album_media.append(cover_photo)

            media = media_from_records(album_media)
            if media:
                containers.append(read_album(record, media))
        elif is_post(record):
            media = media_from_records(iter_media_records(record))
            if media:
                containers.append(read_post(record, media))
        elif is_media_set(record):
            media = media_from_records(iter_media_records(record))
            if media:
                containers.append(read_media_set(record, media))
    return tuple(containers)


def _iter_activity_records(source: Path) -> Iterator[dict[str, Any]]:
    """Yield top-level JSON records from every file under ``posts``."""
    for path in find_json_files(source, POSTS_DIRECTORY):
        value = load_json(path)
        records = value if isinstance(value, list) else [value]
        for record in records:
            if isinstance(record, dict):
                yield record
