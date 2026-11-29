# Acceptance criterion (AC#1): count_words extracts tokens, lowercases,
# ignore_case=False, min_len, and sorts by (-count, word).
# Verify count_words extracts [A-Za-z0-9]+ tokens, lowercases by default,
# preserves case with ignore_case=False, filters by min_len, and sorts by
# (-count, word).

import pytest

from wordfreq.cli import count_words


def test_count_words_extracts_alphanumeric_tokens_only():
    result = count_words("abc 123, def-ghi_jkl!")

    assert dict(result) == {"abc": 1, "123": 1, "def": 1, "ghi": 1, "jkl": 1}


@pytest.mark.parametrize(
    "text",
    ["Hello HELLO hello", "hELLO Hello HeLLo"],
    ids=["all-cases-mixed-order", "irregular-casing"],
)
def test_count_words_lowercases_by_default(text):
    result = count_words(text)

    assert dict(result) == {"hello": 3}


def test_count_words_ignore_case_false_preserves_case():
    result = count_words("Hello HELLO hello", ignore_case=False)

    assert dict(result) == {"Hello": 1, "HELLO": 1, "hello": 1}


def test_count_words_min_len_filters_short_tokens():
    result = count_words("a bb ccc dddd", min_len=3)

    assert dict(result) == {"ccc": 1, "dddd": 1}


def test_count_words_sorts_by_descending_count():
    result = count_words("b a b c a b")

    assert list(result) == [("b", 3), ("a", 2), ("c", 1)]


def test_count_words_sorts_ties_by_word_ascending():
    result = count_words("zebra apple apple zebra")

    assert list(result) == [("apple", 2), ("zebra", 2)]
