from facebook_media_archive.json_readers.exif import ExifData
from facebook_media_archive.json_readers.images import JsonImage
from facebook_media_archive.json_readers.media import JsonMedia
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
    media = JsonMedia.from_dict({"uri": "photo.jpg"})

    assert media.creation_timestamp is None

def test_enrich_exif_fills_missing_dates():
    original = JsonImage.from_dict(
        {
            "uri": "photo.jpg",
            "creation_timestamp": 42,
            "media_metadata": {
                "photo_metadata": {"exif_data": [{"taken_timestamp": 21}]}
            },
        }
    )
    enriched = original.enrich_exif()

    assert enriched.exif.datetime_original == "1970:01:01 00:00:21"
    assert enriched.exif.datetime == "1970:01:01 00:00:42"
    assert enriched.exif.title is None
    assert enriched.exif.image_description is None
    assert original.exif.datetime_original is None
    assert original.exif.datetime is None


def test_enrich_exif_preserves_existing_values():
    media = JsonImage(
        uri="photo.jpg",
        exif=ExifData(
            datetime_original="2000:01:02 03:04:05",
            datetime="2001:02:03 04:05:06",
        ),
    )
    enriched = media.enrich_exif()

    assert enriched.exif.datetime_original == "2000:01:02 03:04:05"
    assert enriched.exif.datetime == "2001:02:03 04:05:06"


def test_enrich_exif_fills_missing_description_fields():
    media = JsonImage(
        uri="photo.jpg",
        title="A title",
        description="A description",
    )

    enriched = media.enrich_exif()

    assert enriched.exif.title == "A title"
    assert enriched.exif.image_description == "A description"
