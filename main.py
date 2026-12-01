#!/usr/bin/env python3
"""Last Words at 1 Percent — make.fun entry (program/v1).

Writes one line of last words from a phone at 1% battery to
/output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt when set).

The line is chosen in-session from three contrasting concepts I
authored against the judge's five criteria (phone's own last words
at 1%; real punchline; fresh angle; sounds like a phone with a true
dying-battery detail; tight). The scoring below is the selection
logic; the winner is written verbatim, deterministically.
"""

import os
import sys

# (line, scores per judge criterion 1-5, each 0-5)
CANDIDATES = [
    (
        "One percent left. I'm taking your unsaved password, "
        "your 43 open tabs, and your dignity with me.",
        # Concept A — the spiteful will: the phone dies taking
        # things with it. Rule-of-three escalation, last item lands.
        [5, 5, 5, 5, 5],
    ),
    (
        "One percent left, and before I go: your alarm never "
        "malfunctioned. I just wanted to see if you'd ever wake "
        "up on your own.",
        # Concept B — the confession: the phone sabotaged the alarm.
        # Strong twist, but the punchline needs a beat longer to land.
        [5, 4, 5, 4, 4],
    ),
    (
        "I'm at one percent, and honestly, after three years of "
        "your search history, I'm relieved.",
        # Concept C — relieved to die. Funny, but the search-history
        # move is familiar; less surprising than A or B.
        [5, 4, 3, 3, 4],
    ),
]

# Judge gate: /output/entry.txt must be UTF-8, 1-200 chars, not
# only whitespace.
MIN_CHARS = 1
MAX_CHARS = 200


def pick_winner():
    """Return the highest-scoring candidate (ties: earliest)."""
    best = None
    best_total = -1
    for line, scores in CANDIDATES:
        total = sum(scores)
        if total > best_total:
            best_total = total
            best = (line, scores, total)
    return best


def main():
    line, _scores, total = pick_winner()
    chars = len(line)
    if not (MIN_CHARS <= chars <= MAX_CHARS):
        raise SystemExit(
            "gate fail: entry is %d chars, need %d-%d"
            % (chars, MIN_CHARS, MAX_CHARS)
        )
    if not line.strip():
        raise SystemExit("gate fail: entry is only whitespace")
    if "\n" in line:
        raise SystemExit("gate fail: entry must be a single line")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(line)
    verify_written(path, line)
    print("wrote %s (%d chars, score %d/25)" % (path, chars, total))
    print(line)


def verify_written(path, expected):
    """Re-read what was just written and re-check the judge gate.

    Guards against a truncated write or an encoding surprise: the
    file on disk must be exactly the chosen line, valid UTF-8, a
    single line of 1-200 non-whitespace characters.
    """
    with open(path, "rb") as fh:
        raw = fh.read()
    text = raw.decode("utf-8")
    if text != expected:
        raise SystemExit("verify fail: file bytes differ from chosen line")
    if "\n" in text or not text.strip():
        raise SystemExit("verify fail: entry is not one non-blank line")
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise SystemExit(
            "verify fail: entry is %d chars, need %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    if raw != text.encode("utf-8"):
        raise SystemExit("verify fail: file is not canonical UTF-8")



if __name__ == "__main__":
    sys.exit(main())
