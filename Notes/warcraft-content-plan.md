# Plan: Warcraft species and Mass Polymorph

What the `new-content-check` skill still listed as `todo` on 2026-12-15, after the December 2026 drop was done ([december-2026-drop-plan.md](december-2026-drop-plan.md)). Nothing new had appeared on the wiki since.

| Kind | Name | Wiki page |
|---|---|---|
| 16 species (World of Warcraft) | Dracthyr, Draenei, Dwarf (Warcraft), Earthen, Elf (Warcraft), Forsaken, Gnome (Warcraft), Goblin, Haranir, Human (Warcraft), Orc (Warcraft), Pandaren, Tauren, Troll, Vulpera, Worgen | `species:<name>`, `species:<name>-wow` for the five that share a Player's Handbook name |
| Spell (level 9) | Mass Polymorph (World of Warcraft) | `spell:mass-polymorph` |

The Warcraft feats (Clearcasting, Hot Streak, ...) were already implemented, so Warcraft content is in scope.

**Status (2026-12-15):** in progress. done. Mass Polymorph was committed as `9dbffc0f`; the species, their combat effects and tests, and the baseline are in the next commit. Nothing tracked on the wiki is `todo` any more.

**Other agents** are fixing discovered issues in the same tree. Agents on this plan only create new species files; `rules/`, `model/`, `combat/`, `tests/` and the existing species are off-limits.

## 1. Species

- [x] **Scrape the text.** There's no species scraper. A scratch script rendered the 16 pages with `scrapers/wikidot_page_renderer.py` and appended them to `character_content/species/species.txt` as a new `WARCRAFT SPECIES (World of Warcraft)` section, in the format the other sections use.
- [x] **Check the spells they grant.** Every cantrip and lineage spell already exists as a spell class (Arcane Pulse, Entropic Embrace, Mind Sliver, Thorn Whip, Spike Growth, ...).
- [x] **Implement them** with two `character-engine-dev` agents in parallel, on disjoint species. Each species is a builder `character_content/species/<Name>.py` plus `character_content/features/species_features/<Name>Features.py`. The Character Creator registry finds them by scanning the folder. File names follow the baseline's rule: `DwarfWarcraft`, `ElfWarcraft`, `GnomeWarcraft`, `HumanWarcraft`, `OrcWarcraft`.
  - A: Dracthyr, Draenei, Dwarf (Warcraft), Earthen, Elf (Warcraft), Forsaken, Gnome (Warcraft), Goblin
  - B: Haranir, Human (Warcraft), Orc (Warcraft), Pandaren, Tauren, Troll, Vulpera, Worgen
  - Done. Dwarf, Human and Orc (Warcraft) reuse the Player's Handbook features (word-for-word text), and the Warcraft Elf and Gnome reuse the shared ones. A 17th builder, **Mechagnome**, is in `GnomeWarcraft.py`: it's on the Gnome (Warcraft) page with its own trait list. Verified: only new files changed, no off-limits path changed, everything compiles and imports, and there are no house-rule findings.
  - Only on the cards: creature type (Dragon, Undead, Construct: no species sets it yet), Dracthyr's Fly Speed (DI-091), conditional effects (Pandaren's falling-only resistance; the Worgen's bestial-form Speed, Necrotic Resistance and Darkvision) and play-time effects (Hit Point Dice on a Short Rest, cantrip swaps, Heroic Inspiration).
  - New issue DI-162: the Player's Handbook Human can't choose Small size.
- [x] **Follow-ups:** tags were set by the implementers (`tag_report check` OK; Gnomish Lineage is `utility` per the rubric, though the Player's Handbook Rock Gnome's identical feature is untagged). `feature-combat-effects` wrote the species' rows (0 trigger problems on a level-20, a level-4 multiclass and a level-3 build). Left `None` with reasons: Azerite Surge and Mulgore Tauren (replace an attack of the Attack action, step 9.3), Highmountain Tauren (a move granted by an action, step 9.14), Horns and Goring Rush (Unarmed Strike changes), Built for Success (step 9.12), Quaking Palm. The main session added Bloodied Frenzy's Advantage-while-Bloodied modifier, and wired Instinctual Shift as an extension of Darkflight so its Initiative row spends Darkflight's use. `test-bughunter` added 534 tests to `tests/content/species/test_species.py`. Its one bug, **DI-163** (non-Humanoid species never declared their creature type, so Hold Person held a Forsaken and Turn Undead skipped one), is fixed for all seven: Forsaken, Mechagnome, Dracthyr, Changeling, Hexblood, Kalashtar, Warforged. New issues logged: DI-161 (converter can't import gate names), DI-162 (Player's Handbook Human can't be Small), DI-164 (a Barbarian/Monk build without default equipment has no Unarmed Strike). The species list in in `builds/examples/_template.py` is updated.
- [x] **Check:** `verify-agent-work` and `review-house-rules` passed. Both implementers rendered every species and lineage on a registered build. The Character Creator round-trip caught a name clash: Elf (Warcraft)'s feature class `ElvenLineage` shadowed the Player's Handbook Elf's lineage enum in generated code. It's renamed `AzerothElvenLineageTrait`, and no other species enum shares a class name. The run of 2159 tests passes.

Not modelled: **Renown.** Every Warcraft species starts a faction's Renown Score at 3. The engine has no Renown, so it stays in the feature text.

## 2. Mass Polymorph

**Decided (the user, 2026-12-15): take the World of Warcraft version.** As with every other reprint, the 2024 one wins. The 2014 Xanathar's class (Bard, Sorcerer and Wizard; up to ten chosen creatures within 120 ft; any Beast up to each target's CR) had only rules, tags and a target, and no build used it.

- [x] Scraped the record into `spells_dnd2024.json`, removed the old class from `Level9.py` and `__init__.py`, and regenerated it with `SpellClassConverter --name "Mass Polymorph"` (Wizard only, a 30-ft Emanation with `area=`). `--drift` is clean.
- [x] Tags `control, heal` (the old class's, minus `utility`), target ENEMY. Polymorph itself is tagged only `heal`; the rubric says a hostile polymorph is `control`, so that one may be worth a look.
- [x] Improved description (`spell-improved-descriptions`), then combat effects (`spell-combat-effects`). The effect is a Wisdom save with a "Mass Polymorph" badge, gated to Beasts, Giants, Humanoids and Monstrosities (the others succeed automatically). The Temporary Hit Points equal to the Beast form's HP are a note, because `temp_hp` holds only a fixed amount. `caster_described_spells.json` was regenerated for its row (+30 lines, nothing removed). The converter couldn't write the gate import; logged as DI-161.

## 3. Wrap up

- [x] `python .claude/skills/new-content-check/check_new_content.py --update`: done, all 35 species and 528 spells are `have`.
- [ ] Commit with `git-commit` and push to main.
