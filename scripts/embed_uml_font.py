#!/usr/bin/env python3
"""Embed a subset of the system CJK font into PlantUML SVGs.

Why
---
PlantUML SVGs reference a font by name (e.g. ``font-family="Microsoft YaHei"``).
When the viewer (a headless browser, GitHub's image proxy, a CI host without
CJK fonts) lacks that font, the Chinese text collapses to tofu boxes.

This script makes the diagram **self-contained**: it extracts every character
used in the SVG's ``<text>`` nodes, subsets the system CJK font down to exactly
those glyphs, and inlines it as a base64 ``@font-face``. The result renders
correctly anywhere with zero font dependency.

Run it on the pre-rendered PlantUML SVGs after ``render_uml.py``:

    python scripts/embed_uml_font.py                 # all docs/_static/uml/*.svg
    python scripts/embed_uml_font.py path/to/x.svg   # selected files

The system font path is resolved per-platform; on CI (no CJK font) this script
must be run on an authoring machine that HAS the font, and the emitted SVG is
then committed.
"""

from __future__ import annotations

import base64
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

# Microsoft YaHei lives in this TTC on Windows authoring machines.
WINDOWS_YAHEI = "C:/Windows/Fonts/msyh.ttc"
EMBED_FAMILY = "UmlCJK"  # family name injected into the SVG


def find_source_font() -> tuple[str, int]:
    """Return (font_path, font_number) for a usable CJK font on this host."""
    import os

    candidates = [
        (WINDOWS_YAHEI, 0),
        (WINDOWS_YAHEI, 1),
    ]
    for path, num in candidates:
        if os.path.exists(path):
            try:
                TTFont(path, fontNumber=num)  # sanity check it opens
                return path, num
            except Exception:
                continue
    raise FileNotFoundError(
        "No CJK source font found on this host; run embed_uml_font.py on a "
        "machine that ships Microsoft YaHei (Windows)."
    )


def collect_chars(svg: str) -> set[str]:
    texts = re.findall(r"<text[^>]*>([^<]*)</text>", svg)
    chars: set[str] = set()
    for t in texts:
        chars.update(t)
    return chars


def subset_font(font_path: str, font_number: int, chars: set[str]) -> bytes:
    opts = subset.Options()
    opts.glyph_names = False          # drop postscript names -> smaller
    opts.recalc_bounds = True
    opts.recalc_timestamp = False
    opts.drop_tables += ["DSIG"]
    opts.notdef_outline = True
    opts.name_IDs = ["*"]
    opts.name_legacy = False
    opts.layout_features = []         # we only need glyph outlines
    opts.hinting = False

    unicodes = {ord(c) for c in chars}
    text = ",".join(f"{u:X}" for u in sorted(unicodes))
    s = subset.Subsetter(options=opts)
    s.populate(unicodes=unicodes)
    font = TTFont(font_path, fontNumber=font_number)
    s.subset(font)
    out = Path("_subset_tmp.ttf")
    font.save(out)
    data = out.read_bytes()
    out.unlink()
    return data


def embed(svg: str, font_data: bytes) -> str:
    b64 = base64.b64encode(font_data).decode("ascii")
    font_face = (
        "<style>"
        "@font-face{"
        f"font-family:'{EMBED_FAMILY}';"
        "font-weight:400;font-style:normal;"
        f"src:url(data:font/ttf;base64,{b64}) format('truetype');"
        "}"
        "</style>"
    )
    # Inject the @font-face right after the opening <svg ...> tag (always present,
    # even when the SVG has a self-closing <defs/> — the defs branch above would
    # never match "<defs>" literally, so we insert at the <svg> boundary instead).
    svg = re.sub(r"(<svg[^>]*>)", rf"\1{font_face}", svg, count=1)
    # Point every text element at the embedded family instead of the system one.
    svg = svg.replace("'Microsoft YaHei'", f"'{EMBED_FAMILY}'")
    svg = svg.replace('"Microsoft YaHei"', f"'{EMBED_FAMILY}'")
    return svg


def process(path: Path) -> bool:
    svg = path.read_text(encoding="utf-8")
    if EMBED_FAMILY in svg and "data:font/ttf;base64," in svg:
        print(f"[embed] skip (already embedded): {path}")
        return False
    chars = collect_chars(svg)
    if not chars:
        print(f"[embed] skip (no <text>): {path}")
        return False
    font_path, font_number = find_source_font()
    font_data = subset_font(font_path, font_number, chars)
    out = embed(svg, font_data)
    path.write_text(out, encoding="utf-8")
    kb = len(font_data) / 1024
    print(f"[embed] ok    {path}  chars={len(chars)} font={kb:.1f}KB")
    return True


def main() -> int:
    args = sys.argv[1:]
    if args:
        files = [Path(p).resolve() for p in args]
    else:
        root = Path(__file__).resolve().parents[1]
        files = sorted((root / "docs" / "_static" / "uml").rglob("*.svg"))
    if not files:
        print("[embed] no SVG files found")
        return 0
    done = sum(process(f) for f in files)
    print(f"[embed] embedded {done}/{len(files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
