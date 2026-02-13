# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A collection of small MCP (Model Context Protocol) tool servers, each as a self-contained `uv` script with PEP 723 inline metadata. No virtualenvs or install steps needed.

## Structure

- `servers/` — each `.py` file is a standalone MCP server (one tool per file)
- `generate-config.py` — scans `servers/` and outputs `claude-desktop-config.json`

## Adding a New MCP Server

1. Create a new `.py` file in `servers/` with inline `# /// script` metadata and `mcp[cli]` as a dependency
2. Use `FastMCP` from `mcp.server.fastmcp` to define tools
3. Run `uv run generate-config.py` to regenerate the Claude Desktop config
4. Copy the config into Claude Desktop: **Settings > Developer > Edit Config**

## Running

```bash
# Run config generator
uv run generate-config.py

# Test an MCP server directly
uv run servers/youtube-playlist.py
```
