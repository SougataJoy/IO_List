#   excel_export.py

"""Everything about the Excel file: create, reopen, save. No GUI code in here."""
import os
from datetime import date

from openpyxl import Workbook, load_workbook
from openpyxl.utils import column_index_from_string
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.properties import PageSetupProperties

from json_export import BASE_DIR, ensure_folder, load_json, delete_json
from io_cards import signal_type
from io_layouts import KINDS, signal_rows
from sample_layout import COVER, IO_SHEET, SIGNAL, STYLES

EXCEL_DIR = os.path.join(BASE_DIR, "Excel_Files")     # folder for Excel files

SHEET_NAME = "CoverPage"

THIN = Side(style="thin")

# (key in the JSON, header shown in Excel), in the order of the Sample1 sheet
REV_COLUMNS = [
    ("Rev. No. :",    "REV. NO."),
    ("Date :",        "DATE"),
    ("Description :", "DESCRIPTION"),
    ("Prepared By :", "PREPARED BY"),
    ("Checked By :",  "CHECKED BY"),
    ("Approved By :", "APPROVED BY"),
]
# cover page revision table: first column of each field and its last column
REV_SPANS = [("C", "C"), ("D", "E"), ("F", "I"), ("J", "L"), ("M", "O"), ("P", "R")]
REV_FIRST_HEADER_ROW = 34          # header row when there are up to 4 revisions
REV_ROW_HEIGHT, REV_HEADER_HEIGHT = 21.0, 21.75


def _short_name(label):
    """'VENDOR :    M/s.' -> 'VENDOR'"""
    return label.split(":")[0].strip().rstrip(".")


# ---------------------------------------------------------------- styles
def _style(cell, style_no):
    """Applies one entry of sample_layout.STYLES to a cell."""
    name, size, bold, fill, borders, horizontal, vertical, wrap = STYLES[style_no]
    cell.font = Font(name=name, size=size, bold=bold)
    if fill:
        cell.fill = PatternFill("solid", fgColor=fill.lstrip("#"))
    cell.border = Border(left=THIN if "L" in borders else None,
                         right=THIN if "R" in borders else None,
                         top=THIN if "T" in borders else None,
                         bottom=THIN if "B" in borders else None)
    cell.alignment = Alignment(horizontal=horizontal, vertical=vertical,
                               wrap_text=wrap or None)


def _write_layout(ws, layout, values=None, skip_rows=(), row_shift=None):
    """Copies widths, heights, merged cells, styles and texts of a layout
    (taken from Sample1.xlsx). values = {'A1': 'text'} replaces the texts."""
    values = values or {}
    for col, width in layout["widths"].items():
        ws.column_dimensions[col].width = width
    for row, height in layout["heights"].items():
        if row not in skip_rows:
            ws.row_dimensions[row].height = height
    for rng in layout["merges"]:
        ws.merge_cells(rng)
    for coord, (text, style_no) in layout["cells"].items():
        cell = ws[coord]
        if cell.row in skip_rows:
            continue
        _style(cell, style_no)
        value = values.get(coord, text)
        if value is not None:
            cell.value = value


# ---------------------------------------------------------------- create
def _cover_page(ws, rev, doc, logo_path):
    ws.sheet_view.showGridLines = False
    n = len(rev.get("Rev. No. :", []))
    header_row = max(REV_FIRST_HEADER_ROW, 18 + n)
    shift = header_row - REV_FIRST_HEADER_ROW

    # ---- cover-page table (rows 6 to 16, like Sample1) --------------------
    values = {}
    row = 6
    for label, value in doc.items():
        if label == "Rev. No. :":      # shown at the right of the first row
            continue
        name = _short_name(label)
        if name == "VENDOR" and not str(value).upper().startswith("M/S"):
            value = "M/s. " + str(value)
        values[f"C{row}"] = name
        values[f"I{row}"] = value
        row += 1
    values["P6"] = doc.get("Rev. No. :", "")

    # rows 1-29 as in Sample1; the revision block (30-34) is drawn below
    top = {"cells": {k: v for k, v in COVER["cells"].items() if int(k[1:]) < 30},
           "merges": [m for m in COVER["merges"] if int(m.split(":")[0][1:]) < 30],
           "widths": COVER["widths"], "heights": COVER["heights"]}
    _write_layout(ws, top, values)

    # ---- frame: right line and bottom line move down with the table -------
    frame_right = COVER["cells"]["S29"][1]
    for r in range(30, header_row + 2):
        _style(ws.cell(r, 19), frame_right)
    for coord, (text, style_no) in COVER["cells"].items():
        if int(coord[1:]) == 36:
            _style(ws[f"{coord[0]}{36 + shift}"], style_no)
    ws.row_dimensions[36 + shift].height = COVER["heights"][36]
    ws.row_dimensions[1].height = COVER["heights"][1]

    # ---- revision table at the bottom: newest on top, header below --------
    data_style = {col: COVER["cells"][f"{col}30"][1] for col in "CDEFGHIJKLMNOPQR"
                  if f"{col}30" in COVER["cells"]}
    head_style = {col: COVER["cells"][f"{col}34"][1] for col in data_style}

    def draw_row(r, texts, styles, height):
        ws.row_dimensions[r].height = height
        for col, st in styles.items():
            _style(ws[f"{col}{r}"], st)
        for (first, last), text in zip(REV_SPANS, texts):
            ws[f"{first}{r}"] = text
            if first != last:
                ws.merge_cells(f"{first}{r}:{last}{r}")

    draw_row(header_row, [t for _, t in REV_COLUMNS], head_style, REV_HEADER_HEIGHT)
    for k, i in enumerate(reversed(range(n))):       # newest revision first
        draw_row(header_row - n + k, [rev[key][i] for key, _ in REV_COLUMNS],
                 data_style, REV_ROW_HEIGHT)

    # ---- logo (optional) ------------------------------------------------
    if logo_path and os.path.exists(logo_path):
        try:
            from openpyxl.drawing.image import Image
            img = Image(logo_path)
            ratio = 50 / img.height
            img.width, img.height = int(img.width * ratio), 50
            ws.add_image(img, "B2")
        except Exception:
            pass                       # Pillow missing or bad image: skip the logo

    ws.print_area = f"B2:S{header_row + 2}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)


def sheet_title(name, number, used):
    """'GS;CPU_Pnl1' -> 'IO List;GS;CPU_Pnl1' (valid, unique, max 31 letters)."""
    clean = "".join("_" if ch in '[]:*?/\\' else ch for ch in (name or "").strip())
    title = f"IO List;{clean or number}"[:31]
    base, k = title, 2
    while title.lower() in used:
        title = f"{base[:28]}_{k}"
        k += 1
    used.add(title.lower())
    return title


def _node_line(panel_name, node):
    """'LIOP1 for GS, CPU PNL1;' + 'N02' -> 'LIOP1 for GS, CPU PNL1; N02'."""
    panel_name = panel_name.strip()
    return f"{panel_name} {node}" if panel_name.endswith(";") else f"{panel_name}; {node}"


def _title_line(ws, r, text, style_no, height):
    """The orange line over the signals of one node (merged A:U)."""
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=21)
    for c in range(1, 22):
        _style(ws.cell(r, c), style_no)
    ws.cell(r, 1, text)
    ws.row_dimensions[r].height = height


def _channel_block(ws, r, kind, rows):
    """Writes the rows of one channel (styles of Sample1) and returns the next row."""
    count, merged = KINDS[kind]
    template = SIGNAL[kind]
    for i, values in enumerate(rows):
        height, styles = template[i]
        ws.row_dimensions[r + i].height = height
        for col, style_no in styles.items():
            _style(ws[f"{col}{r + i}"], style_no)
        for col, value in values.items():
            if value not in (None, ""):
                ws[f"{col}{r + i}"] = value
    for col in merged:
        ws.merge_cells(f"{col}{r}:{col}{r + count - 1}")
    return r + count


def _io_sheet(ws, doc, page, number, tick=None):
    """One IO List sheet: the 6 header rows of Sample1, then one title line
    for every node, then the signal rows of every slot (see io_layouts.py)"""
    name = page.get("IO List", "") or f"IO List {number}"
    values = {"A1": doc.get("CLIENT :", ""),
              "A2": f"IO List; {doc.get('PROJECT NAME :', '')}; {name}",
              "A3": doc.get("PO REFERENCE :", ""),
              "L3": doc.get("JC NO :", "")}
    _write_layout(ws, IO_SHEET, values)

    row_no, node_style, node_height = IO_SHEET["node_row"]
    nodes = page.get("Nodes") or []
    r = row_no
    if not nodes:                                   # no nodes entered yet
        _title_line(ws, r, "NO IO CARDS UNDER THIS CONTROLLER", node_style, node_height)
    serial = 1
    for n in nodes:
        if tick:
            tick()                                  # progress: one node started
        panel = n.get("Panel Name") or name
        _title_line(ws, r, _node_line(panel, n["Node"]), node_style, node_height)
        r += 1
        for slot in n.get("Slots", []):
            channels = signal_rows(n["Node"], slot["Slot"], slot["Card"],
                                   signal_type(slot["Card"]), slot["Option"],
                                   slot["Channels"], serial, panel)
            serial += len(channels)
            for kind, rows in channels:
                r = _channel_block(ws, r, kind, rows)

    ws.sheet_view.zoomScale = IO_SHEET["sheet_zoom"]
    ws.print_title_rows = "2:6"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)


def create_workbook(data, logo_path=None, progress=None):
    """Builds the workbook of Sample1.xlsx from
    data = {'rev': ..., 'doc': ..., 'pages': [...]}:
    a CoverPage sheet and one 'IO List;<name>' sheet for every IO list."""
    # progress(step, done, total): step is "cover" or "sheets" (see gui08A)
    note = progress or (lambda *a: None)
    rev, doc = data["rev"], data["doc"]
    wb = Workbook()
    ws = wb.active
    ws.title = SHEET_NAME
    note("cover", 0, 1)
    _cover_page(ws, rev, doc, logo_path)
    note("cover", 1, 1)
    pages = data.get("pages", [])
    total = max(1, sum(max(1, len(p.get("Nodes") or [])) for p in pages))
    done = [0]

    def tick():
        done[0] += 1
        note("sheets", done[0], total)

    note("sheets", 0, total)
    used = {SHEET_NAME.lower()}
    for number, page in enumerate(data.get("pages", []), start=1):
        title = sheet_title(page.get("IO List", ""), number, used)
        _io_sheet(wb.create_sheet(title), doc, page, number, tick)
    note("sheets", total, total)
    return wb


# ---------------------------------------------------------------- save
def save_workbook(wb, xlsx_path):
    """Raises PermissionError if that file is open in Excel/WPS."""
    ensure_folder(os.path.dirname(os.path.abspath(xlsx_path)))
    wb.save(xlsx_path)


# ---------------------------------------------------------------- reopen
def open_workbook(xlsx_path):
    """Opens an existing Excel file (to read or edit it)."""
    return load_workbook(xlsx_path)


def _text(value):
    """Cell value as text (a date retyped in Excel becomes dd.mm.yyyy)."""
    if value is None:
        return ""
    if isinstance(value, date):
        return value.strftime("%d.%m.%Y")
    return str(value).strip()


def read_excel(xlsx_path, primary_info):
    """Reads a cover page made by this tool back into
    {'rev': {label: [oldest ... newest]}, 'doc': {label: value}}.
    primary_info = the cover-page table (TABLE_PRIMARY_INFO)."""
    wb = open_workbook(xlsx_path)
    if SHEET_NAME not in wb.sheetnames:
        raise ValueError(f"No '{SHEET_NAME}' sheet in this file.")
    ws = wb[SHEET_NAME]

    header_row = next((r for r in range(1, ws.max_row + 1)
                       if _text(ws.cell(r, 3).value) == REV_COLUMNS[0][1]), None)
    if header_row is None:
        raise ValueError("Revision table not found in this file.")

    # cover-page table: names in column C, values in column I
    labels = {_short_name(label): label for label in primary_info}
    doc = {}
    for r in range(6, header_row):
        name = _short_name(_text(ws.cell(r, 3).value))
        if name in labels:
            value = _text(ws.cell(r, 9).value)
            if name == "VENDOR" and value.upper().startswith("M/S."):
                value = value[4:].strip()
            doc[labels[name]] = value
    doc["Rev. No. :"] = _text(ws["P6"].value)

    # revision table: the oldest revision sits just above the header
    rev = {key: [] for key, _ in REV_COLUMNS}
    cols = [column_index_from_string(first) for first, _ in REV_SPANS]
    r = header_row - 1
    while r > 0 and _text(ws.cell(r, 3).value):
        for col, (key, _) in zip(cols, REV_COLUMNS):
            rev[key].append(_text(ws.cell(r, col).value))
        r -= 1

    return {"rev": rev, "doc": doc}


# ---------------------------------------------------------------- JSON -> Excel
def generate_excel(json_path, xlsx_path, logo_path=None):
    """Creates the Excel file, then deletes the JSON (only if the save worked)."""
    data = load_json(json_path)
    wb = create_workbook(data, logo_path)
    save_workbook(wb, xlsx_path)
    delete_json(json_path)    # reached only after a successful save
