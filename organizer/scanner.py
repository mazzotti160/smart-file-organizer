import os

_MANAGED_DIRS = {"images", "videos", "documents", "archives", "others", "duplicates", "logs"}


def scan_directory(directory: str) -> list[str]:
    """Return paths of all non-hidden files in the immediate level of *directory*."""
    files: list[str] = []
    try:
        for entry in os.scandir(directory):
            if entry.is_file(follow_symlinks=False) and not entry.name.startswith("."):
                files.append(entry.path)
    except PermissionError as exc:
        print(f"  Warning: cannot read '{directory}': {exc}")
    return files
