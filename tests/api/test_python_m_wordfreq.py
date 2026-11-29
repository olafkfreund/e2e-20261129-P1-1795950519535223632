# Criterion (AC#3): main and `python -m wordfreq` read stdin, exit 0 on success
# or 2 on missing files. Subtask: verify `python -m wordfreq` run as a subprocess
# reads stdin, prints ranked output, and exits 2 for a missing file.

import subprocess
import sys

import pytest


def _run_module(args, stdin_text=None, cwd=None):
    return subprocess.run(
        [sys.executable, "-m", "wordfreq", *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        timeout=30,
        cwd=cwd,
    )


@pytest.fixture
def sample_text():
    return "the cat the dog the bird cat\n"


def test_module_run_stdin_input_exit_zero(sample_text, tmp_path):
    result = _run_module([], stdin_text=sample_text, cwd=tmp_path)
    assert result.returncode == 0


def test_module_run_stdin_input_prints_most_frequent_word_first(sample_text, tmp_path):
    result = _run_module([], stdin_text=sample_text, cwd=tmp_path)
    assert result.stdout.index("the") < result.stdout.index("cat")


def test_module_run_stdin_input_prints_word_in_output(sample_text, tmp_path):
    result = _run_module([], stdin_text=sample_text, cwd=tmp_path)
    assert "dog" in result.stdout


def test_module_run_missing_file_exit_two(tmp_path):
    missing = tmp_path / "does_not_exist.txt"
    result = _run_module([str(missing)], cwd=tmp_path)
    assert result.returncode == 2
