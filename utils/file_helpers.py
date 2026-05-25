"""File helper utilities for temporary file management."""

import tempfile
import os
from pathlib import Path


def save_temp_file(content: bytes, suffix: str = ".tmp") -> str:
    """Save content to a temporary file and return the path.

    Args:
        content: File content as bytes
        suffix: File extension

    Returns:
        Path to the temporary file
    """
    fd, path = tempfile.mkstemp(suffix=suffix)
    try:
        os.write(fd, content)
    finally:
        os.close(fd)
    return path


def cleanup_temp_file(path: str) -> None:
    """Delete a temporary file if it exists.

    Args:
        path: Path to the temporary file
    """
    try:
        if os.path.exists(path):
            os.unlink(path)
    except OSError:
        pass


def get_file_size_mb(content: bytes) -> float:
    """Get file size in megabytes.

    Args:
        content: File content as bytes

    Returns:
        Size in MB
    """
    return len(content) / (1024 * 1024)
