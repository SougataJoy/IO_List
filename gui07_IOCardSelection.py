#gui07_IOCardSelection.py

import traceback
import tkinter as tk
from tkinter import ttk, messagebox

from io_cards import (cards_for_category, channel_count, connection_options,
                      signal_type)
from io_layouts import DEFAULT_RANGE, options_for
from lib_GUI import _page, _nav_buttons, _switch_page, PAGE_SIZE

PAGE_WIDTH, PAGE_HEIGHT = 920, 600
NO_CARD = ""                                  # empty slot (spare)


def new_channels(card, count):
    """Empty channel lines of a card, with the usual range and unit."""
    low, high, unit = DEFAULT_RANGE[signal_type(card)]
    return [{"Tag No.": "", "Description": "", "Low": low, "High": high,
             "Unit": unit, "Remarks": ""} for _ in range(count)]


def IOCardSelection(panel_index, on_prev, on_next, pages_data, on_save,
                    category="", page_size=None):
    """One page per IO list: for every node and slot (1 to Ending Slot) the
    card and its connection option are chosen. Saved per node as
    node['Slots'] = [{'Slot', 'Card', 'Option', 'Channels': [...]}]."""
    root = _page("IOCardSelection", f"{PAGE_WIDTH}x{PAGE_HEIGHT}", False, False)
    panel = pages_data[panel_index]
    nodes = panel.get("Nodes") or []
    font = ("Segoe UI", 10)
    cards = cards_for_category(category)
    rows = []                                 # (node, slot, card box, option box)

    tk.Label(root, text=f"IO List {panel_index + 1}: {panel['IO List'] or '-'}"
                        "   (IO Cards of every Slot)",
             font=("Segoe UI", 12, "bold")).pack(side="top", pady=(20, 8))

    area = tk.Frame(root, height=430, width=PAGE_WIDTH - 40)
    area.pack(side="top")
    area.pack_propagate(False)
    canvas = tk.Canvas(area, highlightthickness=0)
    sb = ttk.Scrollbar(area, orient="vertical", command=canvas.yview)
    body = tk.Frame(canvas)
    body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=body, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)
    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    canvas.bind("<Enter>", lambda e: canvas.bind_all(
        "<MouseWheel>", lambda w: canvas.yview_scroll(int(-w.delta / 120), "units")))
    canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

    def wheel(event):
        canvas.yview_scroll(int(-event.delta / 120), "units")
        return "break"

    if not nodes:
        tk.Label(body, text="No nodes in this IO list.", font=font).pack(pady=20)

    for node in nodes:
        tk.Label(body, text=f"{node['Node']}   ({node.get('Panel Name') or '-'})",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 2))
        old = {s["Slot"]: s for s in node.get("Slots", [])}
        for slot in range(int(node.get("Starting Slot", 1)),
                          int(node["Ending Slot"]) + 1):
            saved = old.get(slot, {})
            line = tk.Frame(body)
            line.pack(anchor="w", pady=1)
            tk.Label(line, text=f"Slot {slot:02d}", font=font, width=8,
                     anchor="w").pack(side="left", padx=(20, 4))
            tk.Label(line, text="Card:", font=font).pack(side="left")
            card_box = ttk.Combobox(line, values=[NO_CARD] + cards, width=9,
                                    state="readonly", font=font)
            card_box.set(saved.get("Card", NO_CARD))
            card_box.pack(side="left", padx=(3, 14))
            tk.Label(line, text="Option:", font=font).pack(side="left")
            opt_box = ttk.Combobox(line, values=[], width=7, state="readonly",
                                   font=font)
            opt_box.pack(side="left", padx=(3, 14))
            info = tk.Label(line, text="", font=font, fg="gray30")
            info.pack(side="left")

            def refresh(_e=None, cb=card_box, ob=opt_box, lab=info, keep=saved):
                card = cb.get()
                if not card:
                    ob.config(values=[], state="disabled")
                    ob.set("")
                    lab.config(text="spare")
                    return
                opts = options_for(card, connection_options(card))
                ob.config(values=opts, state="readonly")
                if ob.get() in opts:
                    pass                                  # keep the option
                elif keep.get("Card") == card and keep.get("Option") in opts:
                    ob.set(keep["Option"])                # saved earlier
                else:
                    ob.set(opts[0])
                lab.config(text=f"{signal_type(card)}, {channel_count(card)} channels")

            for box in (card_box, opt_box):       # wheel scrolls the page, never the box
                box.bind("<MouseWheel>", wheel)
            card_box.bind("<<ComboboxSelected>>", refresh)
            refresh()
            rows.append((node, slot, card_box, opt_box))

    def collect():
        """Writes the choices into the nodes; channel texts already typed are
        kept when the same card and option stay in the slot."""
        by_node = {}
        for node, slot, cb, ob in rows:
            by_node.setdefault(node["Node"], (node, []))[1].append((slot, cb.get(), ob.get()))
        for node, items in by_node.values():
            old = {s["Slot"]: s for s in node.get("Slots", [])}
            slots = []
            for slot, card, option in items:
                if not card:
                    continue
                prev = old.get(slot, {})
                if option not in options_for(card, connection_options(card)):
                    option = options_for(card, connection_options(card))[0]
                count = channel_count(card)
                if prev.get("Card") == card:
                    channels = prev.get("Channels", [])[:count]
                    channels += new_channels(card, count - len(channels))
                else:
                    channels = new_channels(card, count)
                slots.append({"Slot": slot, "Card": card, "Option": option,
                              "Channels": channels})
            node["Slots"] = slots

    def save():
        collect()
        on_save()

    def open_panel(index):
        IOCardSelection(index, on_prev, on_next, pages_data, on_save,
                        category, page_size).mainloop()

    def go_prev():
        save()
        if panel_index == 0:
            _switch_page(root, on_prev)
        else:
            _switch_page(root, lambda: open_panel(panel_index - 1))

    def go_next():
        try:
            save()
        except Exception:                       # show the reason instead of doing nothing
            messagebox.showerror("IOCardSelection", traceback.format_exc())
            return
        if panel_index + 1 < len(pages_data):
            _switch_page(root, lambda: open_panel(panel_index + 1))
        else:
            _switch_page(root, on_next)

    _nav_buttons(root, go_prev, go_next)
    return root


def Interface_007(panel_index, on_prev, on_next, pages_data, on_save,
                  category="", page_size=PAGE_SIZE):
    return IOCardSelection(panel_index, on_prev, on_next, pages_data, on_save,
                           category, page_size)
