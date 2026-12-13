#   gui_CardsDataCheck.py
"""Read-only window that shows what is inside the IO_Cards_Data folder."""

import tkinter as tk
from tkinter import ttk

from io_cards import CARDS_DIR, SELECTION_FILES, check_cards_data
from lib_GUI import _page, _switch_page

COMM_COLUMNS = [("Comm. Card", 90), ("Cards", 520), ("Status", 200)]
CARD_COLUMNS = [("Card", 70), ("Signal", 60), ("Channels", 70),
                ("Connection Options", 160), ("Confirmed", 80),
                ("Notes", 260), ("Status", 120)]


def _table(book, title, columns, rows, status_col=-1):
    """One tab with a read-only table; rows whose status is not OK are red."""
    page = tk.Frame(book)
    book.add(page, text=f"{title} ({len(rows)})")
    tree = ttk.Treeview(page, columns=[c for c, _ in columns], show="headings")
    tree.tag_configure("bad", foreground="firebrick")
    for col, width in columns:
        tree.heading(col, text=col)
        tree.column(col, width=width, anchor="w")
    for row in rows:
        tree.insert("", "end", values=row,
                    tags=("bad",) if row[status_col] != "OK" else ())
    ys = ttk.Scrollbar(page, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=ys.set)
    tree.pack(side="left", fill="both", expand=True)
    ys.pack(side="right", fill="y")


def show_cards_data_check(on_close):
    """Check page (read-only: nothing is changed on disk).
    on_close runs after this window closes, by the Close button or the X."""
    win = _page("IO Cards Data - Check", "900x520", False, False)

    def close():
        _switch_page(win, on_close)

    win.protocol("WM_DELETE_WINDOW", close)

    result = check_cards_data()
    problems = result["problems"]
    summary = ("All files found and readable." if not problems
               else f"{problems} problem(s) found - see the Status column.")
    tk.Label(win, text=f"Folder: {CARDS_DIR}", font=("Segoe UI", 9),
             anchor="w").pack(fill="x", padx=12, pady=(10, 0))
    tk.Label(win, text=summary, font=("Segoe UI", 10, "bold"), anchor="w",
             fg="green" if not problems else "firebrick"
             ).pack(fill="x", padx=12, pady=(2, 6))

    # buttons and notes at the bottom first, so the tables never push them off
    tk.Button(win, text="Close", width=10, command=close
              ).pack(side="bottom", pady=(0, 10))
    if result["issues"]:
        tk.Label(win, text="\n".join(result["issues"]), font=("Segoe UI", 9),
                 fg="firebrick", justify="left", anchor="w"
                 ).pack(side="bottom", fill="x", padx=12, pady=(0, 6))

    book = ttk.Notebook(win)
    book.pack(fill="both", expand=True, padx=10, pady=(0, 6))

    series_list = list(SELECTION_FILES)               # 800 Series IO, 500 ...
    for series in series_list:
        rows = [r[1:] for r in result["selections"] if r[0] == series]
        _table(book, f"Comm Cards for {series}", COMM_COLUMNS, rows)
    for series in series_list:
        rows = [(c[0],) + c[2:] for c in result["cards"] if c[1] == series]
        _table(book, f"Cards for {series}", CARD_COLUMNS, rows)
    return win
