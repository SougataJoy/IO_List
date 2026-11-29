# json_export.py

"""Everything about JSON files: create, reopen, save, delete. No GUI code in here."""
import json
import os

BASE_DIR  = os.path.dirname(os.path.abspath(__file__))
JSON_DIR  = os.path.join(BASE_DIR, "JSON_Files")      # folder for .json files
JSON_PATH = os.path.join(JSON_DIR, "document_data.json")


# ---------------------------------------------------------------- folders
def ensure_folder(folder):
    """Creates the folder if it does not exist yet, and returns it."""
    os.makedirs(folder, exist_ok=True)
    return folder


# ---------------------------------------------------------------- create
def create_document_data(rev_data, doc_values, primary_info, pages_data):
    """Builds the dictionary that is stored in the JSON file.
    Empty cover-page fields get their default from primary_info."""
    doc = {label: doc_values.get(label) or default
           for label, default in primary_info.items()}
    if rev_data["Rev. No. :"]:
        # the cover page REV. is always the latest revision
        doc["Rev. No. :"] = rev_data["Rev. No. :"][-1]
    return {"rev": rev_data, "doc": doc, "pages": pages_data}


# ---------------------------------------------------------------- save
def save_json(path, data):
    ensure_folder(os.path.dirname(os.path.abspath(path)))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------- reopen
def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- helpers
def json_exists(path):
    return os.path.exists(path)


def delete_json(path):
    os.remove(path)
