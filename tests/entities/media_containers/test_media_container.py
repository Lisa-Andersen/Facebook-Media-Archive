from facebook_media_archive.entities import (
    Album,
    JsonImage,
    MediaContainer,
    MediaSet,
    Message,
    Post,
)


def test_media_entities_match_the_media_container_protocol():
    media = (JsonImage(uri="photo.jpg"),)

    containers = (
        Post(media=media),
        Album(media=media),
        MediaSet(media=media),
        Message(media=media),
    )

    assert all(isinstance(container, MediaContainer) for container in containers)
