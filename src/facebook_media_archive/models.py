"""Small typed models shared by import stages."""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class MediaCandidate:
    """A media file found in a Facebook export."""

    original_path: Path
    media_type: str
    captured_at: datetime | None = None
    media_created_at: datetime | None = None
    source_type: str | None = None
    source_id: str | None = None
    title: str | None = None
    description: str | None = None
