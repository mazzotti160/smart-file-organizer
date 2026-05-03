#!/usr/bin/env python3
"""
smart-file-organizer — CLI entry point.

Usage:
    python main.py <directory> [--dry-run] [--remove-duplicates] [--delete-duplicates]
"""
import argparse
import os
import sys

from organizer.duplicates import find_duplicates
from organizer.logger import Logger
from organizer.scanner import scan_directory
from organizer.sorter import sort_files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="organize",
        description="Smart File Organizer — automatically organize, rename, and deduplicate files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python main.py ./Downloads
  python main.py ./Downloads --dry-run
  python main.py ./Downloads --remove-duplicates
  python main.py ./Downloads --remove-duplicates --dry-run
  python main.py ./Downloads --delete-duplicates
        """,
    )
    parser.add_argument("directory", help="Target directory to organize")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Simulate all actions without modifying any files",
    )
    parser.add_argument(
        "--remove-duplicates",
        action="store_true",
        help="Detect duplicates and move them to a /duplicates folder",
    )
    parser.add_argument(
        "--delete-duplicates",
        action="store_true",
        help="Detect duplicates and permanently delete them (use with caution)",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()

    target = os.path.abspath(args.directory)
    if not os.path.isdir(target):
        print(f"Error: '{target}' is not a valid directory.")
        sys.exit(1)

    dry_run: bool = args.dry_run
    mode_label = " [DRY RUN]" if dry_run else ""

    logger = Logger(target, dry_run=dry_run)

    print(f"\nSmart File Organizer{mode_label}")
    print(f"Target : {target}\n")

    files = scan_directory(target)
    if not files:
        print("No files found in the target directory.")
        logger.save()
        return

    print(f"Found {len(files)} file(s).\n")

    handle_dupes = args.remove_duplicates or args.delete_duplicates
    if handle_dupes:
        dupe_action = "delete" if args.delete_duplicates else "move"
        find_duplicates(files, target, action=dupe_action, dry_run=dry_run, logger=logger)
        # Refresh the file list — duplicates may have been removed
        files = scan_directory(target)

    sort_files(files, target, dry_run=dry_run, logger=logger)

    logger.save()
    print(f"\nLog saved to: {logger.log_path}")
    print(f"Done{mode_label}.\n")


if __name__ == "__main__":
    main()
