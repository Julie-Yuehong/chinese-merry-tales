"""Tests for scripts/build_edition.py, and checks of the TEI file itself."""

import pytest
from lxml import etree

from build_edition import NS, TEI_FILE, XML, check, clean, groups_of, inner, pointers

TEI_NS = "http://www.tei-c.org/ns/1.0"


def element(xml):
    """Parse a small piece of TEI for a test."""
    return etree.fromstring(f'<div xmlns="{TEI_NS}">{xml}</div>')


@pytest.fixture(scope="module")
def tree():
    return etree.parse(str(TEI_FILE))


# ---- the functions


def test_pointers_splits_and_strips_the_hash():
    assert pointers(element('<seg ana="#SUB #RET"/>')[0], "ana") == ["SUB", "RET"]


def test_clean_joins_english_with_one_space_and_chinese_with_none():
    assert clean("a\n    b", "en") == "a b"
    assert clean("今年\n    好", "cmn") == "今年好"


def test_line_break_inside_a_word_drops_the_hyphen():
    p = element("<p>a little recrea-<lb break='no'/>tion. On<lb/>the first day</p>")[0]
    assert inner(p, {}, "en") == "a little recreation. On the first day"


def test_chinese_lines_are_joined_without_a_space():
    p = element("<p>今年<lb/>好</p>")[0]
    assert inner(p, {}, "cmn") == "今年好"


def test_passages_linked_by_corresp_share_a_group():
    tale = element(
        '<seg xml:id="a"/><seg xml:id="b" corresp="#a"/>'
        '<seg xml:id="c" corresp="#b"/><seg xml:id="d"/>')
    groups = groups_of(tale)
    assert groups["a"] == groups["b"] == groups["c"]
    assert groups["d"] != groups["a"]


# ---- the TEI file


def test_tei_has_no_dangling_pointers(tree):
    assert check(tree) == []


def test_every_tale_has_three_versions_in_the_same_order(tree):
    tales = tree.findall(".//tei:div[@type='tale']", NS)
    assert len(tales) == 7
    for tale in tales:
        languages = [v.get(XML + "lang").split("-")[0]
                     for v in tale.iterfind("tei:div[@type='version']", NS)]
        assert languages == ["lzh", "cmn", "en"], tale.get("n")


def test_mandarin_and_english_versions_carry_one_judgement(tree):
    level1 = {c.get(XML + "id")
              for c in tree.findall(".//tei:taxonomy", NS)[0].iterfind("tei:category", NS)}
    for version in tree.iterfind(".//tei:div[@type='version']", NS):
        judgement = pointers(version, "ana")
        if version.get(XML + "lang").startswith("lzh"):
            assert judgement == []
        else:
            assert len(judgement) == 1 and judgement[0] in level1, version.get(XML + "id")


def test_xml_ids_are_unique(tree):
    ids = [el.get(XML + "id") for el in tree.iter() if el.get(XML + "id")]
    assert len(ids) == len(set(ids))
