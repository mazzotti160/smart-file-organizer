#!/usr/bin/env python3
"""
smart-file-organizer — entry point.

  No arguments   →  launch GUI
  --gui          →  launch GUI
  <directory>    →  run CLI
"""
import argparse
import os
import sys


def _launch_gui() -> None:
    from gui import launch
    launch()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="organize",
        description="Smart File Organizer — automatically organize, rename, and deduplicate files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
examples:
  python main.py                               # open GUI
  python main.py --gui                         # open GUI explicitly
  python main.py ./Downloads                   # organize via CLI
  python main.py ./Downloads --dry-run         # simulate
  python main.py ./Downloads --remove-duplicates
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
        help="Move duplicate files to a /duplicates folder",
    )
    parser.add_argument(
        "--delete-duplicates",
        action="store_true",
        help="Permanently delete duplicate files (use with caution)",
    )
    return parser


def _run_cli() -> None:
    from organizer.runner import run_organizer

    args = _build_parser().parse_args()
    target = os.path.abspath(args.directory)

    if not os.path.isdir(target):
        print(f"Error: '{target}' is not a valid directory.")
        sys.exit(1)

    run_organizer(
        target,
        dry_run=args.dry_run,
        remove_duplicates=args.remove_duplicates,
        delete_duplicates=args.delete_duplicates,
    )


def main() -> None:
    no_args  = len(sys.argv) == 1
    gui_flag = len(sys.argv) == 2 and sys.argv[1] == "--gui"

    if no_args or gui_flag:
        _launch_gui()
    else:
        _run_cli()


if __name__ == "__main__":
    main()
