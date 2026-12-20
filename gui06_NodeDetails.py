
#gui06_NodeDetails.py

import tkinter as tk
from tkinter import ttk, messagebox

from lib_GUI import (_page, _nav_buttons, _switch_page, _range_ok,
                     _labeled_box, _readonly_box,
                     PAGE_SIZE, MIN_SLOT, MAX_SLOT, MAX_CLUSTERS, DEFAULT_NODE)

NODE_PAGE_WIDTH = 920          # this page is wider, to fit the Panel Name column
NODE_PAGE_HEIGHT = 600
ZERO_START = ("Mix", "500 Series IO")      # these categories may start at slot 0


def _mark(start, end):
    """Ending Slot box turns light red while Ending < Starting."""
    ok = _range_ok(start, end)
    style = ttk.Style(end)
    style.map("Bad.TCombobox", fieldbackground=[("readonly", "#ffb3b3")])
    end.config(style="TCombobox" if ok else "Bad.TCombobox")


def _link(start, end):
    """Ending Slot can never be lower than Starting Slot: its list only offers
    slots from the Starting Slot up, and it follows when Starting Slot rises."""
    every = [int(v) for v in end.cget("values")]

    def refresh(_ev=None):
        low = int(start.get())
        end.config(values=[str(v) for v in every if v >= low])
        if int(end.get()) < low:
            end.set(str(low))
        _mark(start, end)

    start.bind("<<ComboboxSelected>>", refresh, add="+")
    end.bind("<<ComboboxSelected>>", lambda ev: _mark(start, end), add="+")
    refresh()


def _slots_ok(items):
    """items = [(start_box, end_box, name), ...]. Last safety check on `next>`."""
    for start, end, name in items:
        if not _range_ok(start, end):
            _mark(start, end)
            messagebox.showwarning(
                "Slot range", f"{name}: Ending Slot must not be lower than "
                              "Starting Slot.")
            end.focus_set()
            return False
    return True


def _as_text(box):
    """Makes a read-only box look like plain text (no frame, no white box).
    It still holds its value, so .get() keeps working."""
    box.config(relief="flat", bd=0, highlightthickness=0, takefocus=0,
               cursor="arrow", readonlybackground=box.master.cget("bg"))
    return box


def NodeDetails(panel_index, on_prev, on_next, pages_data, on_save,
                page_size=PAGE_SIZE, category=""):
    """One page per panel (pages_data[panel_index]): a Node line for every node
    from Starting Node to Ending Node, each with 0..MAX_CLUSTERS cluster lines.
    on_prev runs before the first panel, on_next after the last panel."""
    root = _page("NodeDetails", f"{NODE_PAGE_WIDTH}x{NODE_PAGE_HEIGHT}",
                 False, False)
    panel = pages_data[panel_index]
    first, last = int(panel["Starting Node"]), int(panel["Ending Node"])
    by_name = {node["Node"]: node for node in panel.get("Nodes", [])}
    saved_nodes = [by_name.get(f"N{i:02d}", {}) for i in range(first, last + 1)]
    font = ("Segoe UI", 10) 
    node_rows = []                             # one dict per node line
    zero_ok = category in ZERO_START           # Starting Slot: choose 0 or 1
    low_slot = 0 if zero_ok else MIN_SLOT      # lowest slot number allowed
    high_slot = 10 if category == "500 Series IO" else MAX_SLOT

    def end_box(parent, saved_value):
        """Ending Slot dropdown: Mix 0-12, 500 Series IO 0-10, 800 Series IO 1-12."""
        values = [str(n) for n in range(low_slot, high_slot + 1)]
        box = ttk.Combobox(parent, values=values, width=3, state="readonly",
                           justify="center", font=font)
        saved_value = str(saved_value)
        box.set(saved_value if saved_value in values else
                (DEFAULT_NODE if DEFAULT_NODE in values else values[0]))
        box.bind("<MouseWheel>", lambda ev: "break")    # wheel only scrolls the page
        return box

    def start_box(parent, saved_value):
        """Starting Slot: a 0 / 1 dropdown (first option 0) for Mix and
        500 Series IO, plain text 1 otherwise."""
        if not zero_ok:
            return _as_text(_readonly_box(parent, MIN_SLOT, 5))
        box = ttk.Combobox(parent, values=("0", "1"), width=3, state="readonly",
                           justify="center", font=font)
        box.set(str(saved_value) if str(saved_value) in ("0", "1") else "0")
        box.bind("<MouseWheel>", lambda ev: "break")    # wheel only scrolls the page
        return box


    # ---- one node line (+ its cluster lines) --------------------------------
    def add_node(node_no, saved):
        name = f"N{node_no:02d}"
        frame = tk.Frame(body)
        frame.pack(anchor="w", pady=2)
        main = tk.Frame(frame)
        main.pack(anchor="w")
        cl_frame = tk.Frame(frame)             # cluster lines are drawn here
        cl_frame.pack(anchor="w")

        _labeled_box(main, "Node:", _as_text(_readonly_box(main, name, 7)))

        s = start_box(main, saved.get("Starting Slot", "0"))
        _labeled_box(main, "Starting Slot:", s)

        e = end_box(main, saved.get("Ending Slot", DEFAULT_NODE))
        _labeled_box(main, "Ending Slot:", e)
        _link(s, e)

        saved_cl = saved.get("Clusters", [])
        ncl_var = tk.StringVar(value=str(len(saved_cl)))            # initially 0
        tk.Label(main, text="No of Cl.:", font=font).pack(side="left")
        tk.Spinbox(main, from_=0, to=MAX_CLUSTERS, width=4, textvariable=ncl_var,
                   state="readonly", justify="center", font=font).pack(side="left", padx=(3, 12))

        panel_box = tk.Entry(main, font=font, width=18)    # any text
        panel_box.insert(0, saved.get("Panel Name", ""))
        _labeled_box(main, "Panel Name:", panel_box)

        row = {"name": name, "s": s, "e": e, "ncl": ncl_var,
               "panel": panel_box, "clusters": []}
        node_rows.append(row)

        def make_cluster_line(i):
            """Build cluster line i once (parent = cl_frame); it is only shown/hidden later."""
            old = saved_cl[i] if i < len(saved_cl) else {}
            cname = f"{name}C{i + 1:02d}"
            line = tk.Frame(cl_frame)
            tk.Label(line, text=f"Node: {name}", font=font, width=11, anchor="w"
                     ).pack(side="left", padx=(0, 4))
            _labeled_box(line, "Cluster:", _as_text(_readonly_box(line, cname, 9)))

            cs = start_box(line, old.get("Starting Slot", "0"))
            _labeled_box(line, "Starting Slot:", cs)

            ce = end_box(line, old.get("Ending Slot", DEFAULT_NODE))
            _labeled_box(line, "Ending Slot:", ce)
            _link(cs, ce)
            return {"name": cname, "line": line, "s": cs, "e": ce}

        def draw_clusters(*_):
            """Show exactly 'No of Cl.' cluster lines; values typed earlier are kept."""
            n = int(ncl_var.get())
            while len(row["clusters"]) < n:
                row["clusters"].append(make_cluster_line(len(row["clusters"])))
            for i, c in enumerate(row["clusters"]):
                if i < n:
                    c["line"].pack(anchor="w", pady=1)   # no-op if already shown
                else:
                    c["line"].pack_forget()

        ncl_var.trace_add("write", draw_clusters)
        draw_clusters()

    # ---- layout ---------------------------------------------------------------
    tk.Label(root, text=f"IO List {panel_index + 1}: {panel['IO List'] or '-'}",
             font=("Segoe UI", 12, "bold"), anchor="center").pack(side="top", pady=(20, 8))

    area = tk.Frame(root, height=430, width=NODE_PAGE_WIDTH - 40)
    area.pack(side="top")
    area.pack_propagate(False)
    canvas = tk.Canvas(area, highlightthickness=0)
    sb = ttk.Scrollbar(area, orient="vertical", command=canvas.yview)
    body = tk.Frame(canvas)
    body.bind("<Configure>", lambda ev: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=body, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)
    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    canvas.bind("<Enter>", lambda ev: canvas.bind_all(
        "<MouseWheel>", lambda w: canvas.yview_scroll(int(-w.delta / 120), "units")))
    canvas.bind("<Leave>", lambda ev: canvas.unbind_all("<MouseWheel>"))

    for k, node_no in enumerate(range(first, last + 1)):
        add_node(node_no, saved_nodes[k] if k < len(saved_nodes) else {})

    # ---- save / navigation -------------------------------------------------------
    def collect():
        return [{"Node": r["name"],
                 "Starting Slot": r["s"].get() or DEFAULT_NODE,
                 "Ending Slot":   r["e"].get() or DEFAULT_NODE,
                 "No of Cl.":     int(r["ncl"].get()),
                 "Panel Name":    r["panel"].get().strip(),
                 "Clusters": [{"Cluster": c["name"],
                               "Starting Slot": c["s"].get() or DEFAULT_NODE,
                               "Ending Slot":   c["e"].get() or DEFAULT_NODE}
                              for c in r["clusters"][:int(r["ncl"].get())]]}
                for r in node_rows]

    def save():
        panel["Nodes"] = collect()
        on_save()

    def range_items():
        items = []
        for r in node_rows:
            items.append((r["s"], r["e"], r["name"]))
            for c in r["clusters"][:int(r["ncl"].get())]:
                items.append((c["s"], c["e"], c["name"]))
        return items

    def open_panel(index):
        NodeDetails(index, on_prev, on_next, pages_data, on_save,
                    page_size).mainloop()

    def go_prev():
        save()
        if panel_index == 0:
            _switch_page(root, on_prev)
        else:
            _switch_page(root, lambda: open_panel(panel_index - 1))

    def go_next():
        if not _slots_ok(range_items()):
            return
        save()
        if panel_index + 1 < len(pages_data):
            _switch_page(root, lambda: open_panel(panel_index + 1))
        else:
            _switch_page(root, on_next)

    _nav_buttons(root, go_prev, go_next)
    return root


def Interface_006(panel_index, on_prev, on_next, pages_data, on_save,
                  page_size=PAGE_SIZE, category=""):
    return NodeDetails(panel_index, on_prev, on_next, pages_data, on_save,
                       page_size, category)
