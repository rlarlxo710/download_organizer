import ctypes
import os
import time
from pathlib import Path

from config import ARCHIVE_DIR_NAME, CATEGORY_NAMES, TEMP_EXTENSIONS


def is_hidden_or_system(path: Path) -> bool:
    """Return True for hidden or system files (Windows-aware, dot-prefix aware)."""
    if path.name.startswith("."):
        return True
    try:
        attrs = ctypes.windll.kernel32.GetFileAttributesW(str(path))
        if attrs == -1:
            return False
        FILE_ATTRIBUTE_HIDDEN = 0x2
        FILE_ATTRIBUTE_SYSTEM = 0x4
        return bool(attrs & (FILE_ATTRIBUTE_HIDDEN | FILE_ATTRIBUTE_SYSTEM))
    except Exception:
        return False


def is_managed_dir(path: Path) -> bool:
    """Return True if the path is one of the organizer-managed subdirectories."""
    return path.name in CATEGORY_NAMES or path.name == ARCHIVE_DIR_NAME


def should_skip(path: Path) -> bool:
    """Return True if the file should not be processed."""
    if not path.is_file():
        return True
    if is_hidden_or_system(path):
        return True
    if path.suffix.lower() in TEMP_EXTENSIONS:
        return True
    return False


def get_file_age_days(path: Path) -> float:
    """Return how many days ago the file was last modified."""
    mtime = path.stat().st_mtime
    return (time.time() - mtime) / 86400


def format_size(size_bytes: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} PB"


def safe_move(src: Path, dst_dir: Path) -> Path:
    """
    Move src into dst_dir, preserving file timestamps.
    If a file with the same name exists, appends (1), (2), … suffix.
    Returns the final destination path.
    """
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name

    if dst.exists():
        stem = src.stem
        suffix = src.suffix
        counter = 1
        while dst.exists():
            dst = dst_dir / f"{stem} ({counter}){suffix}"
            counter += 1

    # Preserve timestamps before move
    stat = src.stat()
    os.rename(src, dst)
    try:
        os.utime(dst, (stat.st_atime, stat.st_mtime))
    except OSError:
        pass

    return dst
