# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp[cli]", "yt-dlp"]
# ///

import json

import yt_dlp
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("YouTube Playlist")


@mcp.tool()
def get_playlist_info(playlist_url: str) -> str:
    """Get video info from a YouTube playlist. Returns JSON with playlist title and a list of videos, each containing: title, duration (seconds), url, view_count, channel, and thumbnail."""
    ydl_opts = {
        "quiet": True,
        "extract_flat": True,
        "no_warnings": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(playlist_url, download=False)

    videos = []
    for entry in info["entries"]:
        if not entry.get("title"):
            continue
        thumbnails = entry.get("thumbnails") or []
        thumbnail = thumbnails[-1]["url"] if thumbnails else None
        videos.append({
            "title": entry.get("title"),
            "duration": entry.get("duration"),
            "url": entry.get("url"),
            "view_count": entry.get("view_count"),
            "channel": entry.get("channel"),
            "thumbnail": thumbnail,
        })

    result = {
        "playlist_title": info.get("title", "Playlist"),
        "video_count": len(videos),
        "videos": videos,
    }
    return json.dumps(result, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run()
