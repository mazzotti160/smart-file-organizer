"""
Smart File Organizer — graphical interface (Tkinter).

Launched automatically when main.py is run without arguments,
or explicitly with:  python main.py --gui
"""
import os
import queue
import threading
import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk

from organizer.runner import run_organizer

_BG_LOG   = "#1e1e1e"
_FG_LOG   = "#d4d4d4"
_FG_MOVE  = "#9cdcfe"
_FG_DUPE  = "#f0b429"
_FG_DONE  = "#4ec994"
_FG_WARN  = "#f48771"


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Smart File Organizer")
        self.minsize(640, 520)
        self.resizable(True, True)

        self._queue: queue.Queue = queue.Queue()
        self._running = False

        self._build_ui()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        outer = {"padx": 14, "pady": 6, "sticky": "ew"}
        out_exp = {"padx": 14, "pady": 6, "sticky": "nsew"}

        # Folder selection
        folder_frame = ttk.LabelFrame(self, text=" Target Folder ", padding=(10, 6))
        folder_frame.grid(row=0, column=0, **outer)
        folder_frame.columnconfigure(0, weight=1)

        self._folder_var = tk.StringVar(value="")
        path_entry = ttk.Entry(folder_frame, textvariable=self._folder_var, state="readonly")
        path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(folder_frame, text="Browse...", command=self._browse).grid(row=0, column=1)

        # Options
        opt_frame = ttk.LabelFrame(self, text=" Options ", padding=(10, 6))
        opt_frame.grid(row=1, column=0, **outer)

        self._dry_run_var = tk.BooleanVar()
        self._remove_dupes_var = tk.BooleanVar()

        ttk.Checkbutton(
            opt_frame,
            text="Dry-run  —  simulate all actions without changing any files",
            variable=self._dry_run_var,
        ).pack(anchor="w", pady=2)
        ttk.Checkbutton(
            opt_frame,
            text="Remove duplicates  —  move identical files to /duplicates folder",
            variable=self._remove_dupes_var,
        ).pack(anchor="w", pady=2)

        # Organize button
        self._btn = ttk.Button(
            self,
            text="  Organize Now  ",
            command=self._start,
        )
        self._btn.grid(row=2, column=0, padx=14, pady=(4, 2), sticky="ew")

        # Log output
        log_frame = ttk.LabelFrame(self, text=" Output ", padding=(10, 6))
        log_frame.grid(row=3, column=0, **out_exp)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)

        self._log = scrolledtext.ScrolledText(
            log_frame,
            state="disabled",
            wrap="word",
            font=("Consolas", 9),
            background=_BG_LOG,
            foreground=_FG_LOG,
            insertbackground=_FG_LOG,
            relief="flat",
            borderwidth=0,
        )
        self._log.grid(row=0, column=0, sticky="nsew")

        self._log.tag_config("info",    foreground=_FG_LOG)
        self._log.tag_config("move",    foreground=_FG_MOVE)
        self._log.tag_config("dupe",    foreground=_FG_DUPE)
        self._log.tag_config("done",    foreground=_FG_DONE)
        self._log.tag_config("warning", foreground=_FG_WARN)

        # Status bar
        self._status_var = tk.StringVar(value="Ready.")
        ttk.Label(self, textvariable=self._status_var, anchor="w").grid(
            row=4, column=0, padx=14, pady=(2, 8), sticky="ew"
        )

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------

    def _browse(self) -> None:
        path = filedialog.askdirectory(title="Select folder to organize")
        if path:
            self._folder_var.set(os.path.abspath(path))

    def _start(self) -> None:
        target = self._folder_var.get().strip()
        if not target:
            self._append("Please select a folder first.\n", "warning")
            return
        if not os.path.isdir(target):
            self._append(f"Path not found: {target}\n", "warning")
            return
        if self._running:
            return

        self._running = True
        self._btn.config(state="disabled")
        self._log_clear()
        self._status_var.set("Running...")

        threading.Thread(
            target=self._worker,
            args=(target, self._dry_run_var.get(), self._remove_dupes_var.get()),
            daemon=True,
        ).start()
        self.after(50, self._poll_queue)

    def _worker(self, target: str, dry_run: bool, remove_dupes: bool) -> None:
        try:
            run_organizer(
                target,
                dry_run=dry_run,
                remove_duplicates=remove_dupes,
                on_output=lambda text: self._queue.put(("output", text)),
            )
            self._queue.put(("done", None))
        except Exception as exc:
            self._queue.put(("error", str(exc)))

    def _poll_queue(self) -> None:
        try:
            while True:
                kind, data = self._queue.get_nowait()
                if kind == "output":
                    self._append(data, self._classify(data))
                elif kind == "done":
                    self._status_var.set("Done.")
                    self._btn.config(state="normal")
                    self._running = False
                    return
                elif kind == "error":
                    self._append(f"\nError: {data}\n", "warning")
                    self._status_var.set("An error occurred.")
                    self._btn.config(state="normal")
                    self._running = False
                    return
        except queue.Empty:
            pass

        if self._running:
            self.after(50, self._poll_queue)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _classify(text: str) -> str:
        upper = text.upper()
        if any(k in upper for k in ("MOVE", "SORT", "WOULD MOVE")):
            return "move"
        if any(k in upper for k in ("DUPLICATE", "DUPE", "KEEP", "DELETE")):
            return "dupe"
        if any(k in upper for k in ("DONE", "LOG SAVED", "ORGANIZED", "FINISHED")):
            return "done"
        if any(k in upper for k in ("WARNING", "ERROR", "CANNOT")):
            return "warning"
        return "info"

    def _append(self, text: str, tag: str = "info") -> None:
        self._log.config(state="normal")
        self._log.insert("end", text, tag)
        self._log.see("end")
        self._log.config(state="disabled")

    def _log_clear(self) -> None:
        self._log.config(state="normal")
        self._log.delete("1.0", "end")
        self._log.config(state="disabled")


def launch() -> None:
    app = App()
    app.mainloop()
