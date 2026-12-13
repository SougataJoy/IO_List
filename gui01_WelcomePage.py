#   gui01_WelcomePage.py

from lib_GUI import _page, _green_button, _switch_page, _title_container
from gui01a.gui01a01_CardsDataCheck import show_cards_data_check


def welcome_page(on_create):
    """Welcome page. on_create runs after 'Create New Document' is clicked."""
    root = _page("Welcome", "460x460", False, False)

    container = _title_container(root, "Welcome to the IO List Preparation Tool")

    _green_button(container, "Create New Document",
                  lambda: _switch_page(root, on_create)
                  ).grid(row=1, column=0, pady=20)

    # read-only: only shows what is inside the IO_Cards_Data folder
    def open_check():
        # the check page closes back to a new welcome page
        show_cards_data_check(
            lambda: welcome_page(on_create).mainloop()).mainloop()

    _green_button(container, "Check IO Cards Data",
                  lambda: _switch_page(root, open_check)
                  ).grid(row=2, column=0, pady=20)

    return root

def Interface_001(on_create):
    return welcome_page(on_create)
