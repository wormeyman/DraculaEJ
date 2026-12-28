#!/usr/bin/env python3
"""Make the PNGs for the Plymouth boot splash from the KDE login splash art.

Usage: make_plymouth_images.py OUT_DIR   (needs rsvg-convert and ImageMagick)
Plymouth can't read SVG, so the ring is drawn as a PNG here.
"""

import subprocess
import sys
from pathlib import Path

SPLASH = (
    Path(__file__).resolve().parent.parent
    / "plasma/look-and-feel/com.eric.DraculaEJ/contents/splash/images"
)

# Drawn large; the theme scales them down to the screen.
ENTRY = """<svg xmlns="http://www.w3.org/2000/svg" width="720" height="88">
<rect x="2" y="2" width="716" height="84" rx="20" fill="#282a36" stroke="#bd93f9" stroke-width="4"/>
</svg>"""
DOT = """<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40">
<circle cx="20" cy="20" r="19" fill="#f8f8f2"/>
</svg>"""


def main() -> None:
    match sys.argv[1:]:
        case [folder]:
            out = Path(folder)
        case _:
            sys.exit(__doc__)
    out.mkdir(parents=True, exist_ok=True)

    def magick(source: str, name: str, *options: str) -> None:
        subprocess.run(["magick", SPLASH / source, *options, "-strip", out / name], check=True)

    def draw(svg: bytes, name: str, *options: str) -> None:
        subprocess.run(["rsvg-convert", *options, "--output", out / name], input=svg, check=True)

    magick("background.png", "background.png", "-resize", "1920x1080!")
    magick("logo.png", "moon.png")
    draw((SPLASH / "busy02.svg").read_bytes(), "ring.png", "--width=500", "--height=500")
    draw(ENTRY.encode(), "entry.png")
    draw(DOT.encode(), "dot.png")


if __name__ == "__main__":
    main()
