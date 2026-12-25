"""Update the level (age) and XP bar in svg/genta.svg from the birthday.

Level = age. The XP bar shows how far through the current year of age we are.
Run with an optional YYYY-MM-DD argument to simulate a date.
"""
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

BIRTHDAY = date(1998, 10, 20)
BAR_WIDTH = 308  # full width of the XP track in the SVG
SVG = Path(__file__).resolve().parent.parent / "svg" / "genta.svg"

if len(sys.argv) > 1:
    today = date.fromisoformat(sys.argv[1])
else:
    today = datetime.now(timezone(timedelta(hours=7))).date()  # Vietnam time

level = today.year - BIRTHDAY.year - ((today.month, today.day) < (BIRTHDAY.month, BIRTHDAY.day))
last = date(BIRTHDAY.year + level, BIRTHDAY.month, BIRTHDAY.day)
nxt = date(BIRTHDAY.year + level + 1, BIRTHDAY.month, BIRTHDAY.day)
percent = round((today - last).days / (nxt - last).days * 100)
width = max(4, round(BAR_WIDTH * percent / 100))

svg = SVG.read_text(encoding="utf-8")
edits = [
    (r'(<text id="lv"[^>]*>)\d+(</text>)', rf"\g<1>{level}\g<2>"),
    (r'(<text id="next"[^>]*>)[^<]*(</text>)', rf"\g<1>NEXT · LV.{level + 1}\g<2>"),
    (r'(<rect id="xp"[^>]*? width=")\d+(")', rf"\g<1>{width}\g<2>"),
    (r"(30%, 100% \{ width: )\d+(px; \})", rf"\g<1>{width}\g<2>"),
]
for pattern, repl in edits:
    svg, n = re.subn(pattern, repl, svg)
    if n != 1:
        sys.exit(f"Expected exactly one match for {pattern!r}, found {n}")
SVG.write_text(svg, encoding="utf-8", newline="\n")
print(f"{today}: level {level}, XP {percent}% ({width}px)")
