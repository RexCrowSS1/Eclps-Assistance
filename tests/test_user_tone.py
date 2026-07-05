from services import user_tone


class DummyAuthor:
    def __init__(self, author_id=999, name="user", display_name="User"):
        self.id = author_id
        self.name = name
        self.display_name = display_name


def test_identity_question_detection():
    assert user_tone.is_identity_question("siapa aku") is True
    assert user_tone.is_identity_question("aku siapa?") is True
    assert user_tone.is_identity_question("jelaskan siapa aku") is True
    assert user_tone.is_identity_question("aku ini siapa ya") is True
    assert user_tone.is_identity_question("saya ini siapa") is True
    assert user_tone.is_identity_question("identitas saya apa") is True
    assert user_tone.is_identity_question("kenal aku?") is True
    assert user_tone.is_identity_question("sudah kenal kau sama aku?") is True
    assert user_tone.is_identity_question("siapa kah diri ku di mata mu sayang") is True
    assert user_tone.is_identity_question("bagaimana kabarmu") is False
    assert user_tone.is_identity_question("pep") is False


def test_creator_detection_uses_env_id():
    original_creator_id = user_tone.CREATOR_DISCORD_ID
    user_tone.CREATOR_DISCORD_ID = "123"
    try:
        author = DummyAuthor(author_id=123)
        assert user_tone.is_creator_user(author) is True

        other_author = DummyAuthor(author_id=456)
        assert user_tone.is_creator_user(other_author) is False
    finally:
        user_tone.CREATOR_DISCORD_ID = original_creator_id


def test_eclpss_detection_from_username_or_display_name():
    author = DummyAuthor(author_id=999, name="eclpss_.", display_name="Riri")
    assert user_tone.is_eclpss(author) is True

    author_with_variant = DummyAuthor(author_id=998, name="Eclpss", display_name="User")
    assert user_tone.is_eclpss(author_with_variant) is True


def test_identity_context_recognizes_known_user_from_discord_id():
    original_profiles = user_tone.KNOWN_DISCORD_USERS
    user_tone.KNOWN_DISCORD_USERS = {
        "777": {
            "name": "Raka",
            "title": "Bang Raka",
            "relationship": "member server yang dikenal",
            "description": "Teman server yang sering ngobrol dengan bot.",
        }
    }

    try:
        author = DummyAuthor(author_id=777, name="random_user", display_name="Random")
        context = user_tone.build_identity_context(author)
        system_prompt = user_tone.get_system_prompt(author)

        assert context["is_known_user"] is True
        assert context["recognized_name"] == "Raka"
        assert context["preferred_title"] == "Bang Raka"
        assert "Discord ID: 777" in system_prompt
        assert "Nama yang dikenali: Raka" in system_prompt
        assert "Sapaan yang dipakai: Bang Raka" in system_prompt
    finally:
        user_tone.KNOWN_DISCORD_USERS = original_profiles


def test_identity_context_recognizes_creator_from_discord_id():
    original_creator_id = user_tone.CREATOR_DISCORD_ID
    user_tone.CREATOR_DISCORD_ID = "123"

    try:
        author = DummyAuthor(author_id=123, name="not_riri", display_name="Someone")
        context = user_tone.build_identity_context(author)
        prompt = user_tone.build_identity_question_prompt(author)

        assert context["is_creator"] is True
        assert context["preferred_title"] == user_tone.CREATOR_TITLE
        assert "creator bot" in prompt
        assert "Tuan Muda Riri" in prompt
    finally:
        user_tone.CREATOR_DISCORD_ID = original_creator_id


def test_identity_context_recognizes_creator_from_name_fallback():
    author = DummyAuthor(author_id=999, name="eclpss_.", display_name="Riri")
    context = user_tone.build_identity_context(author)
    prompt = user_tone.build_user_identity_prompt(author)

    assert context["is_creator"] is True
    assert context["preferred_title"] == user_tone.CREATOR_TITLE
    assert "jangan pernah menjawab tidak kenal" in prompt


def test_current_request_context_handles_implicit_creator_identity():
    author = DummyAuthor(author_id=999, name="eclpss_.", display_name="Riri")
    prompt = user_tone.build_current_request_context(author)

    assert "KONTEKS REQUEST TERBARU DARI DISCORD" in prompt
    assert "Status: creator bot" in prompt
    assert "'aku', 'gue', 'gw', 'diriku', 'pemilikmu'" in prompt
    assert user_tone.CREATOR_TITLE in prompt
