"""--style and --layout default to `random`, resolved from the seed."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from wallgen.field import LAYOUTS
from wallgen.params import STYLE_NAMES, resolve_choice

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


def test_explicit_choice_passes_through():
    assert resolve_choice("arcs", STYLE_NAMES, 1, "style") == "arcs"


def test_random_is_deterministic_for_a_seed():
    a = resolve_choice("random", STYLE_NAMES, 42, "style")
    assert a == resolve_choice("random", STYLE_NAMES, 42, "style")
    assert a in STYLE_NAMES


def test_random_covers_every_style_and_layout_across_seeds():
    assert {
        resolve_choice("random", STYLE_NAMES, s, "style") for s in range(200)
    } == set(STYLE_NAMES)
    layouts = tuple(sorted(LAYOUTS))
    assert {resolve_choice("random", layouts, s, "layout") for s in range(200)} == set(
        layouts
    )


def test_style_and_layout_are_drawn_independently():
    pairs = {
        (
            resolve_choice("random", STYLE_NAMES, s, "style"),
            resolve_choice("random", tuple(sorted(LAYOUTS)), s, "layout"),
        )
        for s in range(200)
    }
    assert len(pairs) > len(STYLE_NAMES)


def test_defaults_are_random():
    r = run("--help")
    assert "--style" in r.stdout and "random" in r.stdout


def test_no_style_or_layout_is_the_same_as_random():
    a = run("--seed", "9", "--size", "640x360")
    b = run(
        "--seed", "9", "--size", "640x360", "--style", "random", "--layout", "random"
    )
    assert a.returncode == 0 and a.stdout == b.stdout


@pytest.mark.parametrize("seed", [1, 2, 3, 4, 5, 6])
def test_random_equals_the_resolved_explicit_choice(seed):
    layouts = tuple(sorted(LAYOUTS))
    style = resolve_choice("random", STYLE_NAMES, seed, "style")
    layout = resolve_choice("random", layouts, seed, "layout")
    auto = run("--seed", str(seed), "--size", "640x360")
    explicit = run(
        "--seed", str(seed), "--size", "640x360", "--style", style, "--layout", layout
    )
    assert auto.stdout == explicit.stdout


def test_different_seeds_reach_different_styles():
    outputs = {run("--seed", str(s), "--size", "320x180").stdout for s in range(1, 9)}
    assert len(outputs) == 8


def test_the_resolved_choice_is_reported_on_stderr():
    r = run("--seed", "3", "--size", "320x180")
    assert "style:" in r.stderr and "layout:" in r.stderr


def test_explicit_choices_are_not_reported():
    r = run("--seed", "3", "--size", "320x180", "--style", "tri", "--layout", "radial")
    assert r.stderr == ""


def test_other_defaults_stay_fixed():
    r = run("--seed", "3", "--dry-run")
    assert "1920x1080" in r.stdout


def test_dry_run_shows_the_resolved_values():
    r = run("--seed", "3", "--dry-run")
    assert "style random" not in r.stdout and "layout random" not in r.stdout
