"""Check timing and readability in UTF-8 SubRip subtitles."""

import argparse
import math
import re
import sys
import unicodedata
from pathlib import Path


TIMESTAMP = r"([0-9]{2,}:[0-5][0-9]:[0-5][0-9],[0-9]{3})"
TIMING = re.compile(TIMESTAMP + r"[ \t]+-->[ \t]+" + TIMESTAMP)


def milliseconds(timestamp):
    hours, minutes, seconds, fraction = map(int, re.split("[:,]", timestamp))
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + fraction


def parse_cues(source):
    source = source.strip()
    if not source:
        raise ValueError("The subtitle file is empty.")
    for number, block in enumerate(re.split(r"\n(?:[ \t]*\n)+", source), 1):
        lines = block.splitlines()
        timing = TIMING.fullmatch(lines[1].strip()) if len(lines) >= 3 else None
        if not timing or not re.fullmatch(r"[0-9]+", lines[0].strip()):
            raise ValueError(f"Invalid SRT block {number}. Expected index, timing and text.")
        start, end = map(milliseconds, timing.groups())
        if end <= start:
            raise ValueError(f"Block {number} must end after it starts.")
        yield start, end, number, timing[1], lines[2:]


def character_count(line):
    visible = re.sub(r"</?(?:b|i|u|s|font)(?:\s+[^<>]*)?>", "", line, flags=re.I)
    return sum(not char.isspace() for char in unicodedata.normalize("NFC", visible))


def positive_limit(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise argparse.ArgumentTypeError("Expected a finite positive number.")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--max-cps", type=positive_limit, default=12)
    parser.add_argument("--max-line-length", type=int, default=24)
    args = parser.parse_args()
    if args.max_line_length < 1:
        parser.error("--max-line-length must be positive.")

    try:
        cues = sorted(parse_cues(args.file.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2

    latest_end = 0
    latest_block = None
    warnings = 0
    for start, end, block, timestamp, lines in cues:
        prefix = f"{timestamp} (block {block})"
        lengths = [character_count(line) for line in lines]
        cps = sum(lengths) * 1000 / (end - start)
        if start < latest_end:
            print(f"{prefix} OVERLAP with block {latest_block}")
            warnings += 1
        if end > latest_end:
            latest_end, latest_block = end, block
        if cps > args.max_cps:
            print(f"{prefix} SPEED {cps:.1f} chars/s (limit {args.max_cps:g})")
            warnings += 1
        for line_number, length in enumerate(lengths, 1):
            if length > args.max_line_length:
                print(f"{prefix} LENGTH line {line_number}: {length} chars")
                warnings += 1
    print(f"{len(cues)} cues checked, {warnings} warnings.")
    return int(warnings > 0)


if __name__ == "__main__":
    sys.exit(main())
