import os
import shutil

from organizer.renamer import build_new_name
from utils.file_utils import ensure_dir, get_category

_CATEGORY_DIR: dict[str, str] = {
    "images": "images",
    "videos": "videos",
    "documents": "documents",
    "archives": "archives",
    "others": "others",
}


def sort_files(files: list[str], base_dir: str, dry_run: bool, logger) -> None:
    if not files:
        print("  Nothing to sort.")
        return

    print("Sorting files...\n")
    count = 0

    for filepath in files:
        filename = os.path.basename(filepath)
        category = get_category(filepath)
        dest_subdir = _CATEGORY_DIR[category]
        dest_dir = os.path.join(base_dir, dest_subdir)
        new_name = build_new_name(filename, dest_dir)
        dest_path = os.path.join(dest_dir, new_name)

        tag = "WOULD MOVE" if dry_run else "MOVE"
        print(f"  [{tag}] {filename}")
        print(f"          -> {dest_subdir}/{new_name}")

        logger.log_move(filepath, dest_path, dry_run=dry_run)

        if not dry_run:
            ensure_dir(dest_dir)
            shutil.move(filepath, dest_path)

        count += 1

    verb = "would be organized" if dry_run else "organized"
    print(f"\n  {count} file(s) {verb}.")
