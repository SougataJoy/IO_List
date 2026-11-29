
#gui05_NodeDetails.py

import tkinter as tk
from tkinter import ttk, messagebox

from lib_GUI import (_page, _nav_buttons, _switch_page, _digits_ok,
                     _default_when_empty, _range_ok, _link_range, PAGE_SIZE,
                     MIN_SLOT, MAX_SLOT, MAX_CLUSTERS, DEFAULT_NODE)


def NodeDetails(panel_index, on_prev, on_next, pages_data, on_save,
                page_size=PAGE_SIZE):
    """One page per panel (pages_data[panel_index]): a Node line for every node
    from Starting Node to Ending Node, each with 0..MAX_CLUSTERS cluster lines.
    on_prev runs before the first panel, on_next after the last panel."""
    root = _page("NodeDetails", page_size, False, False)
    panel = pages_data[panel_index]
    first, last = int(panel["Starting Node"]), int(panel["Ending Node"])
    by_name = {node["Node"]: node for node in panel.get("Nodes", [])}
    saved_nodes = [by_name.get(f"N{i:02d}", {}) for i in range(first, last + 1)]
    font = ("Segoe UI", 10) 
    node_rows = []                             # one dict per node line

    # ---- validation ----------------------------------------------------
    def slot_ok(proposed):
        """Digits only, no leading zero, value between MIN_SLOT and MAX_SLOT."""
        return _digits_ok(proposed, len(str(MAX_SLOT)), MIN_SLOT, MAX_SLOT,
                          leading_zero=False)
    vcmd = (root.register(slot_ok), "%P")

    def slot_box(parent, value):
        box = tk.Entry(parent, font=font, width=5, justify="center",
                       validate="key", validatecommand=vcmd)
        if str(value).isdigit():
            value = str(min(max(int(value), MIN_SLOT), MAX_SLOT))
        box.insert(0, value)
        _default_when_empty(box)
        return box

    def start_box(parent):
        """Starting Slot is always 1: shown in a read-only box."""
        box = tk.Entry(parent, font=font, width=5, justify="center",
                       readonlybackground="white")
        box.insert(0, str(MIN_SLOT))
        box.config(state="readonly")
        return box

    def name_box(parent, value, width):
        box = tk.Entry(parent, font=font, width=width, justify="center",
                       readonlybackground="white")
        box.insert(0, value)
        box.config(state="readonly")           # names follow the N01 / N01C01 pattern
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

        tk.Label(main, text="Node:", font=font).pack(side="left")
        name_box(main, name, 7).pack(side="left", padx=(3, 12))
        tk.Label(main, text="Starting Slot:", font=font).pack(side="left")
        s = start_box(main)
        s.pack(side="left", padx=(3, 12))
        tk.Label(main, text="Ending Slot:", font=font).pack(side="left")
        e = slot_box(main, saved.get("Ending Slot", DEFAULT_NODE))
        e.pack(side="left", padx=(3, 12))
        _link_range(s, e)

        saved_cl = saved.get("Clusters", [])
        ncl_var = tk.StringVar(value=str(len(saved_cl)))            # initially 0
        tk.Label(main, text="No of Cl.:", font=font).pack(side="left")
        tk.Spinbox(main, from_=0, to=MAX_CLUSTERS, width=4, textvariable=ncl_var,
                   state="readonly", justify="center", font=font).pack(side="left", padx=3)

        row = {"name": name, "s": s, "e": e, "ncl": ncl_var, "clusters": []}
        node_rows.append(row)

        def make_cluster_line(i):
            """Build cluster line i once (parent = cl_frame); it is only shown/hidden later."""
            old = saved_cl[i] if i < len(saved_cl) else {}
            cname = f"{name}C{i + 1:02d}"
            line = tk.Frame(cl_frame)
            tk.Label(line, text=f"Node: {name}", font=font, width=11, anchor="w"
                     ).pack(side="left", padx=(0, 4))
            tk.Label(line, text="Cluster:", font=font).pack(side="left")
            name_box(line, cname, 9).pack(side="left", padx=(3, 12))
            tk.Label(line, text="Starting Slot:", font=font).pack(side="left")
            cs = start_box(line)
            cs.pack(side="left", padx=(3, 12))
            tk.Label(line, text="Ending Slot:", font=font).pack(side="left")
            ce = slot_box(line, old.get("Ending Slot", DEFAULT_NODE))
            ce.pack(side="left", padx=(3, 12))
            _link_range(cs, ce)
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
    tk.Label(root, text=f"Panel Name {panel_index + 1}: {panel['Panel Name'] or '-'}",
             font=("Segoe UI", 12, "bold"), anchor="center").pack(side="top", pady=(20, 8))

    area = tk.Frame(root, height=430, width=700)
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
                 "Clusters": [{"Cluster": c["name"],
                               "Starting Slot": c["s"].get() or DEFAULT_NODE,
                               "Ending Slot":   c["e"].get() or DEFAULT_NODE}
                              for c in r["clusters"][:int(r["ncl"].get())]]}
                for r in node_rows]

    def save():
        panel["Nodes"] = collect()
        on_save()

    def first_bad_range():
        for r in node_rows:
            if not _range_ok(r["s"], r["e"]):
                return r["e"], r["name"]
            for c in r["clusters"][:int(r["ncl"].get())]:
                if not _range_ok(c["s"], c["e"]):
                    return c["e"], c["name"]
        return None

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
        bad = first_bad_range()
        if bad:
            box, where = bad
            messagebox.showwarning("Slot range",
                                   f"{where}: Ending Slot must be greater than or equal "
                                   f"to Starting Slot.")
            box.focus_set()
            return                              # stay on this page
        save()
        if panel_index + 1 < len(pages_data):
            _switch_page(root, lambda: open_panel(panel_index + 1))
        else:
            _switch_page(root, on_next)

    _nav_buttons(root, go_prev, go_next)
    return root


def Interface_005(panel_index, on_prev, on_next, pages_data, on_save,
                  page_size=PAGE_SIZE):
    return NodeDetails(panel_index, on_prev, on_next, pages_data, on_save,
                       page_size)
