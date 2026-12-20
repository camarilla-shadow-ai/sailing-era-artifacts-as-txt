# Sailing Era artifacts: rules

Do not use subagents but codex when it available. Economy tokens. Don't eat it all on this project.

Read `starting.point.txt` for context. These rules are strict. Exemplar group: `artifacts.c.skills/`.

## What an artifact is
- One owner file = one testable behavior or contract, implementable and verifiable in one focused session.
- Everything is plain text (`.txt`, UTF-8, LF, final newline, English). No spreadsheets, JSON, generators
  or links as a substitute for data. Short facts, one statement per line. No prose paragraphs.
- Group folder: `artifacts.<letter>.<topic>/`; the letter is the main group (a foundation ... p research),
  listed at the top of `artifacts.index.txt`. At most 20 main groups. A topic may have dotted
  subtopics, each its own flat folder with its own owner: `artifacts.i.craft.cooking/`,
  `artifacts.d.trade-goods.fabric.nanban/`.
- Owner: `artifacts.<letter>.<topic>/artifact.<NNNNN>.<client|server|shared>.<group>.<requirement>.txt`.
  Stable ID = `<side>.<group>.<requirement>`. Priority `NNNNN` is unique; a prerequisite has a lower
  priority than its dependents. IDs never change silently: rename only with the tool.
- Companion (data beside its owner): `<owner stem>.<english-name>.txt`, lowercase-hyphen name.
  One file per displayed name (ship, skill, item, port); same-name variants stay inside, each with
  edition and native ID. Big sets get `<owner stem>.resource-index.txt`. Oversized files split as
  `<stem>.<name>[1].txt`, `[2]` ... with `<stem>.<name>.txt` as the part directory.
- Group folders stay flat. Every owner is listed in `artifacts.index.txt` (`artifacts.py index --apply`).

## Owner lines, in this order
```
title <English subject>                           once, line 1
status <undone|processing|done|rejected>          once, line 2
depends <stable IDs, comma-separated, or none>    once, line 3
identity <NNNNN> <stable ID>                      once, line 4
term <term> = <meaning or unit>
fact <one UWO observation> [n]                    evidence; every fact cites a ref
rule <input> <condition> <observable result>      what Sailing Era does
data <named value, table row, or companion link>
output <repo path of a runtime asset this artifact produces>
asset <producer stable ID> | <reviewed asset path>
ref [n] <path or URL> | <exact record, row, field, section, revision>
test <Subject>_should_<outcome>_when_<condition>  NUnit; one per distinct outcome
open <one specific unresolved question>
```
- fact = what UWO did (evidence). rule = what we choose. Never mix them. A project choice
  says so: `rule Sailing Era choice: ...`. Unknown stays unknown; keep an `open` line for the gap
  even when the project picks a value.
- Thresholds: test the last failing and the first passing value.
- status `done` only after the tests ran and passed; record the result. A test name is planned work.

## Companion lines
- Line 1 `data Resource = <name>` (or `data Section` / `data Directory`), line 2 `data Parent = <owner path>`.
- Then only `data` lines. Catalogs sit between `data Begin = <subject> | Records <n>` and
  `data End = <subject>`; the count excludes reading guides. Explanation, rules and tests stay in the owner.

## Evidence
- Local sources first (`resources.skill/find-evidence/SKILL.md`), then the web. Cite the direct page, row,
  revision or snapshot. Search snippets are leads, not citations. Record failed lookups as `open`.
- Conflicting sources: cite both. Shared ancestry counts once. Source row count is not a name count.
- Translate everything to readable English; keep native IDs, edition, dates and numbers.
  Uncertain translation: mark it provisional.

## Workflow
0. Read `resources.skill/collect-facts/SKILL.md` and follow it.
1. Find the owner: `python3 resources.skill/artifacts/artifacts.py find <words>` or `artifacts.index.txt`.
   Extend the owner that already owns the outcome; otherwise `artifacts.py new ...` (status undone).
2. Keep stable IDs and existing project decisions. If a change invalidates a passed test, say what to recheck.
3. Rename or move only with `artifacts.py rename OLD NEW --apply` (it relinks everything).
4. Finish with `python3 resources.skill/artifacts/artifacts.py check <changed paths>`: 0 problems.
   Corpus-wide change: run `check` with no path.
5. Report: what was created, changed or checked; gaps filled; open questions (also on `open` lines).

## Root files and folders
- `starting.point.txt`: project context. Changes only when the project direction changes. Not a log,
  not a topic list.
- `artifacts.index.txt`: the map of owners. `map.txt`: shared asset and code locators (`Source N`).
- `current.task.txt`: temporary journal of a task spanning threads. Delete when done; a finished brief
  goes to `resources.history/`.
- `resources.skill/<name>/` (tracked): universal skills, a `SKILL.md` plus its scripts, for any AI. Only tools
  that serve fact collection: artifacts (artifacts.py), collect-facts, find-evidence, observe-jp-live.
  `.claude/skills` and `.agents/skills` are links to it.
- Other `resources.*` are local research material: git-ignored, never committed.
- One-off or stale scripts and finished sources move to `../sailing-era-artifacts-as-txt.archieves/`
  (same relative path) with a line in its `ARCHIVE.index.txt`.

## Stack
Headless C# authoritative server, C# SDL3 client, PostgreSQL with Dapper and Npgsql, NUnit.
Unit tests for rules and services, end-to-end tests across running hosts.
