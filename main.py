#!/usr/bin/env python3
"""Print one three-word production outage alert with a parenthetical reason.

The alert is assembled from its two parts and validated against the form
before anything is written: exactly three words before the parenthesis,
a brief parenthetical reason, and at most 140 characters in total.
"""

import os
import sys

ALERT_WORDS = ["Canary", "Died", "Screaming"]
REASON = "we promoted it to 100% anyway"


def build_line(words, reason):
    if len(words) != 3:
        raise ValueError(f"alert must be exactly three words, got {len(words)}")
    if any(not word.strip() or " " in word for word in words):
        raise ValueError("each alert word must be a single non-empty token")
    reason = reason.strip()
    if not reason or "(" in reason or ")" in reason:
        raise ValueError("reason must be brief plain text inside the parenthesis")
    line = f"{' '.join(words)} ({reason})"
    if not 1 <= len(line) <= 140:
        raise ValueError(f"line must be 1-140 characters, got {len(line)}")
    return line


def output_path():
    # The harness reads /output/entry.txt; fall back to a local output
    # folder when /output does not exist (e.g. running on a laptop).
    if os.path.isdir("/output"):
        return "/output/entry.txt"
    return os.path.join(os.getcwd(), "output", "entry.txt")


def check_line(line):
    """Re-check a finished line the way a reader of the alert would."""
    head, sep, tail = line.partition(" (")
    if not sep or not tail.endswith(")"):
        raise ValueError("line must end with a parenthetical reason")
    if len(head.split()) != 3:
        raise ValueError("exactly three words must precede the parenthesis")
    if len(tail[:-1].split()) > 8:
        raise ValueError("parenthetical reason must stay brief")
    return line


def main():
    line = check_line(build_line(ALERT_WORDS, REASON))
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    # Read the file back so a truncated or mangled write cannot pass silently.
    with open(path, encoding="utf-8") as handle:
        written = handle.read().strip()
    if written != line:
        raise ValueError(f"wrote {written!r}, expected {line!r}")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
