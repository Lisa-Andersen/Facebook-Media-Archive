from facebook_media_archive.entities import MediaSet
from facebook_media_archive.json_readers.post_activity.media_set_reader import (
    is_media_set,
    read_media_set,
)


def test_media_set_reader_recognizes_generic_media_lists():
    value = {
        "other_photos_v2": [
            {"uri": "your_facebook_activity/posts/media/photo.jpg"}
        ]
    }

    assert is_media_set(value)
    assert isinstance(read_media_set(value, ()), MediaSet)
