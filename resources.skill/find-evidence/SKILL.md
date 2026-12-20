---
name: find-evidence
description: Map of local UWO evidence (JP wiki, GVDB, EN wiki, nojoy, Ivyro, klankamakazee, WalkerPedia, Google Drive, clients), coverage notes and the exact ref line format. Use when looking for or citing evidence.
---

FIND AND CITE EVIDENCE

All folders below are local and git-ignored. Every converted record starts with a locator
line naming the original file and record; cite that locator in the artifact ref line.
Machine-translated records say so. Read a collection's coverage note before claiming
that something is complete or missing.

WHERE THINGS ARE
resources.jp/wiki/<page>.txt              Japanese wiki, translated, one page per file
resources.jp/wiki.index.txt               page titles
resources.jp/gvdb/<export>.txt            Japanese GVDB exports: quests, items, towns, trade,
                                          FS builds, recipes; gvdb.exports.txt has headers and hashes
resources.jp/recipes/<page>.txt           archived GVDB recipe pages, translated
resources.fandom/pages/<page>.txt         English wiki, one page per file
resources.fandom/pages.index.txt          title, page.id, revision
resources.fandom/images.index.txt         wiki images and the pages using them
resources.general/nojoy/<table>.txt       Korean nojoy database, translated; quest/<id>.txt per quest
resources.general/nojoy2/<table>.txt      second nojoy snapshot (dhoSQL)
resources.general/source.*.txt            saved guides, spreadsheets and captures
resources.uwo-client/english-tables/      official English client tables
resources.uwo-extracted/                  assets and tables extracted from the client
                                          (see resources.skill/find-evidence/SKILL.md)
resources.quests/national-story/          national story chapters
resources.quests/workbooks/               quest spreadsheets with picture anchors
resources.trade/                          saved trade guides
resources.klankamakazee/<table>.txt       klankamakazee.com UWO database (US names): market prices,
                                          item shops, items, skills, aides, archives, collectibles,
                                          discoveries, sea areas, shipbuilding tool; see its sources.txt
resources.walkerpedia/sheet.NN.<tab>.txt  WalkerPedia US community workbook: all discoveries with skill
                                          ranks and routes, landings, ships, formulas (sea speed-up),
                                          links to JP GVDB IDs; see its sources.txt
resources.jp-live/<date>.<topic>.txt      first-hand observations on the JP live server
                                          (resources.skill/observe-jp-live/SKILL.md)
resources.history/                        finished task briefs (context only, never cited)

COVERAGE NOTES
resources.jp/sources.txt
resources.fandom/sources.txt
resources.general/report.coverage.txt
resources.klankamakazee/sources.txt
resources.walkerpedia/sources.txt
resources.uwo-extracted/artifact-sources.txt   research map by mechanic, with lookup examples

SEARCH
python3 resources.skill/artifacts/artifacts.py leads "<english name>" "<native ID>"   all families at once
grep -ril 'sail handling' resources.general/nojoy/
grep -il 'caravel' resources.jp/wiki.index.txt
rg -i 'shipbuilding|build_info' resources.uwo-extracted/artifact-source-index.tsv

CITING
ref [1] resources.jp/wiki/Skill__List.txt | JP wiki Skill/List, snapshot 2026-11-26, row Accuracy
ref [2] resources.fandom/pages/Accuracy.txt | EN wiki revision 118093, effects section
ref [3] resources.general/nojoy/recipe.txt | nojoy / recipe / id=9426 / required_Skill
Keep native IDs, units, region and language. Cite both sides of a conflict.

WEB
After the local pass, search English, Japanese or Korean names. Open the page itself; a
snippet is a lead. Prefer official manuals, patch notes and first-hand observations. Cite
the page, section and date, or an archived revision when the page is gone. Record a failed
lookup as an open line with the exact question.

ORIGINALS
Original sqlite, html, xlsx and json files and the converters that produced the English
text are in ../sailing-era-artifacts-as-txt.archieves/ (see resources.skill/collect-facts/SKILL.md).


UWO CLIENT: EXTRACTED ASSETS AND DECOMPILED CODE
Reference only; nothing from UWO ships with Sailing Era. Paths start at the repository root.
Offline Lisbon walk-around client: ../sailing-era-artifacts-as-txt.archieves/resources.game.uwo/GVOnline2.readme.txt

CLIENT 2. LOOK AT ASSETS IN THE BROWSER (resources.uwo-extracted/)

resources.uwo-extracted/browse/index.html        catalog of everything extracted: images,
                                                 icons, models, hulls, characters, audio; search box
resources.uwo-extracted/lisbon-offline.html      3D WebGL view of the Lisbon scenes
resources.uwo-extracted/town-map/city-NNN.html   town map of one city (255 cities;
                                                 city-001 Seville, city-002 Lisbon); find others by title:
                                                 grep -l '<title>Lisbon' resources.uwo-extracted/town-map/*.html
resources.uwo-extracted/environment/*.html       ports, landmarks, wonders, sky, portraits,
                                                 faces, character bodies and models,
                                                 lisbon-npc-locations
resources.uwo-extracted/world/world-coast-and-ports.png   world chart with coast and ports
../sailing-era-artifacts-as-txt.archieves/resources.game.uwo/offline-tests/character-assets/local-bodies.png   recovered body shapes


CLIENT 3. OPEN FILES DIRECTLY

resources.uwo-extracted/map.txt                  what each folder holds (paths start inside
                                                 resources.uwo-extracted/)
resources.uwo-extracted/artifact-sources.txt     research map by game mechanic; start here
                                                 when looking for evidence for an artifact
areas/<id>/static.glb       town and area geometry (672 areas); textures in areas/textures/
models/named-characters/*.glb, models/meshes/    character and object meshes
ships/*.obj                 ship meshes
terrain/, world/            height grids, sailing grid, coordinates.tsv, npc-evidence.tsv
groups/                     raw archive groups: tables (.jsonl), images (.png), audio (.ogg)
groups/images/sb/b758fd9a61d9dc1b381e/   inventory icons, 48x48; manifest.json maps each
                            block to (group, native ID); group 0-5 equipment, 6 aux_sail,
                            7 cannon, 8 additional_armor, 9 special_equipment, 10 figurehead,
                            11 emblem, 19 map, 23 decoration, 25 ship_decoration,
                            26 crew_equipment, the rest item. Same-name colour variants are
                            separate native IDs with separate blocks. The client keys an icon by
                            (id / 100000, id % 100000): resources.uwo-decompiled/c/005654a0.c and
                            c/00565470.c. No file names exist; names come from the item tables.
                            Item companions cite them as data Icon = <table> <id> | <block path>.
groups/images/sc/4035df64cf565f203ca8/   second icon archive, 48x48,
                            keyed by (group, record ID) of its table: 0 trade_good, 1 ship,
                            2 armor_texture (hull panels), 5 tavern_menu, 9 tarot_card,
                            11 discovery, 13 pet, 17 colony_building, 18 colony_decoration,
                            25 treasure_relic, 32 legacy_information (matched by record count,
                            ID range and picture; other groups unresolved).
Japanese and Korean clients: ../sailing-era-artifacts-as-txt.archieves/resources.uwo-extracted.jp/
                            and .kr/ (README.txt in each); same layout, tables and archives.
                            Japanese names in slot 0, Korean in slot 1.
item-icons/<artifact folder>/<companion name>.<table>-<id>.png   the same icons as named
                            hard links grouped by artifact folder; unlinked.<table>/ holds
                            icons no companion uses; index.tsv lists every link
Models open in Blender (File > Import > glTF or Wavefront OBJ) or any glTF viewer. Blender is
not installed yet. Text tables: grep or rg, for example
  grep -ril --include='*.jsonl' 'caravel' resources.uwo-extracted/groups


CLIENT 4. READ THE DECOMPILED CLIENT (resources.uwo-decompiled/)

c/<address>.c           C pseudocode, one function per file (87,558 functions)
functions.tsv           addresses and names
strings.tsv, string-references.tsv   find a UI text, then the functions that use it
project/uwo.gpr         open in Ghidra 12.2 (installed in ~/.cache/uwo-ghidra)
Rerun or resume: bash ../sailing-era-artifacts-as-txt.archieves/resources.game.uwo/decompile-client.sh --setup
  (../sailing-era-artifacts-as-txt.archieves/resources.game.uwo/decompile-client.readme.txt)
Cite: ref [n] resources.uwo-decompiled/c/0073cc20.c | function 0073cc20, <branch>


CLIENT 5. RE-EXTRACTING

The extraction scripts (script.extract-uwo*.py, script.map-uwo*.py and others) are archived in
../sailing-era-artifacts-as-txt.archieves/resources.tools/. Restore one with mv
(resources.skill/collect-facts/SKILL.md) only when the extraction must be redone.
