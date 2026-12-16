import json
from pathlib import Path

import pytest


@pytest.fixture
def make_export(tmp_path: Path):
    """Create the smallest extracted Facebook export needed by a test."""

    def _make_export(payload: dict) -> Path:
        root = tmp_path / "your_facebook_activity"
        metadata = root / "posts" / "media.json"
        metadata.parent.mkdir(parents=True)
        metadata.write_text(json.dumps(payload), encoding="utf-8")
        return root

    return _make_export
