# HowTo: Cheat Sheet

Everything you can run in this repo. All commands are run from the **repo root**.
Generated `*.html` files are git-ignored.

```bash
pip install -r requirements.txt                 # core: attrs, PyQt6, pytest
pip install beautifulsoup4 requests tqdm        # only for scrapers
```

---

## 1. Character sheets: `run_character_creator.py`

```bash
python run_character_creator.py                       # CHARACTERS and TEST_CHARACTERS in builds/catalog.py
python run_character_creator.py --example             # every build in builds/examples/ instead
python run_character_creator.py --feature-tags --probability-tables
```

| Flag | Effect |
|---|---|
| `--example` | Build the `EXAMPLES` in `builds/catalog.py` instead of its `CHARACTERS` and `TEST_CHARACTERS` |
| `--feature-tags` | Show tag chips (duration, range, save DC, Damage/Heal/…) next to features. The Trigger tag (Passive, Action, Bonus Action, Reaction, After Short Rest, After Long Rest) is always shown |
| `--source-text` | Print the raw rules text instead of the improved descriptions |
| `--probability-tables` | Add tables of success chances for save DCs, spell attacks and weapon attacks |
| `--interactive` | Write the interactive sheet instead of the printable one: `interactive/character.html` in each character's folder, a single page for the screen showing only what the character has at its current level, with clickable uses, HP, slots and conditions, saved in the browser |

**Output:** `Output/<class>_<subclass>_<name>/` (prefixed with `example_` for examples), plus `Output/_blank_template/`.

---

## 2. Create or edit a build

| Want to… | Do |
|---|---|
| Build a character in a GUI | `python run_character_creator_ui.py` → **Preview code** / **Generate** writes `builds/generated/<Name>.py` |
| Tweak an existing build in the GUI | `python run_character_creator_ui.py --load-build builds/characters/<File>.py` (or the **Load build…** button) |
| Write one by hand | Copy `builds/examples/_template.py` → `builds/characters/<Name>.py` and follow the TODOs |
| Include it in `run_character_creator.py` | Add the build's class to `builds/catalog.py`: import the module and add `"<Name>": <module>.<Class>` to `CHARACTERS` |
| Add an example build | Put it in `builds/examples/` and add the build's class to the `EXAMPLES` tuple in `builds/catalog.py` |

Notes: the GUI tabs are Basics / Level features / Equipment / Advanced. Multiclass builds aren't supported in the GUI yet.

---

## 3. Party, item & monster sheets

```bash
python run_build_groups.py                 # joint features/spells/items/weapons pages for the party
python run_build_groups.py --level 4       # only features/spells gained at level 4
python run_build_groups.py --level 4-6     # inclusive level range
python run_item_sheets.py                  # every function in ITEM_SHEETS (builds/catalog.py)
python run_monster_sheets.py Greypaw       # a printable sheet for every monster whose name holds "Greypaw"
python run_monster_sheets.py "Adult Red Dragon" Lich
python run_monster_sheets.py Wolf --exact  # only the monster called exactly "Wolf"
python run_monster_sheets.py "Goblin Warrior" --exact --count 3   # one sheet for three goblins
python run_monster_sheets.py --encounter goblin_warband_ambush     # a sheet per monster line of an encounter
```

| Script | Output |
|---|---|
| `run_build_groups.py` | `Output/BuildGroups/<group>[_levelN]/`, for a group of Curse of the Lich: `--group post_kivi_death` (default: the party with Plös, without Kivi) or `not_obmar` (the original party minus Obmar) |
| `run_item_sheets.py` | `Output/ItemSheets/…`. To add a sheet, add a function that returns an `ItemSheet` (`building/item_sheet.py`) to a module in `builds/item_sheets/` and list it in `ITEM_SHEETS` in `builds/catalog.py` |
| `run_monster_sheets.py` | `Output/MonsterSheets/<name>.html`, one per monster, official or homebrew (`<name>_x3.html` for a group); an encounter's in `Output/MonsterSheets/<encounter id>/`. A name matching more than 12 monsters is refused (be more specific, or `--exact`) |

**Monster sheets** are laid out like the character sheets and made to be printed and marked during a fight: HP to fill in (with the Bloodied threshold), AC, Initiative and its score, Speed, CR with XP and Proficiency Bonus, Exhaustion (unless immune), Death Saves (only for a monster that makes them), Concentration (for a spellcaster), a Notes box, condition boxes (immunities struck through), ability tiles with saves, every skill, then its traits, actions, bonus actions, reactions and legendary actions, with a box per daily use, a box for a recharge and three for legendary actions per round. A monster that casts spells ends with a Spells section: a full spell card for each spell its abilities cast. A simple monster fits on one page.

**Group sheets** (`--count N`, or an encounter line with a `count`) print the stat block once for several identical monsters. A roster has a row per creature ("Goblin Warrior 1", numbered as the combat simulator numbers them) for its HP, Temp HP, Exhaustion, Concentration and Death Saves where they apply, and notes. Each condition and each limited use gets a numbered box per creature. `--encounter` takes an id from a campaign's `encounters.py` and writes its monsters, not its allies.

---

## 4. Combat simulator: `run_combat_simulator.py`

| Flag | Effect |
|---|---|
| `--scenario <id>` | Play an encounter from its campaign's `encounters.py` (its log is set up from the config when it's opened). Its campaign is picked automatically |
| `--campaign <name>` | `curse_of_the_lich` (default), `time_loop_pr` or `a_christmas_guest`. Used when there's no `--scenario` |
| `--player-log [<path>]` | Track the party across sessions. The player log lists where the party has been (encounters, rests); their HP, conditions and slots (and their allies') are replayed from the encounter logs since the last long rest. Who takes part in an encounter comes from `encounters.py`. A log in a campaign's `player_logs/` picks that campaign; with no path, the campaign's own party log (`player_logs/<party id>.json`) |
| `--rest long\|short` | `long`: record a long rest in the player log (the party is fully rested from then on; statistics still count what came before). `short`: open the healing window. Needs `--player-log` |
| `--difficulty` | Print the D&D 2024 encounter difficulty against the players taking part (allies' XP subtracted) and exit |

With no flags it runs the default campaign's first encounter. With only `--player-log` it opens the party between encounters: their cards (and their allies' and summons'), with no turns, where everything the panel does (spells, heals, damage, conditions, summons, Undo) is logged to a between-encounters log, `combat_logs/between_encounters/<time>.json`, listed in the player log like an encounter's and replayed onto the party the same way. Loading an encounter that gets played, or resting, ends that stretch; the next one gets a log of its own. Pick an encounter with Load Encounter, or rest.

**Campaigns and encounters** are configured in one file per campaign: `campaigns/<C>/encounters.py` holds a `CONFIG` listing its party (imported character builder classes) and every encounter (imported monster and ally stat-block classes, who of the party takes part, description, difficulty note). The format is in [campaigns/ENCOUNTERS.md](campaigns/ENCOUNTERS.md). An encounter's log is an empty `{}` until the encounter is opened in the window, which sets it up from the config. After changing the config, check it (this empties the logs of fights not started yet):

```bash
python -m tools.prepare_encounters --all            # check every config, empty every log not started
python -m tools.prepare_encounters --check          # check only
```

**Simulate an encounter** to balance it: `tools/simulate_encounter.py` plays it many times through the fight core, with no window, and prints how often the party won, the rounds, each player character's deaths and drops to 0 Hit Points, and what the simulation couldn't do (triggers it declined, prompts left for the GM, combatants with nothing it can use). The party is the encounter's campaign's. The fights are shared out among one process per CPU (`--workers` sets how many) and play the same however they're shared; progress is printed as it goes.

```bash
python -m tools.simulate_encounter wrath_of_durmor                              # 100 runs, seed 1
python -m tools.simulate_encounter wrath_of_durmor --runs 500 --seed 7
python -m tools.simulate_encounter wrath_of_durmor --workers 1                  # all in this process
python -m tools.simulate_encounter cursed_harald --leave-out Kivi               # repeatable, part of a name
python -m tools.simulate_encounter goblin_scouting_party --count "Goblin Boss=1"  # repeatable; 0 leaves a line out
```

**Common recipes** (`PL=campaigns/curse_of_the_lich/player_logs/main_party.json`)

```bash
python run_combat_simulator.py --scenario ashelm_church                          # no party tracking
python run_combat_simulator.py --scenario wrath_of_durmor --player-log $PL
python run_combat_simulator.py --scenario goblin_warband_ambush --difficulty
python run_combat_simulator.py --player-log $PL                                  # the party between encounters
python run_combat_simulator.py --player-log $PL --rest long
python run_combat_simulator.py --player-log campaigns/time_loop_pr/player_logs/main_party.json   # picks time_loop_pr
python run_combat_simulator.py --campaign time_loop_pr --player-log                                   # the same
```

Exact per-campaign commands: [CurseOfTheLich](campaigns/curse_of_the_lich/CHEATSHEET.md), [TimeLoopPR](campaigns/time_loop_pr/CHEATSHEET.md), [AChristmasGuest](campaigns/a_christmas_guest/CHEATSHEET.md).
To add a campaign, create `campaigns/<Name>/` with an `encounters.py`, and make its `Campaign` from it in `campaigns/__init__.py` and add it to `CAMPAIGNS` there.

Every encounter keeps its fight in its `combat_logs/<id>.json`. When that log holds a fight in progress, the window asks **Continue Encounter** (pick up where it stopped) or **Restart Encounter** (set up again from the config, fight undone for the party; the old log is kept as `<id>_restarted_<timestamp>.json`).

**In the window:** **Load Encounter...** (the campaign's encounters with their description, players, monsters and how far each fight got; start, continue or restart one) · **End Encounter** (mark the fight ended in both logs and go back to the party between encounters) · **Short Rest...** / **Long Rest** (between fights, or before starting a loaded encounter) · **Roll for Monsters** / **Roll for All** / **Start Combat** (initiative, with a dialog for ties; Enter moves between the fields and starts the fight) · **+ Add Combatant** · **Next Combatant / Next Round** · **Undo Last Action** · **Use / Cast...** (Shift+C: a source's attacks, actions, spells and features, or any effect, on its targets) · damage with **Apply** (type it as `12 fi` or `7 pi + 3 fi`; counts resistances; **Ignore Resist** applies the amount typed; **½ Saved** halves it; a Concentration save appears on the card) · the turn column (who's up and next, reminders, a monster's actions to click, the encounter log always open below them) · **Player Screen** (the turn order for a second screen) · **Player Link** (the same view on players' phones, see below) · **Settings** · **Encounter Log** · **Player Log** · **Statistics** · **Rules** · a turn timer (Start / Pause / Reset).

**Player Link:** a read-only live view of the fight for anyone on the same Wi-Fi, with no app, account or new package. The button starts a small web server inside the combat window and shows a link like `http://192.168.0.143:8765` to give the players, with **Copy** and an address list. If a phone can't connect, try another address: a VPN or a virtual adapter can take the top spot. A Tailscale address comes last, for players joining from home. Closing the dialog leaves the link running, and the button then reads **Player Link (on)**; **Stop** ends it. Nothing listens on the network until the button is clicked.

The page shows what the Player Screen shows (`combat/ui/player_view.py` decides): the round, the turn order, everyone's HP as a bar colored like the GM's cards, each combatant's size, AC and speed, and no hidden monsters. Under that, **Encounter log** opens what's happened so far, newest first: the latest round turn by turn, with damage and healing in a column of their own, and each earlier round folded to its totals until it's tapped. It only covers the fight itself, and leaves out lines that name a monster the players couldn't perceive at the time, plus a monster's private conditions, running effects, concentration and cover. Fights logged before this feature don't show their earlier lines. The page updates within a second or two, says "Lost connection" if it stops getting updates, and nothing on it can change the fight. Anyone on the Wi-Fi can open the link while it's running, and they see only what's on this page. Phones need the same Wi-Fi as the PC, with mobile data off. Guest networks often keep devices apart; a phone hotspot gets round that. [Notes/active/player-web-view-plan.md](Notes/active/player-web-view-plan.md) has the design and troubleshooting.

**Informative or Limited:** the **Players see** list in the Player Link dialog, or **Limited player view** in Settings, picks how much both the Player Screen and the link show. Informative, the default, is everything above. Limited is for players who'd rather know less about the monsters. Player characters' rows don't change, since players can tell each other all of that anyway. A monster's row shows its name, visible conditions, speed, the damage it has taken this encounter, a word for its health, what those and attack rolls have shown of its maximum HP and AC and what the log has shown of its resistances and immunities, with no current HP, size or the AC itself. The encounter log stays on the link in both views. The word goes Healthy (above 75% of max HP), Injured (above 50%), Bloodied (half or fewer), Dying (a quarter or fewer), Defeated (0 HP). The bar moves in steps with the word, and a monster's row never carries its exact HP. Damage taken goes up with each hit, stays put when the monster heals, and Undo takes it back. Each roll typed in the GM's Attack roll field narrows the AC down, since players know what they rolled and whether it hit: a miss on 10 reads AC > 10, a hit on 17 reads AC ≤ 17, both read 10 < AC ≤ 17, and only the best of what's known is kept. When a miss and a hit meet it reads AC = 11. A natural 20 or 1 shows nothing, as the AC played no part, and neither does a hidden attacker's roll. The notes are about the AC without cover, so they stay true when a monster leaves it. The word and the damage taken narrow the maximum HP down the same way, since players can do that sum themselves: 12 lost and Bloodied reads Max HP 17–24, as 16 would be Dying and 25 Injured, 12 lost and Healthy reads Max HP ≥ 49, each new word tightens it, and healing in the log comes off the sum. When it's pinned down it reads Max HP = 30. A hit on a hidden monster adds nothing, and neither does anything after temporary HP soaks damage, since the sum no longer matches the HP really lost and the note would be false. Resistances and immunities show the moment the log gives them away: a hit the log calls (resisted) adds Resists Fire, one it calls (immune) adds Immune to Fire, and an effect that fails with "is immune to Frightened" adds Immune to Frightened. Each is listed once, whichever way the hit went on a save. Ignore Resist shows nothing, as the log then says plain damage, and neither does a line players can't read. Petrified's own Resistance to all damage and Immunity to Poisoned add nothing either, since they say nothing about the monster. The choice is kept between runs, and players can't change it.

**Battle map:** **G**, or the **Arena** button at the top of the turn column, shows the fight as a grid in place of the cards: a token per combatant to select, target, move (click it, then a cell, or drag it; the cells it can reach this turn shaded) and hover for the distance from the source, with Undo and the panel working as with the cards. The Custom Effect dialog's **Select targets in area** aims a spell's or action's area (Sphere, Cone, Line, Cube, Emanation, or a Wall by its two ends, read from its text) on the map, and whoever is in it becomes the targets; in a colour you pick, and, for an effect that lasts (Moonbeam, Spirit Guardians, Grease), kept on the map until its time runs out or its caster's concentration ends; click a kept area to read it, recolour it, target who's in it or end it. A Wall of Force blocks movement and is Total Cover while it lasts. Flyers, swimmers and burrowers move by the speed picked in the bar over the map, a flyer at the altitude set there (counted into distances), and one that can't stay aloft falls. Positions are saved with the fight. Controls: [KEYBOARD_SHORTCUTS.md](combat/ui/KEYBOARD_SHORTCUTS.md#on-the-battle-map); design: [Notes/done/combat-arena-plan.md](Notes/done/combat-arena-plan.md).

**Map Painter:** **Ctrl+M**, or the **Map Painter** button, designs an encounter's battle map: its size, walls, Difficult Terrain and water, the ground's height, Dim Light and Darkness, objects (tables, barrels, pillars, a campfire that reminds whoever steps in it) and where each combatant starts. Left-drag paints, right-drag clears, Shift+drag fills a block. It's saved to `campaigns/<Campaign>/maps/<encounter id>.json`, and the fight plays on it: walls can't be entered, Difficult Terrain, climbing and swimming cost movement, height counts into distances, the target label says when a target is Obscured, objects and creatures in the way give cover (counted into the AC and Dexterity saves), and walls stop areas. Reach and range count too: Long range's Disadvantage, and a warning past a reach or range. Controls: [KEYBOARD_SHORTCUTS.md](combat/ui/KEYBOARD_SHORTCUTS.md#the-map-painter); design: [Notes/done/map-painter-plan.md](Notes/done/map-painter-plan.md).

**In-app keyboard shortcuts** (full list: [KEYBOARD_SHORTCUTS.md](combat/ui/KEYBOARD_SHORTCUTS.md))

| Key | Action | Key | Action |
|---|---|---|---|
| `Enter` | Next turn | `Space` | Select active combatant |
| `N`/`P` or `→`/`←` | Next/prev source | `Shift+N`/`Shift+P` or `↓`/`↑` | Next/prev target |
| `D` / `H` / `T` | Focus Damage / Heal / Temp HP | `A` / `B` / `R` | Log Action / Bonus / Reaction |
| `1`–`9` | Cast spell slot of that level | `C` / `Ctrl+C` | Add / remove Concentrating |
| `Ctrl+Shift+C` | Clear target conditions | `Ctrl+N` | Add combatant |
| `Ctrl+Z` | Undo | `Esc` | Clear selection |
| `Ctrl+O` | Load encounter | `G` | Cards / battle map |
| `Ctrl+M` | Map Painter | `Shift+Enter` | Previous turn |
| `Shift+C` | Use / Cast dialog | `Shift+A` | Focus Attack roll |
| `I` | More Info | | |

**Statistics**

Every action logged in the window feeds the battle statistics, in five categories: **Damage** (dealt and taken, in total and per damage type), **Healing** (healing and temp HP, given and received), **Conditions** (given and received, per condition), **Spells** (slots used per level, casts per spell) and **Outcomes** (knockouts, times downed, deaths).

- **In the window:** the **Statistics** button has an *Encounter* tab per category (this fight, every combatant) and a *Players* tab per category (the tracked party's lifetime totals; needs `--player-log`).
- **As a report:** one standalone HTML page per campaign with the party's lifetime totals, bar charts and the full breakdown tables. Pick the campaign with `--campaign` (default `curse_of_the_lich`).

```bash
python -m tools.create_player_statistics_report                         # Curse of the Lich
python -m tools.create_player_statistics_report --campaign time_loop_pr
python -m tools.create_player_statistics_report --log <log.json> --output report.html
```

The report goes to `campaigns/<C>/player_statistics_report.html`. Lifetime totals, in both the window and the report, cover every session: every encounter log the player log lists, plus the sessions older long rests archived to `main_party_long_rest_*.json`. A campaign without a player log yet has nothing to report.

---

## 5. Monster tools (`tools/monsters/`)

| Command | What it does |
|---|---|
| `python tools/monsters/monster_score.py "Name" ["Name" …] [-v]` | Power score relative to the monster's own CR (0.5 = average). `-v` prints the breakdown per stat. Homebrew target is 0.4–0.6 |
| `python tools/monsters/monster_cr_compare.py "Name" … [-v]` | Implied CR plus the delta from the assigned CR, so monsters at different CRs can be compared. `-v` prints the score at every CR |
| `python -m tools.monsters.generate_monster_cr_distributions` | → `tools/monsters/monster_cr_distributions.html` (stat distributions per CR plus a power leaderboard) |
| `python -m tools.monsters.generate_monster_cr_compare` | → `tools/monsters/monster_cr_compare.html` (sortable implied-CR table of official monsters) |
| `python tools/monsters/scrape_monsters.py` | Scrape aidedd.org → `content/monsters/monsters_raw.json` (needs the scraper deps) |
| `python -m tools.monsters.generate_monsters` | Regenerate `content/monsters/cr_*/monsters.py` (each ending with its `MONSTERS` tuple) and the package's `__init__.py` files from the raw JSON. ⚠ Overwrites every `monsters.py`, the hand-edited ones too; the committed files no longer match its output (DI-156) |
| `python -m tools.monsters.draft_monster_effects "Name" "description"` | Print the `combat_effects=` a stat-block ability's text gives, as Python: a draft for a hand-written monster's ability, to check and fix |

Hand-made monsters go in `content/monsters/cr_<x>/monsters_homebrew.py`, each class listed in that module's `MONSTERS` tuple; `content/monsters/catalog.py` lists the modules (`catalog_monsters()` is every stat block).

---

## 6. Content generators & scrapers

**Spells pipeline:** scrape → merge → convert to classes → compendium

| Command | Output |
|---|---|
| `python -m tools.scrapers.dnd2024_spell_scraper` | `content/spells/spells_dnd2024.json` |
| `python -m tools.scrapers.dnd5e_spell_scraper` | `content/spells/spells_dnd5e.json` |
| `python -m tools.scrapers.aidedd_spell_scraper` | `content/spells/spells_aidedd.json` (for names already in the two files above) |
| `python -m tools.spell_class_converter --name <spell>` (or `--described`, `--level N`, `--all`; `--dry-run`) | Turns spells' JSON into classes in `content/spells/spell_classes/`, which the factory then uses; checks each against its JSON. Every spell is a class: this is for a spell scraped since. Skips spells that have a class |
| `python -m tools.spell_class_converter --drift` | **Run after any spell re-scrape.** Lists spell classes whose scraped record changed since they were converted, and how their rules now differ; merge by hand, then `--accept <spell>` (repeatable) re-stamps the class |
| `python sheets/spell_compendium.py` | `content/spells/AllSpells.html` (every spell, grouped by level) |

**Source texts & handouts**

| Command | Output |
|---|---|
| `python -m tools.scrapers.wikidot_subclass_scraper_2024 [class:slug …]` | `SourceTexts/SubclassTexts2024/` (e.g. `paladin:oath-of-the-ancients`). Without arguments it uses the built-in list |
| `python -m tools.scrapers.wikidot_subclass_scraper_2014 [class:slug …]` | `SourceTexts/SubclassTexts2014/` (e.g. `druid:spores`) |
| `python -m tools.scrapers.fetch_subclass_roster_2014` | Fetches every subclass listed in `tools/scrapers/subclasses2014.txt` into `SourceTexts/SubclassTexts2014/` |
| `python -m tools.scrapers.wikidot_class_scraper [class:main …]` | `SourceTexts/ClassTexts/` |
| `python -m tools.scrapers.invocation_scrapers` | Regenerates `content/classes/warlock/invocations/invocation_names.py` |
| `python -m tools.scrapers.generate_class_handouts` | `Output/ClassHandouts/index.html` + one page per 2024 class |
| `cd content && python features/feature_generation/generate_features.py` | Turns `Input.txt` ("Level N: Name" + text) into Feature class stubs in `Output.py` |

---

## 7. Small demos (hardcoded inputs, edit the `__main__` block)

| Command | Prints / writes |
|---|---|
| `python -m combat.encounters.difficulty` | Sample 2024 difficulty calculation plus sanity checks |
| `python -m rules.odds` | `damage_report.txt`: hit and damage odds for one attack profile |
| `python -m content.spells.spell_factory.factory` | One spell's merged description ("Fireball") |
| `python -m content.classes.warlock.invocations.invocation_factory` | One invocation's description |

---

## 8. Dev: tests, formatting, type checking (Git Bash / WSL)

```bash
./run_tests.sh                         # all tests (args are passed to pytest)
./run_tests.sh -k builder -x -q        # filter, stop at first failure, quiet
./run_tests.sh tests/content/feats/test_origin_feats.py # one file (tests/ mirrors the code)
./run_tests.sh -m slow                 # opt-in full order-invariance matrix
UPDATE_SNAPSHOTS=1 ./run_tests.sh tests/sheets/test_build_snapshots.py   # accept new golden snapshots (add -k <build> to limit)
SNAPSHOT_DUMP_DIR=/some/dir ./run_tests.sh tests/sheets/test_build_snapshots.py   # also dump rendered pages (for diff -r)
./format.sh            # Black, in place      |  ./format.sh --check   # report only
./format_changed.sh    # Black on changed .py files only (FILE... for specific files, --check to report)
./format_changed.sh --staged   # format the staged .py files and re-stage them (what the git-commit agent runs)
./typecheck.sh         # pyright, whole repo  |  ./typecheck.sh engine # one folder
```

---

## 9. Where things land

Where code goes is [ARCHITECTURE.md](ARCHITECTURE.md)'s; this is where the scripts write.

| Path | Contents |
|---|---|
| `Output/<build>/` | Character sheets (`character.html`, features/, spells, items) |
| `Output/BuildGroups/`, `Output/ItemSheets/`, `Output/ClassHandouts/` | Party, item and handout pages |
| `Output/MonsterSheets/` | Printable monster sheets (`run_monster_sheets.py`) |
| `campaigns/<C>/player_logs/` | `main_party.json`, where the party has been (plus older `*_long_rest_<timestamp>.json` archives). Local, git-ignored |
| `campaigns/<C>/encounters.py` | The campaign's party and encounters ([format](campaigns/ENCOUNTERS.md)) |
| `campaigns/<C>/maps/` | Painted battle maps, one per encounter (the Map Painter) |
| `campaigns/<C>/combat_logs/` | One log per encounter (`{}` until it's opened), with every event of its fight. Local, git-ignored, like the `*_restarted_*` backups |
| `campaigns/<C>/player_statistics_report.html` | The campaign's player statistics report (git-ignored, like all `*.html`) |
| `builds/generated/` | Build files from the Character Creator GUI |
| `Guides/` | Static player guides (`ChoosingYourSpecies.html`, `ChoosingYourSubclass.html`), open directly |
| `tests/snapshots/` | Golden build stats and sheet hashes |

---

## 10. Claude Code agents and skills

Ask Claude Code to use an agent by name. Skills are shared know-how that agents preload, and you can also invoke them yourself (`/balance-monster`, `/verify-agent-work`, ...).

- **What exists:** [.claude/skills/agent-index/SKILL.md](.claude/skills/agent-index/SKILL.md) lists every agent (by domain folder, with model, preloaded skills, what it's for, and which agents it points to) and every skill (who preloads it, its scripts). It's generated from their frontmatter, so it's always current; Claude also consults it as the `agent-index` skill.
- **How it works:** [Notes/agent-workflow.md](Notes/agent-workflow.md).
