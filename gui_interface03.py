
# gui_interface03.py

import tkinter as tk
from tkinter import ttk
from tkcalendar import DateEntry

from lib_GUI import (
    _page,
    _add_placeholder,
    _get_entry_value,
    _set_entry_value,
    JCNoEntry,
    _nav_buttons
)
from revision_data import REV_DATA, revision_count

def _read_widget(w):
    """Read the actual value from the widget."""

    if isinstance(w, (JCNoEntry, DateEntry, ttk.Combobox)):
        return w.get()

    return _get_entry_value(w)


def _restore_widget(w, value):
    """Restore previously saved widget value."""

    if not value:
        return

    if isinstance(w, JCNoEntry):
        w.set(value)

    elif isinstance(w, DateEntry):
        w.set_date(value)

    elif isinstance(w, ttk.Combobox):
        w.set(value)

    else:
        _set_entry_value(w, value)


def primary_input(on_prev, on_next, primary_info,
                  saved_data, page_size="760x600"):

    root = _page("CoverPageDetails", page_size, False, False)

    def save_page():
        for label, widget in widgets.items():
            saved_data["doc"][label] = _read_widget(widget)

    # Previous Interface
    def open_interface_02():
        save_page()
        root.destroy()
        on_prev()

    # Next Interface
    def open_interface_04():
        save_page()
        root.destroy()
        on_next()

    container = tk.Frame(root)
    container.pack(side="top", pady=(20, 0))

    # Main Title
    tk.Label(
        container,
        text="Cover Page Details",
        font=("Segoe UI", 12, "bold"),
        anchor="center"
    ).grid(row=0, column=0, columnspan=2,
           sticky="ew", pady=10)

    widgets = {}

    # Input Table for Document Details
    for i, (label_text, default_value) in enumerate(
            primary_info.items(), start=1):

        tk.Label(
            container,
            text=label_text,
            font=("Segoe UI", 10),
            anchor="w"
        ).grid(row=i, column=0, sticky="w",
               padx=(20, 5), pady=3)

        if label_text == "JC NO :":
            entry = JCNoEntry(container)

        else:
            entry = tk.Entry(
                container,
                font=("Segoe UI", 10),
                width=45
            )
            _add_placeholder(entry, default_value)

        widgets[label_text] = entry

        _restore_widget(
            entry,
            saved_data["doc"].get(label_text)
        )

        if label_text == "Rev. No. :" and revision_count():
            _set_entry_value(
                entry,
                REV_DATA["Rev. No. :"][-1]
            )

        entry.grid(row=i, column=1, sticky="w",
                   padx=(20, 5), pady=3)

    _nav_buttons(
        root,
        open_interface_02,
        open_interface_04
    )

    return root

def Interface_003(on_prev, on_next, primary_info,
                  saved_data, page_size="760x600"):
    return primary_input(on_prev, on_next, primary_info,
                         saved_data, page_size)

