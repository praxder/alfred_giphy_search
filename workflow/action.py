"""Entry point invoked by Alfred for the selected-result action (copy-gif).

Enter downloads the chosen GIF to a persistent cache path and copies it to the
clipboard as a *file reference* (`POSIX file`), so pasting into Slack, Messages,
etc. preserves the animation. Copying raw image data would paste only the first
frame.
"""

from __future__ import annotations

import contextlib
import subprocess
import sys
import urllib.parse

from workflow import cache


class DownloadError(Exception):
    """Raised when the selected GIF cannot be downloaded."""


class ClipboardError(Exception):
    """Raised when the GIF cannot be placed on the macOS clipboard."""


def copy_gif(url, *, fetcher=None, clipboard=None, notifier=None):
    fetcher = fetcher or _fetch_gif_to_cache
    clipboard = clipboard or _copy_file_to_clipboard
    notifier = notifier or _notify

    if not url:
        notifier("Cannot copy GIF", "No GIF URL was provided.")
        return 1

    try:
        path = fetcher(url)
    except DownloadError as exc:
        notifier("GIF download failed", str(exc))
        return 1

    if not path:
        notifier("GIF download failed", "Could not download the GIF.")
        return 1

    try:
        clipboard(path)
    except ClipboardError as exc:
        notifier("Clipboard copy failed", str(exc))
        return 1

    return 0


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    if len(argv) < 3:
        _notify("Action failed", "Missing arguments. Expected: action <mode> <url>")
        return 1

    mode, url = argv[1], argv[2]
    if mode == "copy-gif":
        return copy_gif(url)

    _notify("Action failed", f"Unknown action mode: {mode}")
    return 1


def _fetch_gif_to_cache(url, *, timeout=cache.GIF_TIMEOUT):
    if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
        raise DownloadError("Only http and https GIF URLs are supported.")
    path = cache.fetch_gif(url, cache_dir=cache.workflow_cache_dir(), timeout=timeout)
    if not path:
        raise DownloadError("The URL did not return a usable GIF.")
    return path


def _copy_file_to_clipboard(path):
    script = f'set the clipboard to POSIX file "{_applescript_string(path)}"'
    try:
        subprocess.run(
            ["/usr/bin/osascript", "-e", script],
            check=True,
            capture_output=True,
        )
    except FileNotFoundError as exc:
        raise ClipboardError("osascript binary not found") from exc
    except subprocess.CalledProcessError as exc:
        stderr = (exc.stderr or b"").decode("utf-8", errors="replace").strip()
        raise ClipboardError(stderr or f"osascript exited {exc.returncode}") from exc


def _applescript_string(text):
    return text.replace("\\", "\\\\").replace('"', '\\"')


def _notify(title, message):
    safe_title = _applescript_string(title or "GIPHY Search")
    safe_message = _applescript_string(message or "")
    script = f'display notification "{safe_message}" with title "{safe_title}"'
    with contextlib.suppress(FileNotFoundError, subprocess.TimeoutExpired, OSError):
        subprocess.run(
            ["/usr/bin/osascript", "-e", script],
            check=False,
            capture_output=True,
            timeout=5,
        )
    print(f"{title}: {message}", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
