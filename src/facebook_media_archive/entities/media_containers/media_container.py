"""Shared interface for entities that contain media."""

from abc import ABC

from ..media import JsonMedia


class MediaContainer(ABC):
    """Base class for entities that explicitly own typed media."""

    media: tuple[JsonMedia, ...]
