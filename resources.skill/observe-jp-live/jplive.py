#!/usr/bin/env python3
"""Japanese live server helpers.

  jplive.py todo [PATH...]   write resources.jp-live/todo.<date>.txt: open lines a player can check in
                             game (fees, prices, ranks, chances, times, menus, messages), by folder
  jplive.py new TOPIC        write resources.jp-live/<date>.<topic>.txt with an observation skeleton
"""
import datetime
import re
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").is_file())
sys.path.insert(0, str(ROOT / "resources.skill" / "artifacts"))
import artifacts as A  # noqa: E402

LIVE = ROOT / "resources.jp-live"
SEEN = re.compile(r"\b(fee|cost|price|ducats?|rank|chance|rate|success|fail\w*|minutes?|hours?|days?|seconds?|"
                  r"time|refund\w*|menu|button|message|shown|display\w*|npc|limit|maximum|minimum|cap|"
                  r"require\w*|need\w*|consume\w*|reward\w*|drop\w*|allow\w*|can\b|charge\w*|stack\w*|"
                  r"durability|speed|damage|amount|quantity|how many|how much)\b", re.I)
NOT_SEEN = re.compile(r"\b(revision|client id|native id|wiki|translation|translate\w*|table|record|edition|"
                      r"source|spelling|icon|model|asset|nunit|implement\w*|C#|server and storage)\b", re.I)


def todo(paths):
    owners, _ = A.load()
    rows = {}
    for o in sorted(owners.values(), key=lambda o: o.rel):
        if paths and not any(o.rel.startswith(p.rstrip("/")) for p in paths):
            continue
        for n, line in enumerate(o.lines, 1):
            if line.startswith("open ") and SEEN.search(line) and not NOT_SEEN.search(line):
                rows.setdefault(o.rel.split("/")[0], []).append(f"check {o.rel}:{n} | {line[5:]}")
    LIVE.mkdir(exist_ok=True)
    out = LIVE / f"todo.{datetime.date.today()}.txt"
    text = ["JP LIVE PLAY LIST | open lines a player can check in game", "Add per group: place <JP port or sea> | <job, ranks, items, ducats to bring>", ""]
    for folder, items in rows.items():
        text += [f"group {folder}", *items, ""]
    out.write_text("\n".join(text), encoding="utf-8")
    print(f"{sum(map(len, rows.values()))} checks in {len(rows)} groups -> {out.relative_to(ROOT)}")


def new(topic):
    topic = re.sub(r"[^a-z0-9-]+", "-", topic.lower()).strip("-")
    LIVE.mkdir(exist_ok=True)
    (LIVE / "shots").mkdir(exist_ok=True)
    out = LIVE / f"{datetime.date.today()}.{topic}.txt"
    if out.exists():
        sys.exit(f"{out.relative_to(ROOT)} exists")
    out.write_text(
        f"JP LIVE OBSERVATIONS | {topic} | {datetime.date.today()}\n\n"
        "observation 1 | <date, time JST> | world <server name> | <place>\n"
        "state <job, relevant skill ranks, equipment, ship, notable items>\n"
        "action <what was done, in order>\n"
        "seen <Japanese text as shown> = <English translation, numbers exact>  (chances: seen k of N <outcome>)\n"
        "shot resources.jp-live/shots/<date>/<file>.png\n", encoding="utf-8")
    print(out.relative_to(ROOT))


def main():
    a = sys.argv[1:]
    if a[:1] == ["todo"]:
        todo(a[1:])
    elif a[:1] == ["new"] and len(a) == 2:
        new(a[1])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
