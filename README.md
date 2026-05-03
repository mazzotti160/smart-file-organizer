# Smart File Organizer

> A Python CLI tool that automatically organizes cluttered directories — sorts files by type, renames them with a date prefix, and removes duplicates.

---

## The Problem

Downloads folders and desktops accumulate hundreds of files over time. Finding anything becomes a chore, duplicates waste disk space, and filenames like `image(3)-final-FINAL.png` tell you nothing about when a file was created.

## The Solution

`smart-file-organizer` scans a directory and, in one command:

- **Sorts** every file into a category subfolder (`images/`, `videos/`, `documents/`, `archives/`, `others/`)
- **Renames** each file to `YYYY-MM-DD_original-name.ext` — sortable by date, collision-free
- **Removes duplicates** detected by SHA-256 content hash
- **Logs** every action to a timestamped `logs/log_*.txt` file
- **Simulates** all of the above without touching anything (`--dry-run`)

---

## Features

| Feature | Description |
|---|---|
| Category sorting | Moves files into `images/`, `videos/`, `documents/`, `archives/`, `others/` |
| Smart renaming | Prefixes every file with `YYYY-MM-DD_`, sanitizes the name, resolves conflicts |
| Duplicate detection | SHA-256 hash comparison; keeps one copy, moves/deletes the rest |
| Dry-run mode | Full simulation — see exactly what would happen before committing |
| Detailed logging | Timestamped `log.txt` records every move, rename, and duplicate action |
| Zero dependencies | Pure Python standard library — no `pip install` required |

---

## Requirements

- Python 3.10 or higher

---

## Installation

```bash
git clone https://github.com/your-username/smart-file-organizer.git
cd smart-file-organizer
```

No packages to install. That's it.

---

## Usage

```bash
python main.py <directory> [options]
```

### Options

| Flag | Description |
|---|---|
| `--dry-run` | Simulate everything — no files are moved or deleted |
| `--remove-duplicates` | Move duplicate files to a `duplicates/` subfolder |
| `--delete-duplicates` | Permanently delete duplicate files |

---

## Examples

### Preview what would happen (safe, no changes)

```bash
python main.py ./Downloads --dry-run
```

```
Smart File Organizer [DRY RUN]
Target : /home/user/Downloads

Found 42 file(s).

Checking for duplicates...

  Duplicate group (sha256: 3d4f9a1b7c2e8f0a...)
    KEEP        : photo_vacation.jpg
    WOULD MOVE  : photo_vacation(1).jpg  →  duplicates/photo_vacation(1).jpg

  1 duplicate(s) would be handled.

Sorting files...

  [WOULD MOVE] invoice_march.pdf
              → documents/2024-03-15_invoice_march.pdf
  [WOULD MOVE] photo_vacation.jpg
              → images/2024-03-15_photo_vacation.jpg
  ...

  41 file(s) would be organized.

Log saved to: /home/user/Downloads/logs/dryrun_log_20240315_142301.txt
Done [DRY RUN].
```

---

### Organize and move duplicates to `/duplicates`

```bash
python main.py ./Downloads --remove-duplicates
```

---

### Organize and permanently delete duplicates

```bash
python main.py ./Downloads --delete-duplicates
```

---

### Organize only (no duplicate handling)

```bash
python main.py ./Downloads
```

---

## Output Structure

After running on a messy `Downloads/` folder:

```
Downloads/
├── images/
│   ├── 2024-03-15_photo-vacation.jpg
│   └── 2024-03-15_screenshot-001.png
├── videos/
│   └── 2024-03-15_demo-recording.mp4
├── documents/
│   ├── 2024-03-15_invoice-march.pdf
│   └── 2024-03-15_notes.txt
├── archives/
│   └── 2024-03-15_project-backup.zip
├── others/
│   └── 2024-03-15_unknown-file.bin
├── duplicates/          ← only if --remove-duplicates was used
│   └── 2024-03-15_photo-vacation_copy.jpg
└── logs/
    └── log_20240315_142301.txt
```

---

## Project Structure

```
smart-file-organizer/
│
├── main.py                  # CLI entry point (argparse)
│
├── organizer/
│   ├── scanner.py           # Scans directory, returns file list
│   ├── sorter.py            # Categorizes and moves files
│   ├── renamer.py           # YYYY-MM-DD_ renaming + conflict resolution
│   ├── duplicates.py        # SHA-256 hash comparison and handling
│   └── logger.py            # Timestamped log file writer
│
├── utils/
│   └── file_utils.py        # Extension→category map, shared helpers
│
├── logs/                    # Auto-generated log files
├── requirements.txt         # Empty — stdlib only
└── README.md
```

---

## Supported File Types

| Category | Extensions |
|---|---|
| Images | `.jpg` `.jpeg` `.png` `.gif` `.bmp` `.webp` `.svg` `.ico` `.tiff` `.heic` `.raw` |
| Videos | `.mp4` `.avi` `.mkv` `.mov` `.wmv` `.flv` `.webm` `.m4v` `.mpeg` `.3gp` |
| Documents | `.pdf` `.doc` `.docx` `.txt` `.xls` `.xlsx` `.ppt` `.pptx` `.csv` `.rtf` `.md` `.html` `.json` `.epub` |
| Archives | `.zip` `.rar` `.7z` `.tar` `.gz` `.bz2` `.xz` `.iso` `.dmg` |
| Others | Anything not matched above |

---

## License

MIT — free to use, modify, and distribute.
