"""Tests for the copy-gif action."""

import unittest

from workflow import action


class Recorder:
    def __init__(self):
        self.calls = []

    def __call__(self, *args):
        self.calls.append(args)


class CopyGif(unittest.TestCase):
    def test_given_url_when_copied_then_fetched_path_goes_to_clipboard(self):
        # Arrange
        clipboard = Recorder()
        notifier = Recorder()
        # Act
        code = action.copy_gif(
            "https://media.giphy.com/x/d.gif",
            fetcher=lambda url: "/cache/gifs/x.gif",
            clipboard=clipboard,
            notifier=notifier,
        )
        # Assert
        self.assertEqual(code, 0)
        self.assertEqual(clipboard.calls, [("/cache/gifs/x.gif",)])

    def test_given_blank_url_when_copied_then_returns_error_and_notifies(self):
        notifier = Recorder()
        code = action.copy_gif("", clipboard=Recorder(), notifier=notifier)
        self.assertEqual(code, 1)
        self.assertEqual(len(notifier.calls), 1)

    def test_given_download_error_when_copied_then_returns_error(self):
        def fetcher(url):
            raise action.DownloadError("nope")

        code = action.copy_gif("https://x/y.gif", fetcher=fetcher, clipboard=Recorder(), notifier=Recorder())
        self.assertEqual(code, 1)

    def test_given_fetch_returns_none_when_copied_then_returns_error(self):
        code = action.copy_gif(
            "https://x/y.gif", fetcher=lambda url: None, clipboard=Recorder(), notifier=Recorder()
        )
        self.assertEqual(code, 1)

    def test_given_clipboard_error_when_copied_then_returns_error(self):
        def clipboard(path):
            raise action.ClipboardError("boom")

        code = action.copy_gif(
            "https://x/y.gif", fetcher=lambda url: "/x.gif", clipboard=clipboard, notifier=Recorder()
        )
        self.assertEqual(code, 1)


class ApplescriptString(unittest.TestCase):
    def test_given_quotes_and_backslashes_when_escaped_then_both_escaped(self):
        self.assertEqual(action._applescript_string(r'a"b\c'), r'a\"b\\c')


if __name__ == "__main__":
    unittest.main()
