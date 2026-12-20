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

def current_data():
    """Everything entered so far: revisions, cover page, IO lists, card setting."""
    data = create_document_data(REV_DATA, SAVED_DATA["doc"],
                                TABLE_PRIMARY_INFO, PAGES_DATA)
    data["card_setting"] = SAVED_DATA["card_setting"]
    return data


def save_to_file(path=JSON_PATH):
    """Writes the revision lists, cover-page data and pages to a JSON file."""
    save_json(path, current_data())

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

# Page order:
#   01 Welcome -> 02 Cover Page Revision -> 03 Slave Card Setting
#   -> 04 Primary Input -> 05 Document Details -> 06 Node Details (one per
#   IO list) -> 07 IO Card Selection (one per IO list) -> 08 Channel Input
#   (one per IO list) -> 08A Progress -> 09 Output Preview -> 10 Download Final Excel

def Interface_02():     # Cover Page Revision Page
    from gui02_CoverPageRevision import Interface_002
    return Interface_002(on_prev=lambda: Interface_01().mainloop(),
                         on_next=lambda: Interface_03().mainloop(),
                         page_size=PAGE_SIZE)


def Interface_03():     # Slave Card Setting Page
    from gui03_SlaveCardSetting import Interface_003
    return Interface_003(
        on_prev=lambda: Interface_02().mainloop(),
        on_next=go_to_interface_04,
        saved_data=SAVED_DATA["card_setting"],
        page_size=PAGE_SIZE
    )


def go_to_interface_04():
    ''' Callback to close Interface_03 and launch Interface_04.
    Saves data to JSON file. '''
    save_to_file()
    Interface_04().mainloop()


def Interface_04():     # Primary Input Page
    from gui04_PrimaryInput import Interface_004
    return Interface_004(
        on_prev=lambda: Interface_03().mainloop(),
        on_next=go_to_interface_05,
        primary_info=TABLE_PRIMARY_INFO,
        saved_data=SAVED_DATA,
        page_size=PAGE_SIZE
    )


def go_to_interface_05():
    ''' Callback to close Interface_04 and launch Interface_05.
    Saves data to JSON file. '''
    save_to_file()
    Interface_05().mainloop()


def Interface_05():     # Document Details Page
    from gui05_DocumentDetails import Interface_005
    return Interface_005(
        on_prev=lambda: Interface_04().mainloop(),
        on_next=go_to_interface_06,
        pages_data=PAGES_DATA,
        page_size=PAGE_SIZE
    )


def go_to_interface_06():
    ''' Callback to close Interface_05 and launch Interface_06.
    Saves data to JSON file. '''
    save_to_file()
    Interface_06().mainloop()


def Interface_06(panel_index=0):    # Node Details Page
    from gui06_NodeDetails import Interface_006
    return Interface_006(
        panel_index=panel_index,
        on_prev=lambda: Interface_05().mainloop(),
        on_next=go_to_interface_07,
        pages_data=PAGES_DATA,
        on_save=save_to_file,
        page_size=PAGE_SIZE,
        category=SAVED_DATA["card_setting"].get("IO Card Category", "")
    )


def go_to_interface_07():
    ''' Callback to close Interface_06 and launch Interface_07.
    Saves data to JSON file. '''
    save_to_file()
    Interface_07().mainloop()


def Interface_07(panel_index=0):    # IO Card Selection Page (card + option of every slot)
    from gui07_IOCardSelection import Interface_007
    return Interface_007(
        panel_index=panel_index,
        on_prev=lambda: Interface_06(len(PAGES_DATA) - 1).mainloop(),
        on_next=go_to_interface_08,
        pages_data=PAGES_DATA,
        on_save=save_to_file,
        category=SAVED_DATA["card_setting"].get("IO Card Category", ""),
        page_size=PAGE_SIZE
    )


def go_to_interface_08():
    ''' Callback to close Interface_07 and launch Interface_08.
    Saves data to JSON file. '''
    save_to_file()
    Interface_08().mainloop()


def Interface_08(panel_index=0):    # Channel Input Page (tags, descriptions, range, unit)
    from gui08_ChannelInput import Interface_008
    return Interface_008(
        panel_index=panel_index,
        on_prev=lambda: Interface_07(len(PAGES_DATA) - 1).mainloop(),
        on_next=go_to_interface_08a,
        pages_data=PAGES_DATA,
        on_save=save_to_file,
        page_size=PAGE_SIZE
    )


def go_to_interface_08a():
    ''' Callback to close Interface_08 and launch Interface_08A.
    Saves data to JSON file. '''
    save_to_file()
    Interface_08A().mainloop()


def Interface_08A():        # Progress Page (builds the output, checks for changes)
    from gui08A_ProgressPage import Interface_008A
    return Interface_008A(
        on_prev=lambda: Interface_08(len(PAGES_DATA) - 1).mainloop(),
        on_next=go_to_interface_09,
        get_data=current_data,
        logo_path=LOGO_PATH
    )


def go_to_interface_09():
    ''' Callback to close Interface_08 and launch Interface_09.
    Saves data to JSON file. '''
    save_to_file()
    Interface_09().mainloop()


def Interface_09():         # Output Preview Page (the Excel output, as it will be saved)
    from gui09_OutputPreview import Interface_009
    return Interface_009(
        on_prev=lambda: Interface_08(len(PAGES_DATA) - 1).mainloop(),
        on_next=go_to_interface_10,
        get_data=current_data,
        logo_path=LOGO_PATH
    )


def go_to_interface_10():
    ''' Callback to close Interface_09 and launch Interface_10.
    Saves data to JSON file. '''
    save_to_file()
    Interface_10().mainloop()


def Interface_10():         # Download Final Excel Page
    from gui10_DownloadFinalExcel import Interface_010
    return Interface_010(
        on_prev=lambda: Interface_09().mainloop(),
        on_save=save_to_file,
        logo_path=LOGO_PATH,
        page_size=PAGE_SIZE
    )


def run():
    Interface_01().mainloop()

if __name__ == "__main__":
    run()
