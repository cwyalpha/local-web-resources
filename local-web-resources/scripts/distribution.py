"""Shared boundary for release inventory, SHA-256 lock and local verification."""
from pathlib import Path

# Explicit local fixtures from .gitignore. Other unreviewed files fail validation.
LOCAL_FILES = {
    'libs/editors/codemirror/addon/mode/multiplex_test.min.js',
    'libs/layout/gridstack.js/vitest.config.min.js',
    'libs/layout/gridstack.js/vitest.setup.min.js',
    'test-data/sample.json',
}


def included(relative: Path) -> bool:
    return relative.name != '.DS_Store' and relative.as_posix() not in LOCAL_FILES
