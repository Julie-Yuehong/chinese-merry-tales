"""Save the Internet Archive's OCR text of the pages this edition uses.

The Internet Archive item cu31924023401411 comes with OCR text in DjVu XML,
one <OBJECT> for each scanned leaf. This script takes the leaves listed in
data/CMT/pages.csv and writes the OCR of each one, unchanged, to
data/CMT/ocr/CMT_pNNN.txt (one printed line per line of text).

These files are the uncorrected OCR. They are kept as they are, so that the
corrected transcription can be compared with them (character and word error
rate). Do not edit them by hand.

Usage:
    python scripts/fetch_ocr.py
"""

import csv
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

IA_ITEM = "cu31924023401411"
URL = "https://archive.org/download/{item}/{item}_djvu.xml"
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "CMT"
MANIFEST = DATA_DIR / "pages.csv"
OCR_DIR = DATA_DIR / "ocr"
TRIES = 4


def read_manifest(path=MANIFEST):
    """Return the rows of pages.csv as a list of dictionaries."""
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def download_xml(item=IA_ITEM):
    """Download the DjVu XML of the item and return it as bytes."""
    request = urllib.request.Request(
        URL.format(item=item), headers={"User-Agent": "research-script/1.0"}
    )
    for attempt in range(1, TRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                return response.read()
        except (OSError, urllib.error.HTTPError) as error:
            # The Internet Archive sometimes answers with a server error;
            # waiting a little and asking again is usually enough.
            if attempt == TRIES:
                raise
            print(f"attempt {attempt} failed ({error}); trying again")
            time.sleep(5 * attempt)


def leaf_number(page_object):
    """Return the leaf number of one <OBJECT>, read from its file name.

    The file name looks like cu31924023401411_0016.djvu, where 0016 is the
    leaf number that the Internet Archive also uses in its page addresses.
    """
    for param in page_object.iter("PARAM"):
        if param.get("name") == "PAGE":
            return int(param.get("value").rsplit("_", 1)[1].split(".")[0])
    raise ValueError("OBJECT without a PAGE parameter")


def page_lines(page_object):
    """Return the OCR text of one <OBJECT> as a list of lines."""
    lines = []
    for line in page_object.iter("LINE"):
        words = [word.text for word in line.iter("WORD") if word.text]
        lines.append(" ".join(words))
    return lines


def ocr_by_leaf(xml_bytes):
    """Return a dictionary: leaf number -> list of OCR lines."""
    root = ET.fromstring(xml_bytes)
    return {leaf_number(obj): page_lines(obj) for obj in root.iter("OBJECT")}


def main():
    pages = ocr_by_leaf(download_xml())
    OCR_DIR.mkdir(exist_ok=True)
    for row in read_manifest():
        lines = pages[int(row["ia_leaf"])]
        target = OCR_DIR / (Path(row["file"]).stem + ".txt")
        target.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"{target.name}: {len(lines)} lines")


if __name__ == "__main__":
    main()
