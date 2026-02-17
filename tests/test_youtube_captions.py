import importlib.util
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest


def _import_server():
    """Import the youtube-captions server module despite the hyphenated filename."""
    server_path = Path(__file__).parent.parent / "servers" / "youtube-captions.py"
    spec = importlib.util.spec_from_file_location("youtube_captions", server_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules["youtube_captions"] = module
    spec.loader.exec_module(module)
    return module


server = _import_server()


# --- Mock helpers ---


@dataclass
class MockSnippet:
    text: str
    start: float
    duration: float


@dataclass
class MockTranscript:
    snippets: list
    video_id: str
    language: str
    language_code: str
    is_generated: bool


# --- URL parsing tests (pure function, no mocking) ---


class TestExtractVideoId:
    def test_standard_url(self):
        assert server._extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_short_url(self):
        assert server._extract_video_id("https://youtu.be/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_url_with_extra_params(self):
        assert server._extract_video_id("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=120") == "dQw4w9WgXcQ"

    def test_embed_url(self):
        assert server._extract_video_id("https://www.youtube.com/embed/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_bare_video_id(self):
        assert server._extract_video_id("dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_mobile_url(self):
        assert server._extract_video_id("https://m.youtube.com/watch?v=dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_v_url(self):
        assert server._extract_video_id("https://www.youtube.com/v/dQw4w9WgXcQ") == "dQw4w9WgXcQ"

    def test_invalid_url_raises(self):
        with pytest.raises(ValueError, match="Could not extract video ID"):
            server._extract_video_id("https://example.com/not-youtube")

    def test_empty_string_raises(self):
        with pytest.raises(ValueError):
            server._extract_video_id("")

    def test_random_long_string_raises(self):
        with pytest.raises(ValueError):
            server._extract_video_id("not-a-video-id-too-long")


# --- get_captions tool tests (mocked API) ---


class TestGetCaptions:
    @patch.object(server, "YouTubeTranscriptApi")
    def test_successful_caption_fetch(self, mock_api_class):
        mock_instance = MagicMock()
        mock_api_class.return_value = mock_instance
        mock_instance.fetch.return_value = MockTranscript(
            snippets=[
                MockSnippet(text="Hello world", start=0.0, duration=2.5),
                MockSnippet(text="How are you", start=2.5, duration=3.0),
            ],
            video_id="dQw4w9WgXcQ",
            language="English",
            language_code="en",
            is_generated=False,
        )

        result = json.loads(server.get_captions("https://www.youtube.com/watch?v=dQw4w9WgXcQ"))

        assert result["video_id"] == "dQw4w9WgXcQ"
        assert result["language"] == "English"
        assert result["language_code"] == "en"
        assert result["is_generated"] is False
        assert result["segment_count"] == 2
        assert result["segments"][0]["text"] == "Hello world"
        assert result["segments"][0]["start"] == 0.0
        assert result["segments"][0]["duration"] == 2.5
        assert result["segments"][1]["text"] == "How are you"
        mock_instance.fetch.assert_called_once_with("dQw4w9WgXcQ", languages=["en"])

    @patch.object(server, "YouTubeTranscriptApi")
    def test_custom_language(self, mock_api_class):
        mock_instance = MagicMock()
        mock_api_class.return_value = mock_instance
        mock_instance.fetch.return_value = MockTranscript(
            snippets=[MockSnippet(text="Hola mundo", start=0.0, duration=2.0)],
            video_id="dQw4w9WgXcQ",
            language="Spanish",
            language_code="es",
            is_generated=True,
        )

        result = json.loads(server.get_captions("https://www.youtube.com/watch?v=dQw4w9WgXcQ", language="es"))

        assert result["language_code"] == "es"
        assert result["is_generated"] is True
        mock_instance.fetch.assert_called_once_with("dQw4w9WgXcQ", languages=["es"])

    def test_invalid_url_returns_error(self):
        result = json.loads(server.get_captions("https://example.com/not-youtube"))
        assert "error" in result
        assert "Could not extract video ID" in result["error"]

    @patch.object(server, "YouTubeTranscriptApi")
    def test_transcripts_disabled(self, mock_api_class):
        from youtube_transcript_api._errors import TranscriptsDisabled

        mock_instance = MagicMock()
        mock_api_class.return_value = mock_instance
        mock_instance.fetch.side_effect = TranscriptsDisabled("dQw4w9WgXcQ")

        result = json.loads(server.get_captions("dQw4w9WgXcQ"))
        assert "error" in result
        assert "disabled" in result["error"].lower()

    @patch.object(server, "YouTubeTranscriptApi")
    def test_no_transcript_found(self, mock_api_class):
        from youtube_transcript_api._errors import NoTranscriptFound

        mock_instance = MagicMock()
        mock_api_class.return_value = mock_instance
        mock_instance.fetch.side_effect = NoTranscriptFound("dQw4w9WgXcQ", ["en"], MagicMock())

        result = json.loads(server.get_captions("dQw4w9WgXcQ"))
        assert "error" in result

    @patch.object(server, "YouTubeTranscriptApi")
    def test_video_unavailable(self, mock_api_class):
        from youtube_transcript_api._errors import VideoUnavailable

        mock_instance = MagicMock()
        mock_api_class.return_value = mock_instance
        mock_instance.fetch.side_effect = VideoUnavailable("dQw4w9WgXcQ")

        result = json.loads(server.get_captions("dQw4w9WgXcQ"))
        assert "error" in result
        assert "unavailable" in result["error"].lower()
