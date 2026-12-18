"""Thin, zero-IP MCP connector for Deep-Tech Copilot."""

from .cli import ConnectorBridge, build_client_config, main

__all__ = ["ConnectorBridge", "build_client_config", "main"]
__version__ = "0.1.0"
