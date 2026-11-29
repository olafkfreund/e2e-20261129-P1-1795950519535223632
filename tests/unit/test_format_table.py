# AC#2: format_table formats rows as word\tcount lines separated by \n, '' for empty
# (verify rows joined with \n without a trailing newline, and '' for empty input).

import pytest

from wordfreq.cli import format_table


def test_format_table_multiple_rows_joined_with_newline():
    rows = [("the", 3), ("cat", 1)]

    assert format_table(rows) == "the\t3\ncat\t1"


def test_format_table_rows_separated_by_tab_between_word_and_count():
    rows = [("hello", 42)]

    assert format_table(rows) == "hello\t42"


def test_format_table_output_has_no_trailing_newline():
    rows = [("alpha", 2), ("beta", 1), ("gamma", 1)]

    assert not format_table(rows).endswith("\n")


def test_format_table_empty_input_returns_empty_string():
    assert format_table([]) == ""


@pytest.mark.parametrize(
    "rows,expected",
    [
        ([], ""),
        ([("a", 1)], "a\t1"),
        ([("a", 1), ("b", 2)], "a\t1\nb\t2"),
    ],
    ids=["empty", "single_row", "two_rows"],
)
def test_format_table_various_inputs_match_expected_string(rows, expected):
    assert format_table(rows) == expected
