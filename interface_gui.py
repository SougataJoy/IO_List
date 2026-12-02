# interface_gui.py

""" Program for GUI """
import os

from json_export import (BASE_DIR, JSON_PATH,
                         create_document_data, save_json)
from lib_GUI import PAGE_SIZE
from revision_data import REV_DATA, clear_revisions

PAGES_DATA = []
LOGO_PATH = os.path.join(BASE_DIR, "logo.png")
SAVED_DATA = {"doc": {}, "card_setting": {}}

def save_to_file(path=JSON_PATH):
    """Writes the revision lists, cover-page data and pages to a JSON file."""
    data = create_document_data(REV_DATA, SAVED_DATA["doc"],
                                TABLE_PRIMARY_INFO, PAGES_DATA)
    data["card_setting"] = SAVED_DATA["card_setting"]
    save_json(path, data)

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
    SAVED_DATA["card_setting"].clear()
    PAGES_DATA.clear()
    Interface_02().mainloop()

def Interface_01():     # Welcome Page
    from gui01_WelcomePage import Interface_001
    return Interface_001(start_new_document)

def Interface_02():     # New Project Page
    from gui02_NewProj import Interface_002
    return Interface_002(on_prev=lambda: Interface_01().mainloop(),
                         on_next=lambda: Interface_03().mainloop(),
                         page_size=PAGE_SIZE)


def Interface_03():     # Primary Input Page
    from gui03_PrimaryInput import Interface_003
    return Interface_003(
        on_prev=lambda: Interface_02().mainloop(),

        on_next=go_to_interface_04,

        primary_info=TABLE_PRIMARY_INFO,

        saved_data=SAVED_DATA,

        page_size=PAGE_SIZE
    )


def go_to_interface_04():
    ''' Callback to close Interface_03 and launch Interface_04. 
    Saves data to JSON file. '''
    save_to_file()
    Interface_04().mainloop()


def Interface_04():     # Document Details Page
    from gui04_DocumentDetails import Interface_004
    return Interface_004(
        on_prev=lambda: Interface_03().mainloop(),
        on_next=go_to_interface_05,
        pages_data=PAGES_DATA,
        page_size=PAGE_SIZE
    )


def go_to_interface_05():
    ''' Callback to close Interface_04 and launch Interface_05.
    Saves data to JSON file. '''
    save_to_file()
    Interface_05().mainloop()


def Interface_05(panel_index=0):    # Node Details Page
    from gui05_NodeDetails import Interface_005
    return Interface_005(
        panel_index=panel_index,
        on_prev=lambda: Interface_04().mainloop(),
        on_next=go_to_interface_06,
        pages_data=PAGES_DATA,
        on_save=save_to_file,
        page_size=PAGE_SIZE
    )


def go_to_interface_06():
    ''' Callback to close Interface_05 and launch Interface_06.
    Saves data to JSON file. '''
    save_to_file()
    Interface_06().mainloop()


def Interface_06():         # Slave Card Setting Page
    from gui06_SlaveCardSetting import Interface_006
    return Interface_006(
        on_prev=lambda: Interface_05(len(PAGES_DATA) - 1).mainloop(),  # last panel
        on_next=go_to_interface_08,
        saved_data=SAVED_DATA["card_setting"],
        page_size=PAGE_SIZE
    )


def go_to_interface_08():
    ''' Callback to close Interface_06 and launch Interface_08.
    Saves data to JSON file. '''
    save_to_file()
    Interface_08().mainloop()


def Interface_08():         # Download Final Excel Page
    from gui08_DownloadFinalExcel import Interface_008
    return Interface_008(
        on_prev=lambda: Interface_06().mainloop(),
        on_save=save_to_file,
        logo_path=LOGO_PATH,
        page_size=PAGE_SIZE
    )


def run():
    Interface_01().mainloop()

if __name__ == "__main__":
    run()
