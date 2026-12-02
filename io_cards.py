# io_cards.py

""" Reads the IO card files in the 'IO_Cards_Data' folder. No GUI code in here. """
import os

from json_export import BASE_DIR, load_json

CARDS_DIR = os.path.join(BASE_DIR, "IO_Cards_Data")

# series name (as in Primary_Selection.json) -> its card selection file
SELECTION_FILES = {
    "800 Series IO": "Card_Selection_800_Series.json",
    "500 Series IO": "Card_Selection_500_Series.json",
}


def io_series():
    """['800 Series IO', '500 Series IO']  -> first dropdown."""
    return list(load_json(os.path.join(CARDS_DIR, "Primary_Selection.json")))


def comm_cards(series):
    """['CI840', 'CI801']  -> second dropdown."""
    return load_json(os.path.join(CARDS_DIR, "Primary_Selection.json"))[series]


def card_names(series, comm_card):
    """['AI810', 'AO810', ...]  -> card dropdown."""
    return load_json(os.path.join(CARDS_DIR, SELECTION_FILES[series]))[comm_card]


def card_details(card):
    """Full contents of Card_Details/<card>.json."""
    return load_json(os.path.join(CARDS_DIR, "Card_Details", f"{card}.json"))


def channel_count(card):
    return card_details(card)["No. of Channels"]


def connection_options(card):
    """['Uni', '2W', '4W']  -> option dropdown (first entry = default)."""
    return card_details(card)["Connection Options"]
