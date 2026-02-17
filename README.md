# mcp-tools

A collection of small [MCP](https://modelcontextprotocol.io/) tool servers for Claude Desktop. Each server is a single Python file with inline dependencies, run via [uv](https://docs.astral.sh/uv/) — no install steps needed.

## Servers

| Server | Tool | Description |
|--------|------|-------------|
| `youtube-playlist` | `get_playlist_titles` | Extract video titles from a YouTube playlist as markdown |
| `youtube-captions` | `get_captions` | Download closed captions/subtitles for a YouTube video |

## Setup

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/)
2. Generate the Claude Desktop config:
   ```bash
   uv run generate-config.py
   ```
3. Copy the contents of `claude-desktop-config.json` into Claude Desktop (**Settings > Developer > Edit Config**)
4. Restart Claude Desktop

## Adding a new server

1. Create `servers/my-tool.py`:
   ```python
   # /// script
   # requires-python = ">=3.10"
   # dependencies = ["mcp[cli]"]
   # ///
   from mcp.server.fastmcp import FastMCP

   mcp = FastMCP("My Tool")

   @mcp.tool()
   def my_tool(arg: str) -> str:
       """Description shown to Claude."""
       return "result"

   if __name__ == "__main__":
       mcp.run()
   ```
2. Run `uv run generate-config.py` and update your Claude Desktop config
