#!/usr/bin/env python3
"""Checks the language files in locales/ against en.json, the source.

Every other file may leave keys out (they show in English), but may not
invent keys, lose a {place}, or leave a value empty. Prints one line per
problem and how complete each language is; exit code 1 when something is
wrong.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ROOT / "locales"
PLACE = re.compile(r"\{(\w+)\}")


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        print(f"{path.name}: cannot be read: {error}")
        return None


def texts(table):
    return {k: v for k, v in table.items() if not k.startswith("_")}


def main():
    english = load(LOCALES / "en.json")
    if english is None:
        return 1
    source = texts(english)
    problems = 0
    for path in sorted(LOCALES.glob("*.json")):
        if path.name in ("en.json", "template.json"):
            continue
        table = load(path)
        if table is None:
            problems += 1
            continue
        mine = texts(table)
        for key in sorted(mine):
            if key not in source:
                print(f"{path.name}: {key} is not in en.json and would never show")
                problems += 1
            elif not isinstance(mine[key], str) or not mine[key].strip():
                print(f"{path.name}: {key} is empty")
                problems += 1
            elif sorted(PLACE.findall(mine[key])) != sorted(PLACE.findall(source[key])):
                print(f"{path.name}: {key} has places {PLACE.findall(mine[key])}, English has {PLACE.findall(source[key])}")
                problems += 1
        done = sum(1 for key in source if key in mine)
        print(f"{path.name}: {done} of {len(source)} texts ({done * 100 // len(source)}%)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
