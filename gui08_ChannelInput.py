#gui08_ChannelInput.py

import traceback
import tkinter as tk
from tkinter import ttk, messagebox

from lib_GUI import _page, _nav_buttons, _switch_page, PAGE_SIZE

PAGE_WIDTH, PAGE_HEIGHT = 1100, 640
FIELDS = [("Tag No.", 20), ("Description", 38), ("Low", 7), ("High", 7),
          ("Unit", 8), ("Remarks", 24)]
CH_PX = 40                                     # width of the 'Ch.' column
FIELD_PX = {"Tag No.": 160, "Description": 300, "Low": 70, "High": 70,
            "Unit": 80, "Remarks": 220}        # same pixels for header and rows


def set_columns(frame):
    """Header and rows share these column widths, so they always line up."""
    frame.columnconfigure(0, minsize=CH_PX)
    for c, (name, _w) in enumerate(FIELDS, start=1):
        frame.columnconfigure(c, minsize=FIELD_PX[name])


def ChannelInput(panel_index, on_prev, on_next, pages_data, on_save,
                 page_size=None):
    """One page per IO list: choose a Node and a Slot, then type the Tag No.,
    Description, Range (Low/High), Engg. Unit and Remarks of every channel of
    that card. Values are written into node['Slots'][i]['Channels']."""
    root = _page("ChannelInput", f"{PAGE_WIDTH}x{PAGE_HEIGHT}", False, False)
    panel = pages_data[panel_index]
    nodes = [n for n in panel.get("Nodes", []) if n.get("Slots")]
    font = ("Segoe UI", 10)
    entries = []                              # entry boxes of the slot shown
    shown = {"slot": None}                    # the slot dict they belong to

    tk.Label(root, text=f"IO List {panel_index + 1}: {panel['IO List'] or '-'}"
                        "   (Channel Details)",
             font=("Segoe UI", 12, "bold")).pack(side="top", pady=(18, 6))

    if not nodes:
        tk.Label(root, text="No IO cards were selected in this IO list.",
                 font=font).pack(pady=40)
        node_box = slot_box = None
    else:
        bar = tk.Frame(root)
        bar.pack(side="top", pady=4)
        tk.Label(bar, text="Node:", font=font).pack(side="left")
        node_box = ttk.Combobox(bar, values=[n["Node"] for n in nodes], width=6,
                                state="readonly", font=font)
        node_box.pack(side="left", padx=(3, 16))
        tk.Label(bar, text="Slot:", font=font).pack(side="left")
        slot_box = ttk.Combobox(bar, values=[], width=30, state="readonly", font=font)
        slot_box.pack(side="left", padx=3)

        head = tk.Frame(root)
        head.pack(side="top", anchor="w", padx=(20, 0), pady=(8, 0))
        set_columns(head)
        tk.Label(head, text="Ch.", font=("Segoe UI", 10, "bold")).grid(row=0, column=0)
        for c, (name, _w) in enumerate(FIELDS, start=1):
            tk.Label(head, text=name, font=("Segoe UI", 10, "bold"),
                     anchor="w").grid(row=0, column=c, padx=2, sticky="w")

        area = tk.Frame(root, height=400, width=PAGE_WIDTH - 40)
        area.pack(side="top")
        area.pack_propagate(False)
        canvas = tk.Canvas(area, highlightthickness=0)
        sb = ttk.Scrollbar(area, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas)
        set_columns(body)
        body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=body, anchor="nw")
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        canvas.bind("<Enter>", lambda e: canvas.bind_all(
            "<MouseWheel>", lambda w: canvas.yview_scroll(int(-w.delta / 120), "units")))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

    def current_node():
        return next(n for n in nodes if n["Node"] == node_box.get())

    def slot_text(s):
        return f"Slot {s['Slot']:02d}: {s['Card']};{s['Option']}"

    def store():
        """Typed values -> the slot that is shown."""
        slot = shown["slot"]
        if slot is None:
            return
        for ch, row in zip(slot["Channels"], entries):
            for (name, _w), box in zip(FIELDS, row):
                ch[name] = box.get().strip()

    def draw_slot(_e=None):
        store()
        for w in body.winfo_children():
            w.destroy()
        entries.clear()
        slot = next(s for s in current_node()["Slots"] if slot_text(s) == slot_box.get())
        shown["slot"] = slot
        for k, ch in enumerate(slot["Channels"], start=1):
            tk.Label(body, text=f"{k:02d}", font=font).grid(row=k, column=0)
            row = []
            for c, (name, width) in enumerate(FIELDS, start=1):
                box = tk.Entry(body, font=font, width=1)     # pixel width: set_columns()
                box.insert(0, str(ch.get(name, "")))
                box.grid(row=k, column=c, padx=2, pady=1, sticky="ew")
                row.append(box)
            entries.append(row)

    def draw_node(_e=None):
        store()
        shown["slot"] = None
        slots = current_node()["Slots"]
        slot_box.config(values=[slot_text(s) for s in slots])
        slot_box.set(slot_text(slots[0]))
        draw_slot()

    if nodes:
        node_box.bind("<<ComboboxSelected>>", draw_node)
        slot_box.bind("<<ComboboxSelected>>", draw_slot)
        node_box.set(nodes[0]["Node"])
        draw_node()

    def save():
        if nodes:
            store()
        on_save()

    def open_panel(index):
        ChannelInput(index, on_prev, on_next, pages_data, on_save,
                     page_size).mainloop()

    def go_prev():
        try:
            save()
        except Exception:
            messagebox.showerror("ChannelInput", traceback.format_exc())
            return
        if panel_index == 0:
            _switch_page(root, on_prev)
        else:
            _switch_page(root, lambda: open_panel(panel_index - 1))

    def go_next():
        try:
            save()
        except Exception:                       # show the reason instead of doing nothing
            messagebox.showerror("ChannelInput", traceback.format_exc())
            return
        if panel_index + 1 < len(pages_data):
            _switch_page(root, lambda: open_panel(panel_index + 1))
        else:
            _switch_page(root, on_next)

    _nav_buttons(root, go_prev, go_next)
    return root


def Interface_008(panel_index, on_prev, on_next, pages_data, on_save,
                  page_size=PAGE_SIZE):
    return ChannelInput(panel_index, on_prev, on_next, pages_data, on_save,
                        page_size)
