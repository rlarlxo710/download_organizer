from pathlib import Path

from config import ARCHIVE_DIR_NAME, CATEGORY_MAP, CATEGORY_NAMES, OTHERS_CATEGORY
from display import console, print_move, print_skip, print_summary
from utils import is_managed_dir, safe_move, should_skip


def get_category(path: Path) -> str:
    ext = path.suffix.lower()
    for category, extensions in CATEGORY_MAP.items():
        if ext in extensions:
            return category
    return OTHERS_CATEGORY


def classify_file(path: Path, downloads_dir: Path) -> Path | None:
    """
    Move a single file from the Downloads root to its category subfolder.
    Returns the new path, or None if skipped.
    """
    if should_skip(path):
        return None

    category = get_category(path)
    dst_dir = downloads_dir / category
    dst = safe_move(path, dst_dir)
    return dst


def classify_all(downloads_dir: Path, verbose: bool = True) -> tuple[int, int]:
    """
    Classify all unorganized files in the Downloads root.
    Returns (moved_count, skipped_count).
    """
    candidates = [
        p for p in downloads_dir.iterdir()
        if p.is_file()
    ]

    moved = 0
    skipped = 0

    for path in candidates:
        if should_skip(path):
            if verbose:
                print_skip(path, "임시·숨김 파일")
            skipped += 1
            continue

        category = get_category(path)
        dst_dir = downloads_dir / category
        try:
            dst = safe_move(path, dst_dir)
            if verbose:
                print_move(path, dst, tag="MOVE", color="green")
            moved += 1
        except PermissionError:
            if verbose:
                print_skip(path, "파일이 사용 중")
            skipped += 1
        except OSError as e:
            console.print(f"  [red][ERROR][/red]  {path.name}: {e}")
            skipped += 1

    return moved, skipped
