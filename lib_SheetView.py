# lib_SheetView.py

""" Shows an openpyxl worksheet on screen the way Excel draws it: column
widths, row heights, merged cells, fills, borders, fonts and alignment.
Only the part you can see is drawn, so large sheets stay fast.
Read-only: nothing is ever written to the worksheet. """

import bisect
import tkinter as tk
from datetime import date, datetime
from tkinter import font as tkfont
from tkinter import ttk

from openpyxl.utils import column_index_from_string


DEFAULT_COL_WIDTH = 8.43          # Excel default (characters)
DEFAULT_ROW_HEIGHT = 15.0         # Excel default (points)
GRID_COLOR = "#d9d9d9"
ZOOM_FIT = "Fit width"
ZOOM_PAGE = "Fit page"


def _col_px(chars):
    """Excel column width (characters) -> pixels at 100 %."""
    return int(chars * 7 + 5)


def _row_px(points):
    return points * 4 / 3


def _color(c):
    """openpyxl colour -> '#rrggbb' (None if it is not a plain colour)."""
    if c is None:
        return None
    if c.type == "rgb" and isinstance(c.rgb, str):
        return "#" + c.rgb[-6:]
    if c.type == "theme":
        return {0: "#FFFFFF", 1: "#000000"}.get(c.theme)
    return None


def _text_of(value):
    if value is None:
        return ""
    if isinstance(value, (datetime, date)):
        return value.strftime("%d.%m.%Y")
    if isinstance(value, float):
        return f"{value:g}"
    return str(value)


class SheetView(ttk.Frame):
    """Scrollable, zoomable picture of one worksheet."""

    def __init__(self, parent, ws, zoom=ZOOM_FIT):
        super().__init__(parent)
        self.ws = ws
        self._zoom = zoom
        self._scale = 1.0
        self._fonts = {}
        self._redraw_job = None
        self._load_geometry()
        self._build_offsets()

        self.canvas = tk.Canvas(self, bg="white", highlightthickness=0)
        self.vbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.hbar = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(
            yscrollcommand=lambda a, b: (self.vbar.set(a, b), self._schedule()),
            xscrollcommand=lambda a, b: (self.hbar.set(a, b), self._schedule()))
        self.vbar.pack(side="right", fill="y")
        self.hbar.pack(side="bottom", fill="x")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.canvas.bind("<Configure>", lambda ev: self._relayout())
        self.canvas.bind("<Enter>", self._wheel_on)
        self.canvas.bind("<Leave>", self._wheel_off)

    # ------------------------------------------------------------ geometry
    def _load_geometry(self):
        ws = self.ws
        self.n_rows = max(ws.max_row, 1) + 1
        self.n_cols = max(ws.max_column, 1) + 1

        col_chars = {}
        for letter, dim in ws.column_dimensions.items():
            first = dim.min or column_index_from_string(letter)   # new sheets: no min/max yet
            last = dim.max or first
            for idx in range(first, min(last, self.n_cols) + 1):
                col_chars[idx] = 0 if dim.hidden else (dim.width or DEFAULT_COL_WIDTH)
        self.col_w = [_col_px(col_chars.get(c, DEFAULT_COL_WIDTH))
                      if col_chars.get(c, 1) else 0
                      for c in range(1, self.n_cols + 1)]

        self.row_h = []
        for r in range(1, self.n_rows + 1):
            dim = ws.row_dimensions.get(r) if r in ws.row_dimensions else None
            if dim is not None and dim.hidden:
                self.row_h.append(0)
            else:
                self.row_h.append(_row_px((dim.height if dim is not None and dim.height
                                           else DEFAULT_ROW_HEIGHT)))

        self.merges = []                    # (r1, c1, r2, c2)
        self.merge_at = {}                  # top-left (r, c) -> merge
        self.covered = set()                # cells hidden under a merge
        for m in ws.merged_cells.ranges:
            box = (m.min_row, m.min_col, m.max_row, m.max_col)
            self.merges.append(box)
            self.merge_at[(box[0], box[1])] = box
            for r in range(box[0], box[2] + 1):
                for c in range(box[1], box[3] + 1):
                    if (r, c) != (box[0], box[1]):
                        self.covered.add((r, c))
        self.total_w100 = sum(self.col_w)
        self.total_h100 = sum(self.row_h)

    def _build_offsets(self):
        s = self._scale
        self.xs, self.ys = [0], [0]
        for w in self.col_w:
            self.xs.append(self.xs[-1] + w * s)
        for h in self.row_h:
            self.ys.append(self.ys[-1] + h * s)

    # --------------------------------------------------------------- zoom
    def set_zoom(self, zoom):
        """zoom = 'Fit width', 'Fit page' or a number such as 0.7."""
        self._zoom = zoom
        self._relayout()

    def _relayout(self):
        if self._zoom in (ZOOM_FIT, ZOOM_PAGE):
            fit = max(self.canvas.winfo_width() - 4, 100) / max(self.total_w100, 1)
            if self._zoom == ZOOM_PAGE:
                fit = min(fit, max(self.canvas.winfo_height() - 4, 100)
                          / max(self.total_h100, 1))
            self._scale = max(0.05, min(1.0, fit))
        else:
            self._scale = float(self._zoom)
        self._build_offsets()
        self.canvas.configure(scrollregion=(0, 0, self.xs[-1], self.ys[-1]))
        self._schedule()

    # ------------------------------------------------------------ mouse wheel
    def _wheel_on(self, _ev):
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(
            int(-e.delta / 120), "units"))
        self.canvas.bind_all("<Shift-MouseWheel>", lambda e: self.canvas.xview_scroll(
            int(-e.delta / 120), "units"))

    def _wheel_off(self, _ev):
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Shift-MouseWheel>")

    # ---------------------------------------------------------------- drawing
    def _schedule(self):
        if self._redraw_job is None:
            self._redraw_job = self.after_idle(self._draw)

    def _font(self, cell):
        f = cell.font
        key = (f.name, f.sz, bool(f.b), bool(f.i), round(self._scale, 3))
        if key not in self._fonts:
            size = -max(1, round((f.sz or 11) * 4 / 3 * self._scale))
            self._fonts[key] = tkfont.Font(
                family=f.name or "Calibri", size=size,
                weight="bold" if f.b else "normal",
                slant="italic" if f.i else "roman")
        return self._fonts[key]

    def _visible(self):
        c = self.canvas
        x0, y0 = c.canvasx(0), c.canvasy(0)
        x1, y1 = x0 + c.winfo_width(), y0 + c.winfo_height()
        r0 = max(bisect.bisect_right(self.ys, y0) - 1, 0) + 1
        r1 = min(bisect.bisect_right(self.ys, y1), self.n_rows)
        c0 = max(bisect.bisect_right(self.xs, x0) - 1, 0) + 1
        c1 = min(bisect.bisect_right(self.xs, x1), self.n_cols)
        return r0, r1, c0, c1

    def _box(self, r1, c1, r2, c2):
        return self.xs[c1 - 1], self.ys[r1 - 1], self.xs[c2], self.ys[r2]

    def _draw(self):
        self._redraw_job = None
        cv = self.canvas
        cv.delete("all")
        r0, r1, c0, c1 = self._visible()

        if self.ws.sheet_view.showGridLines is not False:       # Excel grid
            for r in range(r0, r1 + 1):
                cv.create_line(self.xs[c0 - 1], self.ys[r - 1], self.xs[c1], self.ys[r - 1],
                               fill=GRID_COLOR)
            for c in range(c0, c1 + 1):
                cv.create_line(self.xs[c - 1], self.ys[r0 - 1], self.xs[c - 1], self.ys[r1],
                               fill=GRID_COLOR)

        todo = []                                   # cells to paint: (r1, c1, r2, c2)
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if (r, c) in self.covered:
                    continue
                todo.append(self.merge_at.get((r, c), (r, c, r, c)))
        for m in self.merges:                        # merges that start off screen
            if (m[2] >= r0 and m[0] <= r1 and m[3] >= c0 and m[1] <= c1
                    and not (r0 <= m[0] <= r1 and c0 <= m[1] <= c1)):
                todo.append(m)

        cells = []
        for (a, b, c_, d) in todo:                   # pass 1: fills
            cell = self.ws.cell(a, b)
            x1, y1, x2, y2 = self._box(a, b, c_, d)
            fill = _color(cell.fill.fgColor) if cell.fill.fill_type == "solid" else None
            if fill:
                cv.create_rectangle(x1, y1, x2, y2, fill=fill, outline="")
            cells.append((cell, (a, b, c_, d), (x1, y1, x2, y2)))

        for cell, (a, b, c_, d), (x1, y1, x2, y2) in cells:      # pass 2: borders, text
            self._borders(cell, (a, b, c_, d), x1, y1, x2, y2)
            self._text(cell, x1, y1, x2, y2)

    def _borders(self, cell, box, x1, y1, x2, y2):
        r1, c1, r2, c2 = box
        left = self.ws.cell(r1, c1).border.left
        top = self.ws.cell(r1, c1).border.top
        right = self.ws.cell(r1, c2).border.right
        bottom = self.ws.cell(r2, c1).border.bottom
        for side, coords in ((left, (x1, y1, x1, y2)), (right, (x2, y1, x2, y2)),
                             (top, (x1, y1, x2, y1)), (bottom, (x1, y2, x2, y2))):
            if side is not None and side.style:
                self.canvas.create_line(*coords, fill="black",
                                        width=2 if side.style in ("medium", "thick") else 1)

    def _text(self, cell, x1, y1, x2, y2):
        text = _text_of(cell.value)
        if not text or x2 - x1 < 2 or y2 - y1 < 2:
            return
        al = cell.alignment
        h = al.horizontal or ("right" if isinstance(cell.value, (int, float)) else "left")
        v = al.vertical or "bottom"
        pad = 3
        x = {"left": x1 + pad, "right": x2 - pad}.get(h, (x1 + x2) / 2)
        y = {"top": y1 + 2, "bottom": y2 - 2}.get(v, (y1 + y2) / 2)
        anchor = {"top": "n", "bottom": "s"}.get(v, "") + {"left": "w", "right": "e"}.get(h, "")
        self.canvas.create_text(
            x, y, text=text, font=self._font(cell), anchor=anchor or "center",
            justify={"left": "left", "right": "right"}.get(h, "center"),
            fill=_color(cell.font.color) or "black",
            width=(x2 - x1 - 2 * pad) if al.wrap_text else 0)
