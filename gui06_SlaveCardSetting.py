
#   gui06_SlaveCardSetting.py

import tkinter as tk
from tkinter import ttk, messagebox

from io_cards import io_series
from lib_GUI import _page, _nav_buttons, _switch_page, _title_container, PAGE_SIZE

PLACEHOLDER = "select"
MIX_OPTION = "Mix"
CATEGORY_KEY = "IO Card Category"


def SlaveCardSetting(on_prev, on_next, saved_data, page_size=PAGE_SIZE):
    """Asks which category all the IO cards belong to.
    The answer is kept in saved_data[CATEGORY_KEY]."""
    root = _page("SlaveCardSetting", page_size, False, False)

    # series from Primary_Selection.json, plus 'Mix'
    options = io_series() + [MIX_OPTION]

    container = _title_container(root, "Slave Card Setting")

    tk.Label(container, text="All IO Cards are from which category?",
             font=("Segoe UI", 10)).grid(row=1, column=0, pady=(10, 5))

    category_box = ttk.Combobox(container, values=options, width=30,
                                state="readonly", font=("Segoe UI", 10))
    category_box.grid(row=2, column=0, pady=5)

    # restore the earlier choice when coming back to this page
    saved = saved_data.get(CATEGORY_KEY)
    category_box.set(saved if saved in options else PLACEHOLDER)

    def save_page():
        value = category_box.get()
        saved_data[CATEGORY_KEY] = "" if value == PLACEHOLDER else value

    def go_prev():
        save_page()
        _switch_page(root, on_prev)

    def go_next():
        if category_box.get() == PLACEHOLDER:
            messagebox.showwarning("IO Cards",
                                   "Please select the IO card category.")
            return                                  # stay on this page
        save_page()
        _switch_page(root, on_next)

    _nav_buttons(root, go_prev, go_next)
    return root


def Interface_006(on_prev, on_next, saved_data, page_size=PAGE_SIZE):
    return SlaveCardSetting(on_prev, on_next, saved_data, page_size)
