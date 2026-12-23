#!/usr/bin/env python3
"""Compare translation-coverage.txt (ids logged by dualPyBoy.py) with the translation files.

    python3 coverage_report.py                       # per-stream summary
    python3 coverage_report.py --missing             # also list every message not seen yet
    python3 coverage_report.py --missing --stream 24 # only stream 24
    python3 coverage_report.py --pending             # list messages seen in play but not revised yet
    python3 coverage_report.py --show S24M003        # print the English text of one id
    python3 coverage_report.py --missing-and-pending # append a table of not-seen ids that lack a revision

Defaults: --translation translation  --coverage translation-coverage.txt  --revised translation-revised.txt
translation-coverage.txt = messages met while playing (written by dualPyBoy.py).
translation-revised.txt  = messages you have manually revised after playing (same SnnMnnn format, one per
line, maintained by hand; a missing file counts as empty). "to do" = seen but not revised yet.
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


def load_ids(path):
    """-> set of (stream, msg) from a file of SnnMnnn lines; missing file = empty; other lines ignored."""
    ids = set()
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            m = re.fullmatch(r"S(\d+)M(\d+)", line.split("#")[0].strip().upper())
            if m:
                ids.add((int(m.group(1)), int(m.group(2))))
    return ids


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
    ap.add_argument("--revised", default="translation-revised.txt",
                    help="file of manually revised ids (SnnMnnn per line; missing file = empty)")
    ap.add_argument("--pending", action="store_true", help="list messages seen but not revised yet")
    ap.add_argument("--missing", action="store_true", help="list messages not seen yet")
    ap.add_argument("--missing-and-pending", action="store_true",
                    help="append a table of all ids not seen yet and not revised, sorted by id")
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

    seen = load_ids(a.coverage)
    if not os.path.exists(a.coverage):
        print("(no coverage file %r yet)" % a.coverage)
    revised = load_ids(a.revised)

    counted = {k for k, v in msgs.items() if a.all or has_text(v)}
    skipped = len(msgs) - len(counted)
    unknown = sorted(seen - set(msgs))
    streams = sorted({s for s, _ in counted})
    if a.stream is not None:
        streams = [s for s in streams if s == a.stream]

    tot = hit = rev = 0
    print("%-7s %9s  %-20s %9s %6s" % ("stream", "seen", "", "revised", "to do"))
    for s_ in streams:
        ids = sorted(m for (ss, m) in counted if ss == s_)
        got = [m for m in ids if (s_, m) in seen]
        done = [m for m in got if (s_, m) in revised]
        tot += len(ids); hit += len(got); rev += len(done)
        bar = "#" * round(20 * len(got) / len(ids)) if ids else ""
        # add colorization for visibility
        if len(ids) == len(got):
            bar = "\033[32m" + bar + "\033[0m"
        revisedPfx = ""
        revisedSfx = ""
        if len(done) > 0 and len(done) == len(ids):
            # revised the whole content
            revisedPfx = "\033[32m"
            revisedSfx = "\033[0m"
        elif len(done) > 0 and len(done) == len(got):
            revisedPfx = "\033[92m"
            revisedSfx = "\033[0m"

        print("S%02d     %4d/%-4d  %-20s %s%4d/%-4d%s %5d" % (s_, len(got), len(ids), bar,
                                                      revisedPfx, len(done), len(got), revisedSfx, len(got) - len(done)))
        if a.missing and len(got) != len(ids):
            print("        not seen: " + ranges([m for m in ids if (s_, m) not in seen]))
        if a.pending and len(got) != len(done):
            print("        to revise: " + ranges([m for m in got if (s_, m) not in revised]))
    print("-" * 56)
    print("seen    %4d/%-4d  (%.1f%%)   [%d control-only messages not counted]" % (
        hit, tot, 100.0 * hit / max(1, tot), skipped))
    print("revised %4d/%-4d  of the seen ones (%.1f%%);  %d still to revise" % (
        rev, hit, 100.0 * rev / max(1, hit), hit - rev))
    if unknown:
        print("ids in the coverage file that are not in the translation files: " +
              ", ".join("S%02dM%03d" % k for k in unknown[:10]) + (" ..." if len(unknown) > 10 else ""))
    extra = sorted(revised - set(msgs))
    if extra:
        print("ids in the revised file that are not in the translation files: " +
              ", ".join("S%02dM%03d" % k for k in extra[:10]) + (" ..." if len(extra) > 10 else ""))
    early = sorted(k for k in revised - seen if k in counted)
    if early:
        print("note: %d revised message(s) are not in the coverage file (revised without being logged): %s" % (
            len(early), ", ".join("S%02dM%03d" % k for k in early[:10]) + (" ..." if len(early) > 10 else "")))
    if a.missing_and_pending:
        print_missing_table(msgs, sorted(k for k in counted - seen - revised
                                         if a.stream is None or k[0] == a.stream))


def print_missing_table(msgs, keys, width=60):
    """Table of ids (not seen, not revised) with a one-line preview of the English text."""
    print()
    print("not seen and not revised: %d message(s)" % len(keys))
    if not keys:
        return
    print("%-8s | %s" % ("id", "text"))
    print("-" * 9 + "+" + "-" * (width + 2))
    for k in keys:
        text = " ".join(l.strip() for l in msgs[k]
                        if not (l.startswith("{") and not re.match(r"\{[0-9A-F]{2}\}", l)))
        if len(text) > width:
            text = text[:width - 1] + "…"
        print("S%02dM%03d  | %s" % (k[0], k[1], text))


if __name__ == "__main__":
    main()
