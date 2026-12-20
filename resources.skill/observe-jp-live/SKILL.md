---
name: observe-jp-live
description: Plan, record and cite observations from the live Japanese UWO server: play list of open questions, observation file format, fact and ref lines. Use when the user mentions the JP server, in-game checks, screenshots or resources.jp-live.
---

OBSERVE THE JAPANESE LIVE SERVER AND CITE IT

The live JP server shows what no file holds: server-side results (fees, prices after trades,
success and drop outcomes, timers, rank gates, NPC answers). Each observation is first-hand
evidence and can close an open line. The client tables are already extracted; observe only
what the tables cannot tell.


0. START AND LOG IN (checked 2026-12-16: logged in, RTX 3090 about 62 FPS, vsync)
  resources.skill/observe-jp-live/run-jp-client.sh        also linked as ~/.local/share/uwo-proton/run-uwo-jp
Launcher: first button "ゲーム起動" (Start game). It patches the client in place first (the archive
copy resources.game.uwo.jp becomes the current JP client), then logs in by itself with the saved
trial account (no password typed), then world select and the character.
Only the JP client connects; EU and KR clients use nProtection and never connect.
The JP server refuses non-Japanese addresses: the game uses the HTTP proxy 192.168.0.168:8118
(Hiddify container, exits in Japan), set in the prefix registry (KOEI\GV Online\Login UseProxy,
ProxyServer) and in WinINET Internet Settings. Check the exit: curl -x http://192.168.0.168:8118 https://api.country.is/
First setup on a new machine (the prefix ~/.local/share/uwo-proton/prefix-jp already has it here):
  1. Needs GE-Proton11-14 and umu in ~/.local/share/uwo-proton (same as the offline Lisbon client).
  2. Export the login from the Windows PC that holds the trial account:
       ssh localadmin@192.168.0.209 'reg export "HKCU\Software\KOEI" gvo.reg /y'   then scp it here.
  3. Convert to UTF-8, set "GameFolder" to the Z:\ path of resources.game.uwo.jp, add the WinINET
     proxy (ProxyEnable=1, ProxyServer=192.168.0.168:8118), import with run-jp-client.sh --import FILE.
  4. Delete every copy of the .reg file: it holds the account tokens. Never commit it.
Screenshots for observations: python3 -c "from PIL import ImageGrab; ImageGrab.grab(xdisplay=':0').save('shot.png')"
or the player's own capture, into resources.jp-live/shots/<date>/.


1. RULES
- Decided 2026-12-16: screen only. Traffic is Blowfish-encrypted (VCE middleware, world server
  202.214.51.137:9068); decoding it is not pursued.
- Observe through the normal game client UI only. No memory readers, packet tools, bots, macros
  or modified clients on the live server: they break the operator's terms and risk the account.
- One observation = one action and what the screen showed. Copy numbers exactly.
- Note the edition: values are JP live, revision of that day. US or older values may differ;
  keep both as facts when they disagree.
- Chance: count trials. Write "k of N", never a guessed percent. N at least 20 for a rate.
- Threshold: find the last failing and the first passing value (matches the test rule).


2. PLAY LIST (prepared by a model before a session)
  python3 resources.skill/observe-jp-live/jplive.py todo [artifacts.<group> ...]
writes resources.jp-live/todo.<date>.txt: the open lines one can see in game (a fee, a menu, a rank
gate, a price, a chance, a message), by group. A keyword filter: drop false hits, then regroup by
place so one trip closes many:
  place <JP port or sea> | <what to bring: job, skill ranks, items, ducats>
  check <owner path>:<line> | <what to do> | <what to read off the screen>


3. RECORD (the player, or a model from screenshots)
  python3 resources.skill/observe-jp-live/jplive.py new <topic>      writes the skeleton
File resources.jp-live/<YYYY-MM-DD>.<topic>.txt; screenshots in resources.jp-live/shots/<date>/.
  observation <n> | <date, time JST> | world <server name> | <place>
  state <job, relevant skill ranks, equipment, ship, notable items>
  action <what was done, in order>
  seen <what the screen showed: Japanese text as shown, then English translation, numbers exact>
  shot <screenshot path>                                                    optional
Several trials of one action: one observation with "seen k of N <outcome>".


4. CITE
fact On the JP live server (<date>), <what the screen showed, in English, numbers exact>. [n]
ref [n] resources.jp-live/<date>.<topic>.txt | JP live, world <name>, observation <k>, <date>
Build the ref with: python3 resources.skill/collect-facts/cite.py <observation file> <line> --owner <ID>
Then remove the open line it answers, or narrow it to what is still unknown.
resources.jp-live/ is local research (git-ignored like every resources.* folder).
