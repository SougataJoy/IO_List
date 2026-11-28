# io_cards.py

""" Reads the IO card catalogue (IO_Cards_Store.json). No GUI code in here. """
import json
import os

CARDS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "IO_Cards_Store.json")

with open(CARDS_PATH, encoding="utf-8") as _f:
    CARDS = json.load(_f)


def io_types():
    """['AC800M', 'AC500']  -> first dropdown."""
    return list(CARDS)


def comm_card(io_type):
    """'CI840' for AC800M, 'CI522' for AC500."""
    return CARDS[io_type]["comm_card"]


def card_names(io_type):
    """['CI840', 'AI810', ...]  -> card dropdown for that IO type."""
    return list(CARDS[io_type]["cards"])


def option_names(io_type, card):
    """['AI-Uni', 'AI-2W', ...]  -> option dropdown for that card."""
    return [o["option"] for o in CARDS[io_type]["cards"][card]]


def get_option(io_type, card, option):
    """Full dict: {'option', 'channels', 'type', optional 'groups'}."""
    for o in CARDS[io_type]["cards"][card]:
        if o["option"] == option:
            return o
    raise KeyError((io_type, card, option))


def channel_types(io_type, card, option):
    """One signal type per channel, e.g. ['AI']*8.
    CI522 gives ['DI']*8 + ['DO']*8 + ['DC']*8 (DC = user picks DI or DO)."""
    o = get_option(io_type, card, option)
    if "groups" in o:
        return [g["type"] for g in o["groups"] for _ in range(g["count"])]
    return [o["type"]] * o["channels"]


def dc_choices(io_type, card, option):
    """['DI', 'DO'] if the option has selectable (DC) channels, else []."""
    o = get_option(io_type, card, option)
    for g in o.get("groups", []):
        if "choices" in g:
            return g["choices"]
    return []
