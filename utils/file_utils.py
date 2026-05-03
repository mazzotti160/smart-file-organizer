import os

CATEGORIES: dict[str, set[str]] = {
    "images": {
        ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp",
        ".svg", ".ico", ".tiff", ".tif", ".heic", ".raw",
    },
    "videos": {
        ".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv",
        ".webm", ".m4v", ".mpeg", ".mpg", ".3gp",
    },
    "documents": {
        ".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx",
        ".ppt", ".pptx", ".odt", ".ods", ".odp", ".csv",
        ".rtf", ".md", ".html", ".htm", ".xml", ".json", ".epub",
    },
    "archives": {
        ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2",
        ".xz", ".iso", ".dmg", ".pkg",
    },
}


def get_category(filepath: str) -> str:
    ext = os.path.splitext(filepath)[1].lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "others"


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)
