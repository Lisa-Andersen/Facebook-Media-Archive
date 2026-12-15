from pathlib import Path

from facebook_media_archive.models import MediaCandidate


def test_media_candidate_keeps_original_path():
    candidate = MediaCandidate(Path("posts/media/photo.jpg"), "image")

    assert candidate.original_path == Path("posts/media/photo.jpg")
    assert candidate.media_type == "image"
