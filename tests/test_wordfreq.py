"""Tests for the wordfreq package: helpers, CLI behaviour, and `python -m wordfreq`."""

from __future__ import annotations

import io
import subprocess
import sys
from pathlib import Path

import pytest

from wordfreq.cli import count_words, format_table, main

REPO_ROOT = Path(__file__).resolve().parent.parent


def _set_stdin(monkeypatch: pytest.MonkeyPatch, text: str) -> None:
    monkeypatch.setattr(sys, "stdin", io.StringIO(text))


# --- count_words / format_table ---------------------------------------------


def test_count_words_basic_ranking() -> None:
    text = "Apple banana apple, cherry! Banana apple."
    assert count_words(text) == [("apple", 3), ("banana", 2), ("cherry", 1)]


def test_count_words_breaks_ties_alphabetically() -> None:
    assert count_words("pear kiwi apple mango") == [
        ("apple", 1),
        ("kiwi", 1),
        ("mango", 1),
        ("pear", 1),
    ]
    assert count_words("b a b a c") == [("a", 2), ("b", 2), ("c", 1)]


def test_count_words_lowercases_by_default() -> None:
    assert count_words("Hello HELLO hello") == [("hello", 3)]


def test_count_words_preserves_case_when_ignore_case_false() -> None:
    assert count_words("Apple apple Apple", ignore_case=False) == [
        ("Apple", 2),
        ("apple", 1),
    ]


def test_count_words_only_matches_ascii_alphanumerics() -> None:
    # "naïve" splits at the non-ASCII letter; underscore is not a word char.
    assert count_words("naïve snake_case 42") == [
        ("42", 1),
        ("case", 1),
        ("na", 1),
        ("snake", 1),
        ("ve", 1),
    ]


def test_count_words_min_len_filters_short_words() -> None:
    assert count_words("a bb ccc bb", min_len=2) == [("bb", 2), ("ccc", 1)]


def test_count_words_top_limits_rows() -> None:
    assert count_words("a a b b c", top=1) == [("a", 2)]
    assert count_words("a a b", top=0) == []


def test_count_words_empty_text_returns_empty_list() -> None:
    assert count_words("") == []


def test_count_words_rejects_min_len_below_one() -> None:
    with pytest.raises(ValueError, match="min_len must be >= 1"):
        count_words("a", min_len=0)


def test_count_words_rejects_negative_top() -> None:
    with pytest.raises(ValueError, match="top must be >= 0"):
        count_words("a", top=-1)


def test_format_table_tsv() -> None:
    assert format_table([("apple", 3), ("banana", 2)]) == "apple\t3\nbanana\t2"


def test_format_table_empty_input_returns_empty_string() -> None:
    assert format_table([]) == ""


# --- CLI ----------------------------------------------------------------------


def test_cli_top_and_min_len(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    sample = tmp_path / "sample.txt"
    sample.write_text("to be or not to be that is the question", encoding="utf-8")
    rc = main([str(sample), "--min-len", "3", "--top", "2"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip().splitlines() == ["not\t1", "question\t1"]


def test_cli_reads_stdin_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "b a b\n")
    assert main([]) == 0
    assert capsys.readouterr().out == "b\t2\na\t1\n"


def test_cli_dash_path_reads_stdin(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "b a b\n")
    assert main(["-"]) == 0
    assert capsys.readouterr().out == "b\t2\na\t1\n"


def test_cli_breaks_ties_alphabetically(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "zebra apple mango")
    assert main([]) == 0
    assert capsys.readouterr().out == "apple\t1\nmango\t1\nzebra\t1\n"


def test_cli_lowercases_by_default(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "Apple apple APPLE apple")
    assert main([]) == 0
    assert capsys.readouterr().out == "apple\t4\n"


def test_cli_case_sensitive_counts_spellings_separately(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "Apple apple APPLE apple")
    assert main(["--case-sensitive"]) == 0
    # Ties sort by plain string order, so "APPLE" precedes "Apple".
    assert capsys.readouterr().out == "apple\t2\nAPPLE\t1\nApple\t1\n"


def test_cli_tsv_output_ends_with_single_newline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "a b")
    assert main([]) == 0
    assert capsys.readouterr().out == "a\t1\nb\t1\n"


def test_cli_empty_tsv_output_prints_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "!!! ...")
    assert main([]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_top_zero_succeeds_with_no_rows(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "a b")
    assert main(["--top", "0"]) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == ""


def test_cli_json_output_ends_with_single_newline(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "b a b")
    assert main(["--json"]) == 0
    assert (
        capsys.readouterr().out
        == '[{"word": "b", "count": 2}, {"word": "a", "count": 1}]\n'
    )


def test_cli_json_empty_input_prints_empty_array(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "")
    assert main(["--json"]) == 0
    assert capsys.readouterr().out == "[]\n"


@pytest.mark.parametrize(
    "argv", [["--top", "-1"], ["--min-len", "0"], ["--top", "abc"], ["--bogus"]]
)
def test_cli_invalid_arguments_exit_2_with_stderr(
    argv: list[str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    _set_stdin(monkeypatch, "a b")
    assert main(argv) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err != ""


def test_cli_min_len_zero_reports_reason(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "a b")
    assert main(["--min-len", "0"]) == 2
    assert "min_len must be >= 1" in capsys.readouterr().err


def test_cli_negative_top_reports_reason(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _set_stdin(monkeypatch, "a b")
    assert main(["--top", "-1"]) == 2
    assert "top must be >= 0" in capsys.readouterr().err


def test_cli_missing_file_exits_2(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    missing = tmp_path / "missing.txt"
    assert main([str(missing)]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "cannot read" in captured.err


# --- python -m wordfreq -------------------------------------------------------


def test_python_m_wordfreq_reads_stdin() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "wordfreq", "--top", "1"],
        input="x y x\n",
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout == "x\t2\n"
    assert result.stderr == ""


def test_python_m_wordfreq_json_ends_with_single_newline() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "wordfreq", "--json"],
        input="x y x\n",
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )
    assert result.returncode == 0
    assert result.stdout == ('[{"word": "x", "count": 2}, {"word": "y", "count": 1}]\n')


def test_python_m_wordfreq_missing_file_exits_2(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "wordfreq", str(tmp_path / "missing.txt")],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
        check=False,
    )
    assert result.returncode == 2
    assert result.stdout == ""
    assert result.stderr != ""
