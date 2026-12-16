import pytest

from facebook_media_archive.entities import JsonImage, JsonVideo
from facebook_media_archive.json_readers.media_reader import (
    UnsupportedMediaTypeError,
    media_from_records,
    media_from_record,
)


def test_media_reader_constructs_typed_media():
    assert isinstance(
        media_from_record({"uri": "your_facebook_activity/posts/media/a.jpg"}),
        JsonImage,
    )
    assert isinstance(
        media_from_record({"uri": "your_facebook_activity/posts/media/a.mp4"}),
        JsonVideo,
    )


def test_media_reader_deduplicates_by_uri():
    values = [
        {"uri": "your_facebook_activity/posts/media/a.jpg"},
        {"uri": "your_facebook_activity/posts/media/a.jpg"},
    ]

    assert len(media_from_records(values)) == 1


def test_media_reader_rejects_unsupported_extensions():
    with pytest.raises(UnsupportedMediaTypeError):
        media_from_record({"uri": "your_facebook_activity/posts/media/a.pdf"})
