"""Slow down Platane/snk generated SVG animations while keeping every layer synced.

Multiplies all CSS millisecond animation durations (cells, progress bar, snake)
by SPEED_SCALE (e.g. 1.45 = ~31% slower).
"""

from pathlib import Path
import re
import sys

SPEED_SCALE = 1.45
DURATION_RE = re.compile(r"\b(\d+(?:\.\d+)?)ms\b")


def slow_svg(path: Path, scale: float = SPEED_SCALE) -> None:
    text = path.read_text(encoding="utf-8")

    def repl(match: re.Match[str]) -> str:
        val = float(match.group(1))
        return f"{int(round(val * scale))}ms"

    updated, count = DURATION_RE.subn(repl, text)
    if count == 0:
        raise RuntimeError(f"No ms animation durations found in {path}")
    path.write_text(updated, encoding="utf-8")
    print(f"Slowed {path.name}: {count} durations scaled by {scale}x")


def main() -> None:
    target_dir = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    svgs = sorted(target_dir.glob("*.svg"))
    if not svgs:
        raise RuntimeError(f"No SVG files found in {target_dir}")
    for svg in svgs:
        slow_svg(svg)


if __name__ == "__main__":
    main()
