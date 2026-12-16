from facebook_media_archive.entities import JsonImage, MediaSet


def test_media_set_stores_title_description_and_media():
    media = (JsonImage(uri="photo.jpg"),)

    media_set = MediaSet(
        title="Imported photos",
        description="Photos without another grouping",
        media=media,
    )

    assert media_set.title == "Imported photos"
    assert media_set.description == "Photos without another grouping"
    assert media_set.media == media
