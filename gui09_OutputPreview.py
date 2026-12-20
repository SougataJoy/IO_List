
#   gui09_OutputPreview.py

import tkinter as tk
from tkinter import ttk

from gui08A_ProgressPage import cached_workbook
from lib_GUI import _page, _nav_buttons, _switch_page
from lib_SheetView import SheetView, ZOOM_FIT, ZOOM_PAGE

PREVIEW_PAGE_SIZE = "1200x680"       # wide: the IO List sheets are wide
ZOOMS = {ZOOM_FIT: ZOOM_FIT, ZOOM_PAGE: ZOOM_PAGE, "40 %": 0.4, "55 %": 0.55, "70 %": 0.7,
         "85 %": 0.85, "100 %": 1.0}


def OutputPreview(on_prev, on_next, get_data, logo_path=None,
                  page_size=PREVIEW_PAGE_SIZE):
    """Shows the Excel output exactly as it will be saved: one tab for every
    sheet (CoverPage, then one IO List sheet for each IO list).
    get_data() returns {'rev': ..., 'doc': ..., 'pages': ...}.
    Nothing is saved here; on_prev / on_next run after this window closes."""
    root = _page("OutputPreview", page_size, False, False)

    # the workbook built on the progress page (same function that writes the .xlsx)
    wb = cached_workbook(get_data(), logo_path)

    tk.Label(root, text="Output Preview", font=("Segoe UI", 12, "bold")
             ).pack(side="top", pady=(14, 4))

    bar = tk.Frame(root)
    bar.pack(side="top", fill="x", padx=14)
    tk.Label(bar, text="Zoom :", font=("Segoe UI", 10)).pack(side="left")
    zoom_box = ttk.Combobox(bar, values=list(ZOOMS), width=10, state="readonly",
                            font=("Segoe UI", 10))
    zoom_box.set(ZOOM_FIT)
    zoom_box.pack(side="left", padx=6)

    body = tk.Frame(root)
    body.pack(side="top", fill="both", expand=True, padx=14, pady=(6, 74))
    book = ttk.Notebook(body)
    book.pack(fill="both", expand=True)

    views = {}                                   # tab id -> SheetView (built when opened)
    frames = {}
    for ws in wb.worksheets:
        frame = tk.Frame(book)
        book.add(frame, text=ws.title)
        frames[str(frame)] = (frame, ws)

    def show_current(_event=None):
        key = book.select()
        if key not in views:
            frame, ws = frames[key]
            view = SheetView(frame, ws, ZOOMS[zoom_box.get()])
            view.pack(fill="both", expand=True)
            views[key] = view
        else:
            views[key].set_zoom(ZOOMS[zoom_box.get()])

    book.bind("<<NotebookTabChanged>>", show_current)
    zoom_box.bind("<<ComboboxSelected>>", show_current)
    root.after(50, show_current)

    _nav_buttons(root,
                 lambda: _switch_page(root, on_prev),
                 lambda: _switch_page(root, on_next))
    return root


def Interface_009(on_prev, on_next, get_data, logo_path=None,
                  page_size=PREVIEW_PAGE_SIZE):
    return OutputPreview(on_prev, on_next, get_data, logo_path, page_size)
