---
name: artifacts
description: artifacts.py usage: find, show, new, rename, move, index, check, opens, leads. Use before creating, renaming or moving any artifact file, and to finish every change with check 0 problems.
---

MANAGE ARTIFACTS: FIND, INSPECT, CREATE, RENAME, CHECK

The rules for what goes inside an artifact are in AGENTS.md. This note explains the helper
that finds, creates, renames and checks artifact files so nobody has to relink by hand.
Run every command from the repository root. The helper changes files only in the
artifacts.* folders and the root text files (artifacts.index.txt, map.txt, ...).

  python3 resources.skill/artifacts/artifacts.py <command> ...
  python3 resources.skill/artifacts/artifacts.py --help


1. FIND AN ARTIFACT

  python3 resources.skill/artifacts/artifacts.py find rank cap
  python3 resources.skill/artifacts/artifacts.py find salvage
Lists every owner and companion whose filename or title contains all the words, one per line:
  artifacts.c.skills/artifact.00701.server.progression.skill-rank-cap.txt  |  Skill rank cap
For a full-text search use grep: grep -rl 'Senior Officer' artifacts.c.skills
For topics, artifacts.index.txt lists every owner by group plus frequent lookups.


2. SEE WHAT AN OWNER IS CONNECTED TO

  python3 resources.skill/artifacts/artifacts.py show 00701
  python3 resources.skill/artifacts/artifacts.py show server.progression.skill-rank-cap
Prints the title, status and identity; how many facts, rules, tests and open lines it has;
each dependency with its status; every owner that depends on it ("needed by"); its companion
files; and whether artifacts.index.txt lists it. Use it before editing to see what a change
can affect.


3. CREATE A NEW OWNER

First check with find that no owner already covers the behavior; extend that one if it does.
  python3 resources.skill/artifacts/artifacts.py new artifacts.c.skills next server.progression.skill-reset "Skill reset"
Arguments: topic folder (artifacts.c.skills or c.skills), priority ("next" = highest priority + 1, or an
explicit five-digit number lower than its dependents), stable ID side.group.requirement,
title. It writes an undone skeleton:
  artifacts.c.skills/artifact.00716.server.progression.skill-reset.txt
Then fill in depends, facts, rules, data, refs, tests and open lines, and run
artifacts.py index --apply to list it.
A topic may have dotted subtopics, each its own flat folder with its own owner, for example
artifacts.i.craft.cooking or artifacts.d.trade-goods.fabric.nanban. new creates a missing folder.
A companion is created by hand: copy the owner's filename stem, add .<english-name>.txt,
start it with "data Resource = <name>" and "data Parent = <owner path>".


4. RENAME OR MOVE

Never rename artifact files with mv; links and depends lines would break.
  python3 resources.skill/artifacts/artifacts.py rename OLD NEW            dry run: lists every move and edit
  python3 resources.skill/artifacts/artifacts.py rename OLD NEW --apply    does it
OLD and NEW are paths with or without .txt.
- Owner: the owner moves with all its companions, its identity line is updated, and every
  file that names the old path or the old stable ID (depends lines) is rewritten.
    rename artifacts.c.skills/artifact.00701.server.progression.skill-rank-cap \
           artifacts.c.skills/artifact.00701.server.progression.skill-rank-limit
- One companion: only that file moves and its links are rewritten.
    rename artifacts.c.skills/artifact.00694.shared.catalog.skills.accuracy.txt \
           artifacts.c.skills/artifact.00694.shared.catalog.skills.cannon-accuracy.txt
- Another group: give the new folder in NEW, then run artifacts.py index --apply.
- A whole topic folder, for example to another main group (several pairs in one run):
    rename artifacts.g.passenger-liners artifacts.f.passenger-liners --apply
  Then run artifacts.py index --apply. A new main group letter must first be added to the
  MAIN GROUPS block at the top of artifacts.index.txt.
It refuses when the new priority, stable ID or file already exists.

Many companions to other owners in one pass (for example splitting a register by family):
  python3 resources.skill/artifacts/artifacts.py move LISTFILE            dry run
  python3 resources.skill/artifacts/artifacts.py move LISTFILE --apply    does it
LISTFILE is a plain text file outside the repository with one "OLD NEW" pair of companion
paths per line. Each NEW path must start with the stem of an existing owner; that owner
becomes the file's data Parent. Every link to a moved file is rewritten once. It refuses
when an OLD file is not a companion or a NEW file already exists.


5. KEEP THE INDEX IN STEP

  python3 resources.skill/artifacts/artifacts.py index            shows whether the index is out of date
  python3 resources.skill/artifacts/artifacts.py index --apply    rewrites the group sections
Rebuilds the group sections of artifacts.index.txt from the folders on disk: every owner
under its folder, folders under their main group heading. The text above MAIN GROUPS
(frequent lookups, examples) and the main group names are kept as written.


6. OPEN QUESTIONS AND EVIDENCE LEADS

  python3 resources.skill/artifacts/artifacts.py opens --summary             open lines per folder
  python3 resources.skill/artifacts/artifacts.py opens artifacts.c.skills    each open line as path:line: text
  python3 resources.skill/artifacts/artifacts.py leads 00701                 search the owner's title
  python3 resources.skill/artifacts/artifacts.py leads "special lab" "2037"  phrases, OR-ed, case-insensitive
leads needs rg. It lists the top five files per local source family (JP live, JP wiki, GVDB,
EN wiki, Ivyro, nojoy, klankamakazee, WalkerPedia, Google Drive, clients, decompiled code) with
the first matching line, then the artifacts that already mention the phrase and the matching
lines of the archive index. The full loop: resources.skill/collect-facts/SKILL.md


7. CHECK BEFORE YOU FINISH

  python3 resources.skill/artifacts/artifacts.py check artifacts.c.skills      one group or file
  python3 resources.skill/artifacts/artifacts.py check                           whole corpus (about 6 s)
  python3 resources.skill/artifacts/artifacts.py check --summary                 counts only
Reports every problem at once, grouped by kind, and exits with 1 if there is any. The goal
is "0 problems". What it checks:
- every file: UTF-8, LF, final newline, no untranslated Japanese or Korean, every artifact link
  points to an existing file
- owners: first four lines title/status/depends/identity; identity matches the filename;
  unique priority, stable ID and test names; depends exist and have a lower priority; labels
  in the AGENTS.md order; every fact cites a ref that exists; refs numbered [1], [2], ...;
  ref paths exist; at least one rule and one test; test names Subject_should_x_when_y;
  listed in artifacts.index.txt
- companions: an owner with the same filename stem exists; lines 1-2 are the data header
  and data Parent; only data lines; every data Begin has its matching data End

Ship catalogs have one extra check. After editing artifacts.e.shipbuilding, artifacts.e.ships, artifacts.e.ship-skills
or artifacts.d.items-fs-parts, run:
  python3 resources.skill/artifacts/script.verify-fs-catalog.py
It reads only the artifact text and checks that cities, shipyards, ships, build orders,
supplies and ship-skill recipes refer to each other consistently. Acceptance artifact 00485
cites it.
