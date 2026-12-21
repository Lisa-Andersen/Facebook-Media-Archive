from pathlib import Path
from typing import Any, Iterator

from facebook_media_archive.entities.helper_methods import (
    validate_empty_string,
    validate_timestamp,
)
from facebook_media_archive.entities.media import JsonMedia

from ...entities import Person, Conversation, Message
from facebook_media_archive.json_readers import media_reader
from facebook_media_archive.json_readers.export_reader import ExportReaderError, find_activity_root, load_json
from facebook_media_archive.json_readers.media_reader import media_from_records

MESSAGES_DIR = Path("messages")
STICKERS_DIR = Path("stickers_used") # Directory for stickers, which we want to ignore
MEDIA_KEYS = ("photos", "videos")

def read(source: Path) -> tuple[Conversation, ...]:
    """Read all message folders containing media from the source directory."""
    # We start out by screening conversations if they have media or not
    # We filter out folders that do not contain any media
    message_dir = _message_dir(source)
    mediaFolders = _find_folders_with_media(message_dir)

    conversations: list[Conversation] = []
    for folder in sorted(mediaFolders):
        conversations.extend(_read_conversation(folder))
    return tuple(conversations)

def _message_dir(source: Path) -> Path:
    """Find the root directory of the messages, which contains the messages folder."""
    dir = find_activity_root(source) / MESSAGES_DIR
    if not dir.is_dir():
        raise ExportReaderError(
            f"Could not find the messages directory at {dir}"
        )
    return dir

def _find_folders_with_media(message_dir: Path) -> set[Path]:
    """Returns Parent-folders which contains folders with media inside.
    We assume these parent folders contain json pointing to the media"""
   
    media_extensions = (
        media_reader.IMAGE_EXTENSIONS | media_reader.VIDEO_EXTENSIONS
    )
    folders: set[Path] = set()
    for path in message_dir.rglob("*"):
        if (
            path.is_file()
            and path.suffix.lower() in media_extensions
            and "" not in path.relative_to(message_dir).parts
            and STICKERS_DIR.name not in path.relative_to(message_dir).parts
        ):
            conversation_folder = path.parent
            while conversation_folder != message_dir:
                if any(conversation_folder.glob("message_*.json")):
                    folders.add(conversation_folder)
                    break
                conversation_folder = conversation_folder.parent
    return folders


def _read_conversation(folder: Path) -> Iterator[Conversation]:
    """Yield one Conversation for each JSON file in the folder."""
    json_files: list[Path] = sorted(folder.glob("*.json"))
    if not json_files:
        raise ExportReaderError(
            f"No conversation JSON files found in media folder {folder}"
        )
    for json_file in json_files:
        json = load_json(json_file)
        participants: tuple[Person, ...] = _get_participants(json)
        messages: tuple[Message, ...] = tuple(_messages_from_conversation_json(json))
        yield Conversation(
                participants = participants,
                title = json.get("title"),
                messages = messages
            )


def _get_participants(data: dict[str, Any]) -> tuple[Person, ...]:
    """Get the participants from the given JSON data."""
    if "participants" not in data:
        raise ExportReaderError(
            f"Missing 'participants' key in {data}"
        )
    return tuple(Person(p["name"], None) for p in data.get("participants", []))

def _messages_from_conversation_json(data: dict[str, Any]) -> tuple[Message, ...]:
    """Get the relevant messages from a specific Conversation JSON data."""
    if "messages" not in data:
        raise ExportReaderError(
            f"Missing 'messages' key in {data}"
        )
    messages: list[dict[str, Any]] = list(filter(lambda m: _is_media_message(m), data.get("messages", [])))
    return tuple(_create_message(m) for m in messages)

def _is_media_message(message:  dict[str, Any]) -> bool:
    """Check if the given message contains any media attachments."""
    return any(message.get(key) for key in MEDIA_KEYS)

def _create_message(json_messages: dict[str, Any]) -> Message:
    """Create Message objects from a message JSON data."""
    media: tuple[JsonMedia, ...] = media_from_records(_media_records(json_messages))
    return Message(
        sender=Person(
            validate_empty_string(json_messages.get("sender_name")),
            None,
        ),
        timestamp_ms=validate_timestamp(
            json_messages.get("timestamp_ms"),
            field_name="message",
        ),
        media=media
    )

def _media_records(message: dict[str, Any]):
    for key in ("photos", "videos"):
        yield from message.get(key, [])