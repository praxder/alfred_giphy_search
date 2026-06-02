"""Alfred Grid View JSON output formatting."""

from __future__ import annotations

import hashlib
import json
import os

_FALLBACK_ICON = os.path.normpath(
    os.path.join(os.path.dirname(__file__), "..", "icons", "fallback.png")
)
_ATTRIBUTION = "Powered by GIPHY"


def render(items):
    payload = {"items": list(items)}
    return json.dumps(payload, ensure_ascii=False)


def result_item(result, *, icon_path):
    return {
        "uid": result.id or _uid_for(result.gif_url),
        "type": "default",
        "title": result.title or "GIF",
        "subtitle": _format_subtitle(result),
        "arg": result.gif_url,
        "quicklookurl": result.gif_url,
        "icon": {"path": icon_path or _FALLBACK_ICON},
        "mods": {
            "shift": {"arg": result.gif_url, "subtitle": "⇧ Open in browser (animated)"},
        },
    }


def error_item(title, subtitle="", *, icon_path=None):
    return {
        "title": title,
        "subtitle": subtitle,
        "valid": False,
        "icon": {"path": icon_path or _FALLBACK_ICON},
    }


def missing_config_item():
    return error_item(
        "GIPHY search is not configured",
        "Set your GIPHY API key in the workflow configuration",
    )


def api_error_item(message):
    return error_item("GIPHY search failed", message or "Unknown API error")


def quota_error_item(message):
    return error_item(
        "GIPHY rate limit reached",
        message or "Too many requests — try again shortly",
    )


def empty_results_item(query):
    q = query.strip() if isinstance(query, str) else ""
    subtitle = f"No GIFs for “{q}”" if q else "No GIFs found"
    return error_item("No results", subtitle)


def hint_item():
    return error_item("Type something to search GIPHY", _ATTRIBUTION)


def _format_subtitle(result):
    if result.width and result.height:
        return f"{result.width}×{result.height} · {_ATTRIBUTION}"
    return _ATTRIBUTION


def _uid_for(value):
    return hashlib.sha1(value.encode("utf-8")).hexdigest()
