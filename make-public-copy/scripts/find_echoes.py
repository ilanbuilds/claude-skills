#!/usr/bin/env python3
"""Find words from real data that also appear in a public copy.

    python3 find_echoes.py --real original/data/*.csv original/app.db --public copy/

Reads CSV, TSV, JSON, text and SQLite files. Prints only words that are
already in the copy, with where they are, so nothing new is revealed.
Everyday words will show up too. Judge each: a shop or surname is a leak.
"""

import argparse
import re
import sqlite3
import subprocess
from collections import Counter
from pathlib import Path

WORD = re.compile(r"[^\W\d_][^\W_]{3,}")


def values(path):
    head = path.open("rb").read(16)
    if head.startswith(b"SQLite format 3"):
        db = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
        for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'").fetchall():
            quoted = table.replace('"', '""')
            for row in db.execute(f'SELECT * FROM "{quoted}"'):
                yield from (str(x) for x in row if isinstance(x, str))
    else:
        yield path.read_text("utf-8", "replace")


def main():
    parser = argparse.ArgumentParser(description="Find real data echoed in a public copy.")
    parser.add_argument("--real", nargs="+", required=True, type=Path)
    parser.add_argument("--public", required=True, type=Path)
    args = parser.parse_args()

    real = Counter(w.lower() for path in args.real for text in values(path) for w in WORD.findall(text))
    names = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=args.public, capture_output=True, check=True,
    ).stdout.decode().split("\0")
    found = {}
    for name in filter(None, names):
        content = (args.public / name).read_bytes() if (args.public / name).is_file() else b"\0"
        if b"\0" in content or re.search(r"lock(?:\.json|\.yaml)?$", name):
            continue
        for number, line in enumerate(content.decode("utf-8", "replace").splitlines(), 1):
            for word in WORD.findall(line):
                if word.lower() in real:
                    found.setdefault(word.lower(), []).append(f"{name}:{number}")
    # Rare words first: the fewer places a word is used, the more it says
    for word, places in sorted(found.items(), key=lambda x: (len(x[1]), x[0])):
        more = f" and {len(places) - 3} more" if len(places) > 3 else ""
        print(f"{word:24} {', '.join(places[:3])}{more}")
    print(f"\n{len(found)} words from the real data also appear in the copy")


if __name__ == "__main__":
    main()
