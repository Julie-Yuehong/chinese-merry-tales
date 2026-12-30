"""Build the reading pages of the edition from the TEI file.

Reads data/tei/chinese_merry_tales.xml and writes plain HTML to edition/:
one page per tale, with the three versions side by side, and an index page.
The folder edition/ is emptied at every build: never edit it by hand.

What the script does with the TEI:
  <div type="tale">          one page
  <div type="version">       one column; its @ana is the Level 1 judgement
  <seg> and <note type="original"> with @ana
                             a marked passage with its Level 2 code
  @corresp                   links passages across the columns: pointing at
                             one of them lights up the others
  <note type="editorial">    the editor's note under the column
  <pb n="3"/>                a link to the page image CMT_p003.jpg
  <lb/>                      not shown as a line break; the text runs on

It also checks the TEI and prints a warning for every @ana that points to no
<category> and every @corresp or @source that points to no xml:id.

Usage:
    python scripts/build_edition.py
"""

import html
import shutil
from pathlib import Path

from lxml import etree

ROOT = Path(__file__).resolve().parent.parent
TEI_FILE = ROOT / "data" / "tei" / "chinese_merry_tales.xml"
IMAGES = ROOT / "data" / "CMT"
ASSETS = ROOT / "assets"
SITE = ROOT / "edition"

NS = {"tei": "http://www.tei-c.org/ns/1.0"}
TEI = "{http://www.tei-c.org/ns/1.0}"
XML = "{http://www.w3.org/XML/1998/namespace}"

# The heading of a column, chosen by the language of the version.
COLUMN_TITLES = {
    "lzh": "Literary Chinese",
    "cmn": "Mandarin",
    "en": "English",
}
# What the Level 1 judgement of a column is compared with.
COMPARED_WITH = {
    "cmn": "compared with the literary Chinese parallel",
    "en": "compared with the Mandarin version",
}


def name(element):
    """Return the tag of an element without its namespace: 'seg', 'lb', ..."""
    return etree.QName(element).localname


def pointers(element, attribute):
    """Return what an attribute points to: ana="#SUB #RET" -> ['SUB', 'RET']."""
    return [value.lstrip("#") for value in element.get(attribute, "").split()]


def squeeze(text):
    """Turn every run of spaces and line ends into one space."""
    return " ".join(text.split())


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


def convert(element, groups, lang):
    """Return the HTML of one TEI element and everything inside it."""
    tag = name(element)
    if tag == "lb":
        return ""
    if tag == "pb":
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

    html_tag = "p" if tag == "p" else "span"
    return f'<{html_tag} class="{" ".join(classes)}"{attributes}>{body}</{html_tag}>'


def inner(element, groups, lang):
    """Return the HTML of the text and the children of an element.

    A printed line ends at <lb/>. In English the next line is joined with a
    space; <lb break="no"/> means the line broke inside a word, so the hyphen
    of the printer is left out and nothing is put in its place. Chinese lines
    are joined without a space.
    """
    parts = [html.escape(element.text or "")]
    for child in element:
        if isinstance(child.tag, str):
            if name(child) == "lb":
                before = parts[-1].rstrip()
                if child.get("break") == "no":
                    parts[-1] = before[:-1] if before.endswith("-") else before
                elif lang == "en":
                    parts[-1] = before + " "
                else:
                    parts[-1] = before
            else:
                parts.append(convert(child, groups, lang))
        tail = child.tail or ""
        if isinstance(child.tag, str) and name(child) == "lb":
            tail = tail.lstrip()
        parts.append(html.escape(tail))
    return "".join(parts)


# -------------------------------------------------------------- the pages


def page(title, body, home="../"):
    """Wrap the body of a page in the HTML that every page shares."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="edition.css">
</head>
<body>
<nav class="menu"><a href="{home}">Home</a> <a href="index.html">All tales</a></nav>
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


def column(version, groups, labels, sources):
    """Return the HTML of one version of a tale: one column of the page."""
    lang = version.get(XML + "lang", "")
    short = lang.split("-")[0]
    head = version.find("tei:head", NS)
    heading = inner(head, groups, short) if head is not None else ""
    text = "".join(convert(p, groups, short) for p in version.iterfind("tei:p", NS))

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
            facsimile += f'<p class="facsimile"><a href="img/{image}">Page {pb.get("n")} of the 1909 book (image)</a></p>'

    return f"""<section class="version" lang="{lang}">
<h2>{COLUMN_TITLES.get(short, lang)}</h2>
{source}
{level1}
<h3>{heading}</h3>
{text}
{facsimile}
{notes}
</section>"""


def tale_page(tale, labels, sources, legend):
    """Return the HTML page of one tale."""
    groups = groups_of(tale)
    columns = "".join(column(v, groups, labels, sources)
                      for v in tale.iterfind("tei:div[@type='version']", NS))
    body = f"""<h1>Tale {tale.get("n")}</h1>
<p class="legend">Marked passages: {legend}. Point at a marked passage to see the passages it corresponds to.</p>
<div class="versions">
{columns}
</div>"""
    return page(f"Tale {tale.get('n')}", body)


def index_page(tales, labels, title):
    """Return the HTML of the index: one row per tale, with both judgements."""
    rows = ""
    for tale in tales:
        cells = {}
        for version in tale.iterfind("tei:div[@type='version']", NS):
            short = version.get(XML + "lang", "").split("-")[0]
            found = judgement(version, labels)
            cells[short] = (f'<td class="level1 {found[0]}">{html.escape(found[1])}</td>'
                            if found else "<td></td>")
            if short == "en":
                head = version.find("tei:head", NS)
                # the title without Woo's note in brackets
                english = squeeze((head.text or "") if head is not None else "")
        rows += (f'<tr><td><a href="{tale.get(XML + "id")}.html">{tale.get("n")}</a></td>'
                 f'<td><a href="{tale.get(XML + "id")}.html">{html.escape(english)}</a></td>'
                 f'{cells.get("cmn", "<td></td>")}{cells.get("en", "<td></td>")}</tr>\n')
    body = f"""<h1>{html.escape(title)}</h1>
<table class="matrix">
<thead><tr><th>Tale</th><th>Woo’s title</th>
<th>Humour in the Mandarin version<br><small>compared with the literary Chinese parallel</small></th>
<th>Humour in the English version<br><small>compared with the Mandarin version</small></th></tr></thead>
<tbody>
{rows}</tbody>
</table>"""
    return page(title, body)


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

    # The legend lists the Level 2 codes: the second <taxonomy> of the header.
    level2 = tree.findall(".//tei:taxonomy", NS)[1]
    legend = ", ".join(
        f'<span class="code code-{c.get(XML + "id")}">{c.get(XML + "id")}</span> '
        f'{html.escape(squeeze(c.findtext("tei:catDesc", namespaces=NS)))}'
        for c in level2.iterfind("tei:category", NS))

    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "img").mkdir(parents=True)
    for asset in ("edition.css", "edition.js"):
        shutil.copy(ASSETS / asset, SITE / asset)

    tales = tree.findall(".//tei:div[@type='tale']", NS)
    for tale in tales:
        target = SITE / f"{tale.get(XML + 'id')}.html"
        target.write_text(tale_page(tale, labels, sources, legend), encoding="utf-8")
        for pb in tale.iterfind(".//tei:pb", NS):
            image = f"CMT_p{int(pb.get('n')):03d}.jpg"
            if (IMAGES / image).exists():
                shutil.copy(IMAGES / image, SITE / "img" / image)
        print("written", target.name)
    (SITE / "index.html").write_text(index_page(tales, labels, title), encoding="utf-8")
    print("written index.html")


if __name__ == "__main__":
    build()
