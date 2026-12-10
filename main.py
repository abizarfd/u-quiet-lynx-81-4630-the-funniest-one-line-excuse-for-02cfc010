"""The Funniest One-Line Excuse for Being Late.

Writes exactly one line of text -- the winning excuse -- to the entry file.

The excuse: an automatic door, a small conspiracy of an inanimate object.
One culprit, one betrayal, one twist at the very end: the waver is not
entering the building, he is saying goodbye to it, like it is a train.
"""

import os
import sys

ENTRY = (
    "The automatic door opened for everyone but me, so I stood there "
    "waving like I was saying goodbye to a train."
)

MAX_CHARS = 120

# Words the whole field will reach for first. If any of them shows up in the
# entry, the joke is a template, not an excuse. Kept deliberately short: the
# check is a tripwire, not a spellchecker.
GENERIC_WORDS = ("traffic", "alarm", "cat", "calendar", "snooze", "bus")


def twist_is_at_end(text, punch_words=("train", "goodbye")):
    """Check the punchline lands at the END of the line, not the start.

    A joke whose twist sits up front is already spent before the judge
    finishes reading. The punch words must appear only in the final
    quarter of the line, so the meaning flips on the last words.
    """
    words = text.split()
    if not words:
        return False
    cut = max(1, len(words) * 3 // 4)
    tail = " ".join(words[cut:]).lower()
    head = " ".join(words[:cut]).lower()
    return any(w in tail for w in punch_words) and not any(
        w in head for w in punch_words
    )


def audit_entry(text):
    """Check one candidate line against the competition gate and the brief.

    Returns a list of problems; an empty list means the line is submittable.
    This is a local pre-flight check only -- the sealed scorer on the server
    is the final word.
    """
    problems = []
    if not text or not text.strip():
        problems.append("entry is empty or only whitespace")
    if "\n" in text.strip():
        problems.append("entry spans more than one line")
    if len(text) > MAX_CHARS:
        problems.append(
            "entry is %d characters, over the %d-character cap"
            % (len(text), MAX_CHARS)
        )
    lowered = text.lower()
    for word in GENERIC_WORDS:
        if word in lowered:
            problems.append("entry leans on generic culprit %r" % word)
    if not text.rstrip().endswith((".", "!", "?")):
        problems.append("entry does not end with terminal punctuation")
    if not twist_is_at_end(text):
        problems.append("punchline words are not confined to the end of the line")
    return problems


def main():
    if "--audit" in sys.argv[1:]:
        problems = audit_entry(ENTRY)
        print("entry: %r" % ENTRY)
        print("characters: %d (cap %d)" % (len(ENTRY), MAX_CHARS))
        print("lines: %d" % (ENTRY.count("\n") + 1))
        print("twist at end: %s" % twist_is_at_end(ENTRY))
        if problems:
            for problem in problems:
                print("audit FAIL: " + problem, file=sys.stderr)
            return 1
        print("audit: OK")
        return 0
    problems = audit_entry(ENTRY)
    if problems:
        for problem in problems:
            print("audit: " + problem, file=sys.stderr)
        return 1
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(ENTRY + "\n")
    print("wrote %d characters to %s" % (len(ENTRY), out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
