import os
from datetime import datetime


def build_new_name(filename: str, dest_dir: str) -> str:
    """
    Return a renamed filename following YYYY-MM-DD_original-name.ext.
    Resolves naming conflicts by appending an incrementing counter.
    """
    name, ext = os.path.splitext(filename)
    date_prefix = datetime.now().strftime("%Y-%m-%d")
    safe_name = _sanitize(name)

    candidate = f"{date_prefix}_{safe_name}{ext.lower()}"
    counter = 1
    while os.path.exists(os.path.join(dest_dir, candidate)):
        candidate = f"{date_prefix}_{safe_name}_{counter}{ext.lower()}"
        counter += 1

    return candidate


def _sanitize(name: str) -> str:
    result = name.replace(" ", "-")
    allowed = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_.")
    result = "".join(c if c in allowed else "-" for c in result)
    while "--" in result:
        result = result.replace("--", "-")
    return result.strip("-") or "file"
