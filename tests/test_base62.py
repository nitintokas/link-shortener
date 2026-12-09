import pytest

from app.base62 import encode


def test_encode_known_values() -> None:
    assert encode(0) == "0"
    assert encode(1) == "1"
    assert encode(10) == "a"
    assert encode(35) == "z"
    assert encode(36) == "A"
    assert encode(61) == "Z"
    assert encode(62) == "10"


def test_encode_rejects_negative() -> None:
    with pytest.raises(ValueError):
        encode(-1)
