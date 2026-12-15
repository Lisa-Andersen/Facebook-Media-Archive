"""Generic helpers for reading an extracted Facebook export."""

import json
from pathlib import Path
from typing import Any, Iterator


ACTIVITY_DIR = Path("your_facebook_activity")


class ExportReaderError(Exception):
    """Raised when an export cannot be read."""


def find_activity_root(source: Path) -> Path:
    """Return the Facebook activity directory under the supplied parent."""
    activity_root = Path(source).expanduser().resolve() / ACTIVITY_DIR
    if activity_root.is_dir():
        return activity_root
    raise ExportReaderError(
        f"Could not find Facebook activity directory at {activity_root}"
    )


def find_json_files(source: Path, relative_directory: Path) -> list[Path]:
    """Return every JSON file below a directory in the export."""
    directory = find_activity_root(source) / relative_directory
    if not directory.is_dir():
        raise ExportReaderError(
            f"Could not find export directory at {directory}"
        )
    return sorted(directory.glob("**/*.json"))


def load_json(path: Path) -> Any:
    """Load one UTF-8 JSON file."""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ExportReaderError(f"Could not read {path}: {error}") from error


def iter_media_records(
    value: Any,
    uri_prefix: str,
) -> Iterator[dict[str, Any]]:
    """Yield media dictionaries whose URI starts with ``uri_prefix``."""
    if isinstance(value, dict):
        uri = value.get("uri")
        if isinstance(uri, str) and uri_prefix in uri:
            yield value
        for child in value.values():
            yield from iter_media_records(child, uri_prefix)
    elif isinstance(value, list):
        for child in value:
            yield from iter_media_records(child, uri_prefix)
