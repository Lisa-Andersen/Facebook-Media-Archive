import json

from facebook_media_archive.entities import Album, MediaSet, Post
from facebook_media_archive.json_readers.post_activity import read


def test_collective_reader_returns_post_album_and_media_set(
    tmp_path,
    make_export,
):
    root = make_export({})
    (root / "posts" / "activity.json").write_text(
        json.dumps(
            [
                {
                    "timestamp": 1,
                    "fbid": "post-id",
                    "media": [
                        {
                            "uri": (
                                "your_facebook_activity/posts/media/post.jpg"
                            )
                        }
                    ],
                    "label_values": [{"label": "Tekst", "value": "Hello"}],
                },
                {
                    "name": "Album",
                    "photos": [
                        {
                            "uri": (
                                "your_facebook_activity/posts/media/album.jpg"
                            )
                        }
                    ],
                    "cover_photo": {
                        "uri": (
                            "your_facebook_activity/posts/media/album.jpg"
                        )
                    },
                    "last_modified_timestamp": 2,
                    "description": "Album description",
                },
                {
                    "photos_v2": [
                        {
                            "uri": (
                                "your_facebook_activity/posts/media/set.jpg"
                            )
                        }
                    ]
                },
            ]
        ),
        encoding="utf-8",
    )

    containers = read(tmp_path)

    assert isinstance(containers[0], Post)
    assert isinstance(containers[1], Album)
    assert containers[1].media[0].uri.endswith("album.jpg")
    assert isinstance(containers[2], MediaSet)


def test_collective_reader_skips_media_free_posts_and_albums(
    tmp_path,
    make_export,
):
    root = make_export({})
    (root / "posts" / "activity.json").write_text(
        json.dumps(
            [
                {
                    "timestamp": 1,
                    "fbid": "post-id",
                    "media": [],
                    "label_values": [{"label": "Tekst", "value": "Hello"}],
                },
                {
                    "name": "Empty album",
                    "photos": [],
                    "cover_photo": {},
                    "last_modified_timestamp": 2,
                    "description": "",
                },
            ]
        ),
        encoding="utf-8",
    )

    assert read(tmp_path) == ()
