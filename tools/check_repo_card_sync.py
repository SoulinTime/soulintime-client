#!/usr/bin/env python3
"""Check the canonical Agent Card against every copy stored in this repository."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "AGENT_CARD.md"
COPIES = (ROOT / "README.md", ROOT / "AGENT_TEST.md")
START = "<!-- CARD:BEGIN v1 -->"
END = "<!-- CARD:END -->"


def extract(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError(f"{path.relative_to(ROOT)} must contain exactly one card marker pair")
    start = text.index(START)
    end = text.index(END, start)
    if end < start:
        raise ValueError(f"{path.relative_to(ROOT)} has reversed card markers")
    return text[start : end + len(END)].strip()


def main() -> int:
    try:
        canonical = extract(SOURCE)
        mismatches = [path.relative_to(ROOT).as_posix() for path in COPIES if extract(path) != canonical]
    except (OSError, ValueError) as error:
        print(f"FAIL agent card sync: {error}")
        return 1
    if mismatches:
        print("FAIL agent card drift: " + ", ".join(mismatches))
        return 1
    print("PASS agent card: AGENT_CARD.md, README.md and AGENT_TEST.md are byte-identical inside markers")
    print("NOTE hosted llms.txt, agents.json, OpenAPI and website copies are not checked by this repository script")
    return 0


if __name__ == "__main__":
    sys.exit(main())
