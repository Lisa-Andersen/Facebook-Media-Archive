"""Person entity."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Person:
    """A person identified by the name supplied by the Facebook export."""

    name: str
    facebook_id: str | None = None
