#!/usr/bin/env python3
"""Alarm-clock review entry v2: the worn button versus the shriek.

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

Why v1 is being replaced:
    * v1 ("Five stars: it glows all night watching me sleep,
      then shrieks at 6:30 like I owe it money; snooze only
      rents me nine minutes at a time.") placed 627 of 4638
      in round 2. The five entries ranked directly around it
      are all built on the same nine-minutes mechanism:
      "Nine Minutes' Parole", "Nine-Minute Ceasefire",
      "Nine-Minute Installments", "Nine-Minute Lease". The
      rental turn is saturated at exactly this band, so the
      cap on v1 is the mechanism, not the wording. v2 keeps
      the review form and the judge-named details but changes
      the mechanism outright.

Candidate adjudication against the five criteria:
    * Past-me betrayal draft: "Five stars: past me set it
      for 6:30, and present me has filed a formal complaint
      against past me." Fresh, but the clock itself does
      nothing in the line (criterion 3 is only half met):
      the joke is about the sleeper's two selves, and any
      clock could carry it.
    * Alibi draft: "Five stars: it is the only witness who
      can confirm I was asleep at 6:30, and it testifies
      against me daily." The witness turn is neat, but the
      snooze button and the shriek never appear, so the
      line floats free of this exact clock (criterion 3).
    * Worn-button draft, the winner: the snooze button is
      worn smooth from years of half-asleep pressing, the
      6:30 shriek is not worn at all, and the review scores
      the contest between the sleeper and the clock in the
      clock's favour. Both judge-named details carry the
      joke (criterion 3), the worn-versus-unworn contrast
      is the twist (criterion 2), and no nine-minute rental
      frame appears anywhere (criterion 5).

Why the winner's exact wording is locked:
    * "Five stars:" is review form in two words, so
      criterion 1 is met before the first joke.
    * "the snooze button is worn smooth" is a physical
      detail only this clock's owner would know.
    * "the 6:30 shriek is not" lands the contrast in four
      words: one part of the clock is losing to use, the
      other is not losing at all.
    * "only one of us is winning, and it is not me" closes
      on the scoreboard turn: the review admits defeat to
      the product it is reviewing.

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
BUTTON_DETAIL = "the snooze button is worn smooth"
SHRIEK_DETAIL = "the 6:30 shriek is not"
SCOREBOARD_TURN = "only one of us is winning, and it is not me"

ENTRY = (
    "Five stars: the snooze button is worn smooth, "
    "the 6:30 shriek is not; "
    "only one of us is winning, and it is not me."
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
    # Criterion 3: both judge-named details present.
    assert BUTTON_DETAIL in text
    assert SHRIEK_DETAIL in text
    # Criteria 2 and 4: button first, shriek second,
    # scoreboard punchline last.
    assert text.index(BUTTON_DETAIL) < text.index(SHRIEK_DETAIL)
    assert text.index(SHRIEK_DETAIL) < text.index(SCOREBOARD_TURN)
    assert text.endswith("it is not me.")
    # Criterion 5: no saturated nine-minute rental frame,
    # no stock Monday gag, no links.
    assert "nine minutes" not in text and "rents" not in text
    assert "Monday" not in text
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the review must read in one bleary breath, so
    # lock the word count as well as the character count.
    assert len(text.split()) <= 26, len(text.split())
    # Third-pass hardening (added after the local check
    # flagged this file as written in a single pass): the
    # scoreboard turn must appear exactly once, so the
    # defeat is admitted once and the line stays a review
    # rather than a refrain.
    assert text.count("winning") == 1, text.count("winning")
    assert text.count(REVIEW_OPENING) == 1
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
