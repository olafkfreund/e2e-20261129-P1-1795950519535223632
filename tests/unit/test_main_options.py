# Acceptance criterion (AC#3): main reads sys.stdin by default, honors
# --case-sensitive, --top, --min-len. Subtask: main reads stdin by default or
# for '-', honors --case-sensitive, --top, --min-len, and returns 0.
import io
import sys

import pytest

from wordfreq.cli import main


def _parse_counts(output: str) -> dict:
    """Parse 'word count' (space or tab separated) lines into a dict."""
    counts = {}
    for line in output.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].isdigit():
            counts[parts[0]] = int(parts[1])
    return counts


@pytest.fixture
def stdin_text(monkeypatch):
    """Replace sys.stdin with an in-memory stream carrying the given text."""

    def _set(text: str):
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))

    return _set


def test_main_default_reads_stdin_returns_zero(stdin_text, capsys):
    stdin_text("apple banana apple\n")
    rc = main([])
    assert rc == 0


def test_main_default_reads_stdin_counts_words(stdin_text, capsys):
    stdin_text("apple banana apple\n")
    main([])
    counts = _parse_counts(capsys.readouterr().out)
    assert counts == {"apple": 2, "banana": 1}


def test_main_dash_argument_reads_stdin_returns_zero(stdin_text, capsys):
    stdin_text("cat dog cat\n")
    rc = main(["-"])
    assert rc == 0


def test_main_dash_argument_reads_stdin_counts_words(stdin_text, capsys):
    stdin_text("cat dog cat\n")
    main(["-"])
    counts = _parse_counts(capsys.readouterr().out)
    assert counts == {"cat": 2, "dog": 1}


def test_main_case_sensitive_flag_keeps_case_distinct(stdin_text, capsys):
    stdin_text("Apple apple APPLE\n")
    rc = main(["--case-sensitive"])
    counts = _parse_counts(capsys.readouterr().out)
    assert rc == 0
    assert counts == {"Apple": 1, "apple": 1, "APPLE": 1}


def test_main_default_case_folds_words_together(stdin_text, capsys):
    stdin_text("Apple apple APPLE\n")
    main([])
    counts = _parse_counts(capsys.readouterr().out)
    assert counts == {"apple": 3}


def test_main_top_option_limits_output_lines(stdin_text, capsys):
    stdin_text("a a a b b c d e f\n")
    rc = main(["--top", "2"])
    lines = [ln for ln in capsys.readouterr().out.splitlines() if ln.strip()]
    assert rc == 0
    assert len(lines) == 2


def test_main_top_option_keeps_most_frequent_word(stdin_text, capsys):
    stdin_text("a a a b b c d e f\n")
    main(["--top", "2"])
    counts = _parse_counts(capsys.readouterr().out)
    assert counts["a"] == 3


def test_main_min_len_option_drops_short_words(stdin_text, capsys):
    stdin_text("a an the apple apple\n")
    rc = main(["--min-len", "3"])
    counts = _parse_counts(capsys.readouterr().out)
    assert rc == 0
    assert counts == {"the": 1, "apple": 2}


def test_main_min_len_option_keeps_words_at_threshold(stdin_text, capsys):
    stdin_text("ab abc abcd\n")
    main(["--min-len", "3"])
    counts = _parse_counts(capsys.readouterr().out)
    assert set(counts) == {"abc", "abcd"}
