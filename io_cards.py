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


def cards_for_category(category):
    """All cards the user may pick for a category ('800 Series IO',
    '500 Series IO' or 'Mix' / '' = both), without repeats."""
    series = [category] if category in SELECTION_FILES else list(SELECTION_FILES)
    cards = []
    for name in series:
        for comm in comm_cards(name):
            for card in card_names(name, comm):
                if card not in cards:
                    cards.append(card)
    return cards


def signal_type(card):
    """'AI', 'AO', 'DI' or 'DO'. Other names in the card file (RTD, TC, mV ...)
    are analogue inputs; a name starting with D is digital."""
    raw = str(card_details(card)["Signal Type"]).strip().upper()
    if raw in ("AI", "AO", "DI", "DO"):
        return raw
    if raw.startswith("D"):
        return "DO" if raw.endswith("O") else "DI"
    if raw.startswith("A") and raw.endswith("O"):
        return "AO"
    return "AI"


# ----------------------------------------------------------------------------
# Check only (never writes): used by the "Check IO Cards Data" window
# ----------------------------------------------------------------------------
REQUIRED_KEYS = ("Card", "Series", "Signal Type", "No. of Channels",
                 "Connection Options")


def _read(path):
    """(data, '') or (None, reason)."""
    try:
        return load_json(path), ""
    except FileNotFoundError:
        return None, "Missing"
    except ValueError as e:                      # includes bad JSON
        return None, f"Invalid JSON: {e}"
    except OSError as e:
        return None, f"Cannot read: {e}"


def check_cards_data():
    """Reads the whole IO_Cards_Data folder and returns
    {'files': [...], 'selections': [...], 'cards': [...], 'issues': [...],
     'problems': int}
    where every item is a tuple of display strings (one table row)."""
    files, selections, cards = [], [], []
    problems = 0
    referenced = {}                              # card -> series
    seen = set()

    def add_file(rel, status):
        nonlocal problems
        seen.add(rel)
        path = os.path.join(CARDS_DIR, rel)
        size = f"{os.path.getsize(path)} B" if os.path.exists(path) else "-"
        folder, name = os.path.split(rel)
        files.append((folder or "IO_Cards_Data", name, size, status))
        if status != "OK":
            problems += 1

    # --- primary + selection files
    primary, why = _read(os.path.join(CARDS_DIR, "Primary_Selection.json"))
    add_file("Primary_Selection.json", "OK" if primary is not None else why)
    primary = primary if isinstance(primary, dict) else {}

    for series, sel_name in SELECTION_FILES.items():
        sel, why = _read(os.path.join(CARDS_DIR, sel_name))
        add_file(sel_name, "OK" if sel is not None else why)
        sel = sel if isinstance(sel, dict) else {}
        if series not in primary:
            problems += 1
            selections.append((series, "-", "-", "Series not in Primary_Selection.json"))
        for comm in primary.get(series, []):
            if comm not in sel:
                problems += 1
                selections.append((series, comm, "-", "Not in " + sel_name))
                continue
            for card in sel[comm]:
                referenced.setdefault(card, series)
            selections.append((series, comm, ", ".join(sel[comm]), "OK"))

    # --- card detail files
    details_dir = os.path.join(CARDS_DIR, "Card_Details")
    for card in sorted(referenced):
        rel = os.path.join("Card_Details", f"{card}.json")
        d, why = _read(os.path.join(CARDS_DIR, rel))
        status = "OK" if d is not None else why
        if d is not None:
            if not isinstance(d, dict):
                status = "Not a card file"
            else:
                miss = [k for k in REQUIRED_KEYS if k not in d]
                if miss:
                    status = "Missing key: " + ", ".join(miss)
                elif d["Card"] != card:
                    status = f"Card name inside file is '{d['Card']}'"
        add_file(rel, status)
        if isinstance(d, dict) and status == "OK":
            cards.append((d["Card"], referenced[card], d["Signal Type"],
                          str(d["No. of Channels"]),
                          ", ".join(d["Connection Options"]),
                          "Yes" if d.get("Options Confirmed") else "No",
                          d.get("Notes", ""), "OK"))
        else:
            cards.append((card, referenced[card], "-", "-", "-", "-", "",
                          status))

    # --- files in the folder that nothing refers to
    if os.path.isdir(CARDS_DIR):
        for folder, _dirs, names in os.walk(CARDS_DIR):
            if "__pycache__" in folder:
                continue
            for n in sorted(names):
                rel = os.path.relpath(os.path.join(folder, n), CARDS_DIR)
                if rel not in seen:
                    add_file(rel, "Not used by any selection file")
    else:
        problems += 1
        files.insert(0, ("-", "IO_Cards_Data", "-", "Folder not found"))
    if os.path.isdir(details_dir) is False and os.path.isdir(CARDS_DIR):
        problems += 1
        files.append(("IO_Cards_Data", "Card_Details", "-", "Folder not found"))

    issues = [f"{folder}\\{name}: {status}" for folder, name, _size, status
              in files if status != "OK"]
    return {"files": files, "selections": selections, "cards": cards,
            "issues": issues, "problems": problems}
