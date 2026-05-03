import hashlib
import os
import shutil

from utils.file_utils import ensure_dir


def compute_hash(filepath: str, chunk_size: int = 8192) -> str:
    h = hashlib.sha256()
    try:
        with open(filepath, "rb") as fh:
            while chunk := fh.read(chunk_size):
                h.update(chunk)
    except (OSError, PermissionError):
        return ""
    return h.hexdigest()


def find_duplicates(
    files: list[str],
    base_dir: str,
    action: str,
    dry_run: bool,
    logger,
) -> None:
    print("Checking for duplicates...\n")

    hashes: dict[str, list[str]] = {}
    for filepath in files:
        digest = compute_hash(filepath)
        if digest:
            hashes.setdefault(digest, []).append(filepath)

    duplicates_dir = os.path.join(base_dir, "duplicates")
    total_dupes = 0

    for digest, paths in hashes.items():
        if len(paths) < 2:
            continue

        keeper, *dupes = paths
        total_dupes += len(dupes)

        print(f"  Duplicate group (sha256: {digest[:16]}...)")
        print(f"    KEEP   : {os.path.basename(keeper)}")

        for dupe in dupes:
            dupe_name = os.path.basename(dupe)

            if action == "delete":
                tag = "WOULD DELETE" if dry_run else "DELETE"
                print(f"    {tag:12}: {dupe_name}")
                logger.log_duplicate(dupe, "deleted", dry_run=dry_run)
                if not dry_run:
                    os.remove(dupe)
            else:
                dest = _unique_dest(duplicates_dir, dupe_name)
                tag = "WOULD MOVE" if dry_run else "MOVE"
                print(f"    {tag:12}: {dupe_name}  ->  duplicates/{os.path.basename(dest)}")
                logger.log_duplicate(
                    dupe,
                    f"moved to duplicates/{os.path.basename(dest)}",
                    dry_run=dry_run,
                )
                if not dry_run:
                    ensure_dir(duplicates_dir)
                    shutil.move(dupe, dest)

        print()

    if total_dupes == 0:
        print("  No duplicates found.\n")
    else:
        verb = "would be handled" if dry_run else "handled"
        print(f"  {total_dupes} duplicate(s) {verb}.\n")


def _unique_dest(directory: str, filename: str) -> str:
    dest = os.path.join(directory, filename)
    if not os.path.exists(dest):
        return dest
    base, ext = os.path.splitext(filename)
    counter = 1
    while os.path.exists(dest):
        dest = os.path.join(directory, f"{base}_{counter}{ext}")
        counter += 1
    return dest
