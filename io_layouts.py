# io_layouts.py

"""How an IO card + connection option becomes the signal rows of the IO list
(patterns taken from Sample1.xlsx). No GUI code and no Excel code in here:
signal_rows() returns plain data that excel_export.py writes into the sheet.

Layouts known from Sample1:
  AI810;2W  3 rows per channel      AI810;4W  3 rows per channel
  AO810     2 rows per channel      DI818,64TB  2 rows per channel
  DO818 (RB)  2 rows + relay board  SV:DO818    2 rows + relay board + solenoid
Every other card/option uses the nearest of these (see layout_of())."""

# kind -> (rows per channel, columns merged over the rows of one channel)
KINDS = {
    "AI3": (3, "ABCDFGHIJKV"),
    "AO2": (2, "ABCDGHIJKV"),
    "DI2": (2, "ABCDEFGHIJKLV"),
    "DO2": (2, "ABCDEFGHIJKLPV"),
    "SV2": (2, "ABCDEFGHIJKLPV"),
}

DEFAULT_RANGE = {"AI": ("0", "100", "%"), "AO": ("0", "100", "%"),
                 "DI": ("0", "1", "BIN"), "DO": ("0", "1", "BIN")}

# options that are not in the card files but are offered for these cards
EXTRA_OPTIONS = {"DO818": ["SV"]}


def options_for(card, file_options):
    """Connection options shown for a card: the card file's, plus the extra ones."""
    return list(file_options) + [o for o in EXTRA_OPTIONS.get(card, [])
                                 if o not in file_options]


def layout_of(card, signal, option):
    """-> (kind, I/O TYPE text, signal type text, terminal-block prefix)"""
    if signal == "AI":
        if option == "2W":
            return "AI3", f"{card};2W", "AI(2 Wire)", "AI"
        if option == "4W":
            return "AI3", f"{card};4W", "AI(4 Wire)", "AI"
        return "AO2", f"{card};{option}", f"AI({option})", "AI"
    if signal == "AO":
        return "AO2", card, "AO", "AO"
    if signal == "DI":
        text = f"{card},64TB" if card == "DI818" else card
        return "DI2", (text if option == "NRB" else f"{text};{option}"), "DI", "DI"
    # DO
    if option == "SV":
        return "SV2", f"SV:{card}", "DO", "DO"
    return "DO2", (card if option == "RB" else f"{card};{option}"), "DO", "DO"


def _number(text):
    """'5' -> 5, '2.5' -> 2.5, anything else stays as typed."""
    try:
        value = float(str(text).replace(",", "."))
    except ValueError:
        return text
    return int(value) if value == int(value) else value


def _terminal(k, signal):
    """DI/DO terminal of channel k: D1 C1 B1 A1 D2 C2 ... (AI/AO: C<k>)."""
    return f"{'DCBA'[(k - 1) % 4]}{(k - 1) // 4 + 1}"


def signal_rows(node, slot, card, signal, option, channels, serial, panel):
    """The rows of one slot. channels = [{'Tag No.', 'Description', 'Low',
    'High', 'Unit', 'Remarks'}, ...]. Returns [(kind, [row, ...])] one entry
    per channel; every row is {'A': value, ...} keyed by Excel column letter."""
    nn = node[1:]                          # 'N02' -> '02'
    ss = f"{slot:02d}"
    kind, io_text, sig_text, tb = layout_of(card, signal, option)
    out = []
    for k, ch in enumerate(channels, start=1):
        kk = f"{k:02d}"
        prefix = f"{node}:{ss}"
        dflt = DEFAULT_RANGE[signal]
        first = {"A": serial + k - 1,
                 "B": f"{node}_{ss}_{signal}_{kk}",
                 "C": ch.get("Tag No.", ""), "D": ch.get("Description", ""),
                 "E": io_text, "F": sig_text,
                 "G": _number(ch.get("Low", dflt[0])), "H": _number(ch.get("High", dflt[1])),
                 "I": ch.get("Unit", dflt[2]),
                 "J": f"{node}_{ss}", "K": f"{card if option == 'SV' else io_text}_{ss}:{kk}",
                 "M": panel, "V": ch.get("Remarks", "")}
        if kind == "AI3" and option == "2W":
            first.update(L=f"C{k}", S=f"FD{nn}:24V DC(+)", T=f"{prefix}:{tb}TB:{2*k-1:02d}")
            r2 = {"E": io_text, "L": f"B{k}", "M": panel, "N": f"{prefix}:{kk}",
                  "S": f"{prefix}:{kk}", "T": f"{prefix}:{tb}TB:{2*k:02d}"}
            r3 = {"E": io_text, "L": f"A{k}", "M": panel, "N": f"FD{nn}:0VDC"}
            rows = [first, r2, r3]
        elif kind == "AI3":                  # 4W
            first.update(L=f"C{k}")
            r2 = {"E": io_text, "L": f"B{k}", "M": panel, "N": f"{prefix}:{2*k-1:02d}",
                  "S": f"{prefix}:{2*k-1:02d}", "T": f"{prefix}:{tb}TB:{2*k-1:02d}"}
            r3 = {"E": io_text, "L": f"A{k}", "M": panel, "N": f"{prefix}:{2*k:02d}",
                  "S": f"{prefix}:{2*k:02d}", "T": f"{prefix}:{tb}TB:{2*k:02d}"}
            rows = [first, r2, r3]
        elif kind == "AO2":                  # AO and other analogue options
            first.update(L=f"C{k}", N=f"{prefix}:{2*k-1:02d}", S=f"{prefix}:{2*k-1:02d}",
                         T=f"{prefix}:{tb}TB:{2*k-1:02d}")
            r2 = {"E": io_text, "F": sig_text, "L": f"A{k}", "M": panel,
                  "N": f"{prefix}:{2*k:02d}", "S": f"{prefix}:{2*k:02d}",
                  "T": f"{prefix}:{tb}TB:{2*k:02d}"}
            rows = [first, r2]
        elif kind == "DI2":
            first.update(L=_terminal(k, signal), S=f"FD{nn}:24VDC",
                         T=f"{prefix}:{tb}TB:{2*k-1:02d}")
            r2 = {"M": panel, "N": f"{prefix}:{kk}", "S": f"{prefix}:{kk}",
                  "T": f"{prefix}:{tb}TB:{2*k:02d}"}
            rows = [first, r2]
        else:                                # DO2 / SV2
            grp, j = (k - 1) // 8 + 1, (k - 1) % 8 + 1
            first.update(L=_terminal(k, signal), T=f"{prefix}:DOTB:{2*k-1:02d}")
            r2 = {"M": panel, "T": f"{prefix}:DOTB:{2*k:02d}"}
            if option == "NRB":
                first["S"] = f"{prefix}:{2*k-1:02d}"
                r2["S"] = f"{prefix}:{2*k:02d}"
            else:                            # relay board (RB) and solenoid (SV)
                first.update(N=f"{prefix}:DORB{grp}:{kk}", O=f"{j}+",
                             P=f"{prefix}:DORB{grp}:R{j}", Q=f"O{j}")
                r2.update(N="0VDC", O=f"{j}-", Q=f"P{j}")
                if option == "SV":
                    first.update(R=f"{prefix}:{kk}", S=f"{prefix}:{kk}")
                    r2.update(R="SV:24VDC", S="SV:0VDC")
                else:
                    first["S"] = f"{prefix}:{2*k-1:02d}"
                    r2["S"] = f"{prefix}:{2*k:02d}"
            rows = [first, r2]
        out.append((kind, rows))
    return out
