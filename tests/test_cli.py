import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ANSI = re.compile(r"\x1b\[")


def run(*args, stdin=subprocess.DEVNULL):
    env = {
        "PATH": os.environ["PATH"],
        "PYTHONPATH": str(ROOT),
        "HOME": os.environ.get("HOME", "/"),
    }
    return subprocess.run(
        [sys.executable, "-m", "wallgen", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        stdin=stdin,
        timeout=30,
    )


def test_help_exits_zero_with_usage_on_stdout():
    r = run("--help")
    assert r.returncode == 0
    assert r.stdout.lstrip().startswith("usage:") or "Usage:" in r.stdout
    assert "--seed" in r.stdout


def test_help_has_capitalised_usage_line():
    r = run("-h")
    assert "Usage:" in r.stdout


def test_unknown_flag_exits_two_on_stderr():
    r = run("--nope")
    assert r.returncode == 2
    assert r.stderr.strip() != ""
    assert r.stdout == ""


@pytest.mark.parametrize(
    "bad", ["abc", "100", "0x100", "100x-5", "100x", "x100", "99999x99999"]
)
def test_invalid_size_exits_two(bad):
    r = run("--size", bad, "--seed", "1")
    assert r.returncode == 2
    assert "size" in r.stderr.lower()


def test_same_seed_same_bytes():
    a = run("--seed", "7", "--size", "320x180")
    b = run("--seed", "7", "--size", "320x180")
    assert a.returncode == 0
    assert a.stdout == b.stdout
    assert a.stdout.startswith("<svg")


def test_svg_declares_requested_size():
    r = run("--seed", "1", "--size", "640x360")
    assert 'width="640"' in r.stdout
    assert 'height="360"' in r.stdout
    assert 'viewBox="0 0 640 360"' in r.stdout


def test_every_fill_is_in_the_palette():
    r = run("--seed", "3", "--size", "320x180")
    fills = set(re.findall(r'fill="(#[0-9A-Fa-f]{6})"', r.stdout))
    assert fills, "expected at least the background fill"
    assert fills <= {"#0B0B0C", "#121214", "#18181B", "#222226", "#64646B", "#F5A623"}


def test_without_seed_the_chosen_seed_is_reported_on_stderr():
    r = run("--size", "320x180")
    assert r.returncode == 0
    assert re.search(r"seed[:= ]+\d+", r.stderr)


def test_no_ansi_without_a_terminal():
    r = run("--seed", "1", "--size", "320x180")
    assert not ANSI.search(r.stderr)
    assert not ANSI.search(r.stdout)


def test_out_writes_file_and_keeps_stdout_empty(tmp_path):
    out = tmp_path / "w.svg"
    r = run("--seed", "1", "--size", "320x180", "--out", str(out))
    assert r.returncode == 0
    assert out.read_text().startswith("<svg")
    assert r.stdout == ""


def test_existing_out_without_force_fails_and_is_untouched(tmp_path):
    out = tmp_path / "w.svg"
    out.write_text("KEEP")
    r = run("--seed", "1", "--size", "320x180", "--out", str(out))
    assert r.returncode == 2
    assert "--force" in r.stderr
    assert out.read_text() == "KEEP"


def test_force_overwrites(tmp_path):
    out = tmp_path / "w.svg"
    out.write_text("OLD")
    r = run("--seed", "1", "--size", "320x180", "--out", str(out), "--force")
    assert r.returncode == 0
    assert out.read_text().startswith("<svg")


def test_missing_palette_file_exits_one():
    r = run("--seed", "1", "--palette", "/nonexistent/palette.json")
    assert r.returncode == 1
    assert r.stderr.splitlines()[-1].startswith("error:")


def test_version_flag():
    r = run("--version")
    assert r.returncode == 0
    assert re.search(r"\d+\.\d+\.\d+", r.stdout)


def test_defaults_draw_triangles():
    r = run("--seed", "1", "--size", "640x360")
    assert r.returncode == 0
    assert "<path" in r.stdout


def test_zero_accent_has_no_amber_in_the_svg():
    r = run("--seed", "1", "--size", "640x360", "--accent", "0")
    assert "#F5A623" not in r.stdout


def test_accent_draws_amber():
    r = run(
        "--seed",
        "1",
        "--size",
        "1280x720",
        "--style",
        "tri",
        "--accent",
        "0.08",
        "--density",
        "1",
    )
    assert "#F5A623" in r.stdout


@pytest.mark.parametrize(
    "flag,value",
    [
        ("--accent", "0.5"),
        ("--accent", "-1"),
        ("--density", "2"),
        ("--density", "abc"),
        ("--style", "nope"),
        ("--layout", "nope"),
    ],
)
def test_bad_style_options_exit_two(flag, value):
    r = run("--seed", "1", flag, value)
    assert r.returncode == 2
    assert r.stderr.strip() != ""


@pytest.mark.parametrize("layout", ["radial", "vertical", "diagonal", "horizontal"])
def test_every_layout_runs(layout):
    r = run("--seed", "1", "--size", "640x360", "--layout", layout)
    assert r.returncode == 0
    assert r.stdout.startswith("<svg")


def test_out_file_follows_the_umask_not_0600(tmp_path):
    import stat

    out = tmp_path / "w.svg"
    old = os.umask(0o022)
    try:
        r = run("--seed", "1", "--size", "320x180", "--out", str(out))
    finally:
        os.umask(old)
    assert r.returncode == 0
    assert stat.S_IMODE(out.stat().st_mode) & 0o044 == 0o044


@pytest.mark.parametrize(
    "style",
    [
        "tri",
        "arcs",
        "halftone",
        "orbits",
        "blocks",
        "cubes",
        "hatch",
        "honeycomb",
        "waves",
    ],
)
def test_each_style_runs_from_the_cli(style):
    r = run("--seed", "1", "--size", "640x360", "--style", style)
    assert r.returncode == 0
    assert r.stdout.startswith("<svg") and "<path" in r.stdout
