"""GIPHY search API client and response mapping."""

from __future__ import annotations

import contextlib
import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass

API_URL = "https://api.giphy.com/v1/gifs/search"
DEFAULT_TIMEOUT = 8.0
DEFAULT_LIMIT = 9
MAX_LIMIT = 50
DEFAULT_RATING = "pg-13"

# Renditions tried, in order, for the animated GIF that gets copied/opened.
# downsized first (small, paste-friendly); original last (can be many MiB).
_GIF_RENDITIONS = ("downsized", "downsized_medium", "fixed_width", "original")
# Renditions tried, in order, for the static first-frame grid thumbnail.
_STILL_RENDITIONS = ("fixed_width_still", "original_still")


@dataclass(frozen=True)
class GifResult:
    id: str
    title: str
    page_url: str
    still_url: str
    gif_url: str
    width: int
    height: int


@dataclass(frozen=True)
class SearchConfig:
    api_key: str
    rating: str = DEFAULT_RATING
    limit: int = DEFAULT_LIMIT


class MissingConfigError(Exception):
    """Raised when the GIPHY API key is missing."""


class ApiError(Exception):
    """Raised when the GIPHY API returns an error."""

    def __init__(self, message, *, status=None):
        super().__init__(message)
        self.status = status


class QuotaError(ApiError):
    """Raised when the GIPHY API reports a rate limit."""


def validate_config(config):
    if not config.api_key:
        raise MissingConfigError("giphy_api_key")


def map_response(payload):
    results = []
    for item in payload.get("data") or []:
        images = item.get("images") or {}
        gif = _pick_rendition(images, _GIF_RENDITIONS)
        gif_url = gif.get("url") or ""
        if not gif_url:
            continue
        still = _pick_rendition(images, _STILL_RENDITIONS)
        results.append(
            GifResult(
                id=item.get("id") or "",
                title=item.get("title") or "",
                page_url=item.get("url") or "",
                still_url=still.get("url") or "",
                gif_url=gif_url,
                width=_safe_int(gif.get("width")),
                height=_safe_int(gif.get("height")),
            )
        )
    return results


def search_gifs(query, config, *, timeout=DEFAULT_TIMEOUT):
    validate_config(config)
    params = {
        "api_key": config.api_key,
        "q": query,
        "limit": str(_clamp_limit(config.limit)),
        "rating": config.rating or DEFAULT_RATING,
    }
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            body = resp.read()
    except urllib.error.HTTPError as exc:
        raise _http_error(exc) from exc
    except urllib.error.URLError as exc:
        raise ApiError(f"Network error: {exc.reason}") from exc
    try:
        payload = json.loads(body)
    except (json.JSONDecodeError, TypeError) as exc:
        raise ApiError("Invalid JSON response from GIPHY") from exc
    return map_response(payload)


def _pick_rendition(images, names):
    for name in names:
        rendition = images.get(name) or {}
        if rendition.get("url"):
            return rendition
    return {}


def _clamp_limit(limit):
    try:
        n = int(limit)
    except (TypeError, ValueError):
        n = DEFAULT_LIMIT
    return max(1, min(MAX_LIMIT, n))


def _safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def _http_error(exc):
    message = exc.reason if isinstance(exc.reason, str) else str(exc.reason)
    body = b""
    with contextlib.suppress(Exception):
        body = exc.read()
    if body:
        with contextlib.suppress(json.JSONDecodeError, TypeError, AttributeError):
            payload = json.loads(body)
            meta = payload.get("meta") or {}
            message = meta.get("msg") or payload.get("message") or message
    if exc.code == 429:
        return QuotaError(message or "GIPHY rate limit reached", status=exc.code)
    return ApiError(message or "GIPHY API error", status=exc.code)
