from facebook_media_archive.entities import Person


def test_person_preserves_export_name():
    person = Person(name="Sender")

    assert person.name == "Sender"
    assert person.facebook_id is None


def test_person_preserves_optional_facebook_id():
    person = Person(name="Sender", facebook_id="123456789")

    assert person.facebook_id == "123456789"
