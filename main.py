"""Compatibility entrypoint for local IDE runs.

The actual ASGI application lives in app.main.
"""

from app.main import app


__all__ = ["app"]
