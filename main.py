"""
Downloads Organizer — CLI entry point.

Commands:
  classify   Downloads 루트의 파일을 카테고리 폴더로 분류
  archive    90일 이상 된 파일을 Archive 폴더로 이동
  watch      실시간으로 Downloads를 감시하며 자동 분류
  status     Downloads 폴더 현황 표시
  schedule   Windows 작업 스케줄러에 자동 아카이빙 등록/해제
"""

# ── Windows UTF-8 모드 자동 전환 ──────────────────────────────────────────────
import sys, os
if os.name == "nt" and sys.flags.utf8_mode == 0:
    os.execv(sys.executable, [sys.executable, "-X", "utf8"] + sys.argv)

# ── 의존성 자동 설치 ──────────────────────────────────────────────────────────
import subprocess
import sys


def _ensure_deps() -> None:
    missing = []
    for pkg in ("rich", "click", "watchdog"):
        try:
            __import__(pkg)
        except ModuleNotFoundError:
            missing.append(pkg)
    if missing:
        print(f"[setup] 필요한 패키지 설치 중: {', '.join(missing)} …")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--quiet", *missing]
        )
        print("[setup] 설치 완료!\n")


_ensure_deps()

# ── 나머지 임포트 ──────────────────────────────────────────────────────────────
import os
from pathlib import Path

import click
from rich.console import Console

from archiver import archive_all
from classifier import classify_all
from config import (
    ARCHIVE_DIR_NAME,
    ARCHIVE_THRESHOLD_DAYS,
    CATEGORY_NAMES,
    DOWNLOADS_DIR,
)
from display import console, print_header, print_status, print_summary
from watcher import start_watching

# ── CLI ───────────────────────────────────────────────────────────────────────

@click.group()
@click.option(
    "--dir", "downloads_dir",
    default=str(DOWNLOADS_DIR),
    show_default=True,
    help="대상 Downloads 폴더 경로",
)
@click.pass_context
def cli(ctx: click.Context, downloads_dir: str) -> None:
    """Downloads 폴더 자동 정리 도구"""
    ctx.ensure_object(dict)
    path = Path(downloads_dir)
    if not path.exists():
        console.print(f"[red]오류:[/red] 폴더가 존재하지 않습니다: {path}")
        raise SystemExit(1)
    ctx.obj["downloads_dir"] = path


@cli.command()
@click.option("--quiet", "-q", is_flag=True, help="이동 내역을 출력하지 않음")
@click.pass_context
def classify(ctx: click.Context, quiet: bool) -> None:
    """Downloads 루트의 파일을 카테고리 폴더로 분류합니다."""
    downloads_dir: Path = ctx.obj["downloads_dir"]
    print_header("파일 분류")
    console.print(f"  [dim]대상 폴더:[/dim] {downloads_dir}\n")

    moved, skipped = classify_all(downloads_dir, verbose=not quiet)
    print_summary(moved, skipped, label="분류 완료")

    if moved == 0 and skipped == 0:
        console.print("  [dim]분류할 파일이 없습니다.[/dim]\n")


@cli.command()
@click.option("--days", default=ARCHIVE_THRESHOLD_DAYS, show_default=True,
              help="아카이빙 기준 일수")
@click.option("--quiet", "-q", is_flag=True, help="이동 내역을 출력하지 않음")
@click.pass_context
def archive(ctx: click.Context, days: int, quiet: bool) -> None:
    """지정한 일수보다 오래된 파일을 Archive 폴더로 이동합니다."""
    downloads_dir: Path = ctx.obj["downloads_dir"]
    print_header(f"아카이빙  ({days}일 이상)")
    console.print(f"  [dim]대상 폴더:[/dim] {downloads_dir}\n")

    moved, skipped = archive_all(downloads_dir, verbose=not quiet)
    print_summary(moved, skipped, label="아카이빙 완료")

    if moved == 0 and skipped == 0:
        console.print(f"  [dim]{days}일 이상 된 파일이 없습니다.[/dim]\n")


@cli.command()
@click.pass_context
def watch(ctx: click.Context) -> None:
    """Downloads 폴더를 실시간 감시하며 새 파일을 자동 분류합니다."""
    downloads_dir: Path = ctx.obj["downloads_dir"]
    print_header("실시간 감시")
    start_watching(downloads_dir)


@cli.command()
@click.pass_context
def status(ctx: click.Context) -> None:
    """Downloads 폴더의 카테고리별 현황을 보여줍니다."""
    downloads_dir: Path = ctx.obj["downloads_dir"]
    print_header("폴더 현황")
    print_status(downloads_dir, CATEGORY_NAMES, ARCHIVE_DIR_NAME)


# ── 스케줄러 서브그룹 ─────────────────────────────────────────────────────────

TASK_NAME = "FileOrganizerArchive"


@cli.group()
def schedule() -> None:
    """Windows 작업 스케줄러로 자동 아카이빙을 설정합니다."""


@schedule.command("add")
@click.option("--time", "run_time", default="02:00", show_default=True,
              help="실행 시각 (HH:MM)")
@click.option("--days", default=ARCHIVE_THRESHOLD_DAYS, show_default=True,
              help="아카이빙 기준 일수")
@click.pass_context
def schedule_add(ctx: click.Context, run_time: str, days: int) -> None:
    """매일 지정 시각에 자동 아카이빙 작업을 등록합니다."""
    downloads_dir: Path = ctx.obj["downloads_dir"]
    script = Path(__file__).resolve()
    cmd = (
        f'"{sys.executable}" "{script}" '
        f'--dir "{downloads_dir}" archive --days {days} --quiet'
    )
    task_cmd = (
        f'schtasks /Create /F /SC DAILY /ST {run_time} '
        f'/TN "{TASK_NAME}" /TR {cmd!r}'
    )
    result = subprocess.run(task_cmd, shell=True, capture_output=True, text=True)
    if result.returncode == 0:
        console.print(
            f"  [green]등록 완료[/green]  매일 [bold]{run_time}[/bold]에 "
            f"아카이빙이 실행됩니다. (작업명: {TASK_NAME})"
        )
    else:
        console.print(f"  [red]등록 실패[/red]\n{result.stderr}")


@schedule.command("remove")
def schedule_remove() -> None:
    """등록된 자동 아카이빙 작업을 제거합니다."""
    result = subprocess.run(
        f'schtasks /Delete /F /TN "{TASK_NAME}"',
        shell=True, capture_output=True, text=True,
    )
    if result.returncode == 0:
        console.print(f"  [green]제거 완료[/green]  작업 '{TASK_NAME}'이 삭제되었습니다.")
    else:
        console.print(f"  [yellow]제거 실패[/yellow] (등록된 작업이 없을 수 있습니다.)\n{result.stderr}")


@schedule.command("list")
def schedule_list() -> None:
    """등록된 스케줄 정보를 조회합니다."""
    result = subprocess.run(
        f'schtasks /Query /TN "{TASK_NAME}" /FO LIST',
        shell=True, capture_output=True, text=True,
    )
    if result.returncode == 0:
        console.print(result.stdout)
    else:
        console.print(f"  [dim]등록된 스케줄이 없습니다. (작업명: {TASK_NAME})[/dim]")


# ── 진입점 ────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    cli()
