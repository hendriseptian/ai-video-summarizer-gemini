import ast
import pathlib
import re
import unittest
from urllib.parse import parse_qs, urlsplit


SOURCE = pathlib.Path("src/main.py").read_text(encoding="utf-8")
TREE = ast.parse(SOURCE)
FUNCTION = next(
    node for node in TREE.body
    if isinstance(node, ast.FunctionDef)
    and node.name == "normalize_youtube_url"
)
NAMESPACE = {
    "re": re,
    "parse_qs": parse_qs,
    "urlsplit": urlsplit,
}
exec(compile(ast.Module(body=[FUNCTION], type_ignores=[]), "src/main.py", "exec"), NAMESPACE)
normalize_youtube_url = NAMESPACE["normalize_youtube_url"]


class YouTubeUrlValidationTests(unittest.TestCase):
    VIDEO_ID = "abcdefghijk"
    CANONICAL = "https://www.youtube.com/watch?v=abcdefghijk"

    def test_standard_watch_url(self):
        self.assertEqual(
            normalize_youtube_url("https://www.youtube.com/watch?v=abcdefghijk"),
            self.CANONICAL,
        )

    def test_short_url_without_scheme(self):
        self.assertEqual(
            normalize_youtube_url("youtu.be/abcdefghijk"),
            self.CANONICAL,
        )

    def test_shorts_url(self):
        self.assertEqual(
            normalize_youtube_url("https://youtube.com/shorts/abcdefghijk"),
            self.CANONICAL,
        )

    def test_embed_and_live_urls(self):
        self.assertEqual(
            normalize_youtube_url("https://www.youtube.com/embed/abcdefghijk"),
            self.CANONICAL,
        )
        self.assertEqual(
            normalize_youtube_url("https://youtube.com/live/abcdefghijk"),
            self.CANONICAL,
        )

    def test_rejects_lookalike_hosts(self):
        self.assertEqual(
            normalize_youtube_url("https://notyoutube.com/watch?v=abcdefghijk"),
            "",
        )
        self.assertEqual(
            normalize_youtube_url("https://youtube.com.evil.test/watch?v=abcdefghijk"),
            "",
        )

    def test_rejects_non_http_schemes(self):
        self.assertEqual(
            normalize_youtube_url("javascript://youtube.com/watch?v=abcdefghijk"),
            "",
        )

    def test_rejects_invalid_video_ids(self):
        self.assertEqual(
            normalize_youtube_url("https://youtube.com/watch?v=short"),
            "",
        )

    def test_rejects_empty_and_non_string_values(self):
        self.assertEqual(normalize_youtube_url(""), "")
        self.assertEqual(normalize_youtube_url(None), "")


if __name__ == "__main__":
    unittest.main()
