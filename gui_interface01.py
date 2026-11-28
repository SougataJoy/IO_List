#   gui_interface01.py

import tkinter as tk
from lib_GUI import _page, _label


def welcome_page(on_create):
    """Welcome page. on_create runs after 'Create New Document' is clicked."""
    root = _page("WelcomePage", "460x460", False, False)

    def create():
        root.destroy()
        on_create()

    _label(root, "Welcome to the IO List Preparation Tool",
           font=("Segoe UI", 12, "bold"), anchor="center",
           pack={"pady": 10})

    tk.Button(root, text="Create New Document",
              bg="green", fg="white",
              activebackground="green", activeforeground="white",
              font=("Times New Roman", 12, "bold"),
              padx=12, pady=6, command=create).pack(pady=20)

    return root

def Interface_001(on_create):
    return welcome_page(on_create)