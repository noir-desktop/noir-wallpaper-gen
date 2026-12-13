"""PNG export through ImageMagick."""

import os
import shutil
import subprocess


class ExportError(Exception):
    """The PNG could not be produced."""


def svg_to_png(svg: str, path: str, timeout: float = 120.0) -> None:
    magick = shutil.which("magick")
    if magick is None:
        raise ExportError(
            "ImageMagick 'magick' was not found on PATH; install it, or write the SVG with --out"
        )
    existed = os.path.exists(path)
    try:
        result = subprocess.run(
            [magick, "-background", "none", "svg:-", path],
            input=svg,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        raise ExportError(f"magick timed out after {timeout:g}s") from None
    except OSError as exc:
        raise ExportError(f"cannot run magick: {exc.strerror or exc}") from exc
    if result.returncode != 0:
        if not existed and os.path.exists(path):
            os.unlink(path)  # do not leave a partial image behind
        detail = result.stderr.strip().splitlines()[-1:] or ["no details"]
        raise ExportError(
            f"magick failed with exit code {result.returncode}: {detail[0][:200]}"
        )
