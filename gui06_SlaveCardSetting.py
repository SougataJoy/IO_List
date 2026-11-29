
#   gui06_SlaveCardSetting.py

import tkinter as tk
from tkinter import ttk, messagebox

from lib_GUI import (_page, _nav_buttons, _switch_page, _digits_ok,
                     _default_when_empty, _range_ok, _link_range, PAGE_SIZE,
                     MIN_SLOT, MAX_SLOT, MAX_CLUSTERS, DEFAULT_NODE)


def SlaveCardSetting(panel_index, on_prev, on_next, pages_data, on_save,
                     page_size=PAGE_SIZE):
    '''Just want to know if the user wants to fix the IOs'''
    
    

def Interface_006(panel_index, on_prev, on_next, pages_data, on_save,
                  page_size=PAGE_SIZE):
    return SlaveCardSetting(panel_index, on_prev, on_next, pages_data, on_save,
                       page_size)
