"""Standard codec strategies for JaiNT-cryPt."""

from __future__ import annotations

import base64
import html
import json
import urllib.parse
from typing import List

from .strategy import CodecStrategy


# Individual codecs


class UrlCodec(CodecStrategy):
    """URL encoding and decoding."""

    def key(self) -> str:
        return "url"

    def label(self) -> str:
        return "URL"

    def encode(self, s: str) -> str:
        return urllib.parse.quote(s, safe="")

    def decode(self, s: str) -> str:
        return urllib.parse.unquote(s)


class HtmlCodec(CodecStrategy):
    """HTML entity encoding and decoding."""

    def key(self) -> str:
        return "html"

    def label(self) -> str:
        return "HTML entities"

    def encode(self, s: str) -> str:
        return html.escape(s, quote=False)

    def decode(self, s: str) -> str:
        return html.unescape(s)


class JsonCodec(CodecStrategy):
    """JSON string encoding and decoding."""

    def key(self) -> str:
        return "json"

    def label(self) -> str:
        return "JSON string"

    def encode(self, s: str) -> str:
        return json.dumps(s, ensure_ascii=False)

    def decode(self, s: str) -> str:
        try:
            val = json.loads(s)
            if isinstance(val, (dict, list)):
                return json.dumps(val, ensure_ascii=False, separators=(",", ":"))
            return str(val)
        except Exception:
            return "[Invalid JSON]"


class SqlSingleQuoteCodec(CodecStrategy):
    """Double single quotes for SQL strings."""

    def key(self) -> str:
        return "sql"

    def label(self) -> str:
        return "SQL (single quotes doubled)"

    def encode(self, s: str) -> str:
        return s.replace("'", "''")


class Base64Codec(CodecStrategy):
    """Standard Base64 codec."""

    def key(self) -> str:
        return "b64"

    def label(self) -> str:
        return "Base64"

    def encode(self, s: str) -> str:
        return base64.b64encode(s.encode("utf-8")).decode("ascii")

    def decode(self, s: str) -> str:
        pad = "=" * (-len(s) % 4)
        try:
            return base64.b64decode(s + pad).decode("utf-8", errors="replace")
        except Exception:
            return "[Invalid Base64]"


class Base64UrlCodec(CodecStrategy):
    """URL-safe Base64 codec."""

    def key(self) -> str:
        return "b64url"

    def label(self) -> str:
        return "Base64 URL-safe"

    def encode(self, s: str) -> str:
        return base64.urlsafe_b64encode(s.encode("utf-8")).decode("ascii").rstrip("=")

    def decode(self, s: str) -> str:
        pad = "=" * (-len(s) % 4)
        try:
            return base64.urlsafe_b64decode(s + pad).decode("utf-8", errors="replace")
        except Exception:
            return "[Invalid Base64 URL-safe]"


class HexCodec(CodecStrategy):
    """Hexadecimal codec."""

    def key(self) -> str:
        return "hex"

    def label(self) -> str:
        return "Hex"

    def encode(self, s: str) -> str:
        return s.encode("utf-8").hex()

    def decode(self, s: str) -> str:
        try:
            return bytes.fromhex(s).decode("utf-8", errors="replace")
        except Exception:
            return "[Invalid Hex]"


class UnicodeEscapeCodec(CodecStrategy):
    """Unicode escape codec."""

    def key(self) -> str:
        return "unicode"

    def label(self) -> str:
        return "Unicode escapes"

    def encode(self, s: str) -> str:
        # Mirrors decode and avoids Python-level looping for efficiency
        return s.encode("unicode_escape").decode("ascii")

    def decode(self, s: str) -> str:
        try:
            return s.encode("utf-8").decode("unicode_escape")
        except Exception:
            return "[Invalid Unicode]"


# Default registry in preferred order
DEFAULT_STRATEGIES: List[CodecStrategy] = [
    UrlCodec(),
    HtmlCodec(),
    JsonCodec(),
    SqlSingleQuoteCodec(),
    Base64Codec(),
    Base64UrlCodec(),
    HexCodec(),
    UnicodeEscapeCodec(),
]

DEFAULT_ORDER: List[str] = [s.key() for s in DEFAULT_STRATEGIES]
