"""
Core pipeline — shared by both CLI and GUI modes.

Accepts an optional on_output callback so callers can capture each print()
call in real time (used by the GUI to stream text into the log widget).
When on_output is None, output goes to sys.stdout as usual.
"""
import io
import sys
from typing import Callable

from organizer.duplicates import find_duplicates
from organizer.logger import Logger
from organizer.scanner import scan_directory
from organizer.sorter import sort_files


class _CallbackStream(io.TextIOBase):
    def __init__(self, callback: Callable[[str], None]) -> None:
        self._cb = callback

    def write(self, text: str) -> int:
        if text:
            self._cb(text)
        return len(text)

    def flush(self) -> None:
        pass


def run_organizer(
    target: str,
    dry_run: bool = False,
    remove_duplicates: bool = False,
    delete_duplicates: bool = False,
    on_output: Callable[[str], None] | None = None,
) -> str:
    """
    Run the full organize pipeline.
    Returns the path to the saved log file.
    """
    if on_output is not None:
        old_stdout = sys.stdout
        sys.stdout = _CallbackStream(on_output)
    try:
        return _pipeline(target, dry_run, remove_duplicates, delete_duplicates)
    finally:
        if on_output is not None:
            sys.stdout = old_stdout


def _pipeline(
    target: str,
    dry_run: bool,
    remove_duplicates: bool,
    delete_duplicates: bool,
) -> str:
    mode_label = " [DRY RUN]" if dry_run else ""
    logger = Logger(target, dry_run=dry_run)

    print(f"\nSmart File Organizer{mode_label}")
    print(f"Target : {target}\n")

    files = scan_directory(target)
    if not files:
        print("No files found in the target directory.")
        logger.save()
        return logger.log_path

    print(f"Found {len(files)} file(s).\n")

    if remove_duplicates or delete_duplicates:
        action = "delete" if delete_duplicates else "move"
        find_duplicates(files, target, action=action, dry_run=dry_run, logger=logger)
        files = scan_directory(target)

    sort_files(files, target, dry_run=dry_run, logger=logger)

    logger.save()
    print(f"\nLog saved to: {logger.log_path}")
    print(f"Done{mode_label}.\n")
    return logger.log_path
