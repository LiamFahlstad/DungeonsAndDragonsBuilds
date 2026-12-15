# Plan: D&D Beyond Drops - December 2026

New 2024 content found by the `new-content-check` skill on 2026-12-15:

| Kind | Name | Wiki page |
|---|---|---|
| Subclass | Circle of Vermin (Druid) | `druid:circle-of-vermin` |
| Spell (level 3) | Bolster from Death | `spell:bolster-from-death` |
| Spell (level 3) | Chilling Fog | `spell:chilling-fog` |
| Spell (level 4) | Conjure Vermin | `spell:conjure-vermin` |

**Status (2026-12-15):** done, apart from one golden snapshot (see Follow-ups). The spells were committed and pushed as `79287db7`; the subclass and baseline are in the second commit.

**Running beside the clean-code refactor.** Another agent is changing `Combat/` and `tests/` at the same time (including `tests/snapshots/picker_rows/`). So agents on this plan treat those folders as off-limits, and snapshots are regenerated only with a `-k` filter for the new build, never with a blanket `UPDATE_SNAPSHOTS=1`.

**Order:** spells first, then the subclass. The subclass probably lists Conjure Vermin (and maybe the other two) as circle spells, so those spells need to exist as classes before the subclass can use them.

## 1. Spells

- [x] **Scrape only these three.** Done: added 48 lines to the JSON and changed nothing else. The wiki's text keeps its own quirks (`V,S,M`, `60 ft`, `10 Minutes`); scraped JSON isn't hand-edited. Running `python -m Scrapers.DnD2024SpellScraper` re-scrapes all 528 spells and rewrites `CharacterContent/Spells/spells_dnd2024.json`. That could flag unrelated spells as changed (`tests/test_spell_classes.py::test_no_class_has_drifted_from_its_record`). Instead, a scratch script (in the scratchpad, not the repo) calls the scraper's `fetch_spell()` for each of the three and merges the results into the JSON, keeping the keys sorted. The scraper code doesn't change.
- [x] **Turn them into classes:** `python -m CharacterContent.Spells.SpellClassConverter --name "<spell>"` for each. They go into `CharacterContent/Spells/SpellClasses/Level3.py` and `Level4.py`. The converter also collapses and reorders those modules' import blocks, which is cosmetic.
- [x] **Fill in each spell's class.** These run **one after another**, not in parallel: they all edit the same two modules, and the combat-effects script rewrites whole classes.
  - [x] `spell-improved-descriptions`: the improved description shown on spell cards. Done and checked: the diff touches only the three new classes.
  - [x] `spell-combat-effects`: the `combat_effects()` method. Done; `check` prints OK. What wasn't modelled is kept as notes: Chilling Fog's Fire Resistance for everyone inside (a badge can't depend on position) and its per-slot area growth; Bolster from Death's once-per-round gate and its upcast on the extra damage (the `when` asks the GM); Conjure Vermin's trigger, once-per-turn rule and Half Cover (no stat-less summon framework yet, and Conjure Animals has none either).
  - [x] the `usage-tags` skill (main session): the role tags on the card. Done, with `target=` as well. Bolster from Death is `buff, damage, heal` / SELF (like False Life). Chilling Fog is `buff, control` / AREA (like Darkness and Fog Cloud). Conjure Vermin is `buff, control, damage, summon` / ENEMY (like Conjure Animals, plus Half Cover and Poisoned).
- [x] **Check:** `tests/test_spell_classes.py`, `test_spell_improved_descriptions.py`, `test_spell_combat_effects.py` and `test_spell_summons.py` pass.

## 2. Subclass: Circle of Vermin

- [x] **Scrape the text:** `python -m Scrapers.WikiDotSubclassScraper2024 druid:circle-of-vermin`, which writes `SourceTexts/SubclassTexts2024/circle_of_vermin.txt`. Features: Circle Spells and Vermin Companions (3), Strengthened Swarm (6), Vermin Protectors (10), Vermin Dominion (14). Circle spells include Conjure Vermin at Druid level 7.
- [x] **Implement it** with the `subclass-implementer` agent (opus): the Druid subclass enum entry, `CharacterContent/Classes/SubClasses2024/DruidVermin.py`, the builder wiring and an example build `Builds/Examples/Y2024_Druid_Vermin_<Name>.py`. Model it on DruidLand, DruidMoon, DruidSea and DruidStars. Features start at level 3 and use `origin="Circle of Vermin Druid Level N"`, like the sibling circles ("Circle of the Stars Druid Level 3").
- [x] **Follow-ups on the new features:**
  - [x] `feature-card-tagger`: action cost, duration and range tags, plus role tags. Activation and target were already set by the implementer. Usage tags were done in the main session: Vermin Companions is `control, damage, summon` (like Faithful Summons and Tentacle of the Deep), Strengthened Swarm `buff, utility`, Vermin Protectors `buff, control, damage`, Vermin Dominion `buff, control`, and Circle Spells has none.
  - [x] `feature-combat-effects`: Vermin Protectors has four rows: the manifest (Bonus Action, use, 10-minute badge), Disengage + Dash as it manifests, Disengage + Dash on later turns, and Infectious Bites on a hit. Vermin Companions, Strengthened Swarm and Vermin Dominion are deliberately `None`, because their effects belong to the swarm familiar's stat block, and Find Familiar has no summon support yet (summon-framework S4.5 / 9.9). The same goes for Drakewarden's bonds and Improved Defender.
  - [x] `feature-extension-auditor`: reviewed by hand instead. Vermin Companions extends `WildCompanion` (itself an extension of Wild Shape), which `_find_parent` resolves by type. Strengthened Swarm and Vermin Dominion extend Vermin Companions; Vermin Protectors stands alone. The `subclass-implementer` and `feature-extension-auditor` prompts said a type parent never matches an extension; they're corrected.
- [x] **Check:** run the `verify-agent-work` and `review-house-rules` skills. The new example build will fail the snapshot test because no snapshot exists for it yet. Read the diff with `snapshot-diffs`, and if it's only the new build, regenerate with `UPDATE_SNAPSHOTS=1`. Then render the sheet once (`run-apps` skill) to look at it. Done: verify-agent-work passed apart from its `.claude/` blind spot; the snapshot diffs are additions for Mirela Gutterwhisk only; the level 3/6/10/14 sheet pages were read with feature tags on.

## 3. Wrap up

- [x] Run `python .claude/skills/new-content-check/check_new_content.py --update`. Done: the four new entries are `have`, and the 51 moved feats are accepted. Shifting Combatant, Tactical Combatant, Pack Fighting and Prone Fighting stayed `have` with `"reason": "Exotic"`, because the script already keeps implemented Exotic feats tracked.
- [x] Committed as two commits (spells `79287db7`, then subclass + `baseline_2024.json`) and pushed to main.

## Things to decide

- ~~**Summons.**~~ Settled: no new stat blocks are needed. Conjure Vermin's swarm has no stat block; it works like Conjure Animals. The subclass's swarm familiar uses Swarm of Bats, Swarm of Rats (CR 0) and Swarm of Piranhas (CR 1), which are already in the generated monster files. Every circle spell already exists as a class.
- ~~**The four feats moved to Exotic.**~~ Settled: the script keeps implemented Exotic feats as `have` (reason "Exotic"), so they stay tracked and nothing needed deciding.

## Follow-ups

- **`tests/snapshots/picker_rows/caster_described_spells.json`** is stale: `test_picker_rows.py::test_every_described_spell` lacks rows for the three new spells. It couldn't be regenerated on 2026-12-15, because the clean-code agent's uncommitted `UntilTurn` work in `Combat/Effects/active_effects.py` made every picker-row golden raise `TypeError: Object of type UntilTurn is not JSON serializable`. Once that work lands, run `UPDATE_SNAPSHOTS=1 ./run_tests.sh -n 0 tests/test_picker_rows.py -k test_every_described_spell` and check the diff is only Bolster from Death, Chilling Fog and Conjure Vermin.
- **Summon framework:** the plan has no step for Circle of Vermin's swarm familiar forms (Swarm of Bats/Rats/Piranhas with Biting Menace, Underfoot, Greater Vigor, Vile Bites and Biting Assault). It belongs under Phase 5 modifiers, next to S5.4 (extra familiar forms). Until then the three summon-boosting features stay `None`.
