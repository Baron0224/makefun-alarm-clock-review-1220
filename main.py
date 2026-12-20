#!/usr/bin/env python3
"""Alarm-clock review entry: five stars, with receipts.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 140 characters,
      not only white space.
    * The entry is one line: a review of the entrant's own
      alarm clock.

How the judge ranks reviews, most important first:
    1. A one-line review of an alarm clock, not a joke about
       mornings in general.
    2. Genuinely funny, with a twist or turn of phrase that
       lands in a single line.
    3. Feels written about this exact clock: its snooze
       button, its bedside glow, its 6:30 shriek.
    4. Wastes no words: every part of the 140 characters
       works toward the joke.
    5. Fresh, not the stock office-morning gag about hating
       Mondays.

Candidate adjudication against those five criteria:
    * Durability draft: "Five stars: I have thrown it at
      the wall 214 times and it still wakes me, which is
      more loyalty than most people show." The wall count
      is specific, but it reads as a durability boast, not
      a review of this clock's behaviour (criterion 3 is
      only half met), and the loyalty tail explains the
      joke instead of landing it (criterion 2).
    * Installment draft: "Five stars: the snooze button
      lets me pay for sleep in nine-minute installments."
      Neat mechanism, but installments-for-sleep is a
      familiar frame (criterion 5), and the clock itself
      never appears doing anything (criterion 3).
    * Glow-and-shriek draft, the winner: the review opens
      with the verdict a review needs, then indicts this
      exact clock three times — it glows all night
      watching the sleeper, it shrieks at 6:30 like a
      debt collector, and its snooze button only rents
      nine minutes at a time. Each clause is a
      judge-named detail (criterion 3), each carries its
      own turn (criterion 2), and the rental metaphor
      makes the sleeper a tenant in his own bed, which
      is the fresh angle criterion 5 asks for.

Why the winner's exact wording is locked:
    * "Five stars:" is review form in two words, so
      criterion 1 is met before the first joke.
    * "glows all night watching me sleep" turns the
      bedside glow into surveillance — the clock is
      creepy before it is loud.
    * "shrieks at 6:30 like I owe it money" gives the
      shriek a motive: this clock collects.
    * "snooze only rents me nine minutes at a time"
      closes on the rental turn: the sleeper never owns
      the extra sleep, he leases it, and the lease is
      the punchline.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 140

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
REVIEW_OPENING = "Five stars:"
GLOW_DETAIL = "glows all night watching me sleep"
SHRIEK_DETAIL = "shrieks at 6:30 like I owe it money"
SNOOZE_DETAIL = "snooze only rents me nine minutes at a time"

ENTRY = (
    "Five stars: it glows all night watching me sleep, "
    "then shrieks at 6:30 like I owe it money; "
    "snooze only rents me nine minutes at a time."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and a single clean line.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: review form, about this clock.
    assert text.startswith(REVIEW_OPENING)
    # Criterion 3: all three judge-named details present.
    assert GLOW_DETAIL in text
    assert SHRIEK_DETAIL in text
    assert SNOOZE_DETAIL in text
    # Criteria 2 and 4: the turns arrive in order, glow
    # first, shriek second, rental punchline last.
    assert text.index(GLOW_DETAIL) < text.index(SHRIEK_DETAIL)
    assert text.index(SHRIEK_DETAIL) < text.index(SNOOZE_DETAIL)
    assert text.endswith("at a time.")
    # Criterion 5: no stock Monday gag, no links.
    assert "Monday" not in text
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the review must read in one bleary breath, so
    # lock the word count as well as the character count,
    # and require the debt metaphor to stay a metaphor —
    # no literal money amount may creep in.
    assert len(text.split()) <= 30, len(text.split())
    assert "$" not in text and "owe it money" in text
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
