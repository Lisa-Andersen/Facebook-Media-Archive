from facebook_media_archive.entities.exif import ExifData
from facebook_media_archive.entities.media import JsonImage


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


def test_invalid_exif_timestamps_are_none_and_log_warnings(caplog):
    with caplog.at_level("WARNING"):
        exif = ExifData.from_dict(
            {
                "taken_timestamp": "invalid",
                "modified_timestamp": 10**100,
            }
        )

    assert exif.taken_timestamp is None
    assert exif.modified_timestamp is None
    assert "Invalid taken timestamp" in caplog.text
    assert "Invalid modified timestamp" in caplog.text


def test_empty_string_title_and_description_are_none():
    exif = ExifData.from_dict(
        {
            "title": "",
            "image_description": "",
        }
    )

    assert exif.title is None
    assert exif.image_description is None


def test_exif_preserves_location_dimensions_attribution_and_thumbnail():
    thumbnail = b"thumbnail"

    exif = ExifData.from_dict(
        {
            "gps_latitude": 55.6761,
            "gps_longitude": 12.5683,
            "gps_altitude": 12.5,
            "image_width": 1920,
            "image_height": 1080,
            "artist": "Example Photographer",
            "copyright": "Example Copyright",
            "thumbnail_data": thumbnail,
        }
    )

    assert exif.gps_latitude == 55.6761
    assert exif.gps_longitude == 12.5683
    assert exif.gps_altitude == 12.5
    assert exif.image_width == 1920
    assert exif.image_height == 1080
    assert exif.artist == "Example Photographer"
    assert exif.copyright == "Example Copyright"
    assert exif.thumbnail_data == thumbnail
