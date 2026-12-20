#!/usr/bin/env python3
"""Write the ref line for one line of a local source file, in the project format.

  cite.py FILE LINE [--owner ID]

Reads the file header (title, page, source, locator, captured, translation) and the record the
line belongs to (the nearest title, id or row line above it in record files), then prints:
  ref [n] FILE | <source and snapshot>, <record>, line LINE
  quote: <the cited line>
--owner ID numbers the ref with that owner's next free number; otherwise [n] stays literal.
"""
import re
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").is_file())
HEAD = ("page", "source", "captured", "snapshot", "revision", "locator")
RECORD = re.compile(r"^(title|name|id|record|row|quest|## )\s*[:=]?\s*(.+)", re.I)


def next_ref(key):
    sys.path.insert(0, str(ROOT / "resources.skill" / "artifacts"))
    import artifacts as A
    owners, _ = A.load()
    o = A.resolve(owners, key)
    if not o:
        sys.exit(f"no owner for {key}")
    refs = [int(m) for l in o.lines for m in re.findall(r"^ref \[(\d+)\]", l)]
    return str(max(refs, default=0) + 1)


def main():
    a = sys.argv[1:]
    if len(a) < 2 or not a[1].isdigit():
        sys.exit(__doc__)
    path = Path(a[0]).resolve()
    rel = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else a[0]
    n = next_ref(a[a.index("--owner") + 1]) if "--owner" in a else "n"
    lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
    line_no = int(a[1])
    if not 1 <= line_no <= len(lines):
        sys.exit(f"{rel} has {len(lines)} lines")
    seps = [i for i, l in enumerate(lines[:line_no - 1]) if l.startswith("=====")]
    block = lines[seps[-1] + 1:line_no - 1][:8] if seps else lines[:8]
    head = {}
    for l in block:
        key, _, value = l.partition(" ")
        if key in HEAD and key not in head:
            head[key] = value.strip()
    where = head.get("page") or head.get("source") or head.get("locator") or rel
    if seps:
        where = head.get("locator") or where
    if "captured" in head:
        where += f", captured {head['captured']}"
    record = ""
    for l in block:
        if l.startswith("record "):
            record = f", {l[7:].strip()}"
    for l in [] if record else reversed(lines[8:line_no - 1]):
        if l.startswith("====="):
            break
        m = RECORD.match(l)
        if m:
            record = f", record {m.group(2).strip()[:80]}"
            break
    print(f"ref [{n}] {rel} | {where}{record}, line {line_no}")
    print(f"quote: {lines[line_no - 1].strip()[:300]}")
    if "machine translation" in "\n".join(block).lower():
        print("note: machine-translated source; mark an uncertain reading as provisional")


if __name__ == "__main__":
    main()
