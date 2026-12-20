#!/usr/bin/env python3
"""Find, inspect, check, rename and create Sailing Era artifacts. Run from anywhere.

  artifacts.py find WORD...            owners and companions whose name or title has every word
  artifacts.py show ID                 owner summary: header, companions, depends, dependents
                                       ID = priority (00701), stable ID or a path
  artifacts.py check [PATH...]         report every rule break (whole corpus when no path)
  artifacts.py check --summary         counts per problem kind only
  artifacts.py rename OLD NEW [--apply]
                                       OLD/NEW = owner path or stem, companion path, or group
                                       folder (several OLD NEW folder pairs allowed).
                                       Moves the owner with all its companions, fixes the
                                       identity line and rewrites every reference. Dry run
                                       unless --apply.
  artifacts.py move LISTFILE [--apply]
                                       move many companions at once; LISTFILE holds one
                                       "OLD NEW" path pair per line; NEW may belong to another
                                       owner (its data Parent line is updated)
  artifacts.py new GROUP PRIORITY STABLE_ID TITLE
                                       write an undone owner skeleton; GROUP = folder or b.skills,
                                       PRIORITY = 00720 or "next"
  artifacts.py index [--apply]       rebuild the group sections of artifacts.index.txt from the
                                       folders (after new, rename or moving folders)
  artifacts.py opens [PATH...] [--summary]
                                       every open line of the owners under PATH (corpus when no
                                       path) as path:line: text; --summary counts per folder
  artifacts.py leads ID|PHRASE [PHRASE...]
                                       where the evidence is: top files per local source family,
                                       artifacts that already mention it, archive index lines.
                                       ID alone searches the owner's title; several phrases = OR
Rules: AGENTS.md. Exit code 1 when check finds problems.
"""
import collections
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "AGENTS.md").is_file())
LABELS = "title status depends identity term fact rule data output asset ref test open".split()
STATUSES = {"undone", "processing", "done", "rejected"}
OWNER_NAME = re.compile(r"artifact\.(\d{5})\.((?:client|server|shared)\.[a-z0-9-]+\.[a-z0-9-]+)\.txt")
STABLE_ID = re.compile(r"(?:client|server|shared)\.[a-z0-9-]+\.[a-z0-9-]+")
TEST_NAME = re.compile(r"[A-Z][A-Za-z0-9]*_should_[a-z0-9_]+_when_[a-z0-9_]+")
TOPIC = r"[a-z0-9-]+(?:\.[a-z0-9-]+)*"
GROUP = re.compile(r"artifacts\.[a-z]\." + TOPIC)
LINK = re.compile(r"artifacts\.[a-z]\." + TOPIC + r"/artifact\.[A-Za-z0-9.\-\[\]_]+?\.txt")
CJK = re.compile(r"[぀-ヿ㐀-鿿가-힣]")
TEXT_FILES = ["artifacts.index.txt", "map.txt", "starting.point.txt", "AGENTS.md", "current.task.txt"]
TEXT_DIRS = ["resources.skill"]


class Owner:
    def __init__(self, path, lines):
        self.path = path
        self.rel = path.relative_to(ROOT).as_posix()
        self.stem = self.rel[:-4]
        self.lines = lines
        head = {l.partition(" ")[0]: l.partition(" ")[2] for l in lines[:4]}
        self.title = head.get("title", "")
        self.status = head.get("status", "")
        self.depends = [d for d in head.get("depends", "").split(", ") if d and d != "none"]
        ident = head.get("identity", "").split(" ")
        self.priority = ident[0] if ident else ""
        self.stable = ident[1] if len(ident) > 1 else ""


def read(path):
    return path.read_bytes().decode("utf-8", errors="replace").split("\n")


def files():
    for group in sorted(ROOT.glob("artifacts.*")):
        if group.is_dir() and GROUP.fullmatch(group.name):
            yield from sorted(group.iterdir())


def load():
    owners, companions = {}, []
    for path in files():
        if path.suffix != ".txt" or not path.is_file():
            continue
        with path.open("rb") as f:
            first = f.readline()
        if first.startswith(b"title "):
            owner = Owner(path, read(path))
            owners[owner.rel] = owner
        else:
            companions.append(path)
    return owners, companions


def resolve(owners, key):
    key = key.removesuffix(".txt").rstrip("/")
    for o in owners.values():
        if key in (o.priority, o.stable, o.stem, o.rel[:-4].split("/")[-1]) or key.endswith("/" + o.stem.split("/")[-1]):
            return o
    # companion path or stem: the owner is the longest matching stem
    matches = [o for o in owners.values() if (key + ".").startswith(o.stem + ".")]
    return max(matches, key=lambda o: len(o.stem)) if matches else None


# ---------------------------------------------------------------- find / show

def cmd_find(words):
    words = [w.lower() for w in words]
    if not words:
        sys.exit("find needs at least one word")
    for path in files():
        with path.open(encoding="utf-8", errors="replace") as f:
            first = f.readline().rstrip("\n")
        label = first.partition(" = ")[2] if first.startswith("data ") else first.partition(" ")[2]
        hay = (path.name + " " + label).lower()
        if all(w in hay for w in words):
            print(f"{path.relative_to(ROOT).as_posix()}  |  {label}")


def cmd_show(key):
    owners, companions = load()
    o = resolve(owners, key)
    if not o:
        sys.exit(f"no owner for {key}")
    count = collections.Counter(l.partition(" ")[0] for l in o.lines if l)
    print(f"{o.rel}\n  title    {o.title}\n  status   {o.status}\n  identity {o.priority} {o.stable}")
    print("  lines    " + ", ".join(f"{k} {count[k]}" for k in LABELS[4:] if count[k]))
    by_id = {x.stable: x for x in owners.values()}
    for d in o.depends:
        x = by_id.get(d)
        print(f"  depends  {d}" + (f"  ({x.priority} {x.status}) {x.rel}" if x else "  MISSING"))
    for x in sorted(owners.values(), key=lambda x: x.priority):
        if o.stable in x.depends:
            print(f"  needed by {x.priority} {x.stable} ({x.status})")
    mine = [p.relative_to(ROOT).as_posix() for p in companions
            if p.relative_to(ROOT).as_posix().startswith(o.stem + ".")]
    print(f"  companions {len(mine)}")
    for rel in mine[:25]:
        print("    " + rel)
    if len(mine) > 25:
        print(f"    ... {len(mine) - 25} more (artifacts.py find {o.stem.split('/')[-1]})")
    index = (ROOT / "artifacts.index.txt").read_text(encoding="utf-8")
    print("  index    " + ("listed" if o.rel in index else "NOT LISTED"))


# ---------------------------------------------------------------- check

def cmd_check(args):
    summary = "--summary" in args
    paths = {(ROOT / a).resolve().relative_to(ROOT).as_posix() for a in args if a != "--summary"}
    owners, companions = load()
    problems = collections.defaultdict(list)

    def report(kind, rel, message=""):
        problems[kind].append(f"{rel}: {message}" if message else rel)

    def wanted(rel):
        return not paths or any(rel == p or rel.startswith(p.rstrip("/") + "/") for p in paths)

    index = (ROOT / "artifacts.index.txt").read_text(encoding="utf-8")
    if not paths:
        folders = [g.name for g in ROOT.glob("artifacts.*") if g.is_dir()]
        for name in folders:
            if not GROUP.fullmatch(name):
                report("bad-group-folder", name, "must be artifacts.<letter>.<topic>[.<subtopic>]")
            elif name not in index:
                report("group-not-in-index", name)
        if len({n.split(".")[1] for n in folders if GROUP.fullmatch(n)}) > 20:
            report("too-many-main-groups", "artifacts.*", "at most 20 main group letters")
    seen_priority, seen_stable, seen_tests = {}, {}, {}
    for o in owners.values():
        seen_priority.setdefault(o.priority, []).append(o.rel)
        seen_stable.setdefault(o.stable, []).append(o.rel)
    by_id = {o.stable: o for o in owners.values()}

    def check_bytes(path, rel):
        data = path.read_bytes()
        if not data.endswith(b"\n"):
            report("no-final-newline", rel)
        if b"\r" in data:
            report("crlf", rel)
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            report("not-utf8", rel)
            return ""
        if CJK.search(text):
            report("untranslated-cjk", rel)
        return text

    def check_links(text, rel):
        for target in set(LINK.findall(text)):
            if not (ROOT / target).is_file():
                report("broken-link", rel, target)

    for o in owners.values():
        rel = o.rel
        if not wanted(rel):
            continue
        text = check_bytes(o.path, rel)
        check_links(text, rel)
        m = OWNER_NAME.fullmatch(o.path.name)
        if not m or (o.priority, o.stable) != m.groups():
            report("identity-vs-filename", rel, f"identity {o.priority} {o.stable}")
        heads = [l.partition(" ")[0] for l in o.lines[:4]]
        if heads != LABELS[:4]:
            report("header", rel, "first four lines must be title, status, depends, identity")
        if o.status not in STATUSES:
            report("status", rel, o.status)
        if len(seen_priority.get(o.priority, [])) > 1:
            report("duplicate-priority", rel, o.priority)
        if len(seen_stable.get(o.stable, [])) > 1:
            report("duplicate-stable-id", rel, o.stable)
        for d in o.depends:
            x = by_id.get(d)
            if not x:
                report("unknown-depends", rel, d)
            elif x.priority >= o.priority:
                report("depends-priority-order", rel, f"{d} has priority {x.priority}")
        if rel not in index:
            report("not-in-index", rel)
        last, refs, cited, labels = -1, [], set(), collections.Counter()
        for n, line in enumerate(o.lines[:-1] if o.lines[-1] == "" else o.lines, 1):
            label, _, value = line.partition(" ")
            if label not in LABELS or not value:
                report("bad-line", rel, f"line {n}: {line[:80]}")
                continue
            labels[label] += 1
            if LABELS.index(label) < last:
                report("label-order", rel, f"line {n}: {label} after {LABELS[last]}")
            last = max(last, LABELS.index(label))
            if label == "fact":
                nums = re.findall(r"\[(\d+)\]", value)
                if not nums:
                    report("fact-without-ref", rel, f"line {n}")
                cited.update(map(int, nums))
            elif label == "ref":
                m = re.match(r"\[(\d+)\] (.+?) \| (.+)", value)
                if not m:
                    report("ref-format", rel, f"line {n}")
                    continue
                refs.append(int(m[1]))
                target = m[2]
                if not target.startswith(("http://", "https://")) and not (ROOT / target).exists():
                    kind = "missing-local-source" if target.startswith(("resources.", "../")) else "missing-ref-path"
                    report(kind, rel, target)
            elif label == "test":
                if not TEST_NAME.fullmatch(value):
                    report("test-name", rel, value)
                elif value in seen_tests:
                    report("duplicate-test", rel, f"{value} also in {seen_tests[value]}")
                seen_tests.setdefault(value, rel)
        if refs != list(range(1, len(refs) + 1)):
            report("ref-numbering", rel, "refs must run [1], [2], ...")
        if cited - set(refs):
            report("fact-cites-missing-ref", rel, str(sorted(cited - set(refs))))
        if not labels["rule"]:
            report("no-rule", rel)
        if not labels["test"]:
            report("no-test", rel)

    stems = sorted((o.stem for o in owners.values()), key=len, reverse=True)
    for path in companions:
        rel = path.relative_to(ROOT).as_posix()
        if not wanted(rel):
            continue
        if path.suffix != ".txt":
            report("not-txt", rel)
            continue
        text = check_bytes(path, rel)
        check_links(text, rel)
        owner = next((s for s in stems if rel.startswith(s + ".")), None)
        if not owner:
            report("orphan-companion", rel, "no owner with this filename stem")
        lines = text.split("\n")
        if not lines[0].startswith("data ") or " = " not in lines[0]:
            report("companion-header", rel, "line 1 must be data Resource|Section|Directory = <name>")
        if len(lines) < 2 or not lines[1].startswith("data Parent = "):
            report("companion-header", rel, "line 2 must be data Parent = <owner path>")
        elif lines[1][14:] not in owners:
            report("companion-parent", rel, lines[1][14:])
        elif owner and lines[1][14:] != owner + ".txt":
            report("companion-parent", rel, f"parent {lines[1][14:]} but stem says {owner}.txt")
        open_section = None
        for n, line in enumerate(lines, 1):
            if line and not line.startswith("data "):
                report("companion-non-data-line", rel, f"line {n}: {line[:60]}")
                break
            if line.startswith("data Begin = "):
                if open_section:
                    report("begin-end", rel, f"line {n}: nested Begin")
                open_section = line[13:].split(" | ")[0].strip()
            elif line.startswith("data End = "):
                if open_section is None or open_section != line[11:].strip():
                    report("begin-end", rel, f"line {n}: End {line[11:60]} does not match Begin")
                open_section = None
        if open_section:
            report("begin-end", rel, f"Begin {open_section[:50]} never ends")

    total = sum(len(v) for v in problems.values())
    for kind in sorted(problems, key=lambda k: -len(problems[k])):
        print(f"{len(problems[kind]):6}  {kind}")
        if not summary:
            for item in problems[kind][:200]:
                print("        " + item)
            if len(problems[kind]) > 200:
                print(f"        ... {len(problems[kind]) - 200} more")
    scope = ", ".join(sorted(paths)) or "whole corpus"
    print(f"{total} problems in {scope} ({len(owners)} owners, {len(companions)} companions scanned)")
    sys.exit(1 if total else 0)


# ---------------------------------------------------------------- rename

def text_targets():
    yield from (p for p in files() if p.suffix == ".txt")
    yield from (ROOT / t for t in TEXT_FILES if (ROOT / t).is_file())
    for d in TEXT_DIRS:
        yield from (p for p in sorted((ROOT / d).rglob("*")) if "__pycache__" not in p.parts and p.suffix in (".txt", ".md", ".py"))


def rewrite(edit, apply):
    """Run edit(path, text) -> text over every text file; return the edited paths."""
    edited = []
    for path in text_targets():
        text = path.read_text(encoding="utf-8", errors="surrogateescape")
        updated = edit(path, text)
        if updated != text:
            edited.append(path.relative_to(ROOT).as_posix())
            if apply:
                path.write_text(updated, encoding="utf-8", errors="surrogateescape")
    for rel in edited[:50]:
        print(f"edit   {rel}")
    if len(edited) > 50:
        print(f"edit   ... {len(edited) - 50} more")
    return edited


def rename_groups(pairs, apply):
    for old, new in pairs:
        if not (ROOT / old).is_dir() or not GROUP.fullmatch(new) or (ROOT / new).exists():
            sys.exit(f"cannot rename group {old} -> {new}: old must exist, new must be free "
                     "and look like artifacts.<letter>.<topic>")
    mapping = dict(pairs)
    pattern = re.compile("|".join(re.escape(o) for o in sorted(mapping, key=len, reverse=True)) + r"(?![a-z0-9-]|\.[a-z0-9])")
    edited = rewrite(lambda path, text: pattern.sub(lambda m: mapping[m[0]], text), apply)
    for old, new in pairs:
        print(f"move   {old}/ -> {new}/")
        if apply:
            (ROOT / old).rename(ROOT / new)
    print(f"{len(pairs)} groups moved, {len(edited)} files edited" + ("" if apply else " (dry run; add --apply)"))
    print("then run artifacts.py index --apply (add a new main group letter to MAIN GROUPS first)")


def cmd_rename(args):
    apply = "--apply" in args
    args = [a.removesuffix(".txt").rstrip("/") for a in args if a != "--apply"]
    if len(args) >= 2 and len(args) % 2 == 0 and (ROOT / args[0]).is_dir():
        return rename_groups(list(zip(args[::2], args[1::2])), apply)
    if len(args) != 2:
        sys.exit("rename OLD NEW [--apply]  or  rename OLD_GROUP NEW_GROUP [OLD_GROUP NEW_GROUP ...] [--apply]")
    old, new = args
    owners, companions = load()
    owner = owners.get(old + ".txt")
    moves = []
    if owner:
        m = re.fullmatch(r"artifacts\.[a-z]\." + TOPIC + r"/artifact\.(\d{5})\.(" + STABLE_ID.pattern + ")", new)
        if not m:
            sys.exit("new owner stem must be artifacts.<letter>.<topic>/artifact.NNNNN.side.group.requirement")
        for o in owners.values():
            if o is not owner and (o.priority == m[1] or o.stable == m[2]):
                sys.exit(f"priority or stable ID already used by {o.rel}")
        moves.append((old + ".txt", new + ".txt"))
        for p in companions:
            rel = p.relative_to(ROOT).as_posix()
            if rel.startswith(old + "."):
                moves.append((rel, new + rel[len(old):]))
        id_change = (owner.stable, m[2]) if owner.stable != m[2] else None
        identity = (f"identity {owner.priority} {owner.stable}", f"identity {m[1]} {m[2]}")
    elif (ROOT / (old + ".txt")).is_file():
        moves.append((old + ".txt", new + ".txt"))
        id_change = identity = None
    else:
        sys.exit(f"{old}.txt not found")
    for src, dst in moves:
        if (ROOT / dst).exists():
            sys.exit(f"target exists: {dst}")
    # rewrite references: whole stem for an owner (covers companions), exact path for a file
    a, b = (old + ".", new + ".") if owner else (old + ".txt", new + ".txt")

    def edit(path, text):
        text = text.replace(a, b)
        if id_change:
            text = re.sub(r"^(depends .*)$", lambda mm: re.sub(
                r"(?<![\w.-])" + re.escape(id_change[0]) + r"(?![\w.-])", id_change[1], mm[1]), text, flags=re.M)
        if owner and path == owner.path:
            text = text.replace(identity[0] + "\n", identity[1] + "\n", 1)
        return text

    edited = rewrite(edit, apply)
    for src, dst in moves:
        print(f"move   {src} -> {dst}")
        if apply:
            (ROOT / dst).parent.mkdir(exist_ok=True)
            (ROOT / src).rename(ROOT / dst)
    print(f"{len(moves)} files moved, {len(edited)} files edited" + ("" if apply else " (dry run; add --apply)"))
    if owner and new.split("/")[0] != old.split("/")[0]:
        print("moved to another group: run artifacts.py index --apply")


def cmd_move(args):
    """Move many companion files in one pass. LISTFILE has one 'OLD NEW' pair of companion paths
    per line. Every reference is rewritten once; a moved file's data Parent line names the owner
    whose stem the NEW path starts with (that owner must already exist)."""
    apply = "--apply" in args
    args = [a for a in args if a != "--apply"]
    if len(args) != 1:
        sys.exit("move LISTFILE [--apply]")
    owners, _ = load()
    pairs = []
    for n, line in enumerate(Path(args[0]).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split()
        if len(parts) != 2:
            sys.exit(f"{args[0]}:{n}: expected 'OLD NEW'")
        old, new = (p if p.endswith(".txt") else p + ".txt" for p in parts)
        if old[:-4] + ".txt" in owners or not (ROOT / old).is_file():
            sys.exit(f"{args[0]}:{n}: {old} is not an existing companion")
        if (ROOT / new).exists():
            sys.exit(f"{args[0]}:{n}: target exists: {new}")
        parent = resolve(owners, new[:-4])
        if not parent or not new.startswith(parent.stem + "."):
            sys.exit(f"{args[0]}:{n}: no owner stem matches {new}")
        pairs.append((old, new, parent))
    if len({p[1] for p in pairs}) != len(pairs) or len({p[0] for p in pairs}) != len(pairs):
        sys.exit("duplicate OLD or NEW path in the list")
    mapping = {o: n for o, n, _ in pairs}
    edited = rewrite(lambda path, text: LINK.sub(lambda m: mapping.get(m[0], m[0]), text), apply)
    for old, new, parent in pairs:
        if apply:
            (ROOT / new).parent.mkdir(exist_ok=True)
            (ROOT / old).rename(ROOT / new)
            text = (ROOT / new).read_text(encoding="utf-8", errors="surrogateescape")
            text = re.sub(r"^data Parent = .*$", f"data Parent = {parent.rel}", text, count=1, flags=re.M)
            (ROOT / new).write_text(text, encoding="utf-8", errors="surrogateescape")
    print(f"{len(pairs)} companions moved, {len(edited)} files edited" + ("" if apply else " (dry run; add --apply)"))


# ---------------------------------------------------------------- new

def cmd_new(args):
    if len(args) < 4:
        sys.exit("new GROUP PRIORITY STABLE_ID TITLE")
    group, priority, stable, title = args[0], args[1], args[2], " ".join(args[3:])
    folders = [g for g in ROOT.glob("artifacts.*") if g.is_dir() and GROUP.fullmatch(g.name)
               and group in (g.name, g.name.split(".", 1)[1], g.name.split(".", 2)[2])]
    if not folders and GROUP.fullmatch("artifacts." + group.removeprefix("artifacts.")):
        folders = [ROOT / ("artifacts." + group.removeprefix("artifacts."))]
        folders[0].mkdir()
    if len(folders) != 1:
        sys.exit(f"unknown group {group}")
    owners, _ = load()
    used = {o.priority for o in owners.values()}
    if priority == "next":
        priority = f"{max(int(p) for p in used if p.isdigit()) + 1:05d}"
    if not re.fullmatch(r"\d{5}", priority) or priority in used:
        sys.exit(f"priority {priority} invalid or used")
    if not STABLE_ID.fullmatch(stable) or any(o.stable == stable for o in owners.values()):
        sys.exit(f"stable ID {stable} invalid or used (side.group.requirement, lowercase-hyphen)")
    path = folders[0] / f"artifact.{priority}.{stable}.txt"
    subject = "".join(w.capitalize() for w in re.split(r"[^a-z0-9]+", stable.split(".")[-1]) if w)
    path.write_text(
        f"title {title}\nstatus undone\ndepends none\nidentity {priority} {stable}\n"
        f"rule <input> <condition> <observable result>\n"
        f"test {subject}_should_<expected>_when_<condition>\n", encoding="utf-8")
    print(f"created {path.relative_to(ROOT).as_posix()}  (fill it in, then run artifacts.py index --apply)")


# ---------------------------------------------------------------- index

def cmd_index(args):
    """Rebuild the group sections of artifacts.index.txt from the folders on disk.
    Text before MAIN GROUPS is kept; main group names come from the MAIN GROUPS block;
    existing owner order inside a section is kept, new owners are appended, gone ones dropped."""
    apply = "--apply" in args
    path = ROOT / "artifacts.index.txt"
    blocks = path.read_text(encoding="utf-8").rstrip("\n").split("\n\n")
    head, names, order = [], {}, {}
    for b in blocks:
        first = b.split("\n")[0]
        if GROUP.fullmatch(first):
            for line in b.split("\n")[1:]:
                order.setdefault(line.split("/")[0], []).append(line)
        elif first == "MAIN GROUPS":
            for line in b.split("\n")[1:]:
                letter, _, name = line.partition("  ")
                names[letter.strip()] = name.strip()
        elif not re.match(r"[A-Z] \| ", first):
            head.append(b)
    owners, _ = load()
    by_folder = collections.defaultdict(list)
    for o in owners.values():
        by_folder[o.rel.split("/")[0]].append(o.rel)
    folders = sorted(g.name for g in ROOT.glob("artifacts.*") if g.is_dir() and GROUP.fullmatch(g.name))
    missing = sorted({f.split(".")[1] for f in folders} - set(names))
    if missing:
        sys.exit(f"add main group letters {missing} to the MAIN GROUPS block first")
    out = head + ["MAIN GROUPS\n" + "\n".join(f"{k}  {names[k]}" for k in sorted(names))]
    current = None
    for folder in folders:
        letter = folder.split(".")[1]
        if letter != current:
            out.append(f"{letter.upper()} | {names[letter]}")
            current = letter
        kept = [l for l in order.get(folder, []) if l in by_folder[folder]]
        kept += sorted(set(by_folder[folder]) - set(kept))
        out.append("\n".join([folder] + kept))
    text = "\n\n".join(out) + "\n"
    old = path.read_text(encoding="utf-8")
    print("artifacts.index.txt " + ("unchanged" if text == old else "updated" if apply else "would change (add --apply)"))
    if apply and text != old:
        path.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------- opens / leads

def cmd_opens(args):
    summary = "--summary" in args
    paths = [a for a in args if a != "--summary"]
    owners, _ = load()
    per_folder = collections.Counter()
    for o in sorted(owners.values(), key=lambda o: o.rel):
        if paths and not any(o.rel.startswith(p.rstrip("/").removesuffix(".txt")) for p in paths):
            continue
        for n, line in enumerate(o.lines, 1):
            if line.startswith("open "):
                per_folder[o.rel.split("/")[0]] += 1
                if not summary:
                    print(f"{o.rel}:{n}: {line[5:]}")
    if summary:
        for folder, n in per_folder.most_common():
            print(f"{n:5}  {folder}")
    print(f"{sum(per_folder.values())} open lines in {len(per_folder)} folders", file=sys.stderr)


SOURCES = [  # label, folder (relative to ROOT); evidence order: local first
    ("jp-live", "resources.jp-live"),
    ("jp-wiki", "resources.jp/wiki"),
    ("jp-gvdb", "resources.jp/gvdb"),
    ("jp-recipes", "resources.jp/recipes"),
    ("en-wiki", "resources.fandom/pages"),
    ("ivyro", "resources.ivyro/text"),
    ("nojoy", "resources.general/nojoy"),
    ("nojoy2", "resources.general/nojoy2"),
    ("general", "resources.general"),
    ("klankamakazee", "resources.klankamakazee"),
    ("walkerpedia", "resources.walkerpedia"),
    ("googledrive", "resources.googledrive"),
    ("quests", "resources.quests"),
    ("trade", "resources.trade"),
    ("us-client", "resources.uwo-client"),
    ("extracted", "resources.uwo-extracted"),
    ("decompiled", "resources.uwo-decompiled"),
]


def rg_counts(patterns, target, extra=()):
    cmd = ["rg", "-i", "-F", "-c", "--no-messages", *extra]
    for p in patterns:
        cmd += ["-e", p]
    out = subprocess.run(cmd + [str(target)], capture_output=True, text=True).stdout
    hits = []
    for line in out.splitlines():
        path, _, n = line.rpartition(":")
        if n.isdigit():
            hits.append((int(n), path))
    return sorted(hits, key=lambda h: (-h[0], h[1]))


def rg_first(patterns, path):
    cmd = ["rg", "-i", "-F", "-n", "-m", "1", "--no-messages"]
    for p in patterns:
        cmd += ["-e", p]
    out = subprocess.run(cmd + [path], capture_output=True, text=True).stdout.strip()
    return out.split("\n")[0][:160]


def cmd_leads(args):
    if not args:
        sys.exit("leads ID|PHRASE [PHRASE...]")
    if not shutil.which("rg"):
        sys.exit("leads needs ripgrep (rg)")
    patterns = args
    if len(args) == 1 and re.fullmatch(r"\d{5}|" + STABLE_ID.pattern, args[0]):
        owners, _ = load()
        o = resolve(owners, args[0])
        if not o:
            sys.exit(f"no owner for {args[0]}")
        patterns = [o.title]
        print(f"owner {o.rel}  (searching its title; give phrases for a sharper search)")
    print("phrases: " + " | ".join(patterns))
    seen = set()
    for label, folder in SOURCES:
        target = ROOT / folder
        if not target.exists():
            continue
        extra = ["-g", "*.txt", "-g", "*.tsv", "-g", "*.c"]
        if label == "general":
            extra += ["-g", "!nojoy/**", "-g", "!nojoy2/**"]
        hits = [h for h in rg_counts(patterns, target, extra) if h[1] not in seen]
        if not hits:
            continue
        seen.update(h[1] for h in hits)
        print(f"\n[{label}] {len(hits)} files")
        for n, path in hits[:5]:
            rel = Path(path).relative_to(ROOT).as_posix()
            print(f"  {n:4}  {rel}\n        {rg_first(patterns, path).partition(':')[2]}")
    hits = rg_counts(patterns, ROOT, ["-g", "artifacts.*/**"])
    print(f"\n[artifacts already mentioning it] {len(hits)} files")
    for n, path in hits[:8]:
        print(f"  {n:4}  {Path(path).relative_to(ROOT).as_posix()}")
    archive = ROOT.parent / (ROOT.name + ".archieves") / "ARCHIVE.index.txt"
    if archive.exists():
        lines = [l for l in archive.read_text(encoding="utf-8", errors="replace").splitlines()
                 if any(p.lower() in l.lower() for p in patterns)]
        print(f"\n[archive index] {len(lines)} lines (restore with mv, see resources.skill/collect-facts/SKILL.md)")
        for l in lines[:8]:
            print("  " + l[:200])


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, args = sys.argv[1], sys.argv[2:]
    {"find": cmd_find, "check": cmd_check, "rename": cmd_rename, "move": cmd_move, "new": cmd_new, "index": cmd_index,
     "opens": cmd_opens, "leads": cmd_leads,
     "show": lambda a: cmd_show(a[0] if a else sys.exit("show ID"))}.get(
        cmd, lambda a: sys.exit(f"unknown command {cmd}; see --help"))(args)


if __name__ == "__main__":
    main()
