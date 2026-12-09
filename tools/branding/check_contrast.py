"""Check every colour pair in branding/tokens.json against WCAG 2.2 contrast.

Text pairs need 4.5:1 and UI pairs need 3:1, in both themes. Exits 1 on any failure.
Run: python tools/branding/check_contrast.py
"""
import json
import sys
from pathlib import Path

TOKENS = Path(__file__).resolve().parents[2] / "branding" / "tokens.json"
TEXT_MIN, UI_MIN = 4.5, 3.0


def luminance(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def ratio(a: str, b: str) -> float:
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def main() -> int:
    data = json.loads(TOKENS.read_text())
    failures = 0
    for theme, colours in data["themes"].items():
        for kind, minimum in (("text", TEXT_MIN), ("ui", UI_MIN)):
            for fg, bg in data["contrast_rules"][kind]:
                value = ratio(colours[fg], colours[bg])
                ok = value >= minimum
                failures += not ok
                print(f"{'ok  ' if ok else 'FAIL'} {theme:5s} {kind:4s} {fg:10s} on {bg:8s} {value:5.1f}  (min {minimum})")
    print(f"\n{failures} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
