#!/usr/bin/env python3
"""Compare translation-coverage.txt (ids logged by dualPyBoy.py) with the translation files.

    python3 coverage_report.py                       # per-stream summary
    python3 coverage_report.py --missing             # also list every message not seen yet
    python3 coverage_report.py --missing --stream 24 # only stream 24
    python3 coverage_report.py --show S24M003        # print the English text of one id

Defaults: --translation translation  --coverage translation-coverage.txt
Control-only messages (no visible text) are left out of the totals; use --all to include them.
"""
import argparse
import glob
import os
import re
import sys

HDR = re.compile(r"^--- S(\d+)\.M(\d+) ---$")


def load_translation(directory):
    """-> {(stream, msg): [lines]} from translation/sNN.txt (comments and blanks removed)."""
    msgs = {}
    for path in sorted(glob.glob(os.path.join(directory, "s*.txt"))):
        cur = None
        for raw in open(path, encoding="utf-8").read().split("\n"):
            line = raw.rstrip("\r")
            m = HDR.match(line)
            if m:
                cur = (int(m.group(1)), int(m.group(2)))
                msgs[cur] = []
            elif cur is not None and line.strip() and not line.startswith("#"):
                msgs[cur].append(line)
    return msgs


def has_text(lines):
    """True if the message prints something (not just {T:..}/{R:..}/{C:..} control lines)."""
    return any(not (l.startswith("{") and not re.match(r"\{[0-9A-F]{2}\}", l)) for l in lines)


def ranges(nums):
    out, start, prev = [], None, None
    for n in nums:
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            out.append((start, prev)); start = prev = n
    if start is not None:
        out.append((start, prev))
    return ", ".join("M%03d" % a if a == b else "M%03d-M%03d" % (a, b) for a, b in out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--translation", default="translation")
    ap.add_argument("--coverage", default="translation-coverage.txt")
    ap.add_argument("--missing", action="store_true", help="list messages not seen yet")
    ap.add_argument("--stream", type=int, help="restrict to one stream")
    ap.add_argument("--all", action="store_true", help="count control-only messages too")
    ap.add_argument("--show", metavar="SnnMnnn", help="print the translation of one message")
    a = ap.parse_args()

    msgs = load_translation(a.translation)
    if not msgs:
        sys.exit("no translation files found in %r" % a.translation)
    if a.show:
        m = re.fullmatch(r"S(\d+)M(\d+)", a.show.upper())
        if not m or (int(m.group(1)), int(m.group(2))) not in msgs:
            sys.exit("unknown id %s" % a.show)
        print("\n".join(msgs[(int(m.group(1)), int(m.group(2)))]))
        return

    seen = set()
    if os.path.exists(a.coverage):
        for line in open(a.coverage, encoding="utf-8"):
            m = re.fullmatch(r"S(\d+)M(\d+)", line.strip().upper())
            if m:
                seen.add((int(m.group(1)), int(m.group(2))))
    else:
        print("(no coverage file %r yet)" % a.coverage)

    counted = {k for k, v in msgs.items() if a.all or has_text(v)}
    skipped = len(msgs) - len(counted)
    unknown = sorted(seen - set(msgs))
    streams = sorted({s for s, _ in counted})
    if a.stream is not None:
        streams = [s for s in streams if s == a.stream]

    tot = hit = 0
    print("%-7s %9s  %s" % ("stream", "seen", ""))
    for s in streams:
        ids = sorted(m for (ss, m) in counted if ss == s)
        got = [m for m in ids if (s, m) in seen]
        tot += len(ids); hit += len(got)
        bar = "#" * round(20 * len(got) / len(ids)) if ids else ""
        print("S%02d     %4d/%-4d  %s" % (s, len(got), len(ids), bar))
        if a.missing and len(got) != len(ids):
            print("        missing: " + ranges([m for m in ids if (s, m) not in seen]))
    print("-" * 40)
    print("total   %4d/%-4d  (%.1f%%)   [%d control-only messages not counted]" % (
        hit, tot, 100.0 * hit / max(1, tot), skipped))
    if unknown:
        print("ids in the coverage file that are not in the translation files: " +
              ", ".join("S%02dM%03d" % k for k in unknown[:10]) + (" ..." if len(unknown) > 10 else ""))


if __name__ == "__main__":
    main()
