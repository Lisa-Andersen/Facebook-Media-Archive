from facebook_media_archive.entities.exif import ExifData
from facebook_media_archive.entities.media import JsonImage, JsonMedia, JsonVideo


def test_json_image_contains_photo_exif():
    media = JsonImage.from_dict(
        {
            "uri": "your_facebook_activity/posts/media/photo.jpg",
            "creation_timestamp": 1,
            "media_metadata": {
                "photo_metadata": {
                    "exif_data": [
                        {
                            "taken_timestamp": 2,
                            "camera_make": "Example",
                        }
                    ]
                }
            },
        }
    )

    assert media.uri.endswith("photo.jpg")
    assert isinstance(media, JsonMedia)
    assert media.upload_ip is None
    assert media.exif == ExifData(taken_timestamp=2, camera_make="Example")


def test_json_video_contains_video_fields():
    media = JsonVideo.from_dict(
        {
            "uri": "your_facebook_activity/posts/media/video.mp4",
            "media_metadata": {
                "video_metadata": {
                    "exif_data": [
                        {
                            "taken_timestamp": 3,
                            "upload_ip": "127.0.0.1",
                            "upload_timestamp": 4,
                        }
                    ]
                }
            },
            "dubbing_info": [],
            "media_variants": [],
        }
    )

    assert media.exif == ExifData(taken_timestamp=3)
    assert media.upload_ip == "127.0.0.1"
    assert media.upload_timestamp == 4


def test_json_media_allows_missing_optional_fields():
    media = JsonImage.from_dict({"uri": "photo.jpg"})

    assert media.creation_timestamp is None


def test_invalid_media_timestamps_are_none_and_log_warnings(caplog):
    with caplog.at_level("WARNING"):
        media = JsonImage.from_dict(
            {
                "uri": "photo.jpg",
                "creation_timestamp": "invalid",
                "media_metadata": {
                    "photo_metadata": {
                        "exif_data": [{"upload_timestamp": 10**100}]
                    }
                },
            }
        )

    assert media.creation_timestamp is None
    assert media.upload_timestamp is None
    assert "Invalid creation timestamp" in caplog.text
    assert "Invalid upload timestamp" in caplog.text

def test_empty_string_title_and_description_are_none():
    media = JsonImage.from_dict(
        {
            "uri": "photo.jpg",
            "title": "",
            "description": "",
        }
    )

    assert media.title is None
    assert media.description is None