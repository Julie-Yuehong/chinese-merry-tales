"""Build the reading pages of the edition from the TEI file.

Reads data/tei/chinese_merry_tales.xml and data/overview.csv and writes plain
HTML to edition/. The folder edition/ is emptied at every build: never edit
it by hand.

Pages written:
  index.html       Explore the Tales: three reading paths and the list of tales
  tNN.html         one page per tale, the three versions side by side
  compare.html     Compare the Tales: the judgements and the kinds of change
  collection.html  Collection Overview: all 101 tales of Woo's book

What the script does with the TEI:
  <div type="tale">          one page
  <div type="version">       one column; its @ana is the Level 1 judgement
  <seg> and <note type="original"> with @ana
                             a marked passage with its Level 2 code(s)
  @corresp                   links passages across the columns: pointing at
                             one of them lights up the others
  <note type="editorial">    the editor's note under the column
  <pb n="3"/>                the page image CMT_p003.jpg, under the English
  <lg>, <l>                  a poem and its lines
  <lb/>                      not shown as a line break; the text runs on

It also checks the TEI and prints a warning for every @ana that points to no
<category> and every @corresp, @source or @target that points to no xml:id.

Usage:
    python scripts/build_edition.py
"""

import csv
import html
import re
import shutil
from collections import Counter
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
TEI_FILE = ROOT / "data" / "tei" / "chinese_merry_tales.xml"
OVERVIEW = ROOT / "data" / "overview.csv"
IMAGES = ROOT / "data" / "CMT"
ASSETS = ROOT / "assets"
SITE = ROOT / "edition"

NS = {"tei": "http://www.tei-c.org/ns/1.0"}
XML = "{http://www.w3.org/XML/1998/namespace}"

# The heading of a column, chosen by the language of the version.
COLUMN_TITLES = {"lzh": "Literary Chinese", "cmn": "Mandarin", "en": "English"}
# What the Level 1 judgement of a column is compared with.
COMPARED_WITH = {
    "cmn": "compared with the literary Chinese parallel",
    "en": "compared with the Mandarin version",
}
STAGES = {"cmn": "Literary Chinese → Mandarin", "en": "Mandarin → English"}

# The reading paths of the edition: title, question, tales (as xml:id).
PATHS = [
    ("01 Lost in Translation", "What happens when Mandarin becomes English?",
     ["t04", "t55", "t18"]),
    ("02 Before Translation", "What had already changed before the tales reached English?",
     ["t70", "t50", "t03"]),
    ("03 What Survives?", "How can humour be preserved across languages?",
     ["t68", "t18", "t04"]),
]

# A tale in which the same characters can be read in two ways. Each reading
# names the passages (xml:id, in the Mandarin version) that it lights up.
READINGS = {
    "t68": [
        ("Read as three wishes", ["t68-cmn-1", "t68-cmn-2", "t68-cmn-3"]),
        ("Read as two predictions", ["t68-cmn-4"]),
    ],
}

MENU = [("../", "Home"), ("index.html", "Explore the Tales"),
        ("compare.html", "Compare the Tales"), ("collection.html", "Collection Overview")]


def name(element):
    """Return the tag of an element without its namespace: 'seg', 'lb', ..."""
    return etree.QName(element).localname


def pointers(element, attribute):
    """Return what an attribute points to: ana="#SUB #RET" -> ['SUB', 'RET']."""
    return [value.lstrip("#") for value in element.get(attribute, "").split()]


def squeeze(text):
    """Turn every run of spaces and line ends into one space."""
    return " ".join(text.split())


def clean(text, lang):
    """Tidy the white space of a piece of text from the TEI file.

    The TEI file is indented, so line ends and spaces inside the text mean
    nothing. In English a run of them becomes one space; in Chinese they are
    left out (the wide space that the Qing editions print is kept).
    """
    if lang == "en":
        return re.sub(r"\s+", " ", text)
    return re.sub(r"[ \t\r\n]+", "", text)


def short_lang(element):
    """Return 'lzh', 'cmn' or 'en' for a version."""
    return element.get(XML + "lang", "").split("-")[0]


# ---------------------------------------------------------------- checking


def check(tree):
    """Return a list of warnings about pointers that point to nothing."""
    ids = {el.get(XML + "id") for el in tree.iter() if el.get(XML + "id")}
    categories = {c.get(XML + "id") for c in tree.iterfind(".//tei:category", NS)}
    warnings = []
    for el in tree.iter():
        if not isinstance(el.tag, str):
            continue
        where = f"line {el.sourceline}, <{name(el)}>"
        for target in pointers(el, "ana"):
            if target not in categories:
                warnings.append(f"{where}: ana points to #{target}, which is not a category")
        for attribute in ("corresp", "source", "target"):
            for target in pointers(el, attribute):
                if target not in ids:
                    warnings.append(f"{where}: {attribute} points to #{target}, which does not exist")
    return warnings


# ------------------------------------------------------- linked passages


def groups_of(tale):
    """Give every linked passage of a tale the number of its group.

    Passages are linked by @corresp. English points to Mandarin, Mandarin to
    literary Chinese, so a group is the whole chain. Returns a dictionary:
    xml:id -> group number.
    """
    group = {}
    for el in tale.iter():
        if isinstance(el.tag, str) and el.get(XML + "id"):
            group[el.get(XML + "id")] = el.get(XML + "id")

    def find(key):
        while group[key] != key:
            key = group[key]
        return key

    for el in tale.iter():
        if not isinstance(el.tag, str):
            continue
        for target in pointers(el, "corresp"):
            if target in group and el.get(XML + "id"):
                group[find(el.get(XML + "id"))] = find(target)

    numbers = {}
    result = {}
    for key in group:
        root = find(key)
        numbers.setdefault(root, len(numbers) + 1)
        result[key] = numbers[root]
    return result


# ------------------------------------------------------------ TEI to HTML

BLOCKS = {"p": "p", "lg": "div", "l": "span"}


def convert(element, groups, lang):
    """Return the HTML of one TEI element and everything inside it."""
    tag = name(element)
    if tag in ("lb", "pb"):
        return ""
    if tag == "note" and element.get("type") == "editorial":
        return ""

    body = inner(element, groups, lang)
    classes = [f"tei-{tag}"]
    attributes = ""

    if tag == "note" and element.get("type") == "original":
        classes.append("original-note")
    codes = pointers(element, "ana")
    identifier = element.get(XML + "id")
    if tag in ("seg", "note") and (codes or element.get("corresp") or identifier):
        classes.append("passage")
        if identifier:
            attributes += f' id="{identifier}" data-group="{groups[identifier]}"'
        if codes:
            attributes += f' data-code="{" ".join(codes)}"'
            body += "".join(f'<sup class="code code-{c}">{c}</sup>' for c in codes)

    html_tag = BLOCKS.get(tag, "span")
    return f'<{html_tag} class="{" ".join(classes)}"{attributes}>{body}</{html_tag}>'


def inner(element, groups, lang):
    """Return the HTML of the text and the children of an element.

    A printed line ends at <lb/>. In English the next line is joined with a
    space; <lb break="no"/> means the line broke inside a word, so the hyphen
    of the printer is left out and nothing is put in its place. Chinese lines
    are joined without a space.
    """
    parts = [html.escape(clean(element.text or "", lang))]
    for child in element:
        is_lb = isinstance(child.tag, str) and name(child) == "lb"
        if is_lb:
            before = parts[-1].rstrip()
            if child.get("break") == "no":
                parts[-1] = before[:-1] if before.endswith("-") else before
            elif lang == "en":
                parts[-1] = before + " "
            else:
                parts[-1] = before
        elif isinstance(child.tag, str):
            parts.append(convert(child, groups, lang))
        tail = clean(child.tail or "", lang)
        parts.append(html.escape(tail.lstrip() if is_lb else tail))
    return "".join(parts)


def plain(element, lang):
    """Return the text of an element without notes, codes or markup."""
    text = element.text or ""
    for child in element:
        if isinstance(child.tag, str) and name(child) != "note":
            text += plain(child, lang)
        text += child.tail or ""
    return clean(text, lang).strip()


# -------------------------------------------------------------- the pages


def page(title, body):
    """Wrap the body of a page in the HTML that every page shares."""
    links = " ".join(f'<a href="{href}">{label}</a>' for href, label in MENU)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="edition.css">
</head>
<body>
<nav class="menu" aria-label="Edition">{links}</nav>
<main>
{body}
</main>
<script src="edition.js"></script>
</body>
</html>
"""


def judgement(version, labels):
    """Return the Level 1 judgement of a version as (key, label), or None."""
    keys = pointers(version, "ana")
    if not keys:
        return None
    return keys[0], labels.get(keys[0], keys[0])


def english_title(tale):
    """Return Woo's title of a tale, without his note in brackets."""
    for version in tale.iterfind("tei:div[@type='version']", NS):
        if short_lang(version) == "en":
            head = version.find("tei:head", NS)
            title = plain(head, "en") if head is not None else ""
            return re.sub(r"^Chapter [IVXLC]+\.\s*—\s*", "", title)
    return ""


def column(version, groups, labels, sources):
    """Return the HTML of one version of a tale: one column of the page."""
    lang = version.get(XML + "lang", "")
    short = short_lang(version)

    heading = ""
    text = ""
    for child in version:
        if not isinstance(child.tag, str):
            continue
        if name(child) == "head":
            heading = inner(child, groups, short)
        elif name(child) in ("p", "lg"):
            text += convert(child, groups, short)

    source = ""
    for key in pointers(version, "source"):
        if key in sources:
            source = f'<p class="source">{html.escape(sources[key])}</p>'

    level1 = '<p class="level1 baseline">Earlier parallel: the starting point of the comparison</p>'
    found = judgement(version, labels)
    if found:
        key, label = found
        level1 = (f'<p class="level1 {key}"><strong>{html.escape(label)}</strong> '
                  f'<span>Humour, {COMPARED_WITH.get(short, "")}</span></p>')

    notes = ""
    for note in version.iterfind("tei:note[@type='editorial']", NS):
        notes += f'<p class="editorial"><strong>Editor’s note.</strong> {inner(note, groups, "en")}</p>'

    facsimile = ""
    for pb in version.iterfind(".//tei:pb", NS):
        image = f"CMT_p{int(pb.get('n')):03d}.jpg"
        if (IMAGES / image).exists():
            facsimile += (f'<details class="facsimile"><summary>Page {pb.get("n")} of the 1909 book</summary>'
                          f'<img src="img/{image}" loading="lazy" '
                          f'alt="Page {pb.get("n")} of Woo, Chinese Merry Tales (1909)"></details>')

    return f"""<section class="version" lang="{lang}">
<h2>{COLUMN_TITLES.get(short, lang)}</h2>
{source}
{level1}
<p class="absent" hidden>No marked counterpart in this version</p>
<h3>{heading}</h3>
{text}
{facsimile}
{notes}
</section>"""


def readings(tale, groups):
    """Return the buttons for a tale that can be read in two ways, or ''."""
    choices = READINGS.get(tale.get(XML + "id"))
    if not choices:
        return ""
    by_id = {el.get(XML + "id"): el for el in tale.iter() if isinstance(el.tag, str)}
    buttons = ""
    for label, passages in choices:
        # the characters of this reading, with a bar wherever the reader pauses
        pieces = []
        for identifier in passages:
            pieces += [p for p in re.split("[。，、]", plain(by_id[identifier], "cmn")) if p]
        wanted = " ".join(str(groups[i]) for i in passages)
        buttons += (f'<button type="button" class="reading" data-groups="{wanted}" aria-pressed="false">'
                    f'{html.escape(label)}<span lang="cmn-Hant">{"｜".join(pieces)}</span></button>')
    return f'<div class="readings"><p>The same eleven characters, read in two ways:</p>{buttons}</div>'


def tale_page(tale, previous, following, labels, sources, legend):
    """Return the HTML page of one tale."""
    groups = groups_of(tale)
    columns = "".join(column(v, groups, labels, sources)
                      for v in tale.iterfind("tei:div[@type='version']", NS))
    around = '<nav class="around" aria-label="Other tales">'
    if previous is not None:
        around += f'<a href="{previous.get(XML + "id")}.html">← Tale {previous.get("n")}</a>'
    if following is not None:
        around += f'<a class="next" href="{following.get(XML + "id")}.html">Tale {following.get("n")} →</a>'
    around += "</nav>"
    title = f"Tale {tale.get('n')}. {english_title(tale)}"
    body = f"""<h1>{html.escape(title)}</h1>
<p class="legend">Marked passages: {legend}. Point at a marked passage to see the passages it corresponds to.</p>
{readings(tale, groups)}
<div class="versions">
{columns}
</div>
{around}"""
    return page(title, body)


def level1_cells(tale, labels):
    """Return the two table cells with the Level 1 judgements of a tale."""
    cells = {}
    for version in tale.iterfind("tei:div[@type='version']", NS):
        found = judgement(version, labels)
        if found:
            cells[short_lang(version)] = f'<td class="level1 {found[0]}">{html.escape(found[1])}</td>'
    return cells.get("cmn", "<td></td>") + cells.get("en", "<td></td>")


def tale_link(tale):
    """Return a link to the page of a tale, with its number and title."""
    return (f'<a href="{tale.get(XML + "id")}.html">{tale.get("n")}. '
            f'{html.escape(english_title(tale))}</a>')


def index_page(tales, title):
    """Explore the Tales: the reading paths and the list of tales."""
    by_id = {tale.get(XML + "id"): tale for tale in tales}
    paths = ""
    for heading, question, members in PATHS:
        items = "".join(f"<li>{tale_link(by_id[m])}</li>" for m in members if m in by_id)
        paths += (f'<section class="path"><h2>{html.escape(heading)}</h2>'
                  f'<p>{html.escape(question)}</p><ol>{items}</ol></section>')
    everything = "".join(f"<li>{tale_link(tale)}</li>" for tale in tales)
    body = f"""<h1>Explore the Tales</h1>
<p class="lead">Seven tales, each in three versions side by side. Choose a path or go straight to a tale.</p>
<div class="paths">{paths}</div>
<h2>All seven tales</h2>
<ul class="plain">{everything}</ul>"""
    return page(f"Explore the Tales · {title}", body)


def compare_page(tales, labels, level2, title):
    """Compare the Tales: the judgements, and the kinds of change per stage."""
    rows = "".join(f"<tr><td>{tale_link(tale)}</td>{level1_cells(tale, labels)}</tr>\n"
                   for tale in tales)

    counts = {stage: Counter() for stage in STAGES}
    for tale in tales:
        for version in tale.iterfind("tei:div[@type='version']", NS):
            stage = short_lang(version)
            if stage in counts:
                for el in version.iterdescendants():
                    if isinstance(el.tag, str):
                        counts[stage].update(pointers(el, "ana"))
    head = "".join(f'<th><span class="code">{code}</span><br><small>{html.escape(label)}</small></th>'
                   for code, label in level2)
    change_rows = "".join(
        f"<tr><th>{label}</th>" + "".join(f"<td>{counts[stage][code]}</td>" for code, _ in level2) + "</tr>\n"
        for stage, label in STAGES.items())

    body = f"""<h1>Compare the Tales</h1>
<h2>What happened to the humour</h2>
<table class="matrix">
<thead><tr><th>Tale</th>
<th>Mandarin version<br><small>compared with the literary Chinese parallel</small></th>
<th>English version<br><small>compared with the Mandarin version</small></th></tr></thead>
<tbody>
{rows}</tbody>
</table>
<h2>Which changes were marked</h2>
<p class="lead">Number of marked passages of each kind in the seven tales. A passage can carry more than one code.</p>
<table class="matrix numbers">
<thead><tr><th>Stage</th>{head}</tr></thead>
<tbody>
{change_rows}</tbody>
</table>"""
    return page(f"Compare the Tales · {title}", body)


def collection_page(tales, title):
    """Collection Overview: the 101 tales of Woo's book, from overview.csv."""
    edited = {int(tale.get(XML + "id")[1:]): tale.get(XML + "id") for tale in tales}
    with open(OVERVIEW, newline="", encoding="utf-8") as handle:
        entries = list(csv.DictReader(handle))
    rows = ""
    for entry in entries:
        number = int(entry["tale"])
        label = html.escape(entry["title_en"])
        if number in edited:
            label = f'<a href="{edited[number]}.html">{label}</a>'
        parallel = "；".join(p for p in (
            f'《笑林廣記》{entry["parallel_xiaolin_guangji"]}' if entry["parallel_xiaolin_guangji"] else "",
            f'《笑得好》{entry["parallel_xiaodehao_or_other"]}' if entry["parallel_xiaodehao_or_other"] else "",
        ) if p)
        rows += (f'<tr{" class=edited" if number in edited else ""}><td>{number}</td><td>{entry["printed_page"]}</td>'
                 f'<td>{label}</td><td lang="zh-Hant">{html.escape(entry["title_zh_woo"])}</td>'
                 f'<td>{html.escape(entry["in_vitale_1908"])}</td>'
                 f'<td lang="zh-Hant">{html.escape(parallel) or "not found"}</td>'
                 f'<td>{"checked" if entry["checked_by_editor"] == "yes" else ""}</td></tr>\n')
    found = sum(1 for e in entries if e["parallel_status"] == "found")
    body = f"""<h1>Collection Overview</h1>
<p class="lead">All {len(entries)} tales of Woo’s book. For {found} of them an earlier literary Chinese
parallel was found; this survey was made with the help of an AI assistant, and only the rows marked
“checked” were compared with the page images by the editor. “Found” means that the same joke occurs in
that collection, not that it was the source. The seven tales edited here are linked.</p>
<table class="matrix collection">
<thead><tr><th>Tale</th><th>Page</th><th>Woo’s title</th><th>Chinese title in Woo</th>
<th>In Vitale (1908)</th><th>Earlier parallel</th><th></th></tr></thead>
<tbody>
{rows}</tbody>
</table>"""
    return page(f"Collection Overview · {title}", body)


# ------------------------------------------------------------------ build


def build():
    tree = etree.parse(str(TEI_FILE))
    for warning in check(tree):
        print("WARNING", warning)

    labels = {c.get(XML + "id"): squeeze(c.findtext("tei:catDesc", namespaces=NS))
              for c in tree.iterfind(".//tei:category", NS)}
    sources = {p.get(XML + "id"): squeeze("".join(p.itertext()))
               for p in tree.iterfind(".//tei:sourceDesc/*", NS) if p.get(XML + "id")}
    title = squeeze(tree.findtext(".//tei:titleStmt/tei:title", namespaces=NS))

    # The Level 2 codes are the categories of the second <taxonomy>.
    level2 = [(c.get(XML + "id"), labels[c.get(XML + "id")])
              for c in tree.findall(".//tei:taxonomy", NS)[1].iterfind("tei:category", NS)]
    legend = ", ".join(f'<span class="code code-{code}">{code}</span> {html.escape(label)}'
                       for code, label in level2)

    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "img").mkdir(parents=True)
    for asset in ("edition.css", "edition.js"):
        shutil.copy(ASSETS / asset, SITE / asset)

    tales = tree.findall(".//tei:div[@type='tale']", NS)
    for position, tale in enumerate(tales):
        previous = tales[position - 1] if position > 0 else None
        following = tales[position + 1] if position + 1 < len(tales) else None
        target = SITE / f"{tale.get(XML + 'id')}.html"
        target.write_text(tale_page(tale, previous, following, labels, sources, legend), encoding="utf-8")
        for pb in tale.iterfind(".//tei:pb", NS):
            image = f"CMT_p{int(pb.get('n')):03d}.jpg"
            if (IMAGES / image).exists():
                shutil.copy(IMAGES / image, SITE / "img" / image)
        print("written", target.name)

    (SITE / "index.html").write_text(index_page(tales, title), encoding="utf-8")
    (SITE / "compare.html").write_text(compare_page(tales, labels, level2, title), encoding="utf-8")
    (SITE / "collection.html").write_text(collection_page(tales, title), encoding="utf-8")
    print("written index.html, compare.html, collection.html")


if __name__ == "__main__":
    build()
