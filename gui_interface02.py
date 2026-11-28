#   gui_interface02.py

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from tkcalendar import DateEntry

from lib_GUI import (_page, 
                     _add_placeholder, 
                     _get_entry_value,
                     _set_entry_value, 
                     _nav_buttons)
from revision_data import (TABLE_REV_INFO, DESCRIPTION_OPTIONS, REV_DATA,
                           revision_count, add_revision, delete_revision,
                           revision_rows_newest_first, next_rev_no)


def _read_widget(w):
    """Real value of a widget on this page."""
    if isinstance(w, (DateEntry, ttk.Combobox)):
        return w.get()
    return _get_entry_value(w)


def new_proj(on_prev, on_next, page_size="760x600"):
    """Revision page. on_prev / on_next run after this window closes."""
    root = _page("CoverPageRevision", page_size, False, False)
    widgets = {}

    # ---- helpers -------------------------------------------------------
    def refresh_table():
        tree.delete(*tree.get_children())
        for row in revision_rows_newest_first():            # newest on top
            tree.insert("", "end", values=row)

    def reset_form():
        """Prepare the form for the NEXT revision."""
        n = revision_count()
        if not n:
            return                                          # first time: defaults stay
        last = {label: REV_DATA[label][-1] for label in REV_DATA}
        for label, w in widgets.items():
            if label == "Rev. No. :":
                _set_entry_value(w, next_rev_no(last[label]))
            elif label == "Date :":
                w.set_date(date.today())
            elif label == "Description :":
                w.set(last[label])
            else:
                _set_entry_value(w, last[label])            # names copied from last row

    def on_add():
        values = {label: (_read_widget(w) or TABLE_REV_INFO[label])
                  for label, w in widgets.items()}
        if values["Rev. No. :"] in REV_DATA["Rev. No. :"]:
            messagebox.showwarning("Revision",
                                   f"{values['Rev. No. :']} already exists.")
            return
        add_revision(values)
        refresh_table()
        reset_form()

    def on_delete():
        sel = tree.selection()
        if not sel:
            messagebox.showinfo("Revision", "Select a row in the table first.")
            return
        # table is shown newest first, data is stored oldest first
        delete_revision(revision_count() - 1 - tree.index(sel[0]))
        refresh_table()
        reset_form()

    def go_prev():
        root.destroy()
        on_prev()

    def go_next():
        if revision_count() == 0:
            on_add()
        if revision_count() == 0:
            return
        root.destroy()
        on_next()

    # ---- layout --------------------------------------------------------
    container = tk.Frame(root)
    container.pack(side="top", pady=(20, 0))

    tk.Label(container, text="Details of the Revision",
             font=("Segoe UI", 12, "bold"), anchor="center"
             ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=10)

    # Form for one revision
    for i, (label_text, default_value) in enumerate(TABLE_REV_INFO.items(), start=1):
        tk.Label(container, text=label_text,
                 font=("Segoe UI", 10), anchor="w"
                 ).grid(row=i, column=0, sticky="w", padx=(20, 5), pady=3)

        if label_text == "Date :":
            entry = DateEntry(container, width=43,
                              date_pattern="dd.mm.yyyy")
        elif label_text == "Description :":
            entry = ttk.Combobox(container, values=DESCRIPTION_OPTIONS,
                                 font=("Segoe UI", 10), width=43, state="readonly")
            entry.current(0)
        else:
            entry = tk.Entry(container, font=("Segoe UI", 10), width=45)
            _add_placeholder(entry, default_value)
        widgets[label_text] = entry
        entry.grid(row=i, column=1, sticky="w", padx=(5, 20), pady=3)

    # Add / Delete buttons
    r = len(TABLE_REV_INFO) + 1
    bar = tk.Frame(container)
    bar.grid(row=r, column=0, columnspan=2, sticky="e", padx=20, pady=8)
    tk.Button(bar, text="Add Revision", bg="green", fg="white",
              font=("Segoe UI", 10, "bold"), command=on_add).pack(side="left", padx=5)
    tk.Button(bar, text="Delete Selected", bg="firebrick", fg="white",
              font=("Segoe UI", 10, "bold"), command=on_delete).pack(side="left", padx=5)

    # Revision table (like the lower part of your Excel cover page)
    cols = [f"c{i}" for i in range(len(TABLE_REV_INFO))]
    tree = ttk.Treeview(container, columns=cols, show="headings", height=6)
    widths = [70, 100, 150, 110, 110, 110]
    for c, label, wd in zip(cols, TABLE_REV_INFO, widths):
        tree.heading(c, text=label.replace(" :", "").upper())   # REV. NO., DATE, ...
        tree.column(c, width=wd, anchor="center")
    tree.grid(row=r + 1, column=0, columnspan=2, padx=20, pady=5)

    # Navigation
    _nav_buttons(root, go_prev, go_next)

    refresh_table()
    reset_form()
    return root

def Interface_002(on_prev, on_next, page_size="760x600"):
    return new_proj(on_prev, on_next, page_size)

