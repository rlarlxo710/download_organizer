from pathlib import Path

from config import ARCHIVE_DIR_NAME, ARCHIVE_THRESHOLD_DAYS, CATEGORY_NAMES
from display import console, print_move, print_skip, print_summary
from utils import get_file_age_days, safe_move, should_skip


def archive_file(path: Path, downloads_dir: Path) -> Path | None:
    """
    Move a single file to Archive/<original_category>/ if it's old enough.
    Returns the new path, or None if not moved.
    """
    if should_skip(path):
        return None
    age = get_file_age_days(path)
    if age < ARCHIVE_THRESHOLD_DAYS:
        return None

    # Preserve original category folder name inside Archive
    category_name = path.parent.name
    dst_dir = downloads_dir / ARCHIVE_DIR_NAME / category_name
    dst = safe_move(path, dst_dir)
    return dst


def archive_all(downloads_dir: Path, verbose: bool = True) -> tuple[int, int]:
    """
    Scan every category folder and archive files older than ARCHIVE_THRESHOLD_DAYS.
    Returns (moved_count, skipped_count).
    """
    moved = 0
    skipped = 0

    for category in CATEGORY_NAMES:
        cat_dir = downloads_dir / category
        if not cat_dir.exists():
            continue

        for path in cat_dir.iterdir():
            if not path.is_file():
                continue
            if should_skip(path):
                skipped += 1
                continue

            age = get_file_age_days(path)
            if age < ARCHIVE_THRESHOLD_DAYS:
                skipped += 1
                continue

            dst_dir = downloads_dir / ARCHIVE_DIR_NAME / category
            try:
                dst = safe_move(path, dst_dir)
                if verbose:
                    print_move(
                        path, dst,
                        tag=f"{int(age)}일",
                        color="yellow",
                    )
                moved += 1
            except PermissionError:
                if verbose:
                    print_skip(path, "파일이 사용 중")
                skipped += 1
            except OSError as e:
                console.print(f"  [red][ERROR][/red]  {path.name}: {e}")
                skipped += 1

    return moved, skipped
