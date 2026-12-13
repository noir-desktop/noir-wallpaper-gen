"""--png (through ImageMagick) and --dry-run, tested with a fake `magick` on PATH."""

import stat
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def fake_magick(tmp_path, exit_code=0):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "magick.log"
    script = bin_dir / "magick"
    script.write_text(
        "#!/bin/sh\n"
        f'echo "$@" > "{log}"\n'
        f'cat > "{tmp_path}/stdin.svg"\n'
        f'[ {exit_code} -eq 0 ] && for last; do :; done && [ {exit_code} -eq 0 ] && echo PNG > "$last"\n'
        f"exit {exit_code}\n"
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return bin_dir, log


def run(tmp_path, *args, path_dirs=(), system_path=True):
    dirs = [*map(str, path_dirs), *(["/usr/bin", "/bin"] if system_path else [])]
    path = ":".join(dirs)
    env = {"PATH": path, "PYTHONPATH": str(ROOT), "HOME": str(tmp_path)}
    return subprocess.run(
        [sys.executable, "-m", "wallgen", *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        stdin=subprocess.DEVNULL,
        timeout=30,
    )


def test_png_calls_magick_with_the_svg_on_stdin(tmp_path):
    bin_dir, log = fake_magick(tmp_path)
    png = tmp_path / "w.png"
    r = run(
        tmp_path,
        "--seed",
        "1",
        "--size",
        "320x180",
        "--png",
        str(png),
        path_dirs=[bin_dir],
    )
    assert r.returncode == 0, r.stderr
    args = log.read_text().split()
    assert "svg:-" in args and args[-1] == str(png)
    assert (tmp_path / "stdin.svg").read_text().startswith("<svg")
    assert png.exists()


def test_png_alone_keeps_the_svg_off_stdout(tmp_path):
    bin_dir, _ = fake_magick(tmp_path)
    r = run(
        tmp_path,
        "--seed",
        "1",
        "--size",
        "320x180",
        "--png",
        str(tmp_path / "w.png"),
        path_dirs=[bin_dir],
    )
    assert r.stdout == ""


def test_png_with_out_writes_both(tmp_path):
    bin_dir, _ = fake_magick(tmp_path)
    svg, png = tmp_path / "w.svg", tmp_path / "w.png"
    r = run(
        tmp_path,
        "--seed",
        "1",
        "--size",
        "320x180",
        "--out",
        str(svg),
        "--png",
        str(png),
        path_dirs=[bin_dir],
    )
    assert r.returncode == 0
    assert svg.read_text().startswith("<svg") and png.exists()


def test_missing_magick_exits_one_with_a_hint(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    r = run(
        tmp_path,
        "--seed",
        "1",
        "--size",
        "320x180",
        "--png",
        str(tmp_path / "w.png"),
        path_dirs=[empty],
        system_path=False,
    )
    assert r.returncode == 1
    assert "error:" in r.stderr.splitlines()[-1] and "magick" in r.stderr
    assert not (tmp_path / "w.png").exists()


def test_failing_magick_exits_one(tmp_path):
    bin_dir, _ = fake_magick(tmp_path, exit_code=3)
    r = run(
        tmp_path,
        "--seed",
        "1",
        "--size",
        "320x180",
        "--png",
        str(tmp_path / "w.png"),
        path_dirs=[bin_dir],
    )
    assert r.returncode == 1
    assert "magick" in r.stderr


def test_existing_png_without_force_is_untouched_and_magick_not_called(tmp_path):
    bin_dir, log = fake_magick(tmp_path)
    png = tmp_path / "w.png"
    png.write_text("KEEP")
    r = run(
        tmp_path,
        "--seed",
        "1",
        "--size",
        "320x180",
        "--png",
        str(png),
        path_dirs=[bin_dir],
    )
    assert r.returncode == 2 and "--force" in r.stderr
    assert png.read_text() == "KEEP"
    assert not log.exists()


def test_dry_run_writes_nothing_and_does_not_call_magick(tmp_path):
    bin_dir, log = fake_magick(tmp_path)
    svg, png = tmp_path / "w.svg", tmp_path / "w.png"
    r = run(
        tmp_path,
        "--seed",
        "1",
        "--size",
        "320x180",
        "--out",
        str(svg),
        "--png",
        str(png),
        "--dry-run",
        path_dirs=[bin_dir],
    )
    assert r.returncode == 0
    assert not svg.exists() and not png.exists() and not log.exists()
    assert "would write" in r.stdout and str(svg) in r.stdout and str(png) in r.stdout


def test_dry_run_without_outputs_does_not_print_the_svg(tmp_path):
    r = run(tmp_path, "--seed", "1", "--size", "320x180", "--dry-run")
    assert r.returncode == 0
    assert not r.stdout.startswith("<svg")
    assert "would write" in r.stdout


def test_dry_run_still_validates_input(tmp_path):
    r = run(tmp_path, "--seed", "1", "--size", "nope", "--dry-run")
    assert r.returncode == 2
