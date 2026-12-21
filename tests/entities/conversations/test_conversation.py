from facebook_media_archive.entities import (
    Conversation,
    JsonImage,
    JsonVideo,
    Message,
    Person,
)


def test_conversation_preserves_sampled_context_and_message_order():
    sender_a = Person(name="Sender A")
    sender_b = Person(name="Sender B")
    first = Message(
        sender=sender_a,
        timestamp_ms=1000,
        content="First message",
        media=(JsonImage(uri="messages/inbox/photo.jpg"),),
    )
    second = Message(
        sender=sender_b,
        timestamp_ms=2000,
        media=(JsonVideo(uri="messages/inbox/video.mp4"),),
    )

    conversation = Conversation(
        participants=(sender_a, sender_b),
        title="Example conversation",
        thread_path="inbox/example",
        is_still_participant=True,
        messages=(first, second),
    )

    assert conversation.participants == (sender_a, sender_b)
    assert conversation.title == "Example conversation"
    assert conversation.thread_path == "inbox/example"
    assert conversation.is_still_participant is True
    assert conversation.messages == (first, second)
    assert conversation.messages[0].media[0].media_type == "image"
    assert conversation.messages[1].media[0].media_type == "video"


def test_message_allows_optional_content_and_empty_media():
    message = Message(sender=Person(name="Sender"), timestamp_ms=3000)

    assert message.content is None
    assert message.media == ()
