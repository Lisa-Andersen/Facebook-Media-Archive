import json
from pathlib import Path

import pytest

from facebook_media_archive.entities import JsonImage
from facebook_media_archive.entities import JsonVideo
from facebook_media_archive.json_readers.export_reader import ExportReaderError
from facebook_media_archive.json_readers.messages.messages_reader import (
    _create_message,
    _find_folders_with_media,
    _get_participants,
    _messages_from_conversation_json,
    _read_conversation,
    read,
)


def _write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value), encoding="utf-8")


def test_read_conversation_builds_conversation_with_media_message(
    tmp_path: Path,
):
    conversation_folder = tmp_path / "conversation"
    conversation_folder.mkdir()
    _write_json(
        conversation_folder / "message_1.json",
        {
            "title": "Example conversation",
            "participants": [{"name": "Sender"}],
            "messages": [
                {
                    "sender_name": "Sender",
                    "timestamp_ms": 1234,
                    "photos": [
                        {"uri": "messages/inbox/example/photos/photo.jpg"}
                    ],
                }
            ],
        },
    )

    conversations = tuple(_read_conversation(conversation_folder))

    assert len(conversations) == 1
    conversation = conversations[0]
    assert conversation.title == "Example conversation"
    assert conversation.participants[0].name == "Sender"
    assert conversation.messages[0].timestamp_ms == 1234
    assert conversation.messages[0].media == (
        JsonImage(uri="messages/inbox/example/photos/photo.jpg"),
    )


def test_read_conversation_raises_when_folder_has_no_json(tmp_path: Path):
    with pytest.raises(ExportReaderError, match="No conversation JSON files"):
        tuple(_read_conversation(tmp_path))


def test_get_participants_raises_when_key_is_missing():
    with pytest.raises(ExportReaderError, match="Missing 'participants' key"):
        _get_participants({})


def test_get_participants_allows_empty_participants():
    assert _get_participants({"participants": []}) == ()


def test_create_message_preserves_missing_timestamp_as_none():
    message = _create_message(
        {
            "sender_name": "Sender",
            "photos": [{"uri": "messages/inbox/example/photos/photo.jpg"}],
        }
    )

    assert message.timestamp_ms is None


def test_messages_without_media_are_excluded():
    messages = _messages_from_conversation_json(
        {
            "messages": [
                {"sender_name": "Sender", "content": "Text only"},
            ]
        }
    )

    assert messages == ()


def test_create_message_reads_photos_and_videos():
    message = _create_message(
        {
            "sender_name": "Sender",
            "photos": [{"uri": "messages/inbox/example/photos/photo.jpg"}],
            "videos": [{"uri": "messages/inbox/example/videos/video.mp4"}],
        }
    )

    assert message.media == (
        JsonImage(uri="messages/inbox/example/photos/photo.jpg"),
        JsonVideo(uri="messages/inbox/example/videos/video.mp4"),
    )


def test_messages_preserve_source_order():
    messages = _messages_from_conversation_json(
        {
            "messages": [
                {
                    "timestamp_ms": 1,
                    "photos": [
                        {"uri": "messages/inbox/example/photos/first.jpg"}
                    ],
                },
                {
                    "timestamp_ms": 2,
                    "videos": [
                        {"uri": "messages/inbox/example/videos/second.mp4"}
                    ],
                },
            ]
        }
    )

    assert tuple(message.timestamp_ms for message in messages) == (1, 2)


def test_read_conversation_yields_one_conversation_per_json_file(
    tmp_path: Path,
):
    _write_json(
        tmp_path / "message_1.json",
        {"participants": [], "messages": []},
    )
    _write_json(
        tmp_path / "message_2.json",
        {"participants": [], "messages": []},
    )

    conversations = tuple(_read_conversation(tmp_path))

    assert len(conversations) == 2


def test_create_message_invalid_timestamp_becomes_none(caplog):
    with caplog.at_level("WARNING"):
        message = _create_message(
            {
                "sender_name": "Sender",
                "timestamp_ms": "invalid",
                "photos": [
                    {"uri": "messages/inbox/example/photos/photo.jpg"}
                ],
            }
        )

    assert message.timestamp_ms is None
    assert "Invalid message timestamp" in caplog.text


def test_read_finds_conversation_from_media_folder(tmp_path: Path):
    conversation_folder = (
        tmp_path
        / "your_facebook_activity"
        / "messages"
        / "inbox"
        / "example"
    )
    (conversation_folder / "photos").mkdir(parents=True)
    (conversation_folder / "photos" / "photo.jpg").touch()
    _write_json(
        conversation_folder / "message_1.json",
        {
            "title": "Example",
            "participants": [],
            "messages": [
                {
                    "photos": [
                        {"uri": "messages/inbox/example/photos/photo.jpg"}
                    ]
                }
            ],
        },
    )

    conversations = read(tmp_path)

    assert len(conversations) == 1
    assert conversations[0].title == "Example"


def test_media_without_nearby_conversation_json_is_ignored(tmp_path: Path):
    media_folder = tmp_path / "messages" / "photos"
    media_folder.mkdir(parents=True)
    (media_folder / "photo.jpg").touch()

    assert _find_folders_with_media(tmp_path / "messages") == set()


def test_find_folders_with_media_ignores_stickers_folder(tmp_path: Path):
    messages_folder = tmp_path / "messages"
    conversation_folder = messages_folder / "inbox" / "example"
    stickers_folder = messages_folder / "stickers_used" / "example"
    conversation_folder.mkdir(parents=True)
    stickers_folder.mkdir(parents=True)
    (conversation_folder / "photo.jpg").touch()
    (conversation_folder / "message_1.json").touch()
    (stickers_folder / "sticker.png").touch()

    folders = _find_folders_with_media(messages_folder)

    assert folders == {conversation_folder}
