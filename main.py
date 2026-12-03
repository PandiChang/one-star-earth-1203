#!/usr/bin/env python3
"""One-Star Earth: An Alien's Verdict.

Reads entry.txt, checks the house gate (UTF-8 text of 1 to 250
characters, not only whitespace, at most two sentences), writes
the entry to /output/entry.txt and prints it. Python 3 standard
library only, no network.
"""

import os
import re
import sys

ENTRY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")
MAX_CHARS = 250
MAX_SENTENCES = 2

# Words whose trailing period does not end a sentence ("Dr.", "e.g.", ...).
ABBREVIATIONS = {
    "mr", "mrs", "ms", "dr", "st", "jr", "sr", "prof", "hon", "vs",
    "eg", "ie", "etc", "approx", "dept", "fig", "no",
}

TERMINATOR_RE = re.compile(r"[.!?…]+[\"'”’)\]]*")


def load_entry() -> str:
    with open(ENTRY_FILE, "r", encoding="utf-8") as f:
        return f.read()


def _is_real_boundary(text: str, match: "re.Match[str]") -> bool:
    """Decide whether a punctuation run actually ends a sentence.

    Periods inside decimals ("1.5"), initials ("J. Smith") and known
    abbreviations ("Dr.", "e.g.") do not; an ellipsis followed by a
    lowercase continuation does not either.
    """
    start, end = match.span()
    punct = match.group()
    after = text[end:end + 1]
    before = text[start - 1:start]

    if punct.startswith("."):
        if after.isalpha():
            return False  # dot inside a token, e.g. the first dot of "e.g."
        if before.isdigit() and after.isdigit():
            return False  # decimal point, e.g. "1.5"
        word_match = re.search(r"([A-Za-z][A-Za-z.]*)$", text[:start])
        if word_match:
            word = word_match.group(1).replace(".", "").lower()
            if word in ABBREVIATIONS:
                return False
            if len(word_match.group(1)) == 1 and word_match.group(1).isupper():
                return False  # single initial, e.g. "J. Smith"
    if punct.startswith("…") or punct.count(".") >= 2:
        rest = text[end:].lstrip()
        if rest and rest[0].islower():
            return False  # ellipsis trailing into the same sentence
    return True


def sentence_count(text: str) -> int:
    count = 0
    last_end = 0
    for match in TERMINATOR_RE.finditer(text):
        if _is_real_boundary(text, match):
            count += 1
            last_end = match.end()
    if text[last_end:].strip():
        count += 1  # trailing fragment with no terminator
    return count


def check_gate(text: str) -> None:
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line (no CR/LF characters)")
    if not text.strip():
        raise ValueError("entry is empty or only whitespace")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry is %d characters, gate is 1-%d" % (len(text), MAX_CHARS)
        )
    if sentence_count(text) > MAX_SENTENCES:
        raise ValueError(
            "entry has %d sentences, brief allows at most %d"
            % (sentence_count(text), MAX_SENTENCES)
        )


def write_entry(text: str) -> str:
    output = "/output/entry.txt"
    try:
        os.makedirs(os.path.dirname(output), exist_ok=True)
        with open(output, "w", encoding="utf-8") as f:
            f.write(text)
    except OSError:
        output = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "output", "entry.txt"
        )
        os.makedirs(os.path.dirname(output), exist_ok=True)
        with open(output, "w", encoding="utf-8") as f:
            f.write(text)
        print("wrote %s (local fallback)" % output, file=sys.stderr)
    return output


def verify_written(text: str, output: str) -> None:
    """Re-read the written file and compare it with the entry, so a
    truncated or altered write can never reach the judge unnoticed."""
    with open(output, "r", encoding="utf-8") as f:
        written = f.read()
    if written != text:
        raise ValueError(
            "written file differs from entry (%d vs %d characters)"
            % (len(written), len(text))
        )
    check_gate(written)


def main() -> int:
    text = load_entry()
    try:
        check_gate(text)
        output = write_entry(text)
        verify_written(text, output)
    except ValueError as e:
        print("gate failed: %s" % e, file=sys.stderr)
        return 1

    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
