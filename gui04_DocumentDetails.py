#   gui04_DocumentDetails.py

import tkinter as tk

from lib_GUI import (_page, _add_placeholder, _get_entry_value,
                     _set_entry_value, _nav_buttons, _switch_page,
                     _check_ranges, _labeled_box, _number_box,
                     _link_range, PAGE_SIZE, MAX_PAGES, MIN_NODE, MAX_NODE,
                     _title_container,DEFAULT_NODE)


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
        items = [(s, e, f"Page {k}")
                 for k, (n, s, e) in enumerate(rows, start=1)]
        if not _check_ranges(items, "Node"):
            return
        save_pages()
        _switch_page(root, on_next)

    def rebuild(saved=None):
        """Draw one row per page and refill what was typed before."""
        old = saved if saved is not None else snapshot()
        for child in rows_frame.winfo_children():
            child.destroy()
        rows.clear()
        font = ("Segoe UI", 10)

        for k in range(int(pages_var.get())):
            saved_row = old[k] if k < len(old) else {}                   # <<< CHANGE 2: values typed before

            n = tk.Entry(rows_frame, font=font, width=20)
            _add_placeholder(n, "Panel Name")
            _labeled_box(rows_frame, f"Panel Name {k + 1} :", n,
                         row=k, column=0, label_padx=(10, 3), box_padx=(0, 10))

            s = _number_box(rows_frame, saved_row.get("Starting Node"),
                            MIN_NODE, MAX_NODE, 8)
            _labeled_box(rows_frame, f"Starting Node {k + 1} :", s,
                         row=k, column=2, label_padx=(0, 3), box_padx=(0, 10))

            e = _number_box(rows_frame, saved_row.get("Ending Node"),
                            MIN_NODE, MAX_NODE, 8)
            _labeled_box(rows_frame, f"Ending Node {k + 1} :", e,
                         row=k, column=4, label_padx=(0, 3), box_padx=(0, 10))

            _set_entry_value(n, saved_row.get("Panel Name", ""))
            _link_range(s, e)
            rows.append((n, s, e))

    container = _title_container(root, "Document Details")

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
