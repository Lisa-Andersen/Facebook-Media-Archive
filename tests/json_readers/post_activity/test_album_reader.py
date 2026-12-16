import json

from facebook_media_archive.entities import JsonImage
from facebook_media_archive.json_readers.post_activity.album_reader import (
    is_album,
    read_album,
)
from facebook_media_archive.json_readers.post_activity import read


def test_album_reader_recognizes_album_shape_and_context():
    cover = {"uri": "your_facebook_activity/posts/media/cover.jpg"}
    value = {
        "name": "Holiday",
        "photos": [],
        "cover_photo": cover,
        "last_modified_timestamp": 42,
        "description": "A trip",
    }

    assert is_album(value)
    cover_media = JsonImage(uri="cover.jpg")
    album = read_album(value, (cover_media,))

    assert album.name == "Holiday"
    assert album.description == "A trip"
    assert album.cover_photo.uri.endswith("cover.jpg")
    assert album.media == (cover_media,)


def test_album_reader_keeps_album_with_only_cover_photo(
    tmp_path,
    make_export,
):
    root = make_export({})
    (root / "posts" / "activity.json").write_text(
        json.dumps(
            {
                "name": "Cover-only album",
                "photos": [],
                "cover_photo": {
                    "uri": (
                        "your_facebook_activity/posts/media/cover.jpg"
                    )
                },
                "last_modified_timestamp": 2,
                "description": "",
            }
        ),
        encoding="utf-8",
    )

    containers = read(tmp_path)

    assert len(containers) == 1
    assert containers[0].media[0].uri.endswith("cover.jpg")
