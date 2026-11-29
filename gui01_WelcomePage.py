#   gui01_WelcomePage.py

from lib_GUI import _page, _label, _green_button, _switch_page


def welcome_page(on_create):
    """Welcome page. on_create runs after 'Create New Document' is clicked."""
    root = _page("WelcomePage", "460x460", False, False)

    _label(root, "Welcome to the IO List Preparation Tool",
           font=("Segoe UI", 12, "bold"), anchor="center",
           pack={"pady": 10})

    _green_button(root, "Create New Document",
                  lambda: _switch_page(root, on_create)).pack(pady=20)

    return root

def Interface_001(on_create):
    return welcome_page(on_create)
