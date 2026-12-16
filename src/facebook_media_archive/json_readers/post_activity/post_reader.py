"""Read Facebook post records.

Some Facebook export files represent a post with a compact record containing
``timestamp``, ``fbid``, ``media``, and ``label_values``. The human-written
post text is stored in ``label_values`` as an item whose ``label`` is
``"Tekst"`` and whose ``value`` contains the text.
"""

from typing import Any

from ...entities import JsonMedia, Post
from ...entities.helper_methods import validate_timestamp


def is_post(value: dict[str, Any]) -> bool:
    """Return whether a record has Facebook's compact post shape.

    The field check intentionally tests for keys rather than validating their
    values. Value validation, especially timestamp validation, belongs to the
    entity construction step so malformed data can be handled consistently.
    """
    return (
        "timestamp" in value
        and "fbid" in value
        and "media" in value
        and "label_values" in value
    )


def read_post(
    value: dict[str, Any],
    media: tuple[JsonMedia, ...],
) -> Post:
    """Construct a Post entity from a classified record."""
    return Post(
        timestamp=validate_timestamp(
            value.get("timestamp"),
            field_name="post",
        ),
        message=_post_message(value),
        media=media,
    )


def _post_message(value: dict[str, Any]) -> str | None:
    """Extract human-written post text from Facebook's export structures.

    ``label_values`` is the primary source for compact post records. It is a
    list of labelled values, so only the item labelled ``"Tekst"`` represents
    the post message. The nested ``data[].post`` form is retained as a fallback
    for the other post-export format.
    """
    for item in value.get("data") or []:
        if isinstance(item, dict) and isinstance(item.get("post"), str):
            return item["post"]
    for label in value.get("label_values") or []:
        if isinstance(label, dict) and (label.get("label") == "Tekst" or label.get("label") == "Send besked"):
            message = label.get("value")
            if isinstance(message, str):
                return message
    return None
