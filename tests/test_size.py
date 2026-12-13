import argparse
import os
import subprocess
import sys
from pathlib import Path

import pytest

from wallgen.cli import SIZE_ALIASES, parse_size

ROOT = Path(__file__).resolve().parent.parent


def run(*args):
    env = {"PATH": os.environ["PATH"], "PYTHONPATH": str(ROOT), "HOME": "/"}
    return subprocess.run(
        [sys.executable, "-m", "wallgen", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=30,
    )


@pytest.mark.parametrize(
    "alias,expected",
    [
        ("fhd", (1920, 1080)),
        ("qhd", (2560, 1440)),
        ("4k", (3840, 2160)),
        ("uwqhd", (3440, 1440)),
    ],
)
def test_aliases(alias, expected):
    assert parse_size(alias) == expected


@pytest.mark.parametrize("text", ["FHD", "Fhd", "QHD", "4K", "UWQHD", "UwQhd"])
def test_aliases_ignore_case(text):
    assert parse_size(text) == SIZE_ALIASES[text.lower()]


def test_alias_table_is_exactly_the_four_names():
    assert set(SIZE_ALIASES) == {"fhd", "qhd", "4k", "uwqhd"}


def test_explicit_sizes_still_work():
    assert parse_size("800x600") == (800, 600)


def test_unknown_alias_is_a_usage_error_that_lists_the_aliases():
    with pytest.raises(argparse.ArgumentTypeError) as e:
        parse_size("8k")
    assert "FHD" in str(e.value) and "UWQHD" in str(e.value)


def test_default_size_is_full_hd():
    r = run("--seed", "1", "--style", "tri", "--layout", "radial")
    assert 'width="1920"' in r.stdout and 'height="1080"' in r.stdout


def test_cli_accepts_an_alias():
    r = run("--seed", "1", "--size", "4K", "--style", "tri", "--layout", "radial")
    assert r.returncode == 0
    assert 'width="3840"' in r.stdout and 'height="2160"' in r.stdout


def test_cli_rejects_an_unknown_alias_with_exit_two():
    r = run("--seed", "1", "--size", "8k")
    assert r.returncode == 2 and "size" in r.stderr.lower()


def test_help_mentions_the_aliases():
    r = run("--help")
    assert "FHD" in r.stdout and "4K" in r.stdout
