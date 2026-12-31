"""HTTP/1.1 for PyWeb: the shared message format, plus this server's limits.

Think of the post office sorting room. The rules for reading an envelope are
the same in every post office, so they live in one shared rule book:
``pynet.http1``, which PyNet's HTTP client and WebSocket handshake use too.
What each post office decides for itself is how big a parcel it takes and how
long it waits. Those are PyWeb's own, in ``Limits``.
"""

import math
from dataclasses import dataclass

from pynet.http1 import (
    KNOWN_METHODS,
    STATUS_REASONS,
    HttpParseError,
    RequestHead,
    encode_chunk,
    encode_response_head,
    parse_request_head,
    split_target,
    wants_keep_alive,
)
from pynet.http1 import request_body_length as body_length

__all__ = [
    "KNOWN_METHODS",
    "STATUS_REASONS",
    "HttpParseError",
    "Limits",
    "RequestHead",
    "body_length",
    "encode_chunk",
    "encode_response_head",
    "parse_head",
    "split_target",
    "wants_keep_alive",
]


@dataclass(frozen=True)
class Limits:
    """Size, count, and time limits for one HTTP server.

    Every value must be positive and finite.
    """

    max_head_bytes: int = 16 * 1024
    max_headers: int = 100
    max_body_bytes: int = 1024 * 1024
    header_timeout: float = 10.0
    body_timeout: float = 30.0
    keepalive_timeout: float = 5.0
    write_timeout: float = 30.0
    max_connections: int = 1_000

    def __post_init__(self) -> None:
        """Validate that every limit is positive and finite."""
        for name, value in vars(self).items():
            if not math.isfinite(value) or value <= 0:
                msg = f"{name} must be positive and finite, got {value!r}"
                raise ValueError(msg)


def parse_head(raw: bytes, limits: Limits) -> RequestHead:
    """Parse the request head (everything before the blank line) within ``limits``.

    Raises:
        HttpParseError: With the status to answer, if the head is malformed
            or has more than ``limits.max_headers`` headers.

    """
    return parse_request_head(raw, max_headers=limits.max_headers)
