#   gui02_CoverPageRevision.py

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from tkcalendar import DateEntry

from lib_GUI import (_page, _add_placeholder, _set_entry_value,
                     _read_widget, _nav_buttons, _switch_page, 
                     _title_container, _button)
from revision_data import (TABLE_REV_INFO, DESCRIPTION_OPTIONS, REV_DATA,
                           revision_count, add_revision, delete_revision,
                           revision_rows_newest_first, next_rev_no)


def new_proj(on_prev, on_next, page_size="760x600"):
    """Revision page. on_prev / on_next run after this window closes."""
    root = _page("CoverPageRevision", page_size, False, False)
    widgets = {}
    next_btn = None                    # found after the nav buttons are drawn

    # ---- helpers -------------------------------------------------------
    def refresh_table():
        tree.delete(*tree.get_children())
        for row in revision_rows_newest_first():            # newest on top
            tree.insert("", "end", values=row)

    def update_next():
        """next> is active only when at least one revision is in the table."""
        has_rev = revision_count() > 0
        if next_btn is not None:
            next_btn.config(state="normal" if has_rev else "disabled",
                            disabledforeground="#9a9a9a")
        if has_rev:
            hint.grid_remove()
        else:
            hint.grid()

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
        update_next()

    def on_delete():
        sel = tree.selection()
        if not sel:
            messagebox.showinfo("Revision", "Select a row in the table first.")
            return
        # table is shown newest first, data is stored oldest first
        delete_revision(revision_count() - 1 - tree.index(sel[0]))
        refresh_table()
        reset_form()
        update_next()

    def go_prev():
        _switch_page(root, on_prev)

    def go_next():
        if revision_count() == 0:
            return                      # next> is disabled until one is added
        _switch_page(root, on_next)

    # ---- layout --------------------------------------------------------
    container = _title_container(root, "Details of the Revision", columns=2)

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
    small = ("Segoe UI", 10, "bold")
    _button(bar, "Add Revision", on_add, "green",
            font=small).pack(side="left", padx=5)
    _button(bar, "Delete Selected", on_delete, "firebrick",
            font=small).pack(side="left", padx=5)
    # Revision table (like the lower part of your Excel cover page)
    cols = [f"c{i}" for i in range(len(TABLE_REV_INFO))]
    tree = ttk.Treeview(container, columns=cols, show="headings", height=6)
    widths = [70, 100, 150, 110, 110, 110]
    for c, label, wd in zip(cols, TABLE_REV_INFO, widths):
        tree.heading(c, text=label.replace(" :", "").upper())   # REV. NO., DATE, ...
        tree.column(c, width=wd, anchor="center")
    tree.grid(row=r + 1, column=0, columnspan=2, padx=20, pady=5)

    hint = tk.Label(container, text="Add at least one revision to continue.",
                    font=("Segoe UI", 9), fg="grey")
    hint.grid(row=r + 2, column=0, columnspan=2, pady=(0, 5))

    # Navigation
    _nav_buttons(root, go_prev, go_next)
    next_btn = next((w for w in root.winfo_children()
                     if isinstance(w, tk.Button) and w.cget("text") == "next>"),
                    None)

    refresh_table()
    reset_form()
    update_next()
    return root

def Interface_002(on_prev, on_next, page_size="760x600"):
    return new_proj(on_prev, on_next, page_size)
