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
