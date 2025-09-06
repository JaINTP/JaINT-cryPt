import pytest

from jaint_crypt.core.strategy import CodecStrategy
from jaint_crypt.core.strategies_std import (
    Base64Codec,
    Base64UrlCodec,
    HexCodec,
    HtmlCodec,
    JsonCodec,
    SqlSingleQuoteCodec,
    UnicodeEscapeCodec,
    UrlCodec,
)


class Dummy(CodecStrategy):
    def key(self) -> str:
        return "dummy"

    def label(self) -> str:
        return "Dummy"


@pytest.mark.parametrize(
    "codec, plain, encoded",
    [
        (UrlCodec(), "a b", "a%20b"),
        (HtmlCodec(), "<a>", "&lt;a&gt;"),
        (JsonCodec(), "hi", '"hi"'),
        (SqlSingleQuoteCodec(), "it's", "it''s"),
        (Base64Codec(), "hi", "aGk="),
        (Base64UrlCodec(), "hi", "aGk"),
        (HexCodec(), "hi", "6869"),
        (UnicodeEscapeCodec(), "hi", "hi"),
    ],
)
def test_encode_decode(codec, plain, encoded):
    assert codec.encode(plain) == encoded
    if codec.__class__.decode is not CodecStrategy.decode:
        assert codec.decode(encoded) == plain


def test_jsoncodec_invalid():
    c = JsonCodec()
    assert c.decode("not json") == "[Invalid JSON]"


def test_jsoncodec_compact():
    c = JsonCodec()
    assert c.decode('{"a": 1}') == '{"a":1}'
    assert c.decode('[1, 2]') == '[1,2]'


def test_base64_invalid():
    c = Base64Codec()
    assert c.decode("a$") == "[Invalid Base64]"


def test_base64url_invalid():
    c = Base64UrlCodec()
    assert c.decode("a$") == "[Invalid Base64 URL-safe]"


def test_hex_invalid():
    c = HexCodec()
    assert c.decode("zz") == "[Invalid Hex]"


def test_unicode_invalid():
    c = UnicodeEscapeCodec()
    assert c.decode("\\uZZZZ") == "[Invalid Unicode]"


def test_strategy_not_implemented():
    d = Dummy()
    with pytest.raises(NotImplementedError):
        d.encode("x")
    with pytest.raises(NotImplementedError):
        d.decode("x")
