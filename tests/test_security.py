from core.security import hash_password, verify_password


def test_same_password_hashes_differently():
    assert hash_password("Marketing#2026") != hash_password("Marketing#2026")


def test_correct_password_verifies():
    stored = hash_password("Marketing#2026")
    assert verify_password(stored, "Marketing#2026") is True


def test_wrong_password_fails():
    stored = hash_password("Marketing#2026")
    assert verify_password(stored, "marketing#2026") is False


def test_hash_is_not_the_password():
    assert "Marketing#2026" not in hash_password("Marketing#2026")


def test_garbage_hash_fails_closed():
    assert verify_password("not-a-hash", "anything") is False
