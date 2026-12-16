from facebook_media_archive.entities import JsonImage
from facebook_media_archive.json_readers.post_activity.post_reader import (
    is_post,
    read_post,
)


def test_post_reader_recognizes_post_shape_and_text_label():
    value = {
        "timestamp": 42,
        "fbid": "post-id",
        "media": [],
        "label_values": [{"label": "Tekst", "value": "Post text"}],
    }

    assert is_post(value)
    post = read_post(value, (JsonImage(uri="photo.jpg"),))

    assert post.message == "Post text"
    assert post.timestamp == 42


def test_post_reader_supports_send_message_label():
    value = {
        "timestamp": 42,
        "fbid": "post-id",
        "media": [],
        "label_values": [{"label": "Send besked", "value": "Message"}],
    }

    assert read_post(value, ()).message == "Message"


def test_post_data_takes_precedence_over_label_data():
    value = {
        "timestamp": 42,
        "fbid": "post-id",
        "media": [],
        "data": [{"post": "Text from post data"}],
        "label_values": [{"label": "Tekst", "value": "Text from label"}],
    }

    assert read_post(value, ()).message == "Text from post data"
