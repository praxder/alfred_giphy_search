"""Tests for the download/cache helpers."""

import os
import tempfile
import unittest

from workflow import cache


class Paths(unittest.TestCase):
    def test_given_same_url_when_thumbnail_path_then_deterministic(self):
        url = "https://media.giphy.com/x/200w_s.jpg"
        self.assertEqual(cache.thumbnail_path(url, "/c"), cache.thumbnail_path(url, "/c"))

    def test_given_url_when_thumbnail_path_then_under_thumbnails_subdir(self):
        path = cache.thumbnail_path("https://media.giphy.com/x/200w_s.jpg", "/c")
        self.assertIn(f"{os.sep}thumbnails{os.sep}", path)

    def test_given_url_when_gif_path_then_under_gifs_subdir_with_gif_ext(self):
        path = cache.gif_path("https://media.giphy.com/x/d.gif", "/c")
        self.assertIn(f"{os.sep}gifs{os.sep}", path)
        self.assertTrue(path.endswith(".gif"))


class IsGif(unittest.TestCase):
    def test_given_gif89a_header_when_checked_then_true(self):
        self.assertTrue(cache.is_gif(b"GIF89a\x00\x01"))

    def test_given_gif87a_header_when_checked_then_true(self):
        self.assertTrue(cache.is_gif(b"GIF87a\x00\x01"))

    def test_given_png_header_when_checked_then_false(self):
        self.assertFalse(cache.is_gif(b"\x89PNG\r\n\x1a\n"))


class FetchThumbnail(unittest.TestCase):
    def test_given_already_cached_file_when_fetched_then_returns_path_without_network(self):
        # Arrange
        url = "https://media.giphy.com/x/200w_s.jpg"
        with tempfile.TemporaryDirectory() as cache_dir:
            path = cache.thumbnail_path(url, cache_dir)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(b"cached")
            # Act
            result = cache.fetch_thumbnail(url, cache_dir=cache_dir)
            # Assert
            self.assertEqual(result, path)

    def test_given_non_http_url_when_fetched_then_returns_none(self):
        self.assertIsNone(cache.fetch_thumbnail("ftp://x/y.gif", cache_dir="/c"))


if __name__ == "__main__":
    unittest.main()
