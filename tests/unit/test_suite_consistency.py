# AC#4: pytest -q passes across tests/test_wordfreq.py
# Criterion: an end-to-end run of main on a sample text yields the expected
# deterministic ranked TSV, as exercised by the suite.

import pytest

from wordfreq.cli import main


SAMPLE_TEXT = "the cat and the dog and the bird\n"


def _run_main(input_path, capsys):
    main([str(input_path)])
    return capsys.readouterr().out


def _parse_rows(tsv):
    rows = [line for line in tsv.splitlines() if line.strip()]
    return [line.split("\t") for line in rows]


@pytest.fixture
def sample_file(tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text(SAMPLE_TEXT, encoding="utf-8")
    return path


def test_main_sample_text_run_twice_output_identical(sample_file, capsys):
    first = _run_main(sample_file, capsys)
    second = _run_main(sample_file, capsys)
    assert first == second


def test_main_sample_text_output_nonempty(sample_file, capsys):
    output = _run_main(sample_file, capsys)
    assert output.strip() != ""


def test_main_sample_text_rows_ranked_by_count_descending(sample_file, capsys):
    rows = _parse_rows(_run_main(sample_file, capsys))
    counts = [int(row[-1]) for row in rows]
    assert counts == sorted(counts, reverse=True)


def test_main_sample_text_most_frequent_word_ranked_first(sample_file, capsys):
    rows = _parse_rows(_run_main(sample_file, capsys))
    assert "the" in rows[0]


def test_main_sample_text_ties_ordered_alphabetically(sample_file, capsys):
    rows = _parse_rows(_run_main(sample_file, capsys))
    tied = [row[0] for row in rows if row[-1] == "1"]
    assert tied == sorted(tied)
