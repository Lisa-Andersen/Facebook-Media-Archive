from facebook_media_archive.entities import JsonImage, Post


def test_post_stores_context_and_media():
    media = (JsonImage(uri="photo.jpg"),)

    post = Post(timestamp=42, message="A post", media=media)

    assert post.timestamp == 42
    assert post.message == "A post"
    assert post.media == media
