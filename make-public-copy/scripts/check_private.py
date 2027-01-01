#!/usr/bin/env python3
"""Stops private details from being shared.

    python3 scripts/check_private.py --words ~/.config/make-public-copy/NAME.words

Checks every file git would share and everything ever committed. The words
file holds your own private words, one per line, and stays outside the project.
Prints where each problem is, never the private text itself.

--strict fails if there is no words file; use it in git hooks.
Made-up data files can be approved in .private-check-allow, one path per line.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# Obvious stand-ins, such as "your-key-here" or "made-up-secret"
FAKE = r"(?![^\s\"'@]*(?:password|passwd|secret|example|test|fake|dummy|sample|changeme|placeholder|made-up|your[-_]|xxxx|<|\$|\{))"

RULES = [
    ("an email address", re.compile(
        r"\b[\w][\w.+-]*@(?!(?:[\w-]+\.)*example\.(?:com|org|net)\b|localhost\b|users\.noreply\.github\.com|(?:anthropic|github)\.com\b)"
        r"[\w-]+(?:\.[\w-]+)*\.[a-z]{2,}\b", re.I)),
    ("a folder on someone's computer", re.compile(r"(?:/(?:Users|home)/|[A-Z]:\\Users\\)(?!(?:you|user|me|name|runner|node|app)\b)[\w.-]+")),
    ("an address with a password in it", re.compile(
        r"\b[a-z][a-z0-9+]*://[^\s:@/'\"<>]+:" + FAKE + r"[^\s@/'\"<>]{6,}@(?!localhost\b|127\.0\.0\.1|(?:[\w-]+\.)*example\.(?:com|org|net)\b)", re.I)),
    ("a private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("an access key", re.compile(
        r"\b(?:gh[pousr]_|github_pat_|glpat-|xox[abprs]-|sk-|sk_(?:live|test)_|rk_live_|vercel_|npm_|AIza|GOCSPX-)[\w-]{16,}|\bAKIA[0-9A-Z]{16}\b")),
    ("a filled-in secret", re.compile(
        r"(?i)\b[\w-]*(?:secret|password|passwd|api[_-]?key|access[_-]?token|auth[_-]?token)[\w-]*[\"']?\s*[:=]\s*[\"']" + FAKE + r"[^\s\"']{8,}[\"']")),
    ("a filled-in setting", re.compile(r"^(?:export )?[A-Z0-9_]*(?:SECRET|PASSWORD|TOKEN|KEY)[A-Z0-9_]*=" + FAKE + r"[^\s\"'#]{8,}$", re.M)),
    ("a chat or email webhook", re.compile(r"hooks\.slack\.com/(?:services|workflows)/\w+|discord(?:app)?\.com/api/webhooks/\d+")),
    ("a phone number", re.compile(r"(?<![\d.-])(?:\+?1[ .-]?)?\(?[2-9]\d{2}\)?[ .-](?!555[ .-]01)[2-9]\d{2}[ .-]\d{4}(?![\d-])")),
    ("a private network address", re.compile(r"\b(?:192\.168|10\.\d{1,3})\.\d{1,3}\.\d{1,3}\b"
        r"|(?:://|@|[\"'`])[\w-]+(?:\.[\w-]+)*\.(?:internal|corp|intranet|lan|ts\.net)\b")),
]
DATA = re.compile(r"\.(?:csv|tsv|xlsx?|db|sqlite3?|dump|sql\.gz|parquet|pem|key|p12|har|log|mbox|ics|vcf)$", re.I)
ENV = re.compile(r"(?:^|/)\.env(?!\.(?:example|sample|template)$)")
LOCK = re.compile(r"(?:^|/)(?:package-lock\.json|npm-shrinkwrap\.json|yarn\.lock|pnpm-lock\.yaml|uv\.lock|poetry\.lock|Cargo\.lock|Gemfile\.lock|go\.sum)$")
SAFE_AUTHOR = re.compile(r"@users\.noreply\.github\.com$|^noreply@(?:github|anthropic)\.com$|@(?:[\w-]+\.)*example\.(?:com|org|net)$|@localhost$")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout


def lines(raw):
    return [x for x in raw.decode("utf-8", "replace").split("\n") if x]


def hidden_details(content):
    """True if a picture or PDF says where, when, by whom or on what it was made."""
    if re.search(rb"/Author\s*[(<]|<dc:creator|<photoshop:|exif:GPS|tiff:(?:Make|Model)", content):
        return True
    for start in re.finditer(rb"MM\x00\x2a|II\x2a\x00", content):
        data = content[start.start():]
        order = "big" if data[:2] == b"MM" else "little"
        at = int.from_bytes(data[4:8], order)
        count = int.from_bytes(data[at:at + 2], order)
        if 0 < count < 200:
            tags = {int.from_bytes(data[at + 2 + 12 * n:at + 4 + 12 * n], order) for n in range(count)}
            # Description, maker, model, date, artist, copyright, location. Size and rotation are harmless.
            if tags & {0x010E, 0x010F, 0x0110, 0x0132, 0x013B, 0x8298, 0x8825}:
                return True
    return False


def main():
    parser = argparse.ArgumentParser(description="Check for private details.")
    parser.add_argument("--words", default=os.environ.get("PRIVATE_WORDS_FILE"))
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args()

    problems = []
    words = []
    path = Path(args.words).expanduser() if args.words else None
    if path and path.exists():
        words = [w.strip() for w in path.read_text().splitlines() if len(w.strip()) > 2]
    elif path or args.strict:
        problems.append("Your list of private words is missing")
    rules = list(RULES)
    if words:
        # Whole words only, so a short name doesn't match inside a longer word
        joined = "|".join(re.escape(w) for w in sorted(words, key=len, reverse=True))
        rules.append(("one of your private words", re.compile(rf"(?<![A-Za-z0-9])(?:{joined})(?![A-Za-z0-9])", re.I)))

    allow_file = Path(".private-check-allow")
    allowed = {x.strip() for x in allow_file.read_text().splitlines() if x.strip() and not x.startswith("#")} if allow_file.exists() else set()

    def scan(where, text):
        for name, rule in rules:
            for number in sorted({text.count("\n", 0, m.start()) + 1 for m in rule.finditer(text)})[:5]:
                problems.append(f"{where}:{number} contains {name}")

    def scan_name(name, prefix=""):
        if ENV.search(name) or (DATA.search(name) and name not in allowed):
            problems.append(f"{prefix}{name} is a kind of file that usually holds private data")
        for label, rule in rules:
            if rule.search(name):
                problems.append(f"{prefix}A file name contains {label}")

    def scan_bytes(name, content):
        if name.lower().endswith(".ipynb"):
            try:
                if any(cell.get("outputs") for cell in json.loads(content).get("cells", [])):
                    problems.append(f"{name} has saved outputs, which can show real data")
            except ValueError:
                pass
        if b"\0" in content[:8000] or re.search(r"\.(?:jpe?g|png|webp|heic|tiff?|pdf)$", name, re.I):
            if hidden_details(content):
                problems.append(f"{name} has hidden details, such as location, device or author")
            # Names can sit readably inside pictures, PDFs and databases
            text = "\n".join(m.decode("ascii") for m in re.findall(rb"[\x20-\x7e]{6,}", content))
            for label, rule in rules:
                if label in ("one of your private words", "an email address") and rule.search(text):
                    problems.append(f"{name} contains {label}")
        elif not LOCK.search(name):
            scan(name, content.decode("utf-8", "replace"))

    names = [x.decode("utf-8", "replace") for x in git("ls-files", "-z", "--cached", "--others", "--exclude-standard").split(b"\0") if x]
    for name in names:
        scan_name(name)
        if Path(name).is_file():
            scan_bytes(name, Path(name).read_bytes())

    # Everything ever saved is shared too, not only the latest version
    commits = int(git("rev-list", "--all", "--count") or 0)
    if commits:
        for person in set(lines(git("log", "--all", "--format=%ae%n%ce"))):
            if not SAFE_AUTHOR.search(person):
                problems.append("A commit shows a real email address")
        scan("Commit names", "\n".join(sorted(set(lines(git("log", "--all", "--format=%an%n%cn"))))))
        scan("Commit messages", git("log", "--all", "--format=%B").decode("utf-8", "replace"))
        for name in sorted(set(lines(git("log", "--all", "--name-only", "--format="))) - set(names)):
            scan_name(name, "Earlier version: ")
        current = {x.split()[1] for x in lines(git("ls-files", "-s"))}
        for entry in lines(git("rev-list", "--all", "--objects")):
            digest, _, name = entry.partition(" ")
            if name and digest not in current and git("cat-file", "-t", digest).strip() == b"blob":
                scan_bytes(f"Earlier version: {name}", git("cat-file", "blob", digest))

    if problems:
        print("Not safe to share yet:\n" + "\n".join(f"  {p}" for p in dict.fromkeys(problems)), file=sys.stderr)
        return 1
    print(f"Nothing private found in {len(names)} files and {commits} saved versions ({len(words)} private words checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
