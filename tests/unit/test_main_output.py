# Criterion (AC#3): terminate non-empty TSV and --json output with final \n;
# nothing for empty TSV.

import pytest

from wordfreq.cli import main


@pytest.fixture
def sample_input(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("the cat sat on the mat the end\n", encoding="utf-8")
    return path


@pytest.fixture
def empty_input(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    return path


@pytest.mark.parametrize(
    "extra_args",
    [[], ["--json"]],
    ids=["tsv", "json"],
)
def test_main_non_empty_output_ends_with_single_newline(capsys, sample_input, extra_args):
    main([str(sample_input), *extra_args])

    out = capsys.readouterr().out

    assert out.endswith("\n")
    assert not out.endswith("\n\n")


def test_main_empty_tsv_output_writes_nothing(capsys, empty_input):
    main([str(empty_input)])

    out = capsys.readouterr().out

    assert out == ""
