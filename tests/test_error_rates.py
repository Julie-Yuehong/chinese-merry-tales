"""Tests for scripts/error_rates.py: the distance and the two ways of cleaning."""

from error_rates import distance, measure, relaxed, strict


def test_distance_on_known_examples():
    assert distance("kitten", "sitting") == 3
    assert distance("", "abc") == 3
    assert distance("same", "same") == 0


def test_distance_works_on_words():
    assert distance("the old man".split(), "the odd man".split()) == 1


def test_strict_only_joins_white_space():
    assert strict("said :  “Too\nsimple.”") == "said : “Too simple.”"


def test_strict_normalises_to_nfc():
    decomposed = "cafe\u0301"          # e followed by a combining accent
    assert strict(decomposed) == "caf\u00e9"


def test_relaxed_ignores_case_and_punctuation():
    assert relaxed("Said one: “We’ve Nothing.”") == "said one weve nothing"


def test_relaxed_keeps_chinese_characters():
    assert relaxed("(Simple Books 低 書.)") == "simple books 低 書"


def test_measure_counts_characters_words_and_chinese():
    result = measure("The 低 book.", "Tbe ^ book.")
    assert result["chinese"] == 1
    assert result["chars_strict"] == len("The 低 book.")
    assert result["char_distance_strict"] == 2      # h -> b, 低 -> ^
    assert result["word_distance_strict"] == 2      # The, 低
