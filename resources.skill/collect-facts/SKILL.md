---
name: collect-facts
description: Collect cited UWO facts into one Sailing Era artifact owner (or one group), close open lines, check 0 problems. Use when the user asks to fill, drain, research, extend or verify an artifact, a group or open questions.
---

COLLECT FACTS: THE LOOP ANY MODEL CAN RUN

For any agent (Claude, Codex, Qwen, Grok ...). Follow the steps literally. Rules for what goes
inside a file are in AGENTS.md; this skill is the working loop. Run commands from the repository
root. One run = one owner (a "card"). Small cards beat long sessions.


0. NEVER
- Never rename or move artifact files with mv. Use artifacts.py rename / move.
- Never delete an existing fact, rule, test or ref. Never change a "rule Sailing Era choice" the
  user made. Never set status done (only after real NUnit runs pass).
- Never write a fact without a ref. Never cite a search snippet; open the page or file itself.
- Never ask the user what a local source can answer: run leads first.
- Never write prose paragraphs, Markdown, JSON or tables in artifacts. One statement per line.
- Never edit files outside your card (other owners, artifacts.index.txt by hand, AGENTS.md,
  starting.point.txt). Need a change there: write it in your report.
- Never commit unless the user asked for commits in this thread.
- No subagents. Codex lanes only when the lead (Claude) runs them:
  /home/jaime/projects.active/a.common.tools/howto.claude.rules.codex.gpt-6.2-sol.txt


1. PICK A CARD
  python3 resources.skill/artifacts/artifacts.py opens --summary          open questions per folder
  python3 resources.skill/artifacts/artifacts.py opens artifacts.c.skills  every open line of a group
  python3 resources.skill/artifacts/artifacts.py find <words>              owner by name
Prefer: a task file the user named (current.task.txt, task.*.txt), else the group order in
task.drain-by-group.txt, else the owner with most open lines in the user's topic.


2. READ THE CARD (one command gives everything)
  python3 resources.skill/collect-facts/card.py <ID> --full
Prints the owner file, line counts, the next free ref number, the decisions already made
(rule Sailing Era choice ...: keep them), and for every open line the names in it with the best
local source files. Then read two or three companions (artifacts.py show <ID> lists them).
Exemplar of good style: artifacts.c.skills/artifact.00701.server.progression.skill-rank-cap.txt


3. FIND EVIDENCE (local first)
  python3 resources.skill/artifacts/artifacts.py leads <ID>                       search the owner title
  python3 resources.skill/artifacts/artifacts.py leads "special lab" "2037"       phrases, OR-ed
Use English name, US client ID, Japanese name and Korean name as separate phrases. leads prints
the best files per source family, the artifacts that already mention it, and archive index lines.
Open each lead and read the exact row or section around the hit:
  rg -n -i '<name>' FILE            then  sed -n 'A,Bp' FILE
Build the ref line from the file and line you read (never type it by hand):
  python3 resources.skill/collect-facts/cite.py FILE LINE --owner <ID>
Source map and coverage notes: resources.skill/find-evidence/SKILL.md
Strength order for mechanics: client tables and decompiled code > JP live observation >
JP wiki / GVDB > Ivyro, klankamakazee, WalkerPedia > EN wiki > player comments (dated).
For names: US client name first; JP and KR names as native ID lines.
Web only after the local pass; then cite the page itself with date or revision.


4. WRITE LINES (templates; keep the AGENTS.md order of labels)
fact <what UWO did, one statement, numbers and units> [n]
fact <same subject, other source disagrees: give its value> [m]          conflict: both stay
ref [n] <path> | <edition, page or table, revision or snapshot date, row or line numbers>
rule <input> <condition> <observable result>                             what Sailing Era does
rule Sailing Era choice: <decision>                                      when sources are silent
test <Subject>_should_<outcome>_when_<condition>                         one per distinct outcome
open <one specific question still unanswered>
Decision table:
  source states it                 -> fact + ref
  two sources disagree             -> two facts, two refs; rule picks one; open stays
  no source, design needs a value  -> rule Sailing Era choice (fair, player-friendly) + open stays
  lookup failed                    -> open "No source found for X (searched: A, B, C)"
  open answered by a fact          -> delete that open line only then
  threshold                        -> tests at the last failing and the first passing value
Number refs [1], [2] ... in order, continuing from the highest. Translate to plain English;
uncertain translation: write "(provisional translation)".
Data catalogs go to companions (only data lines, data Begin/End with record count).


5. PROJECT DECISIONS THAT ALWAYS APPLY (from the user)
- Fair and player-friendly when unsure; real-world logic when assuming how something works.
- No gacha, lottery tickets, random boxes or cash shop. Former cash-shop items become quest
  rewards or are dropped. Useful bags (inventory +1) stay; random-content boxes go.
- English remake: US names; JP and KR data kept when the US edition lacks it.
- Sailing Era is original: our text, quests, art. UWO data is evidence only.


6. CHECK AND REPORT
  python3 resources.skill/artifacts/artifacts.py check <changed paths>     must print 0 problems
  python3 resources.skill/artifacts/artifacts.py index --apply             only after new or rename
  python3 resources.skill/artifacts/script.verify-fs-catalog.py            after ships, ship-skills, fs-parts
Fix only what check reports. Then report in this shape:
  CARD <ID> | facts +a | rules +b | tests +c | opens closed d, added e | check 0 problems
  sources used: <list>   failed lookups: <list>   proposed changes outside the card: <list>
A task spanning threads: one Progress line in its task file (date, step, counts).


7. BULK WORK AND THE ARCHIVE
Write a one-off script in ../sailing-era-artifacts-as-txt.archieves/resources.tools/<task>-steps/,
run it from the repository root, check 0 problems, then add one line to
../sailing-era-artifacts-as-txt.archieves/ARCHIVE.index.txt: date | path | what it does.
Before writing a new script, look for an older one doing the same kind of join:
  grep -i '<keyword>' ../sailing-era-artifacts-as-txt.archieves/ARCHIVE.index.txt
Examples there: seas-steps (load, match by name and box, write companions), titles-steps
(fill condition lines, place JP rows, back-links), trade-step4..7, script.gathering-split.
Codex briefs that passed: ../sailing-era-artifacts-as-txt.archieves/codex/gathering-split/*.brief.txt
A source whose facts are all in artifacts moves to the archive under the same relative path:
  grep -rn '<name>' artifacts.* map.txt resources.skill        nothing may still need it
  mv <path> ../sailing-era-artifacts-as-txt.archieves/<path>
  echo "$(date +%F) | <path> | <reason>" >> ../sailing-era-artifacts-as-txt.archieves/ARCHIVE.index.txt
Restore: mv it back. Originals (sqlite, html, xlsx, json) and their converters are archived there.


8. JAPANESE LIVE SERVER
Observations from the live JP server answer open lines no file can. Protocol:
resources.skill/observe-jp-live/SKILL.md


9. ARGUMENTS (when called as /collect-facts <argument>)
- owner ID or stable ID (`00701`, `server.progression.skill-rank-cap`): run that one card.
- group folder (`artifacts.c.skills`): `python3 resources.skill/artifacts/artifacts.py opens <folder>`,
  then one card per owner, most open lines first; report after each card.
- `jp-live <file>`: convert observations in `resources.jp-live/` into facts and refs
  (`resources.skill/observe-jp-live/SKILL.md` section 4), close the answered opens.
- `jp-live todo`: `python3 resources.skill/observe-jp-live/jplive.py todo`, then group it by place.
- nothing: ask which card, offering the top three folders of `artifacts.py opens --summary`.

Economy: no subagents; read only the lines `leads` points to (`sed -n`), not whole sources.
