import os
from datetime import datetime


class Logger:
    def __init__(self, base_dir: str, dry_run: bool = False) -> None:
        self.base_dir = base_dir
        self.dry_run = dry_run
        self._entries: list[str] = []
        self._started_at = datetime.now()

        logs_dir = os.path.join(base_dir, "logs")
        os.makedirs(logs_dir, exist_ok=True)

        ts = self._started_at.strftime("%Y%m%d_%H%M%S")
        prefix = "dryrun_" if dry_run else ""
        self.log_path = os.path.join(logs_dir, f"{prefix}log_{ts}.txt")

        self._write_header()

    # ------------------------------------------------------------------
    def log_move(self, src: str, dest: str, dry_run: bool = False) -> None:
        tag = "[DRY RUN] " if dry_run else ""
        self._entries.append(f"{tag}MOVE      {src}  ->  {dest}")

    def log_duplicate(self, filepath: str, action_desc: str, dry_run: bool = False) -> None:
        tag = "[DRY RUN] " if dry_run else ""
        self._entries.append(f"{tag}DUPLICATE {filepath}  ->  {action_desc}")

    def save(self) -> None:
        self._entries.append("-" * 60)
        self._entries.append(f"Finished : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        with open(self.log_path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(self._entries) + "\n")

    # ------------------------------------------------------------------
    def _write_header(self) -> None:
        mode = "[DRY RUN]" if self.dry_run else "[LIVE]"
        self._entries += [
            f"Smart File Organizer — {mode}",
            f"Directory : {self.base_dir}",
            f"Started   : {self._started_at.strftime('%Y-%m-%d %H:%M:%S')}",
            "-" * 60,
        ]
