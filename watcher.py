import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler, FileCreatedEvent, FileMovedEvent
from watchdog.observers import Observer

from classifier import classify_file, get_category
from config import ARCHIVE_DIR_NAME, CATEGORY_NAMES
from display import console, print_watch_event
from utils import should_skip

# Seconds to wait after a creation event before trying to move the file
# (lets browsers finish writing before we touch it)
SETTLE_DELAY = 1.5


class DownloadsHandler(FileSystemEventHandler):
    def __init__(self, downloads_dir: Path) -> None:
        self.downloads_dir = downloads_dir
        self._managed = set(CATEGORY_NAMES) | {ARCHIVE_DIR_NAME}

    def _is_root_file(self, path: Path) -> bool:
        """True only for files directly inside Downloads (not in subdirs)."""
        return path.parent == self.downloads_dir

    def _process(self, src_path: str) -> None:
        path = Path(src_path)
        if not self._is_root_file(path):
            return
        if should_skip(path):
            return

        time.sleep(SETTLE_DELAY)

        if not path.exists():
            return

        try:
            category = get_category(path)
            dst = classify_file(path, self.downloads_dir)
            if dst:
                print_watch_event(path, dst, category)
        except PermissionError:
            console.print(f"  [yellow][WAIT][/yellow]  {path.name} — 파일 사용 중, 건너뜁니다.")
        except OSError as e:
            console.print(f"  [red][ERROR][/red]  {path.name}: {e}")

    def on_created(self, event: FileCreatedEvent) -> None:
        if not event.is_directory:
            self._process(event.src_path)

    def on_moved(self, event: FileMovedEvent) -> None:
        if not event.is_directory:
            self._process(event.dest_path)


def start_watching(downloads_dir: Path) -> None:
    handler = DownloadsHandler(downloads_dir)
    observer = Observer()
    observer.schedule(handler, str(downloads_dir), recursive=False)
    observer.start()

    console.print(
        f"\n  [bold cyan]감시 시작[/bold cyan]  "
        f"[dim]{downloads_dir}[/dim]\n"
        f"  새 파일이 추가되면 자동으로 분류합니다. "
        f"[dim](종료: Ctrl+C)[/dim]\n"
    )

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        observer.stop()
        observer.join()
        console.print("\n  [dim]감시를 종료했습니다.[/dim]\n")
