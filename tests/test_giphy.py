"""Tests for the GIPHY API client and response mapping."""

import email.message
import io
import unittest
import urllib.error

from workflow import giphy

SAMPLE_PAYLOAD = {
    "data": [
        {
            "id": "abc123",
            "title": "happy cat",
            "url": "https://giphy.com/gifs/abc123",
            "images": {
                "fixed_width_still": {
                    "url": "https://media.giphy.com/abc123/200w_s.jpg",
                    "width": "200",
                    "height": "150",
                },
                "downsized": {
                    "url": "https://media.giphy.com/abc123/downsized.gif",
                    "width": "320",
                    "height": "240",
                },
                "original": {
                    "url": "https://media.giphy.com/abc123/giphy.gif",
                    "width": "480",
                    "height": "360",
                },
            },
        }
    ]
}


class MapResponse(unittest.TestCase):
    def test_given_full_payload_when_mapped_then_extracts_expected_fields(self):
        # Arrange / Act
        results = giphy.map_response(SAMPLE_PAYLOAD)
        # Assert
        self.assertEqual(len(results), 1)
        result = results[0]
        self.assertEqual(result.id, "abc123")
        self.assertEqual(result.title, "happy cat")
        self.assertEqual(result.page_url, "https://giphy.com/gifs/abc123")
        self.assertEqual(result.still_url, "https://media.giphy.com/abc123/200w_s.jpg")

    def test_given_downsized_present_when_mapped_then_gif_url_prefers_downsized(self):
        result = giphy.map_response(SAMPLE_PAYLOAD)[0]
        self.assertEqual(result.gif_url, "https://media.giphy.com/abc123/downsized.gif")
        self.assertEqual(result.width, 320)
        self.assertEqual(result.height, 240)

    def test_given_only_original_when_mapped_then_gif_url_falls_back_to_original(self):
        # Arrange
        payload = {
            "data": [
                {
                    "id": "x",
                    "images": {"original": {"url": "https://media.giphy.com/x/giphy.gif"}},
                }
            ]
        }
        # Act
        result = giphy.map_response(payload)[0]
        # Assert
        self.assertEqual(result.gif_url, "https://media.giphy.com/x/giphy.gif")

    def test_given_only_original_still_when_mapped_then_still_url_falls_back(self):
        payload = {
            "data": [
                {
                    "id": "x",
                    "images": {
                        "original_still": {"url": "https://media.giphy.com/x/still.jpg"},
                        "downsized": {"url": "https://media.giphy.com/x/d.gif"},
                    },
                }
            ]
        }
        result = giphy.map_response(payload)[0]
        self.assertEqual(result.still_url, "https://media.giphy.com/x/still.jpg")

    def test_given_item_without_any_gif_rendition_when_mapped_then_item_skipped(self):
        payload = {"data": [{"id": "x", "images": {}}]}
        self.assertEqual(giphy.map_response(payload), [])

    def test_given_empty_payload_when_mapped_then_returns_empty_list(self):
        self.assertEqual(giphy.map_response({}), [])


class ValidateConfig(unittest.TestCase):
    def test_given_blank_api_key_when_validated_then_raises_missing_config(self):
        config = giphy.SearchConfig(api_key="")
        with self.assertRaises(giphy.MissingConfigError):
            giphy.validate_config(config)

    def test_given_api_key_when_validated_then_does_not_raise(self):
        giphy.validate_config(giphy.SearchConfig(api_key="key"))


class HttpError(unittest.TestCase):
    def _make_http_error(self, code, reason, body):
        return urllib.error.HTTPError(
            "https://api.giphy.com", code, reason, email.message.Message(), io.BytesIO(body)
        )

    def test_given_429_when_classified_then_returns_quota_error(self):
        # Arrange
        exc = self._make_http_error(429, "Too Many Requests", b'{"meta":{"msg":"Rate limit"}}')
        # Act
        result = giphy._http_error(exc)
        # Assert
        self.assertIsInstance(result, giphy.QuotaError)
        self.assertEqual(str(result), "Rate limit")

    def test_given_403_when_classified_then_returns_api_error(self):
        exc = self._make_http_error(403, "Forbidden", b'{"meta":{"msg":"Invalid key"}}')
        result = giphy._http_error(exc)
        self.assertIsInstance(result, giphy.ApiError)
        self.assertNotIsInstance(result, giphy.QuotaError)


if __name__ == "__main__":
    unittest.main()
