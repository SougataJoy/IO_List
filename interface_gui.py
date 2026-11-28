# interface_gui.py

""" Program for GUI """
import os
import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkcalendar import DateEntry

from excel_export import generate_excel
from lib_GUI import (_page, _add_placeholder, _get_entry_value,
                     _set_entry_value, JCNoEntry, _nav_buttons)
from revision_data import REV_DATA, revision_count, clear_revisions
from gui_interface01 import Interface_001
from gui_interface02 import Interface_002

MIN_SLOT = 1
MAX_SLOT = 12
MAX_PAGES = 10
MIN_NODE = 0
MAX_NODE = 32
MAX_CLUSTERS = 7
DEFAULT_NODE = "1"
PAGES_DATA = []
PAGE_SIZE = "760x600"
BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "document_data.json")
LOGO_PATH = os.path.join(BASE_DIR, "logo.png")
# root = _page("CoverPage", PAGE_SIZE, False, False)
SAVED_DATA = {"doc": {}}

def _read_widget(w):
    """Real value of any widget used on the pages."""
    if isinstance(w, (JCNoEntry, DateEntry, ttk.Combobox)):
        return w.get()
    return _get_entry_value(w)

def _restore_widget(w, value):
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

def _save_page(key, widgets):
    for label, w in widgets.items():
        SAVED_DATA[key][label] = _read_widget(w)

def save_to_file(path=JSON_PATH):
    """Writes the revision lists and the cover-page data to a JSON file."""
    data = {"rev": REV_DATA, "doc": {}, "pages": PAGES_DATA}                                # <<< CHANGE 2
    for label, default in TABLE_PRIMARY_INFO.items():
        data["doc"][label] = SAVED_DATA["doc"].get(label) or default
    if revision_count():                                               # <<< CHANGE 2
        # the cover page REV. is always the latest revision (R3 in your sheet)
        data["doc"]["Rev. No. :"] = REV_DATA["Rev. No. :"][-1]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

# Cover Page Information:
TABLE_PRIMARY_INFO = {
    "DWG/DOC TITLE :" : "IO LIST",
    "Rev. No. :" : "R0",
    "PROJECT NAME :" : "Project Name",
    "CLIENT :" : "Client",
    "END USER :" : "End User",
    "VENDOR :    M/s." : "Subtleweigh Electric (I) Pvt. Ltd.",
    "PO REFERENCE :" : "PO Reference",
    "JC NO :" : "JC No",
    "PACKAGE NAME :" : "-NIL-",
    "REFERENCE CLIENT DOC. NAME / NO. :" : "-NIL-",
    "REFERENCE VENDOR DOCUMENT NO :" : "-NIL-",
    "CUSTOMER PROJECT CODE :" : "-NIL-"
    }

def start_new_document():
    clear_revisions()
    SAVED_DATA["doc"].clear()
    PAGES_DATA.clear()
    Interface_02().mainloop()

def Interface_01():
    return Interface_001(start_new_document)

def Interface_02():
    return Interface_002(on_prev=lambda: Interface_01().mainloop(),
                         on_next=lambda: Interface_03().mainloop(),
                         page_size=PAGE_SIZE)

def Interface_03():
    root = _page("CoverPageDetails", PAGE_SIZE, False, False)

    # Callback to close Interface_03 and launch Interface_02
    def open_interface_02():
        _save_page("doc", widgets)
        root.destroy()
        Interface_02().mainloop()

    # Callback to close Interface_03 and launch Interface_04
    def open_interface_04():
        _save_page("doc", widgets)
        save_to_file()
        root.destroy()
        Interface_04().mainloop()
    
    container = tk.Frame(root)
    container.pack(side="top", pady=(20, 0))

    # Main Title
    tk.Label(container, text="Cover Page Details",
             font=("Segoe UI", 12, "bold"), anchor="center"
             ).grid(row=0, column=0, columnspan=2, sticky="ew", pady=10)
    
    widgets = {}

    # Input Table for Document Details
    for i, (label_text, default_value) in enumerate(
        TABLE_PRIMARY_INFO.items(), start=1):   # start=1: row 0 is the title
        tk.Label(container, text=label_text,
                 font=("Segoe UI", 10), anchor="w"
                 ).grid(row=i, column=0, sticky="w", padx=(20, 5), pady=3)

        if label_text == "JC NO :":
            entry = JCNoEntry(container)
            jc_widget = entry              # keep a reference for validation/saving
        else:
            entry = tk.Entry(container, font=("Segoe UI", 10), width=45)
            _add_placeholder(entry, default_value)
        widgets[label_text] = entry
        _restore_widget(entry, SAVED_DATA["doc"].get(label_text))
        if label_text == "Rev. No. :" and revision_count():
            _set_entry_value(entry, REV_DATA["Rev. No. :"][-1])      # <<< CHANGE 5
        entry.grid(row=i, column=1, sticky="w", padx=(20, 5), pady=3)

    _nav_buttons(root, open_interface_02, open_interface_04)
    return root

def Interface_04():
    root = _page("DocumentDetails", PAGE_SIZE, False, False)
    rows = []

    def row_ok(s, e):
        """True if either box is empty, or Ending >= Starting."""
        sv, ev = _get_entry_value(s), _get_entry_value(e)
        if sv == "" or ev == "":
            return True
        return int(ev) >= int(sv)

    def mark(s, e):
        """Ending box turns light red while the range is wrong."""
        e.config(bg="white" if row_ok(s, e) else "#ffb3b3")

    def snapshot():
        """Current values typed in the rows ('' if a box still shows its placeholder)."""
        return [{"Panel Name":    _get_entry_value(n),
                 "Starting Node": _get_entry_value(s) or DEFAULT_NODE,   # <<< CHANGE 2: empty -> 1
                 "Ending Node":   _get_entry_value(e) or DEFAULT_NODE}   # <<< CHANGE 2: empty -> 1
                for n, s, e in rows]                                     # <<< CHANGE 1: Cluster removed

    def save_pages():
        new_pages = snapshot()
        for old, new in zip(PAGES_DATA, new_pages):
            if "Nodes" in old:
                new["Nodes"] = old["Nodes"]    # keep node/cluster data
        PAGES_DATA[:] = new_pages

    # Callback to close Interface_04 and launch Interface_03
    def open_interface_03():
        save_pages()
        root.destroy()
        Interface_03().mainloop()

    # Callback to close Interface_04 and launch Interface_05
    def open_interface_05():
        for k, (n, s, e) in enumerate(rows, start=1):                    # <<< CHANGE 1: Cluster removed
            if not row_ok(s, e):
                mark(s, e)
                messagebox.showwarning(
                    "Node range",
                    f"Page {k}: Ending Node must be greater than or equal to "
                    f"Starting Node.")
                e.focus_set()
                return                      # stay on this page
        save_pages()
        save_to_file()
        root.destroy()
        Interface_05().mainloop()

    def node_ok(proposed):                                               # <<< CHANGE 2: replaces only_digits
        """Digits only, at most 2 characters, value between MIN_NODE and MAX_NODE."""
        if proposed == "":
            return True                                                  # allow clearing while typing
        return (proposed.isascii() and proposed.isdigit() and len(proposed) <= 2
                and MIN_NODE <= int(proposed) <= MAX_NODE)

    vcmd = (root.register(node_ok), "%P")                                # <<< CHANGE 2: registered once

    def node_box(row, column, saved_value):                              # <<< CHANGE 2: node entry starting at 1
        """Entry for a node number. Starts at 1; an empty box goes back to 1 when left."""
        box = tk.Entry(rows_frame, font=("Segoe UI", 10), width=8, justify="center",
                       validate="key", validatecommand=vcmd)
        box.insert(0, saved_value or DEFAULT_NODE)
        box.grid(row=row, column=column, padx=(0, 10), pady=3)

        def on_leave(_event):
            if not box.get().strip():
                box.insert(0, DEFAULT_NODE)
        box.bind("<FocusOut>", on_leave, add="+")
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

            for box in (s, e):
                box.bind("<KeyRelease>", lambda ev, s=s, e=e: mark(s, e), add="+")
                box.bind("<FocusOut>",   lambda ev, s=s, e=e: mark(s, e), add="+")

            _set_entry_value(n, saved_row.get("Panel Name", ""))         # keep what was typed before
            mark(s, e)
            rows.append((n, s, e))                                       # <<< CHANGE 1: Cluster removed, 3 boxes again

    container = tk.Frame(root)
    container.pack(side="top", pady=(20, 0))

    tk.Label(container, text="Document Details", font=("Segoe UI", 12, "bold")
             ).grid(row=0, column=0, columnspan=2, pady=10)

    top = tk.Frame(container)
    top.grid(row=1, column=0, pady=5)
    tk.Label(top, text="No. of Pages :", font=("Segoe UI", 10)).pack(side="left", padx=5)

    pages_var = tk.StringVar(value=str(len(PAGES_DATA) or 1))
    # readonly: only the arrows change the value, so it can never go below 1
    tk.Spinbox(top, from_=1, to=MAX_PAGES, width=5, textvariable=pages_var,
               state="readonly", font=("Segoe UI", 10)).pack(side="left")

    rows_frame = tk.Frame(container)
    rows_frame.grid(row=2, column=0, pady=10)

    rebuild(saved=PAGES_DATA)                     # restore when coming back with <prev
    pages_var.trace_add("write", lambda *a: rebuild())   # rebuild on every change

    _nav_buttons(root, open_interface_03, open_interface_05)
    return root


def Interface_05(panel_index=0):
    """One page per panel (PAGES_DATA[panel_index]): a Node line for every node
    from Starting Node to Ending Node, each with 0..MAX_CLUSTERS cluster lines."""
    root = _page("NodeDetails", PAGE_SIZE, False, False)
    panel = PAGES_DATA[panel_index]
    first, last = int(panel["Starting Node"]), int(panel["Ending Node"])
    saved_nodes = panel.get("Nodes", [])
    if len(saved_nodes) != last - first + 1:
        saved_nodes = []                       # node range changed: start fresh
    font = ("Segoe UI", 10)
    node_rows = []                             # one dict per node line

    # ---- validation ----------------------------------------------------
    def slot_ok(proposed):
        """Digits only, no leading zero, value between MIN_SLOT and MAX_SLOT."""
        if proposed == "":
            return True                                # allow clearing while typing
        return (proposed.isascii() and proposed.isdigit() and not proposed.startswith("0")
            and len(proposed) <= len(str(MAX_SLOT))
            and MIN_SLOT <= int(proposed) <= MAX_SLOT)
    vcmd = (root.register(slot_ok), "%P")

    def range_ok(s, e):
        sv, ev = s.get(), e.get()
        return sv == "" or ev == "" or int(ev) >= int(sv)

    def mark(s, e):
        e.config(bg="white" if range_ok(s, e) else "#ffb3b3")

    def slot_box(parent, value):
        box = tk.Entry(parent, font=font, width=5, justify="center",
                       validate="key", validatecommand=vcmd)
        if str(value).isdigit():
            value = str(min(max(int(value), MIN_SLOT), MAX_SLOT))
        box.insert(0, value)
        box.bind("<FocusOut>",
                 lambda ev, b=box: b.insert(0, DEFAULT_NODE) if not b.get().strip() else None,
                 add="+")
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

    def link_range(s, e):
        for b in (s, e):
            b.bind("<KeyRelease>", lambda ev, s=s, e=e: mark(s, e), add="+")
            b.bind("<FocusOut>",   lambda ev, s=s, e=e: mark(s, e), add="+")
        mark(s, e)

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
        link_range(s, e)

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
            link_range(cs, ce)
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
        save_to_file()

    def first_bad_range():
        for r in node_rows:
            if not range_ok(r["s"], r["e"]):
                return r["e"], r["name"]
            for c in r["clusters"][:int(r["ncl"].get())]:
                if not range_ok(c["s"], c["e"]):
                    return c["e"], c["name"]
        return None

    def go_prev():
        save()
        root.destroy()
        if panel_index == 0:
            Interface_04().mainloop()
        else:
            Interface_05(panel_index - 1).mainloop()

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
        root.destroy()
        if panel_index + 1 < len(PAGES_DATA):
            Interface_05(panel_index + 1).mainloop()
        else:
            Interface_06().mainloop()

    _nav_buttons(root, go_prev, go_next)
    return root




def Interface_06():
    root = _page("Interface_06", PAGE_SIZE, False, False)

    # Callback to close Interface_06 and launch Interface_05
    def open_interface_05():
        root.destroy()
        Interface_05(len(PAGES_DATA) - 1).mainloop()    # last panel


    def on_generate():
        path = filedialog.asksaveasfilename(
            parent=root, title="Save Excel file", defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")], initialfile="IO_List.xlsx")
        if not path:
            return                                     # user cancelled
        try:
            if not os.path.exists(JSON_PATH):
                save_to_file()
            generate_excel(JSON_PATH, path, LOGO_PATH)
        except PermissionError:
            messagebox.showerror("Excel", "Cannot write the file.\n"
                                 "Close it in Excel/WPS first, then try again.")
            return                                     # JSON is kept
        except Exception as e:
            messagebox.showerror("Excel", f"Could not generate the file:\n{e}")
            return
        messagebox.showinfo("Excel", f"Saved:\n{path}\n\ndocument_data.json was deleted.")

    container = tk.Frame(root)
    container.pack(side="top", pady=(20, 0))

    # Main Title
    tk.Label(container, text="Generate Excel File",
             font=("Segoe UI", 12, "bold"), anchor="center"
             ).grid(row=0, column=0, pady=10)
    

    # Input Table for Document Details
    tk.Button(container, text="Generate Excel", bg="green", fg="white",
              activebackground="green", activeforeground="white",
              font=("Times New Roman", 12, "bold"), padx=12, pady=6,
              command=on_generate).grid(row=1, column=0, pady=20)

    _nav_buttons(root, open_interface_05, None)
    return root

def run():
    Interface_01().mainloop()

if __name__ == "__main__":
    run()

