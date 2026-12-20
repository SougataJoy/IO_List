#gui08A_ProgressPage.py

import json
import tkinter as tk
from tkinter import messagebox

from excel_export import create_workbook
from lib_GUI import _page, _nav_buttons, _switch_page

PAGE_SIZE_PROGRESS = "760x600"
GREEN = "#2e9e44"            # In Progress
BRIGHT_GREEN = "#00d84a"     # Completed
RED = "#d62828"              # Pending
TRACK = "#dcdcdc"

# (key, text, share of the 100 %)
TASKS = [("check", "Checking the input data", 5),
         ("cover", "Building the CoverPage", 10),
         ("sheets", "Building the IO List sheets", 80),
         ("final", "Preparing the Output Preview", 5)]

_cache = {"key": None, "wb": None}      # the last workbook built, and for which data


def _key(data, logo_path):
    """Fingerprint of everything the workbook depends on."""
    return json.dumps([data, logo_path], sort_keys=True, default=str)


def cached_workbook(data, logo_path=None):
    """The workbook of the last build when the data has not changed since,
    otherwise a new one (used by the Output Preview)."""
    key = _key(data, logo_path)
    if _cache["key"] != key:
        _cache["wb"] = create_workbook(data, logo_path)
        _cache["key"] = key
    return _cache["wb"]


def ProgressPage(on_prev, on_next, get_data, logo_path=None, page_size=None):
    """Builds the Excel output while showing a circle (0-100 %) and the works:
    Pending (red), In Progress (green), Completed (bright green).
    <prev / next> appear only when everything is completed. If the data is
    unchanged since the last build nothing is rebuilt."""
    root = _page("ProgressPage", PAGE_SIZE_PROGRESS, False, False)
    font = ("Segoe UI", 11)
    tk.Label(root, text="Preparing the Output",
             font=("Segoe UI", 12, "bold")).pack(side="top", pady=(24, 6))

    size = 220
    canvas = tk.Canvas(root, width=size, height=size, highlightthickness=0)
    canvas.pack(side="top", pady=8)
    pad = 16
    box = (pad, pad, size - pad, size - pad)
    canvas.create_oval(*box, outline=TRACK, width=16)
    arc = canvas.create_arc(*box, start=90, extent=0, style="arc",
                            outline=GREEN, width=16)
    percent_text = canvas.create_text(size / 2, size / 2, text="0 %",
                                      font=("Segoe UI", 28, "bold"))

    note = tk.Label(root, text="", font=("Segoe UI", 10), fg="gray30")
    note.pack(side="top", pady=(0, 6))

    table = tk.Frame(root)
    table.pack(side="top", pady=6)
    status = {}
    for r, (key, text, _w) in enumerate(TASKS):
        tk.Label(table, text=text, font=font, anchor="w", width=32
                 ).grid(row=r, column=0, padx=10, pady=3, sticky="w")
        lab = tk.Label(table, text="Pending", font=("Segoe UI", 11, "bold"),
                       fg=RED, width=12, anchor="w")
        lab.grid(row=r, column=1, padx=10, pady=3)
        status[key] = lab

    state = {"percent": 0, "closed": False}

    def set_status(key, word):
        colour = {"Pending": RED, "In Progress": GREEN, "Completed": BRIGHT_GREEN}[word]
        status[key].config(text=word, fg=colour)

    def show_percent(value):
        value = max(0, min(100, int(value)))
        state["percent"] = value
        done = value >= 100
        canvas.itemconfig(arc, extent=-359.9 * value / 100,
                          outline=BRIGHT_GREEN if done else GREEN)
        canvas.itemconfig(percent_text, text=f"{value} %")

    def share(key, fraction):
        """Percent reached when task `key` is `fraction` done."""
        before = 0
        for k, _t, w in TASKS:
            if k == key:
                return before + w * fraction
            before += w
        return 100

    def finish():
        for k, _t, _w in TASKS:
            set_status(k, "Completed")
        show_percent(100)
        _nav_buttons(root, lambda: _switch_page(root, on_prev),
                     lambda: _switch_page(root, on_next))

    def repaint():
        try:
            root.update()                  # the window stays alive while it builds
        except tk.TclError:
            state["closed"] = True

    def start(key):
        set_status(key, "In Progress")
        repaint()

    def complete(key):
        set_status(key, "Completed")
        show_percent(max(state["percent"], share(key, 1)))
        repaint()

    def work():
        """Builds in the main thread (tkinter is not thread-safe) and repaints
        after every step through the progress callback."""
        try:
            data = get_data()
            start("check")
            key = _key(data, logo_path)
            same = _cache["key"] == key and _cache["wb"] is not None
            complete("check")
            if same:
                note.config(text="No changes since the last build - kept as it is.")
                finish()
                return
            note.config(text="Changes found - the output is being created again.")

            def progress(step, n, total):
                if n == 0:
                    start(step)
                show_percent(max(state["percent"], share(step, n / total)))
                if n == total:
                    complete(step)
                else:
                    repaint()
                if state["closed"]:
                    raise RuntimeError("closed")
            wb = create_workbook(data, logo_path, progress)
            start("final")
            _cache["wb"], _cache["key"] = wb, key
            complete("final")
            finish()
        except Exception:
            if state["closed"]:
                return
            import traceback
            messagebox.showerror("ProgressPage", traceback.format_exc())
            _nav_buttons(root, lambda: _switch_page(root, on_prev), lambda: None)

    def on_close():
        state["closed"] = True
        root.destroy()
    root.protocol("WM_DELETE_WINDOW", on_close)

    root.after(150, work)
    return root


def Interface_008A(on_prev, on_next, get_data, logo_path=None, page_size=None):
    return ProgressPage(on_prev, on_next, get_data, logo_path, page_size)
