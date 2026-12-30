"""Measure how good the Internet Archive's OCR is on the tales of this edition.

For each of the seven tales the script compares

  ground truth: my corrected transcription, data/transcription/taleNN_en.txt
  OCR:          the lines of the same tale in data/CMT/ocr/, as listed in
                data/transcription/ocr_lines.csv

and reports the character error rate (CER) and the word error rate (WER):

  CER = edit distance between the two texts / length of the ground truth

How the figures are made (as in the course, week 6):
  - both texts are normalised to Unicode NFC, and every run of spaces and
    line ends becomes one space;
  - strict: nothing else is changed;
  - relaxed: lower case, and punctuation is left out. Strict and relaxed
    figures cannot be compared with each other;
  - the figure for all tales together is the total distance divided by the
    total length, not the mean of the seven rates.

The OCR engine does not read Chinese. Every Chinese character that Woo prints
is therefore an error; the script says how many there are.

The script prints a table and the most frequent confusions, and writes the
table to data/ocr_error_rates.csv.

Usage:
    python scripts/error_rates.py
"""

import csv
import difflib
import unicodedata
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
TRUTH_DIR = DATA / "transcription"
OCR_DIR = DATA / "CMT" / "ocr"
LINES = TRUTH_DIR / "ocr_lines.csv"
RESULTS = DATA / "ocr_error_rates.csv"


def distance(a, b):
    """Return the edit distance (Levenshtein) between two sequences.

    The number of insertions, deletions and substitutions that turn a into b.
    Works on strings (characters) and on lists (words).
    """
    previous = list(range(len(b) + 1))
    for i, item_a in enumerate(a, start=1):
        current = [i]
        for j, item_b in enumerate(b, start=1):
            current.append(min(previous[j] + 1,                        # deletion
                               current[j - 1] + 1,                     # insertion
                               previous[j - 1] + (item_a != item_b)))  # substitution
        previous = current
    return previous[-1]


def strict(text):
    """NFC, and every run of white space becomes one space."""
    return " ".join(unicodedata.normalize("NFC", text).split())


def relaxed(text):
    """As strict, and also lower case and without punctuation."""
    kept = "".join(c for c in strict(text).lower()
                   if not unicodedata.category(c).startswith("P"))
    return " ".join(kept.split())


def is_chinese(character):
    """True for a Chinese character (CJK Unified Ideographs)."""
    return "\u4e00" <= character <= "\u9fff"


def read_ocr(path=LINES):
    """Return a dictionary: tale number -> the OCR text of that tale."""
    texts = {}
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            lines = (OCR_DIR / row["ocr_file"]).read_text(encoding="utf-8").splitlines()
            part = lines[int(row["first_line"]) - 1:int(row["last_line"])]
            texts.setdefault(int(row["tale"]), []).extend(part)
    return {tale: "\n".join(lines) for tale, lines in texts.items()}


def read_truth(tale):
    """Return the corrected transcription of one tale."""
    return (TRUTH_DIR / f"tale{tale:02d}_en.txt").read_text(encoding="utf-8")


def measure(truth, ocr):
    """Return the distances and lengths of one pair of texts, as a dictionary."""
    result = {"chinese": sum(is_chinese(c) for c in truth)}
    for label, clean in (("strict", strict), ("relaxed", relaxed)):
        t, o = clean(truth), clean(ocr)
        result[f"chars_{label}"] = len(t)
        result[f"char_distance_{label}"] = distance(t, o)
        result[f"words_{label}"] = len(t.split())
        result[f"word_distance_{label}"] = distance(t.split(), o.split())
    return result


def confusions(truth, ocr):
    """Count what the OCR wrote in the place of what: ('m', 'rn') -> 3."""
    t, o = strict(truth), strict(ocr)
    counts = Counter()
    matcher = difflib.SequenceMatcher(None, t, o, autojunk=False)
    for kind, t1, t2, o1, o2 in matcher.get_opcodes():
        if kind != "equal":
            counts[(t[t1:t2], o[o1:o2])] += 1
    return counts


def rate(part, whole):
    """Return part / whole as a percentage with one decimal: '3.2%'."""
    return f"{part / whole:.1%}"


def main():
    ocr = read_ocr()
    rows = []
    total = Counter()
    all_confusions = Counter()
    for tale in sorted(ocr):
        truth = read_truth(tale)
        result = measure(truth, ocr[tale])
        total.update(result)
        all_confusions.update(confusions(truth, ocr[tale]))
        rows.append((str(tale), result))
    rows.append(("all", dict(total)))

    header = ["tale", "characters", "chinese_characters", "cer_strict", "cer_relaxed",
              "words", "wer_strict", "wer_relaxed"]
    table = []
    for label, r in rows:
        table.append([label, r["chars_strict"], r["chinese"],
                      rate(r["char_distance_strict"], r["chars_strict"]),
                      rate(r["char_distance_relaxed"], r["chars_relaxed"]),
                      r["words_strict"],
                      rate(r["word_distance_strict"], r["words_strict"]),
                      rate(r["word_distance_relaxed"], r["words_relaxed"])])

    with open(RESULTS, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(table)

    print("Ground truth: data/transcription/taleNN_en.txt. OCR: Internet Archive.")
    print("  ".join(f"{h:>12}" for h in header))
    for line in table:
        print("  ".join(f"{str(cell):>12}" for cell in line))
    print(f"\nThe row 'all' is total distance / total length. Written to {RESULTS.name}.")

    print("\nMost frequent confusions (strict): ground truth -> OCR, times")
    for (right, wrong), times in all_confusions.most_common(25):
        print(f"  {right!r:>14} -> {wrong!r:<14} {times}")


if __name__ == "__main__":
    main()
