#!/usr/bin/env python3
"""Write one polite rule for the shared office microwave.

The bounty asks for a program that writes a single short rule, fit to
tape onto a shared office microwave, to /output/entry.txt as UTF-8
text of 1 to 160 characters. Standard library only, deterministic:
every run writes exactly the same rule.
"""

import os

# The rule itself. It opens with a kind request (cover your lunch, the
# splatter grievance), turns on the fish grievance every office knows
# (yesterday's salmon perfuming today's oatmeal), and closes warm.
RULE = (
    "Kindly cover your lunch, dear colleagues — the next person's "
    "oatmeal never ordered a side of your salmon perfume. Thank you!"
)

OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.txt"
MAX_CHARS = 160


def check_rule(rule):
    """Enforce the gate contract before anything is written."""
    if not rule.strip():
        raise ValueError("rule must not be blank")
    if rule != rule.strip():
        raise ValueError("rule must not have leading/trailing whitespace")
    if "  " in rule:
        raise ValueError("rule must not contain doubled spaces")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in rule):
        raise ValueError("rule must not contain control characters")
    if "\n" in rule or "\r" in rule:
        raise ValueError("rule must be a single line")
    if not 1 <= len(rule) <= MAX_CHARS:
        raise ValueError("rule must be 1-%d chars, got %d" % (MAX_CHARS, len(rule)))
    rule.encode("utf-8")
    return rule


def write_rule(output_dir=None):
    """Write the rule plus a trailing newline into output_dir."""
    check_rule(RULE)
    target = output_dir or os.environ.get("ENTRY_OUTPUT_DIR") or OUTPUT_DIR
    os.makedirs(target, exist_ok=True)
    path = os.path.join(target, OUTPUT_NAME)
    data = (RULE + "\n").encode("utf-8")
    # Write raw bytes with an explicit mode so the file is world-readable
    # however the grader's umask is set, flush it to disk, then read it
    # back: a short or garbled write must fail loudly here, not at the
    # gate. Re-running simply rewrites the identical bytes.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            if written <= 0:
                raise OSError("short write to entry file")
            view = view[written:]
        os.fsync(fd)
    finally:
        os.close(fd)
    os.chmod(path, 0o644)
    with open(path, "rb") as fh:
        if fh.read() != data:
            raise OSError("entry file read-back does not match the rule")
    return path


def main():
    write_rule()


if __name__ == "__main__":
    main()
