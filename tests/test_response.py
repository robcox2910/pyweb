"""Tests for HTTP response building.

A response is the reply letter. These tests verify that responses
are built and serialised correctly.
"""

from pyweb.http1 import STATUS_REASONS
from pyweb.response import (
    STATUS_PHRASES,
    Response,
    StatusCode,
    html_response,
    json_response,
    method_not_allowed,
    not_found,
    text_response,
)

STATUS_200 = 200
STATUS_404 = 404
STATUS_413 = 413


class TestResponseSerialization:
    """Verify response serialisation to bytes."""

    def test_basic_response(self) -> None:
        """A basic response should serialise with status line and body."""
        resp = Response(status=STATUS_200, body="Hello")
        raw = resp.to_bytes()
        assert b"HTTP/1.1 200 OK" in raw
        assert b"Hello" in raw

    def test_content_length_auto_set(self) -> None:
        """Content-Length should be set automatically."""
        resp = Response(body="Hello")
        raw = resp.to_bytes()
        assert b"Content-Length: 5" in raw

    def test_custom_header(self) -> None:
        """Custom headers should appear in the response."""
        resp = Response(headers={"X-Custom": "value"})
        raw = resp.to_bytes()
        assert b"X-Custom: value" in raw


class TestResponseHelpers:
    """Verify convenience response functions."""

    def test_html_response(self) -> None:
        """html_response should set Content-Type to text/html."""
        resp = html_response("<h1>Hi</h1>")
        assert resp.headers["Content-Type"] == "text/html; charset=utf-8"
        assert resp.body == "<h1>Hi</h1>"
        assert resp.status == STATUS_200

    def test_json_response(self) -> None:
        """json_response should set Content-Type to application/json."""
        resp = json_response('{"ok": true}')
        assert resp.headers["Content-Type"] == "application/json"

    def test_text_response(self) -> None:
        """text_response should set Content-Type to text/plain."""
        resp = text_response("hello")
        assert resp.headers["Content-Type"] == "text/plain"

    def test_not_found(self) -> None:
        """not_found should return a 404 response."""
        resp = not_found()
        assert resp.status == STATUS_404
        assert isinstance(resp.body, str)
        assert "404" in resp.body

    def test_not_found_escapes_html(self) -> None:
        """not_found must HTML-escape the message (no reflected XSS)."""
        resp = not_found("No route for GET /<script>alert(1)</script>")
        assert isinstance(resp.body, str)
        assert "<script>" not in resp.body
        assert "&lt;script&gt;" in resp.body

    def test_method_not_allowed_escapes_html(self) -> None:
        """method_not_allowed must HTML-escape method names in the body."""
        resp = method_not_allowed(["<script>"])
        assert isinstance(resp.body, str)
        assert "<script>" not in resp.body
        assert "&lt;script&gt;" in resp.body

    def test_html_with_status(self) -> None:
        """html_response should accept a custom status code."""
        resp = html_response("<h1>Created</h1>", status=StatusCode.CREATED)
        assert resp.status == StatusCode.CREATED


class TestStatusCode:
    """Verify the StatusCode enum."""

    def test_ok(self) -> None:
        """200 should be OK."""
        assert StatusCode.OK == STATUS_200

    def test_not_found_code(self) -> None:
        """404 should be NOT_FOUND."""
        assert StatusCode.NOT_FOUND == STATUS_404

    def test_413_phrase_matches_rfc_9110(self) -> None:
        """413 should be called Content Too Large, the same as the async server."""
        assert STATUS_PHRASES[STATUS_413] == "Content Too Large"
        assert STATUS_PHRASES[STATUS_413] == STATUS_REASONS[STATUS_413]
