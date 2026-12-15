"""Read post JSON and discover media referenced by post records."""

import json
from pathlib import Path
from typing import Any, Iterator


ACTIVITY_DIR = Path("your_facebook_activity")
POSTS_DIR = Path("posts")


class PostsReaderError(Exception):
    """Raised when post JSON cannot be read."""


def find_activity_root(source: Path) -> Path:
    """Return the Facebook activity directory under the supplied parent."""
    source = Path(source).expanduser().resolve()
    activity_root = source / ACTIVITY_DIR
    if (activity_root / POSTS_DIR).is_dir():
        return activity_root
    raise PostsReaderError(
        f"Could not find Facebook posts directory at "
        f"{activity_root / POSTS_DIR}"
    )


def find_posts_json_files(source: Path) -> list[Path]:
    """Return every JSON file beneath the export's posts directory."""
    activity_root = find_activity_root(source)
    return sorted((activity_root / POSTS_DIR).glob("**/*.json"))


def load_json(path: Path) -> Any:
    """Load one UTF-8 JSON file."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PostsReaderError(f"Could not read {path}: {error}") from error


def iter_media_records(value: Any) -> Iterator[dict[str, Any]]:
    """Yield media dictionaries whose URI points into ``posts/media``."""
    if isinstance(value, dict):
        uri = value.get("uri")
        if isinstance(uri, str) and "posts/media/" in uri:
            yield value
        for child in value.values():
            yield from iter_media_records(child)
    elif isinstance(value, list):
        for child in value:
            yield from iter_media_records(child)


def load_post_media(source: Path) -> dict[str, dict[str, Any]]:
    """Load media records from every JSON file under ``posts``."""
    records: dict[str, dict[str, Any]] = {}
    for path in find_posts_json_files(source):
        for media in iter_media_records(load_json(path)):
            uri = media["uri"]
            normalized_uri = uri.split("your_facebook_activity/", 1)[-1]
            records.setdefault(normalized_uri, media)
    return records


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
