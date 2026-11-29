#   gui04_DocumentDetails.py

import tkinter as tk
from tkinter import messagebox

from lib_GUI import (_page, _add_placeholder, _get_entry_value,
                     _set_entry_value, _nav_buttons, _switch_page,
                     _digits_ok, _default_when_empty, _range_ok, _mark_range,
                     _link_range, PAGE_SIZE, MAX_PAGES, MIN_NODE, MAX_NODE,
                     DEFAULT_NODE)


def DocumentDetails(on_prev, on_next, pages_data, page_size=PAGE_SIZE):
    """Document details page. on_prev / on_next run after this window closes."""
    root = _page("DocumentDetails", page_size, False, False)
    rows = []

    def snapshot():
        """Current values typed in the rows ('' if a box still shows its placeholder)."""
        return [{"Panel Name":    _get_entry_value(n),
                 "Starting Node": _get_entry_value(s) or DEFAULT_NODE,   # <<< CHANGE 2: empty -> 1
                 "Ending Node":   _get_entry_value(e) or DEFAULT_NODE}   # <<< CHANGE 2: empty -> 1
                for n, s, e in rows]                                     # <<< CHANGE 1: Cluster removed

    def save_pages():
        new_pages = snapshot()
        for old, new in zip(pages_data, new_pages):
            if "Nodes" in old:
                new["Nodes"] = old["Nodes"]    # keep node/cluster data
        pages_data[:] = new_pages

    # Callback to close Interface_04 and launch Interface_03
    def open_interface_03():
        save_pages()
        _switch_page(root, on_prev)

    # Callback to close Interface_04 and launch Interface_05
    def open_interface_05():
        for k, (n, s, e) in enumerate(rows, start=1):                    # <<< CHANGE 1: Cluster removed
            if not _range_ok(s, e):
                _mark_range(s, e)
                messagebox.showwarning(
                    "Node range",
                    f"Page {k}: Ending Node must be greater than or equal to "
                    f"Starting Node.")
                e.focus_set()
                return                      # stay on this page
        save_pages()
        _switch_page(root, on_next)

    def node_ok(proposed):                                               # <<< CHANGE 2: replaces only_digits
        """Digits only, at most 2 characters, value between MIN_NODE and MAX_NODE."""
        return _digits_ok(proposed, 2, MIN_NODE, MAX_NODE)

    vcmd = (root.register(node_ok), "%P")                                # <<< CHANGE 2: registered once

    def node_box(row, column, saved_value):                              # <<< CHANGE 2: node entry starting at 1
        """Entry for a node number. Starts at 1; an empty box goes back to 1 when left."""
        box = tk.Entry(rows_frame, font=("Segoe UI", 10), width=8, justify="center",
                       validate="key", validatecommand=vcmd)
        box.insert(0, saved_value or DEFAULT_NODE)
        box.grid(row=row, column=column, padx=(0, 10), pady=3)

        _default_when_empty(box)
        return box

    def rebuild(saved=None):
        """Draw one row per page and refill what was typed before."""
        old = saved if saved is not None else snapshot()
        for child in rows_frame.winfo_children():
            child.destroy()
        rows.clear()
        font = ("Segoe UI", 10)

        for k in range(int(pages_var.get())):
            saved_row = old[k] if k < len(old) else {}                   # <<< CHANGE 2: values typed before

            tk.Label(rows_frame, text=f"Panel Name {k + 1} :", font=font, anchor="w"
                     ).grid(row=k, column=0, sticky="w", padx=(10, 3), pady=3)
            n = tk.Entry(rows_frame, font=font, width=20)
            _add_placeholder(n, "Panel Name")
            n.grid(row=k, column=1, padx=(0, 10), pady=3)

            tk.Label(rows_frame, text=f"Starting Node {k + 1} :", font=font, anchor="w"
                     ).grid(row=k, column=2, sticky="w", padx=(0, 3), pady=3)
            s = node_box(k, 3, saved_row.get("Starting Node"))           # <<< CHANGE 2: starts at 1, limit 0-32

            tk.Label(rows_frame, text=f"Ending Node {k + 1} :", font=font, anchor="w"
                     ).grid(row=k, column=4, sticky="w", padx=(0, 3), pady=3)
            e = node_box(k, 5, saved_row.get("Ending Node"))             # <<< CHANGE 2: starts at 1, limit 0-32

            _set_entry_value(n, saved_row.get("Panel Name", ""))         # keep what was typed before
            _link_range(s, e)
            rows.append((n, s, e))                                       # <<< CHANGE 1: Cluster removed, 3 boxes again

    container = tk.Frame(root)
    container.pack(side="top", pady=(20, 0))

    tk.Label(container, text="Document Details", font=("Segoe UI", 12, "bold")
             ).grid(row=0, column=0, columnspan=2, pady=10)

    top = tk.Frame(container)
    top.grid(row=1, column=0, pady=5)
    tk.Label(top, text="No. of Pages :", font=("Segoe UI", 10)).pack(side="left", padx=5)

    pages_var = tk.StringVar(value=str(len(pages_data) or 1))
    # readonly: only the arrows change the value, so it can never go below 1
    tk.Spinbox(top, from_=1, to=MAX_PAGES, width=5, textvariable=pages_var,
               state="readonly", font=("Segoe UI", 10)).pack(side="left")

    rows_frame = tk.Frame(container)
    rows_frame.grid(row=2, column=0, pady=10)

    rebuild(saved=pages_data)                     # restore when coming back with <prev
    pages_var.trace_add("write", lambda *a: rebuild())   # rebuild on every change

    _nav_buttons(root, open_interface_03, open_interface_05)
    return root


def Interface_004(on_prev, on_next, pages_data, page_size=PAGE_SIZE):
    return DocumentDetails(on_prev, on_next, pages_data, page_size)
