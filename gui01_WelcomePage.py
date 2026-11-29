#   gui01_WelcomePage.py

from lib_GUI import _page, _green_button, _switch_page, _title_container


def welcome_page(on_create):
    """Welcome page. on_create runs after 'Create New Document' is clicked."""
    root = _page("Welcome", "460x460", False, False)

    container = _title_container(root, "Welcome to the IO List Preparation Tool")

    _green_button(container, "Create New Document",
                  lambda: _switch_page(root, on_create)
                  ).grid(row=1, column=0, pady=20)

    return root

def Interface_001(on_create):
    return welcome_page(on_create)
