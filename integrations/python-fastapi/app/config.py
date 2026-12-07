from __future__ import annotations

import os


def database_url() -> str:
    """Return the configured database URL, defaulting to a local SQLite file."""

    return os.getenv("DATABASE_URL", "sqlite:///./data/imports.db")
