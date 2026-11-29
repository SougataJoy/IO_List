
#   gui06_DownloadFinalExcel.py


import tkinter as tk
from tkinter import filedialog, messagebox

from excel_export import EXCEL_DIR, generate_excel
from json_export import JSON_PATH, ensure_folder, json_exists
from lib_GUI import (_page, _nav_buttons, _green_button, _switch_page,
                     PAGE_SIZE)


def DownloadFinalExcel(on_prev, on_save, logo_path=None, page_size=PAGE_SIZE):
    """Download the final Excel file.
    on_prev runs after this window closes; on_save re-creates the JSON file."""
    root = _page("DownloadFinalExcel", page_size, False, False)

    # Callback to close Interface_06 and launch Interface_05
    def open_interface_05():
        _switch_page(root, on_prev)


    def on_generate():
        try:
            ensure_folder(EXCEL_DIR)
        except OSError as e:
            messagebox.showerror("Excel", f"Could not create the folder:\n{e}")
            return
        path = filedialog.asksaveasfilename(
            initialdir=EXCEL_DIR,                      # dialog opens here
            parent=root, title="Save Excel file", defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")], initialfile="IO_List.xlsx")
        if not path:
            return                                     # user cancelled
        try:
            if not json_exists(JSON_PATH):
                on_save()
            generate_excel(JSON_PATH, path, logo_path)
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
    _green_button(container, "Generate Excel", on_generate
                  ).grid(row=1, column=0, pady=20)

    _nav_buttons(root, open_interface_05, None)
    return root

def Interface_006(on_prev, on_save, logo_path=None, page_size=PAGE_SIZE):
    return DownloadFinalExcel(on_prev, on_save, logo_path, page_size)
