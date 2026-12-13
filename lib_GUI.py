# lib_GUI.py

""" Reusable Library for GUI """

import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry

DEFAULT_FONT = ("Segoe UI", 10)
TITLE_FONT = ("Segoe UI", 12, "bold")

# Settings shared by several pages
PAGE_SIZE = "760x600"
MAX_PAGES = 10
MIN_NODE = 0
MAX_NODE = 32
MIN_SLOT = 1
MAX_SLOT = 12
MAX_CLUSTERS = 7
DEFAULT_NODE = "1"



# ----------------------------------------------------------------------------
# Internal helper
# ----------------------------------------------------------------------------
def _place(widget, pack=None, grid=None, place=None, 
           place_widget=True):
    """Place a widget using pack / grid / place (default: pack with pady=5)."""
    if not place_widget:
        return widget
    if grid is not None:
        widget.grid(**grid)
    elif place is not None:
        widget.place(**place)
    else:
        widget.pack(**(pack if pack is not None else {"pady": 5}))
    return widget

#----------------------------------------------------------
# Page
#----------------------------------------------------------
def _page(title, geometry="400x300", 
          resizable_width=False, resizable_height=False):
    root = tk.Tk()
    root.title(title)

    # 1. Extract width and height from the geometry string 

    width, height = map(int, geometry.lower().split("x"))

    # 2. Query monitor dimensions
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    # 3. Calculate center coordinates
    x = int((screen_width - width) / 2)
    y = int((screen_height - height) / 2)

    # 4. Set geometry with calculated offsets
    root.geometry(f"{width}x{height}+{x}+{y}")
    root.resizable(resizable_width, resizable_height)

    return root

#----------------------------------------------------------
# Labels
#----------------------------------------------------------
def _label(parent, text="", font=DEFAULT_FONT, anchor="w", 
           textvariable=None,
           pack=None, grid=None, place=None, place_widget=True,
             **kw):
    w = ttk.Label(parent, text=text, font=font, anchor=anchor,
                  textvariable=textvariable, **kw)
    return _place(w, pack, grid, place, place_widget)


# ----------------------------------------------------------
# Placeholder behaviour for Entry boxes
# ----------------------------------------------------------
def _add_placeholder(entry, placeholder, placeholder_color="grey",
                     normal_color="black"):
    """
    Shows 'placeholder' inside the Entry:
      - box not selected + empty  -> placeholder is shown (grey)
      - box selected              -> placeholder is cleared, ready to type
      - box left while still empty-> placeholder is shown again
    """
    entry._placeholder = placeholder
    entry._showing_placeholder = True

    # Show placeholder at start
    entry.delete(0, tk.END)
    entry.insert(0, placeholder)
    entry.config(fg=placeholder_color)

    def on_focus_in(event):
        # Box selected: clear it only if it is showing the placeholder
        if entry._showing_placeholder:
            entry.delete(0, tk.END)
            entry.config(fg=normal_color)
            entry._showing_placeholder = False

    def on_focus_out(event):
        # Box left: if nothing was written, bring the placeholder back
        if not entry.get().strip():
            entry.delete(0, tk.END)
            entry.insert(0, placeholder)
            entry.config(fg=placeholder_color)
            entry._showing_placeholder = True

    entry.bind("<FocusIn>", on_focus_in)
    entry.bind("<FocusOut>", on_focus_out)
    return entry


def _get_entry_value(entry):
    """Returns the real text typed by the user ('' if only placeholder is showing)."""
    if getattr(entry, "_showing_placeholder", False):
        return ""
    return entry.get()

def _set_entry_value(entry, value, normal_color="black"):
    """Puts a saved value into a placeholder Entry. Empty value keeps the placeholder."""
    if not value:
        return
    entry.delete(0, tk.END)
    entry.insert(0, value)
    entry.config(fg=normal_color)
    entry._showing_placeholder = False

# ----------------------------------------------------------
# JC NO entry:  ppp xxzz - abc   (e.g. PEI 2526 - 123)
# ----------------------------------------------------------
class JCNoEntry(tk.Frame):
    def __init__(self, parent, prefixes=("PEI", "PEW"), font=DEFAULT_FONT,
                 len_xx=2, len_zz=2, len_abc=3):
        super().__init__(parent)
        self._lens = (len_xx, len_zz, len_abc)

        self.prefix = ttk.Combobox(self, values=prefixes, width=5,
                                   state="readonly", font=font)
        self.prefix.current(0)
        self.prefix.pack(side="left")

        self.xx = self._digit_box(len_xx, font)
        self.xx.pack(side="left", padx=(8, 2))

        self.zz = self._digit_box(len_zz, font)
        self.zz.pack(side="left", padx=(2, 0))

        tk.Label(self, text=" - ", font=font).pack(side="left")

        self.abc = self._digit_box(len_abc, font)
        self.abc.pack(side="left")

    def _digit_box(self, max_len, font):
        """Entry that accepts digits only, up to max_len characters."""
        def check(proposed):
            return proposed == "" or (proposed.isascii() and proposed.isdigit()
                                      and len(proposed) <= max_len)
        vcmd = (self.register(check), "%P")
        box = tk.Entry(self, width=max_len + 2, font=font, justify="center",
                       validate="key", validatecommand=vcmd)
        _add_placeholder(box, "0" * max_len)      # <<< CHANGE 1: shows 00 / 00 / 000
        return box

    def is_valid(self):
        """True only when all three numeric parts are completely filled."""
        return True

    def get(self):
        """Returns e.g. 'PEI 2526 - 123'."""
        xx  = _get_entry_value(self.xx).zfill(self._lens[0])
        zz  = _get_entry_value(self.zz).zfill(self._lens[1])
        abc = _get_entry_value(self.abc).zfill(self._lens[2])
        return f"{self.prefix.get()} {xx}{zz} - {abc}"

    def _fill(self, box, value):
        """All-zero or empty means 'nothing typed', so the grey placeholder stays."""
        if value.strip("0"):
            _set_entry_value(box, value)

    def set(self, text):
        """Restores from text like 'PEW 2526 - 123'."""
        try:
            prefix, rest = text.split(" ", 1)
            left, abc = rest.split(" - ")
        except ValueError:
            return
        self.prefix.set(prefix)
        self._fill(self.xx, left[:self._lens[0]])
        self._fill(self.zz, left[self._lens[0]:])
        self._fill(self.abc, abc)

# ----------------------------------------------------------
# <prev / next> buttons: same position on every page
# ----------------------------------------------------------
def _nav_buttons(root, on_prev=None, on_next=None):
    """<prev at bottom-left, next> at bottom-right. Pass None to hide one."""

# inside _nav_buttons, replace only the inner make() function
    def make(text, cmd):
        return _button(root, text, cmd, "gray", fg="black", width=8, pady=4)
    if on_prev:
        make("<prev", on_prev).place(relx=0.0, rely=1.0, x=30, y=-25, anchor="sw")
    if on_next:
        make("next>", on_next).place(relx=1.0, rely=1.0, x=-30, y=-25, anchor="se")

# ----------------------------------------------------------
# Read / restore the value of any widget used on the pages
# ----------------------------------------------------------
def _read_widget(w):
    """Real value of a widget ('' if only the placeholder is showing)."""
    if isinstance(w, (JCNoEntry, DateEntry, ttk.Combobox)):
        return w.get()
    return _get_entry_value(w)


def _restore_widget(w, value):
    """Puts a previously saved value back into a widget."""
    if not value:
        return
    if isinstance(w, (JCNoEntry, ttk.Combobox)):
        w.set(value)
    elif isinstance(w, DateEntry):
        w.set_date(value)
    else:
        _set_entry_value(w, value)

# ----------------------------------------------------------
# Number boxes (node and slot numbers)
# ----------------------------------------------------------
def _digits_ok(proposed, max_len, min_value=None, max_value=None,
               leading_zero=True):
    """Key validation: digits only, limited length and (optional) value range."""
    if proposed == "":
        return True                                # allow clearing while typing
    if not (proposed.isascii() and proposed.isdigit() and len(proposed) <= max_len):
        return False
    if not leading_zero and proposed.startswith("0"):
        return False
    if min_value is not None and int(proposed) < min_value:
        return False
    return max_value is None or int(proposed) <= max_value


def _default_when_empty(box, default=DEFAULT_NODE):
    """An empty box goes back to 'default' when it is left."""
    def on_leave(_event):
        if not box.get().strip():
            box.insert(0, default)
    box.bind("<FocusOut>", on_leave, add="+")


def _range_ok(start, end):
    """True if either box is empty, or Ending >= Starting."""
    sv, ev = start.get(), end.get()
    return sv == "" or ev == "" or int(ev) >= int(sv)


def _mark_range(start, end):
    """Ending box turns light red while the range is wrong."""
    end.config(bg="white" if _range_ok(start, end) else "#ffb3b3")


def _link_range(start, end):
    """Re-checks the range whenever either box is edited or left."""
    for box in (start, end):
        for event in ("<KeyRelease>", "<FocusOut>"):
            box.bind(event, lambda ev: _mark_range(start, end), add="+")
    _mark_range(start, end)

# ----------------------------------------------------------
# Buttons and page switching
# ----------------------------------------------------------
def _green_button(parent, text, command):
    return _button(parent, text, command, "green", padx=12, pady=6)

def _switch_page(root, open_page):
    """Closes the current window, then opens the next one."""
    root.destroy()
    open_page()

# ----------------------------------------------------------
# Common page-building functions
# ----------------------------------------------------------
def _button(parent, text, command, color,
            fg="white", font=("Times New Roman", 12, "bold"), **options):
    """Colored button (not placed: call .pack(), .grid() or .place())."""
    return tk.Button(parent, text=text, command=command,
                     bg=color, fg=fg,
                     activebackground=color, activeforeground=fg,
                     font=font, **options)


def _title_container(root, title, columns=1):
    """Creates the page frame with its title in row 0. Returns the frame."""
    container = tk.Frame(root)
    container.pack(side="top", pady=(20, 0))
    tk.Label(container, text=title, font=TITLE_FONT
             ).grid(row=0, column=0, columnspan=columns, sticky="ew", pady=10)
    return container


def _form_row(parent, row, text, widget,
              label_padx=(20, 5), widget_padx=(5, 20)):
    """Label in column 0, input widget in column 1."""
    tk.Label(parent, text=text, font=DEFAULT_FONT, anchor="w"
             ).grid(row=row, column=0, sticky="w", padx=label_padx, pady=3)
    widget.grid(row=row, column=1, sticky="w", padx=widget_padx, pady=3)
    return widget


def _labeled_box(parent, text, widget, row=None, column=0,
                 label_padx=0, box_padx=(3, 12)):
    """Label followed by a box. Give 'row' to use grid; otherwise pack is used."""
    label = tk.Label(parent, text=text, font=DEFAULT_FONT, anchor="w")
    if row is None:
        label.pack(side="left", padx=label_padx)
        widget.pack(side="left", padx=box_padx)
    else:
        label.grid(row=row, column=column, sticky="w", padx=label_padx, pady=3)
        widget.grid(row=row, column=column + 1, padx=box_padx, pady=3)
    return widget


def _number_box(parent, value, minimum, maximum, width, leading_zero=True):
    """Entry that accepts only whole numbers from minimum to maximum."""
    def check(proposed):
        return _digits_ok(proposed, len(str(maximum)), minimum, maximum,
                          leading_zero)

    text = str(value)
    if not (text.isascii() and text.isdigit()):
        text = DEFAULT_NODE
    number = int(text)
    limited = min(max(number, minimum), maximum)
    if limited != number or not leading_zero:
        text = str(limited)

    box = tk.Entry(parent, font=DEFAULT_FONT, width=width, justify="center",
                   validate="key",
                   validatecommand=(parent.register(check), "%P"))
    box.insert(0, text)
    _default_when_empty(box)
    return box


def _readonly_box(parent, value, width):
    """Centered box that the user cannot edit."""
    box = tk.Entry(parent, font=DEFAULT_FONT, width=width, justify="center",
                   readonlybackground="white")
    box.insert(0, str(value))
    box.config(state="readonly")
    return box


def _check_ranges(items, field):
    """items = [(start_box, end_box, name), ...]; field = 'Node' or 'Slot'.
    Warns about the first wrong range. Returns True if all are correct."""
    for start, end, name in items:
        if not _range_ok(start, end):
            _mark_range(start, end)
            messagebox.showwarning(
                f"{field} range",
                f"{name}: Ending {field} must be greater than or equal to "
                f"Starting {field}.")
            end.focus_set()
            return False
    return True



def _place_window(win, width, height, bottom_reserve=80):
    """Sizes a window and puts it at horizontal centre, top of the screen.
    The size is reduced if the screen is smaller than width x height
    (bottom_reserve leaves room for the taskbar)."""
    screen_w = win.winfo_screenwidth()
    screen_h = win.winfo_screenheight()
    w = min(width, screen_w - 20)
    h = min(height, screen_h - bottom_reserve)
    x = (screen_w - w) // 2
    win.geometry(f"{w}x{h}+{x}+0")
    return w, h


def _page(title, geometry="400x300",
          resizable_width=False, resizable_height=False):
    root = tk.Tk()
    root.title(title)
    width, height = map(int, geometry.lower().split("x"))
    _place_window(root, width, height)
    root.resizable(resizable_width, resizable_height)
    return root


