"""Conversation entity."""

from dataclasses import dataclass, field

from ..people import Person
from .message import Message


@dataclass(frozen=True)
class Conversation:
    """A Messenger conversation containing ordered messages."""

    participants: tuple[Person, ...] = field(default_factory=tuple)
    title: str | None = None
    thread_path: str | None = None
    is_still_participant: bool | None = None
    messages: tuple[Message, ...] = field(default_factory=tuple)
