from facebook_media_archive.json_readers.images import JsonImage
from facebook_media_archive.json_readers.media import ExifData, JsonMedia
from facebook_media_archive.json_readers.videos import JsonVideo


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
    assert media.exif == (
        ExifData(taken_timestamp=2, camera_make="Example"),
    )


def test_json_video_contains_video_fields():
    media = JsonVideo.from_dict(
        {
            "uri": "your_facebook_activity/posts/media/video.mp4",
            "media_metadata": {
                "video_metadata": {
                    "exif_data": [{"upload_timestamp": 3}]
                }
            },
            "dubbing_info": [],
            "media_variants": [],
        }
    )

    assert media.exif == (ExifData(upload_timestamp=3),)


def test_json_media_allows_missing_optional_fields():
    media = JsonMedia.from_dict({"uri": "photo.jpg"})

    assert media.creation_timestamp is None
