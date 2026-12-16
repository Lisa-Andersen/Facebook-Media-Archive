from pathlib import Path

import pytest

from facebook_media_archive.json_readers.posts_reader import (
    UnsupportedMediaTypeError,
    find_post_media,
    load_post_media,
    load_post_media_objects,
)


def test_loads_media_records_from_all_json_files(tmp_path, make_export):
    """Media JSON objects are returned by their normalized media URI."""
    make_export(
        {
            "photos": [
                {
                    "uri": "your_facebook_activity/posts/media/photo.jpg",
                    "creation_timestamp": 1,
                }
            ]
        }
    )

    records = load_post_media(tmp_path)

    record = records["posts/media/photo.jpg"]
    assert record["uri"].endswith("photo.jpg")


def test_deduplicates_media_by_uri(tmp_path, make_export):
    """The same media referenced by two JSON files is loaded only once."""
    root = make_export(
        {"photos": [{"uri": "your_facebook_activity/posts/media/photo.jpg"}]}
    )
    second = root / "posts" / "other.json"
    second.write_text(
        '{"photos": [{"uri": "your_facebook_activity/posts/media/photo.jpg"}]}',
        encoding="utf-8",
    )

    assert len(load_post_media(tmp_path)) == 1


def test_loads_media_as_typed_objects(tmp_path, make_export):
    make_export(
        {
            "photos": [
                {"uri": "your_facebook_activity/posts/media/photo.jpg"},
                {"uri": "your_facebook_activity/posts/media/video.mp4"},
            ]
        }
    )

    objects = load_post_media_objects(load_post_media(tmp_path))

    assert [type(item).__name__ for item in objects] == [
        "JsonImage",
        "JsonVideo",
    ]


def test_rejects_unsupported_media_type(tmp_path, make_export):
    make_export(
        {"photos": [{"uri": "your_facebook_activity/posts/media/file.pdf"}]}
    )

    with pytest.raises(UnsupportedMediaTypeError, match="Unsupported media type"):
        load_post_media_objects(load_post_media(tmp_path))


def test_finds_physical_media_without_json_reference(tmp_path, make_export):
    """Files on disk without a JSON reference are reported separately."""
    root = make_export(
        {"photos": [{"uri": "your_facebook_activity/posts/media/photo.jpg"}]}
    )
    media_dir = root / "posts" / "media"
    media_dir.mkdir(parents=True, exist_ok=True)
    (media_dir / "photo.jpg").write_bytes(b"photo")
    (media_dir / "not-in-json.png").write_bytes(b"other")

    unreferenced = find_post_media(
        tmp_path, load_post_media(tmp_path)
    )

    assert unreferenced == [Path("posts/media/not-in-json.png")]
