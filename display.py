from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

console = Console()


def print_header(title: str) -> None:
    console.print(Panel(
        f"[bold cyan]{title}[/bold cyan]",
        subtitle="[dim]Downloads Organizer[/dim]",
        box=box.ROUNDED,
        border_style="cyan",
    ))


def print_move(src: Path, dst: Path, tag: str = "MOVE", color: str = "green") -> None:
    console.print(
        f"  [[bold {color}]{tag}[/bold {color}]]"
        f"  [dim]{src.parent.name}/[/dim][white]{src.name}[/white]"
        f"  [dim]→[/dim]  "
        f"[{color}]{dst.parent.name}/[/{color}][bold {color}]{dst.name}[/bold {color}]"
    )


def print_skip(path: Path, reason: str) -> None:
    console.print(
        f"  [[dim]SKIP[/dim]]  [dim]{path.name} — {reason}[/dim]"
    )


def print_summary(moved: int, skipped: int, label: str = "완료") -> None:
    console.print()
    console.rule(f"[bold green]{label}[/bold green]")
    console.print(
        f"  이동: [bold green]{moved}[/bold green]개    "
        f"건너뜀: [dim]{skipped}[/dim]개"
    )
    console.print()


def print_status(downloads_dir: Path, category_names: list[str], archive_dir_name: str) -> None:
    from utils import format_size

    table = Table(
        title=f"[bold]{downloads_dir}[/bold] 현황",
        box=box.ROUNDED,
        show_lines=False,
        border_style="cyan",
        header_style="bold cyan",
    )
    table.add_column("폴더", style="white", min_width=14)
    table.add_column("파일 수", justify="right", style="yellow")
    table.add_column("총 크기", justify="right", style="green")

    rows: list[tuple[str, int, int]] = []

    # Root-level unclassified files
    root_files = [
        f for f in downloads_dir.iterdir()
        if f.is_file() and not f.name.startswith(".")
    ]
    root_size = sum(f.stat().st_size for f in root_files)
    rows.append(("(미분류)", len(root_files), root_size))

    for name in category_names:
        cat_dir = downloads_dir / name
        if not cat_dir.exists():
            continue
        files = [f for f in cat_dir.iterdir() if f.is_file()]
        size = sum(f.stat().st_size for f in files)
        rows.append((name, len(files), size))

    # Archive subtotal
    archive_dir = downloads_dir / archive_dir_name
    if archive_dir.exists():
        files = list(archive_dir.rglob("*"))
        files = [f for f in files if f.is_file()]
        size = sum(f.stat().st_size for f in files)
        rows.append((archive_dir_name, len(files), size))

    total_files = sum(r[1] for r in rows)
    total_size = sum(r[2] for r in rows)

    for name, count, size in rows:
        style = "dim" if count == 0 else ""
        table.add_row(name, str(count), format_size(size), style=style)

    table.add_section()
    table.add_row("[bold]합계[/bold]", f"[bold]{total_files}[/bold]", f"[bold]{format_size(total_size)}[/bold]")

    console.print()
    console.print(table)
    console.print()


def print_watch_event(path: Path, dst: Path, category: str) -> None:
    console.print(
        f"  [bold cyan][NEW][/bold cyan]  "
        f"[white]{path.name}[/white]  [dim]→[/dim]  "
        f"[green]{category}/{dst.name}[/green]"
    )
