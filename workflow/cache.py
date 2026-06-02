"""Download and on-disk cache under Alfred's workflow cache directory.

Thumbnails (static first frames) are cached for grid icons; full GIFs are
cached to a persistent path because the clipboard holds a *file reference* to
them — the file must outlive the copy action so paste still works.
"""

from __future__ import annotations

import contextlib
import hashlib
import os
import tempfile
import urllib.error
import urllib.parse
import urllib.request

THUMBNAIL_TIMEOUT = 4.0
GIF_TIMEOUT = 15.0
MAX_THUMBNAIL_BYTES = 5 * 1024 * 1024  # 5 MiB
MAX_GIF_BYTES = 25 * 1024 * 1024  # 25 MiB
_THUMBNAIL_SUBDIR = "thumbnails"
_GIF_SUBDIR = "gifs"


def workflow_cache_dir():
    base = os.environ.get("alfred_workflow_cache") or os.path.join(  # noqa: SIM112
        tempfile.gettempdir(), "alfred-giphy-search-cache"
    )
    os.makedirs(base, exist_ok=True)
    return base


def thumbnail_path(url, cache_dir):
    return os.path.join(cache_dir, _THUMBNAIL_SUBDIR, f"{_digest(url)}{_extension_for(url)}")


def gif_path(url, cache_dir):
    return os.path.join(cache_dir, _GIF_SUBDIR, f"{_digest(url)}.gif")


def fetch_thumbnail(url, *, cache_dir, timeout=THUMBNAIL_TIMEOUT):
    if not _is_http(url):
        return None
    return _download(url, thumbnail_path(url, cache_dir), max_bytes=MAX_THUMBNAIL_BYTES, timeout=timeout)


def fetch_gif(url, *, cache_dir, timeout=GIF_TIMEOUT):
    if not _is_http(url):
        return None
    return _download(
        url, gif_path(url, cache_dir), max_bytes=MAX_GIF_BYTES, timeout=timeout, validator=is_gif
    )


def is_gif(body):
    return body.startswith(b"GIF87a") or body.startswith(b"GIF89a")


def _download(url, path, *, max_bytes, timeout, validator=None):
    if os.path.isfile(path) and os.path.getsize(path) > 0:
        return path
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            body = resp.read(max_bytes + 1)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError):
        return None
    if not body or len(body) > max_bytes:
        return None
    if validator is not None and not validator(body):
        return None
    return _atomic_write(body, path)


def _atomic_write(body, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp_fd, tmp_path = tempfile.mkstemp(prefix=".dl-", dir=os.path.dirname(path))
    try:
        with os.fdopen(tmp_fd, "wb") as f:
            f.write(body)
        os.replace(tmp_path, path)
    except OSError:
        with contextlib.suppress(OSError):
            os.unlink(tmp_path)
        return None
    return path


def _is_http(url):
    return bool(url) and urllib.parse.urlsplit(url).scheme in ("http", "https")


def _digest(url):
    return hashlib.sha1(url.encode("utf-8")).hexdigest()


def _extension_for(url):
    base = url.split("?", 1)[0].split("#", 1)[0]
    _, ext = os.path.splitext(base)
    ext = ext.lower()
    if ext in {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}:
        return ext
    return ".jpg"
