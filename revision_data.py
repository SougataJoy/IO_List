#   revision_data.py

"""Revision data. No GUI code in here."""
import re

DESCRIPTION_OPTIONS = ["FOR APPROVAL", "AS BUILD"]
# Revision Information:
TABLE_REV_INFO = {
    "Rev. No. :" : "R0",
    "Date :" : "",
    "Description :" : "",
    "Prepared By :" : "SP",
    "Approved By :" : "SR",
    "Checked By :" : "PKR",
    }

# Same index in every list = same revision, oldest first.
REV_DATA = {label: [] for label in TABLE_REV_INFO}

def revision_count():
    return len(REV_DATA["Rev. No. :"])

def add_revision(values):
    """values = {'Rev. No. :': 'R3', 'Date :': ..., ...}"""
    for label in REV_DATA:
        REV_DATA[label].append(values.get(label, ""))

def delete_revision(index):
    for lst in REV_DATA.values():
        del lst[index]

def clear_revisions():
    for lst in REV_DATA.values():
        lst.clear()

def set_revisions(rows):
    """For your future 'load existing IO List' feature: rows = list of dicts, oldest first."""
    clear_revisions()
    for row in rows:
        add_revision(row)

def revision_rows_newest_first():
    return [[REV_DATA[label][i] for label in REV_DATA]
            for i in reversed(range(revision_count()))]

def next_rev_no(last):
    """'R3' -> 'R4'. Returns '' if the pattern is not letters+digits."""
    m = re.match(r"^(\D*)(\d+)$", last or "")
    return f"{m.group(1)}{int(m.group(2)) + 1}" if m else ""
