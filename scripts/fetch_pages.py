"""Download the page images of Woo's Chinese Merry Tales (1909) that this
edition uses.

Source: Internet Archive item cu31924023401411 (Cornell University Library copy).
The list of pages is read from data/CMT/pages.csv. A page that is already on
disk is skipped, so the script can be run again safely.

Usage:
    python scripts/fetch_pages.py
"""

import csv
import http.client
import time
import urllib.request
from pathlib import Path

IA_ITEM = "cu31924023401411"
URL = "https://archive.org/download/{item}/page/n{leaf}.jpg"
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "CMT"
MANIFEST = DATA_DIR / "pages.csv"
TRIES = 4


def read_manifest(path=MANIFEST):
    """Return the rows of pages.csv as a list of dictionaries."""
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def page_url(leaf, item=IA_ITEM):
    """Return the Internet Archive URL of one scanned leaf."""
    return URL.format(item=item, leaf=leaf)


def fetch(url, target):
    """Download url to target. Fail if the answer is not a JPEG."""
    request = urllib.request.Request(url, headers={"User-Agent": "research-script/1.0"})
    for attempt in range(1, TRIES + 1):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = response.read()
            break
        except (OSError, http.client.HTTPException) as error:
            if attempt == TRIES:
                raise
            print(f"retry  {target.name} ({error.__class__.__name__})")
            time.sleep(5)
    if not data.startswith(b"\xff\xd8"):
        raise ValueError(f"{url} did not return a JPEG image")
    target.write_bytes(data)
    return len(data)


def main():
    for row in read_manifest():
        target = DATA_DIR / row["file"]
        if target.exists():
            print(f"skip   {row['file']} (already there)")
            continue
        size = fetch(page_url(row["ia_leaf"]), target)
        print(f"saved  {row['file']}  p.{row['printed_page']}  {size // 1024} KB")
        time.sleep(1)  # be polite to the server


if __name__ == "__main__":
    main()
