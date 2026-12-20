#!/usr/bin/env python3
"""One card in one command: everything a model needs to work on one owner.

  card.py ID [--full]     ID = priority (00701), stable ID or owner path

Prints: the owner header and line counts, the next free ref number, the decisions already made
(rule Sailing Era choice), then every open line with the names found in it and the best local
source files for those names (rg over the source families of artifacts.py leads).
--full also prints the whole owner file first.
"""
import re
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").is_file())
sys.path.insert(0, str(ROOT / "resources.skill" / "artifacts"))
import artifacts as A  # noqa: E402

SKIP = set("""Which What Does Did Do Is Are Was Were How When Where Why Who Whether Can Could Should
Will Would If The A An In On At For From To Of And Or No Not Is It Its This That These Those
UWO Sailing Era JP US KR EN English Japanese Korean Resolve Execute Source Sources Client
Confirm Check Link Find Record Decide List Add Keep Use Whether Each Every Some Other""".split())
NAME = re.compile(r"[A-Z][\w'’-]*(?:\s+(?:of|the|de|du|la|da|del|and)?\s*[A-Z][\w'’-]*)*")
QUOTED = re.compile(r"\"([^\"]{3,60})\"")
NUMBER_ID = re.compile(r"\b\d{4,9}\b")


def names(text):
    found = QUOTED.findall(text)
    for m in NAME.finditer(text):
        words = m.group(0).split()
        while words and words[0] in SKIP:
            words = words[1:]
        name = " ".join(words)
        if len(name) >= 4 and name not in found:
            found.append(name)
    found += [n for n in NUMBER_ID.findall(text) if n not in found]
    multi = [f for f in found if " " in f or f.isdigit() or f in QUOTED.findall(text)]
    return (multi or found)[:6]


def best_sources(patterns, limit=3):
    out, seen = [], set()
    for label, folder in A.SOURCES:
        target = ROOT / folder
        if not target.exists():
            continue
        extra = ["-g", "*.txt", "-g", "*.tsv"]
        if label == "general":
            extra += ["-g", "!nojoy/**", "-g", "!nojoy2/**"]
        for n, path in [h for h in A.rg_counts(patterns, target, extra) if h[1] not in seen][:2]:
            seen.add(path)
            out.append((n, label, Path(path).relative_to(ROOT).as_posix()))
    return sorted(out, key=lambda h: -h[0])[:limit]


def main():
    args = [a for a in sys.argv[1:] if a != "--full"]
    if not args:
        sys.exit(__doc__)
    owners, companions = A.load()
    o = A.resolve(owners, args[0])
    if not o:
        sys.exit(f"no owner for {args[0]}")
    if "--full" in sys.argv:
        print("\n".join(o.lines).rstrip("\n") + "\n" + "-" * 72)
    labels = [l.partition(" ")[0] for l in o.lines if l]
    refs = [int(m) for l in o.lines for m in re.findall(r"^ref \[(\d+)\]", l)]
    mine = [p for p in companions if p.relative_to(ROOT).as_posix().startswith(o.stem + ".")]
    print(f"CARD {o.priority} {o.stable}\n  file      {o.rel}\n  title     {o.title}\n  status    {o.status}")
    print("  lines     " + ", ".join(f"{k} {labels.count(k)}" for k in A.LABELS[4:] if labels.count(k)))
    print(f"  companions {len(mine)}   next ref [{max(refs, default=0) + 1}]")
    choices = [l for l in o.lines if l.startswith("rule Sailing Era choice")]
    if choices:
        print("\nDECISIONS ALREADY MADE (keep them)")
        for l in choices:
            print("  " + l[:200])
    opens = [(n, l[5:]) for n, l in enumerate(o.lines, 1) if l.startswith("open ")]
    print(f"\nOPEN LINES {len(opens)}")
    for n, text in opens:
        found = names(text) or [o.title]
        print(f"\n  line {n}: {text[:220]}")
        print("    search: " + " | ".join(found))
        for count, label, rel in best_sources(found):
            print(f"    {count:4}  [{label}] {rel}")
    print(f"\nNEXT: open each file above, read the hit lines (rg -n -i 'NAME' FILE), write fact/ref lines,"
          f"\n      cite with: python3 resources.skill/collect-facts/cite.py FILE LINE --owner {o.priority}")


if __name__ == "__main__":
    main()
