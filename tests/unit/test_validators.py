from app.utils.validators import is_valid_phone, parse_positive_decimal, parse_positive_int
from app.utils.security import looks_like_spam


def test_valid_phone():
    assert is_valid_phone("+998901234567")
    assert is_valid_phone("998901234567")
    assert not is_valid_phone("12345")


def test_positive_decimal():
    assert parse_positive_decimal("65.5") is not None
    assert parse_positive_decimal("-5") is None
    assert parse_positive_decimal("abc") is None


def test_positive_int():
    assert parse_positive_int("10") == 10
    assert parse_positive_int("-1") is None
    assert parse_positive_int("abc") is None


def test_spam_detection():
    assert looks_like_spam("aaaaaaaaaaaaaaaaa")
    assert looks_like_spam("http://a.com http://b.com http://c.com")
    assert not looks_like_spam("Bu oddiy tavsif matni.")
