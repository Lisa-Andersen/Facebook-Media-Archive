from pathlib import Path

import pytest

from facebook_media_archive.json_readers.export_reader import (
    ExportReaderError,
    find_activity_root,
    find_json_files,
)


def test_finds_activity_root_from_parent(tmp_path, make_export):
    """The CLI input is the parent containing ``your_facebook_activity``."""
    root = make_export({"other_photos_v2": []})

    assert find_activity_root(tmp_path) == root
    assert find_json_files(tmp_path, Path("posts")) == [
        root / "posts" / "media.json"
    ]


def test_rejects_missing_export(tmp_path):
    """An input without the expected Facebook folder is rejected clearly."""
    with pytest.raises(ExportReaderError, match="Could not find"):
        find_activity_root(tmp_path)
