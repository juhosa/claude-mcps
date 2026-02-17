# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp[cli]", "youtube-transcript-api"]
# ///

import json
import re
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
)
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("YouTube Captions")


def _extract_video_id(url: str) -> str:
    """Extract YouTube video ID from various URL formats or a bare ID."""
    if re.match(r"^[a-zA-Z0-9_-]{11}$", url):
        return url

    parsed = urlparse(url)

    if parsed.hostname in ("youtu.be",):
        video_id = parsed.path.lstrip("/")
        if video_id:
            return video_id.split("/")[0]

    if parsed.hostname in ("www.youtube.com", "youtube.com", "m.youtube.com"):
        if parsed.path == "/watch":
            qs = parse_qs(parsed.query)
            if "v" in qs:
                return qs["v"][0]
        for prefix in ("/embed/", "/v/"):
            if parsed.path.startswith(prefix):
                return parsed.path[len(prefix) :].split("/")[0].split("?")[0]

    raise ValueError(
        f"Could not extract video ID from: {url}. "
        "Please provide a valid YouTube URL or 11-character video ID."
    )


@mcp.tool()
def get_captions(video_url: str, language: str = "en") -> str:
    """Download closed captions/subtitles for a YouTube video.

    Returns JSON with the video ID, language info, and timestamped caption
    segments. Each segment contains text, start time (seconds), and duration.

    Args:
        video_url: A YouTube video URL or video ID.
        language: Language code for captions (default: "en"). Examples: "en", "es", "fr", "de".
    """
    try:
        video_id = _extract_video_id(video_url)
    except ValueError as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)

    try:
        ytt_api = YouTubeTranscriptApi()
        transcript = ytt_api.fetch(video_id, languages=[language])
    except TranscriptsDisabled:
        return json.dumps(
            {"error": f"Subtitles/closed captions are disabled for video: {video_id}"},
            ensure_ascii=False,
        )
    except NoTranscriptFound:
        return json.dumps(
            {
                "error": f"No transcript found for language '{language}' on video: {video_id}. "
                "Try a different language code."
            },
            ensure_ascii=False,
        )
    except VideoUnavailable:
        return json.dumps(
            {"error": f"Video is unavailable: {video_id}"},
            ensure_ascii=False,
        )
    except Exception as e:
        return json.dumps(
            {"error": f"Failed to fetch captions: {str(e)}"},
            ensure_ascii=False,
        )

    segments = []
    for snippet in transcript.snippets:
        segments.append(
            {
                "text": snippet.text,
                "start": snippet.start,
                "duration": snippet.duration,
            }
        )

    result = {
        "video_id": transcript.video_id,
        "language": transcript.language,
        "language_code": transcript.language_code,
        "is_generated": transcript.is_generated,
        "segment_count": len(segments),
        "segments": segments,
    }
    return json.dumps(result, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run()
