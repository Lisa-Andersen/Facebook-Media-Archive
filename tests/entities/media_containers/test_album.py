from facebook_media_archive.entities import Album, JsonImage


def test_album_stores_album_context_and_media():
    cover = JsonImage(uri="cover.jpg")
    media = (cover,)

    album = Album(
        name="Holiday",
        description="A trip",
        last_modified_timestamp=42,
        cover_photo=cover,
        media=media,
    )

    assert album.name == "Holiday"
    assert album.description == "A trip"
    assert album.last_modified_timestamp == 42
    assert album.cover_photo == cover
    assert album.media == media
