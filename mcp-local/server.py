"""Compatibility launcher for the source checkout; installed CLI uses soulintime_mcp.server."""
from soulintime_mcp.server import *  # noqa: F401,F403

if __name__ == "__main__":
    main()
