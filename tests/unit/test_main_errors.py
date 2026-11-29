# AC#3: return 2 with non-empty stderr on invalid args or missing files; --top 0 succeeds
#
# Subtask main-invalid-args-exit-2: main returns 2 with non-empty stderr for
# negative --top, --min-len 0, and missing files, while --top 0 returns 0 with
# no rows.

import pytest

from wordfreq.cli import main


@pytest.fixture
def sample_file(tmp_path):
    path = tmp_path / "input.txt"
    path.write_text("the quick brown fox jumps over the lazy dog the fox\n", encoding="utf-8")
    return path


@pytest.fixture
def missing_file(tmp_path):
    return tmp_path / "does_not_exist.txt"


@pytest.mark.parametrize(
    "args_builder",
    [
        lambda f: ["--top", "-1", str(f)],
        lambda f: ["--min-len", "0", str(f)],
    ],
    ids=["negative_top", "min_len_zero"],
)
def test_main_invalid_args_returns_exit_code_2(args_builder, sample_file):
    assert main(args_builder(sample_file)) == 2


@pytest.mark.parametrize(
    "args_builder",
    [
        lambda f: ["--top", "-1", str(f)],
        lambda f: ["--min-len", "0", str(f)],
    ],
    ids=["negative_top", "min_len_zero"],
)
def test_main_invalid_args_writes_nonempty_stderr(args_builder, sample_file, capsys):
    main(args_builder(sample_file))
    assert capsys.readouterr().err.strip() != ""


def test_main_missing_file_returns_exit_code_2(missing_file):
    assert main([str(missing_file)]) == 2


def test_main_missing_file_writes_nonempty_stderr(missing_file, capsys):
    main([str(missing_file)])
    assert capsys.readouterr().err.strip() != ""


def test_main_top_zero_returns_exit_code_0(sample_file):
    assert main(["--top", "0", str(sample_file)]) == 0


def test_main_top_zero_outputs_no_rows(sample_file, capsys):
    main(["--top", "0", str(sample_file)])
    rows = [line for line in capsys.readouterr().out.splitlines() if line.strip()]
    assert rows == []
