# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///

"""Generate Claude Desktop MCP config from all server scripts in servers/."""

import json
from pathlib import Path

SERVERS_DIR = Path(__file__).parent / "servers"
CONFIG_PATH = Path(__file__).parent / "claude-desktop-config.json"


def generate():
    servers = {}
    for script in sorted(SERVERS_DIR.glob("*.py")):
        name = script.stem
        servers[name] = {
            "command": "uv",
            "args": ["run", str(script.resolve())],
        }

    config = {"mcpServers": servers}
    CONFIG_PATH.write_text(json.dumps(config, indent=2) + "\n")
    print(f"Generated config with {len(servers)} server(s): {', '.join(servers)}")
    print(f"Written to {CONFIG_PATH}")
    print()
    print("Copy the contents into your Claude Desktop config:")
    print("  Settings > Developer > Edit Config")


if __name__ == "__main__":
    generate()
