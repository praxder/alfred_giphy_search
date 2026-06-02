"""Tests for Alfred Grid View JSON formatting."""

import json
import unittest

from workflow import alfred
from workflow.giphy import GifResult

RESULT = GifResult(
    id="abc123",
    title="happy cat",
    page_url="https://giphy.com/gifs/abc123",
    still_url="https://media.giphy.com/abc123/200w_s.jpg",
    gif_url="https://media.giphy.com/abc123/downsized.gif",
    width=320,
    height=240,
)


class ResultItem(unittest.TestCase):
    def test_given_result_when_built_then_arg_and_quicklook_are_gif_url(self):
        item = alfred.result_item(RESULT, icon_path="/tmp/x.jpg")
        self.assertEqual(item["arg"], RESULT.gif_url)
        self.assertEqual(item["quicklookurl"], RESULT.gif_url)

    def test_given_result_when_built_then_uid_is_giphy_id(self):
        item = alfred.result_item(RESULT, icon_path="/tmp/x.jpg")
        self.assertEqual(item["uid"], "abc123")

    def test_given_icon_path_when_built_then_icon_uses_it(self):
        item = alfred.result_item(RESULT, icon_path="/tmp/x.jpg")
        self.assertEqual(item["icon"], {"path": "/tmp/x.jpg"})

    def test_given_no_icon_path_when_built_then_icon_uses_fallback(self):
        item = alfred.result_item(RESULT, icon_path=None)
        self.assertTrue(item["icon"]["path"].endswith("fallback.png"))

    def test_given_result_when_built_then_shift_mod_opens_in_browser(self):
        item = alfred.result_item(RESULT, icon_path="/tmp/x.jpg")
        self.assertEqual(item["mods"]["shift"]["arg"], RESULT.gif_url)
        self.assertIn("browser", item["mods"]["shift"]["subtitle"].lower())

    def test_given_result_when_built_then_subtitle_includes_attribution(self):
        item = alfred.result_item(RESULT, icon_path="/tmp/x.jpg")
        self.assertIn("Powered by GIPHY", item["subtitle"])

    def test_given_blank_title_when_built_then_title_defaults(self):
        result = GifResult("id", "", "p", "s", "g", 0, 0)
        item = alfred.result_item(result, icon_path=None)
        self.assertEqual(item["title"], "GIF")


class Render(unittest.TestCase):
    def test_given_items_when_rendered_then_valid_json_with_items_array(self):
        item = alfred.result_item(RESULT, icon_path="/tmp/x.jpg")
        payload = json.loads(alfred.render([item]))
        self.assertEqual(payload["items"][0]["uid"], "abc123")


class HelperItems(unittest.TestCase):
    def test_given_error_item_when_built_then_marked_invalid(self):
        self.assertFalse(alfred.error_item("oops")["valid"])

    def test_given_missing_config_when_built_then_mentions_api_key(self):
        self.assertIn("API key", alfred.missing_config_item()["subtitle"])


if __name__ == "__main__":
    unittest.main()
