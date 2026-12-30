# Discovered issues

Bugs, rules mismatches and gaps that agents (and people) found but did not fix in the task at
hand. Every agent may add to this file and mark entries fixed, **only through the script**:

```bash
python .claude/skills/discovered-issues/issues.py list --status open      # what's known
python .claude/skills/discovered-issues/issues.py add --title "..." --area <agent or area> \
    --where "<path:line>" --by <your name> --details "<what's wrong, a failing scenario, a fix>"
python .claude/skills/discovered-issues/issues.py update DI-007 --status fixed --commit <hash> --by <your name>
```

The script locks the file, so several agents can write at the same time. Don't edit entries
with Edit/Write. The `discovered-issues` skill has the rules for when to add, fix or close one.

## Open

### DI-007 · Bloodied is removed when a creature drops to 0 HP
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:_apply_bloodied_condition`
- **Effort:** small
- **Criticality:** low

should_be_bloodied = hp > 0 and hp <= max_hp / 2. Bloodied.md: 'A creature is Bloodied while it has half its Hit Points or fewer remaining' - 0 counts. Low impact (badge only). User deferred this on 2026-10-28.

**History**
- 2026-10-28 rules-checker: found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: still open; the check is now combat/fight/health.py:44 bloodied_change (hp > 0 and hp <= max_hp / 2).
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-013 · Boon effects that apply only while Bloodied are text only
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/feats/epic_boons.py:768`, `content/feats/epic_boons.py:1121`, `content/feats/epic_boons.py:598`
- **Effort:** large
- **Criticality:** low

The engine has no way to express a resistance or immunity that holds only under a condition. So Boon of Desperate Resilience's resistances and Boon of the Furious Storm's immunity (both only while Bloodied), and Boon of the Night Spirit's resistance (only in dim light or darkness), are left out of the sheet's resistance/immunity lists and appear only in the feature text. Fix: a conditional-defense entry (e.g. 'Resistance to X while Bloodied') that the sheet shows with its condition, and that the combat simulator could apply when Bloodied.

**History**
- 2026-10-28 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality low

### DI-016 · No way to add spells to a class's spell list, so Dragonmark 'Spells of the Mark' and Potent Dragonmark's extra slot are text only
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/feats/origin_feats.py:_DragonmarkFeat`, `content/feats/general_feats.py:PotentDragonmark`
- **Effort:** large
- **Criticality:** medium

Each house Dragonmark feat adds a Spells of the Mark table to the Spellcasting/Pact Magic spell list; the engine has no expanded-spell-list support (2014 Warlock patrons' Expanded Spell List is text only too), so the table is only on the feat card. Potent Dragonmark's 'Dragonmark Preparation' (Spells of the Mark always prepared) and its extra spell slot (half level rounded up, max 5, Short or Long Rest, only for Dragonmark spells) aren't modelled either: the slot is a use box plus a slot-level tile. Fix needs a Model-level hook: a feature declaring extra spells for a class list, and a feature-owned spell slot.

**History**
- 2026-10-28 character-engine-dev: found
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality medium

### DI-017 · Feat prerequisites on other feats are not validated (Greater Dragonmarks, Potent Dragonmark, 'Can't have another Dragonmark feat')
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/feats/general_feats.py:_GreaterDragonmarkFeat`
- **Effort:** medium
- **Criticality:** low

Greater Mark of X requires the Mark of X feat, Potent Dragonmark requires any Dragonmark feat, and a Dragonmark feat forbids a second one. No feat checks another feat's presence (only character level is checked, in constructors), so a build can take a Greater mark without its base mark or two house marks. Could be a validate() rule: each feat declares required/excluded feat types, checked with has_feature after all grants.

**History**
- 2026-10-28 character-engine-dev: found
- 2026-10-28 character-engine-dev: Planar Pact feats (OriginFeats.FeyPact/InfernalPact/ShadowPact, 'Can't have another Planar Pact feat') and the six Greater Planar Pacts (GeneralFeats._GreaterPlanarPact subclasses, which need their base pact feat) have the same gap: not validated, stated on the card only.
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-018 · Senses can't express 'gain Darkvision N, or +M if you already have it' with N != M, nor Darkvision unimpeded by magical Darkness
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `engine/ledger/senses.py:39`, `content/feats/origin_feats.py:1809`, `content/feats/origin_feats.py:1759`
- **Effort:** small
- **Criticality:** low

Shadow Pact: 'You gain Darkvision with a range of 60 feet. If you already have Darkvision, its range increases by 30 feet.' GrantOrExtendSense/add_sense_or_extension uses one amount for both cases, so ShadowPact records GrantSense(DARKVISION, 60): a character with 60 ft Darkvision shows 60 instead of 90 (the card states the +30). Suggested fix: an extension_feet argument, range = max(range_feet, best plain grant + extension_feet). Separately, Infernal Pact's Darkvision 'is unimpeded by magical Darkness' (like Devil's Sight); a sense has only a range, so the senses line shows a plain 'Darkvision 30 ft.' and only the card says it sees through magical Darkness.

**History**
- 2026-10-28 character-engine-dev: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-019 · A feat can't grant a spell at a later character level than the one it is taken at
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/feats/general_feats.py:3788`, `content/feats/general_feats.py:3857`
- **Effort:** medium
- **Criticality:** low

Fey Sentinel ('When you reach character level 5, you also always have the Plant Growth spell prepared') and Fey Tormentor (Bestow Curse at character level 5) gate the extra spell on the constructor's character_level. A feat taken at character level 4 is built with character_level=4 (multiclass-builds skill), so a level 5+ build that took it at 4 never gets Plant Growth/Bestow Curse unless the build passes a later level. The feat's Grants scope is stamped with the feat's level and can't add a grant at a later level. Suggested fix: let Grants add a spell 'from character level N', or give grant_to the build's character level like SpeciesGrants.character_level.

**History**
- 2026-10-28 character-engine-dev: found
- 2026-10-28 main-session: code-reviewer: wider than Fey Sentinel/Tormentor. _DragonmarkFeat.free_cast_spells (OriginFeats.py:1734) gates the level-3 Spells of the Mark spell the same way (Detection, Finding, Healing, Hospitality, Scribing, Storm, Warding); passing a higher character_level stamps the grant at that level's page instead. Fix in engine/character/grants.py (level-aware grant), then drop character_level from these feats.
- 2026-10-28 main-session: Feats now declare spells via granted_spells() (FeatureSpell). A level-aware grant could be a FeatureSpell field (e.g. from_character_level) resolved in Character._feature_spell_grants, once the character level at read time is available there.
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-022 · Dragonmark/Planar Pact feats: Shadow Weaver use box, duplicated base-class init, no tests
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/feats/general_feats.py:4764`, `content/feats/general_feats.py:4312`
- **Effort:** small
- **Criticality:** low

(1) ShadowWeaver._USES (1/Long Rest) is for Create Shadow's free Darkness cast, already on the spell row, but the card's activation is Manipulate Shadow (no limit), so it reads as 'Manipulate Shadow once per Long Rest'; remove _USES like Fey Sentinel/Tormentor. (2) _GreaterPlanarPact.__init__ copies _AbilityScoreFeat.__init__'s validation and calls Feature.__init__ directly, while _GreaterDragonmarkFeat calls super and overwrites usage_tags/activation; give _AbilityScoreFeat.__init__ optional usage_tags/activation and have both call it. (3) No tests for any of the ~40 new feats (e.g. Mark of Passage speed 35, Infernal Bulwark AC 10+Dex+CON with dex14/con16 = 15, Aberrant Anatomy Perception expertise + Blindsight 15, Greater Aberrant Mark rejects non-CON, Fey Sentinel rejects level 3). (4) Optional: literal 8 / 10 instead of SPELL_SAVE_DC_BASE / UNARMORED_AC_BASE at GeneralFeats.py:3935,4507,4540,4688,4750. (5) Greater Aberrant Mark / Greater Mark of Healing change the base feat's recharge but the base card still shows the old one.

**History**
- 2026-10-28 code-reviewer: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-038 · Combat UI: a Wild Shape form's duration (hours = half Druid level) isn't tracked
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/WildShape.py`, `combat/ui/rest.py`
- **Effort:** small
- **Criticality:** low

Wild Shape: 'You stay in that form for a number of hours equal to half your Druid level'. The combat UI keeps a form until the Druid leaves it, is Incapacitated, or takes a Long Rest (the player-log replay starts after it). Scenario: a Druid 2-3 (1 hour) ends a fight as a Brown Bear, takes a Short Rest (at least 1 hour) and starts the next encounter still a Brown Bear. Fix: count Short Rests (1 hour each) in the form's state, recorded with a logged event so the replay sees them, and end the form once they reach druid_level // 2 hours.

**History**
- 2026-11-04 main session (Claude Opus 5.5): found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: still open; combat/WildShape.py is now combat/fight/wild_shape.py, and nothing counts a form's hours.
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-039 · Combat UI: merged equipment's bonuses still apply in a Wild Shape form
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/WildShape.py`
- **Effort:** medium
- **Criticality:** medium

Wild Shape: 'Equipment that merges with the form has no effect while you're in that form.' combat/WildShape.py keeps everything a save or skill modifier adds beyond the ability score (character.get_saving_throw_modifier minus the ability modifier), which includes magic items, and the Druid's AC-independent item effects carry over too. Scenario: a Druid with a Cloak of Protection (+1 saves) in Brown Bear form still adds +1 to every save. Fix: separate item bonuses from proficiency and feature bonuses (the ledger's sourced values), and drop items unless the GM marks them as worn by the form.

**History**
- 2026-11-04 main session (Claude Opus 5.5): found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: still open; now combat/fight/wild_shape.py _saving_throws/_skills (own modifier minus the ability modifier keeps item bonuses).
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality medium

### DI-041 · Combat UI: species damage resistances carry into a Wild Shape form
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/WildShape.py`, `combat/PlayerCombatant.py`
- **Effort:** medium
- **Criticality:** medium

Wild Shape keeps only creature type, HP, Hit Dice, INT/WIS/CHA, class features, languages and feats; the rest of the game statistics are the Beast's. combat/WildShape.py adds the form's damage resistances/immunities to the Druid's own, because the combatant dict (built from character.damage_resistances()) doesn't say where each came from. Scenario: a Tiefling (Infernal Legacy) Druid in Brown Bear form still resists Fire. Fix: have PlayerCombatant record each resistance's source, and keep only class-feature and feat ones in a form.

**History**
- 2026-11-04 main session (Claude Opus 5.5): found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: still open; now combat/fight/wild_shape.py _form_statistics (resistances/immunities are the Druid's plus the form's); PlayerCombatant is now combat/fight/new_combatant.py.
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality medium
- 2026-12-22 main session (Claude Opus 5.5): effort medium; Needs PlayerCombatant to record each resistance's source

### DI-042 · Combat UI: damage riders on a Wild Shape form's attacks aren't applied
- **Status:** open
- **Area:** combat-simulator
- **Where:** `content/classes/druid/druid_features.py`, `content/classes/druid/subclasses/druid_moon.py`, `combat/ui/turn_panel_mixin.py`
- **Effort:** large
- **Criticality:** medium

The form's attack buttons roll the stat block's damage only. Not applied: Lunar Radiance (Improved Circle Forms, Moon 6: a form's attacks can deal Radiant instead of their type), Primal Strike (Druid 7: once per turn +1d8 Cold/Fire/Lightning/Thunder on a hit with a Beast form's attack; 2d8 from 15) and Improved Lunar Radiance (Lunar Form, Moon 10: once per turn +2d10 Radiant). The GM must remember and add them by hand. Fix: let a feature declare a rider for form attacks (type swap or extra dice, once per turn) and offer it on the turn column's buttons while current_form(char) is set.

**History**
- 2026-11-04 main session (Claude Opus 5.5): found
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality medium

### DI-052 · 2024 spell usage_tags that don't match the spell text (heal on polymorph spells, control on Find Steed); Conjure X summon tags inconsistent
- **Status:** open
- **Area:** character-engine
- **Where:** `content/spells/spells_dnd2024_extended.json`
- **Effort:** small
- **Criticality:** low

Several 2024 spells carry usage_tags their own text doesn't support, all looking like one bad batch: Find Steed ['control'], Simulacrum ['heal'], True Polymorph ['heal'], Polymorph ['heal'], Shapechange ['heal'], Animal Shapes ['heal'], Astral Projection ['heal'], Alter Self ['damage'], Conjure Celestial ['heal'] (it also deals damage). Separately, 2024 Conjure Animals is tagged summon (an area of spirits) while the same-shaped 2024 Conjure Celestial, Conjure Constructs, Conjure Elemental, Conjure Fey, Conjure Minor Elementals and Conjure Woodland Beings are not. Found during summon-framework S4.1, which only added summon tags; re-tag through the usage-tags skill.

**History**
- 2026-11-05 character-engine-dev: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-056 · Combat UI: an older log's summon resolves to the first spec when one source has two specs of the same creature type
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/Summons.py (source_for, _earlier_names)`
- **Effort:** small
- **Criticality:** low

Since S2.11, summons carry summon_source + summon_spec, so new logs are fine. A summon from a log written before S2.1 has neither key, so source_for falls back to matching the stat block's creature type, and _earlier_names gives the legacy alias "<owner>'s Companion (<type>)" to every spec of that type. With two specs of one type on one source, both resolve to the first spec. No such old log exists today (the four TimeLoopPR logs were rewritten in S2.1, and each companion feature had one spec), so this only matters for logs kept outside the repo.

**History**
- 2026-11-05 main-session: found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: still open; now combat/fight/summoning.py:267 source_for and combat/fight/summons.py:202 _earlier_names.
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-057 · Summon plan: S4.5/S4.7 need Monster Manual stat blocks that CharacterContent can't import
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/spells/spell_summons.py`, `tests/codebase/test_layering.py`, `Notes/active/summon-framework-plan.md (S4.5, S4.7, S3.7)`
- **Effort:** large
- **Criticality:** low

tests/codebase/test_layering.py lets content import only core/helpers/records/model/content, and forbids lazy imports that hide a cycle. So the SPELL_SUMMONS entries for Find Familiar (CR 0 beasts), Animate Dead and Fungal Infestation (Skeleton/Zombie), Create Undead, Danse Macabre etc. can't build their stat blocks from content.monsters. Decide before S4.5 where they come from: handed in by the build as Wild Shape's CreatureForm callables are, or the needed stat blocks moved into a lower layer. Also: an entry must not import a content module that imports SpellFactory (today only CharacterFeats/EpicBoon.py), or Spell.py's import of the registry becomes a cycle.

**History**
- 2026-11-05 main-session: found
- 2026-12-02 claude-main-session: 2026-12-02: SPELL_SUMMONS is gone (spell-identity-plan step 2); a summoning spell's class overrides summons() instead. The import constraint is unchanged: the class is content too.
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality low

### DI-059 · Tests: intermittent UnicodeDecodeError ('charmap' codec, byte 0x8d) in a background thread
- **Status:** open
- **Area:** test-bughunter
- **Where:** `tests/ (unknown test)`
- **Effort:** medium
- **Criticality:** low

One full ./run_tests.sh -q run on 2026-11-05 ended '9303 passed ... 1 warning' with a PytestUnhandledThreadExceptionWarning: a thread's codecs.charmap_decode raised UnicodeDecodeError: 'charmap' codec can't decode byte 0x8d in position 39. Two later runs had no warning. Likely a subprocess whose output is read with the Windows default (cp1252) encoding instead of encoding='utf-8' (0x8d is undefined in cp1252). Which test wasn't captured; grep tests/ for subprocess.run/Popen with text=True and no encoding.

**History**
- 2026-11-05 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-078 · Combat UI: a later step of a casting (spends_use=False) can upcast only by spending a slot
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/ui/conditions_mixin.py (slot_combo, _apply_custom_effect)`
- **Effort:** medium
- **Criticality:** low

The Custom Effect dialog's slot box is both the cost and the upcast level. A row that is a later step of one casting (Ice Knife's explosion, Spirit Guardians: damage, Heroism's temp HP) spends no slot, so it starts at 'No spell slot' with the spell's own dice; choosing a higher slot to get the upcast dice also spends that slot. Nothing remembers the slot the spell was cast with. Suggestion: keep the cast's slot level on the caster's active spell (or the badge's record) and fill a later step's damage at that level without spending; Notes/active/combat-effects-plan/ Q29.

**History**
- 2026-11-10 main session (combat effects 3.5): found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: partly done. A kept area acting again uses the slot level it was cast with (use_cast/dialog.py again_level, arena step 24). A later-step row picked by hand (Ice Knife's explosion, Heroism's temp HP) still only upcasts by spending a slot.
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-089 · A subclass can't replace a base-class feature or the level-2 Fighting Style choice (Demon Hunter: Improved Spectral Sight vs Feral Senses, Void Warrior)
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/classes/ranger/subclasses/ranger_demon_hunter.py`, `content/classes/ranger/ranger.py`
- **Effort:** large
- **Criticality:** medium

Ranger Demon Hunter's Improved Spectral Sight (level 18) says 'This feature replaces the Ranger's Feral Senses feature', but RangerLevel18 always grants FeralSenses and Grants has no way to remove or suppress a base-class feature, so the sheet shows Blindsight 30 (Feral Senses) next to Truesight 30. Likewise the Demon Hunter's Void Warrior (two Warlock cantrips, Wisdom) is an alternative to the level-2 Fighting Style feat, but RangerLevel2.fighting_style is a required FightingStyle, so Void Warrior is only a description card (same for Paladin Blessed Warrior / Ranger Druidic Warrior). Fix: a declared 'replaces=' on subclass grants (or a suppression list the base level checks), and an optional cantrip-pair alternative for the level-2 Fighting Style.

**History**
- 2026-11-14 subclass-implementer: found
- 2026-11-14 subclass-implementer: Oath of the Ebon Blade (content/classes/paladin/subclasses/paladin_ebon_blade.py) hits this four times: Death Coil replaces Lay On Hands, Runic Smite replaces Paladin's Smite, Runic Strikes replaces Radiant Strikes, Improved Death Coil replaces Restoring Touch. The base features stay on the sheet beside them; each replacing card says what it replaces. Holy's Infusion of Light/Beacon of Light still reference Lay On Hands, which is fine.
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality medium

### DI-091 · No Swim/Climb/Fly Speed in the ledger: special movement modes are card text only
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `engine/ledger/ledger.py`, `content/feats/origin_feats.py`
- **Effort:** large
- **Criticality:** medium

SpeedBonus only raises walking speed and CharacterView has no speed query besides base_speed. Features granting a Swim/Climb/Fly Speed (e.g. OriginFeats.ChildOfTheSea's 'Swim Speed equal to your Speed') can only state it on the card, so the sheet's speed block never lists them. Fix: a movement-mode grant in Speed (mode, value or 'equal to Speed' formula) read by the sheet.

**History**
- 2026-11-14 character-engine-dev: found
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality medium

### DI-095 · Pushes and pulls still written only in text, not as CombatEffect.push
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat_effects/combat_effect.py (CombatPush)`
- **Effort:** medium
- **Criticality:** low

Arena step 21 added CombatEffect.push, which the battle map moves targets by. Filled so far: Thunderwave, the Push mastery, the Unarmed Strike's Shove. Still text only, or with no combat effects at all: spells Thunderous Smite (10 + Prone), Gust (up to 5, Medium or smaller), Thorn Whip and Lightning Lure (pulls up to 10), Dust Devil and Gust of Wind (lasting areas); features Pushing Attack maneuver (up to 15, Large or smaller), Open Hand Technique's Push (up to 15), Forceful Blow (15), Marid's Surge (15 + Prone), Tavern Brawler's Push (5), Shield Bash (5 or Prone), Charger (up to 10), Force Demolisher, Force Ballista (up to 5 from the cannon, not the user), Bloated companion's Dreadful Swipe (up to 10), Wrath of the Sea (up to 15, Large or smaller), Thunderbolt Strike (up to 10, Large or smaller), Tempestuous Magic's 20, Mobile Flourish; Repelling Blast (Eldritch Invocation). For spell-combat-effects and feature-combat-effects.

**History**
- 2026-11-18 main-session: found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: now with CombatPush: Tavern Brawler's Push, Wrath of the Sea, Elemental Attunement, Open Hand Technique (plus Thunderwave, Push mastery and Shove from before). The other spells and features listed are still text only.
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-097 · Kept walls other than Wall of Force and Blade Barrier aren't terrain on the map (Wall of Stone, Wall of Ice walk-through)
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/arena/lasting.py`
- **Effort:** medium
- **Criticality:** low

Step 25 reads a kept wall's terrain from its text (wall_terrain): one it calls a barrier or says nothing passes through (Wall of Force) blocks movement and is Total Cover; one that 'provides ... Cover' and whose 'space is Difficult Terrain' (Blade Barrier, Wall of Water) is that. The other walls now read as Walls (parse_area) but give no terrain: Wall of Stone and Wall of Ice are solid (a creature walks through them and has no cover behind them), Prismatic Wall and Wind Wall have rules of their own, Wall of Thorns costs 4 feet a foot and blocks line of sight, Wall of Fire is opaque. Fix: a wall_terrain reading per wording (stone/ice 'panels' with hit points: blocks, Total Cover), or a terrain field on the spell's CombatEffect (the arena plan's Q10); Wall of Thorns' cost needs a cost other than Difficult Terrain's.

**History**
- 2026-11-18 main session (arena step 25): found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: Wall of Stone and Wall of Ice now block and give Total Cover (CombatArea blocks=True, cover=TOTAL). Still left: Prismatic Wall, Wind Wall, Wall of Thorns' 4 ft cost, Wall of Fire's opacity.
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-098 · Fly and Swim Speeds given by features and spells other than Fly are text only, so the battle map can't move them by it
- **Status:** open
- **Area:** feature-combat-effects
- **Where:** `content/species/aasimar.py`, `content/classes/druid/subclasses/druid_stars.py`
- **Effort:** medium
- **Criticality:** low

Step 26 lets a Movement give a speed (combat_effects/modifiers.py: fly_ft, flies (equal to its Speed), swim_ft, swims, hovers), read by combat/arena/speeds.py, and only the Fly spell has one (Movement(fly_ft=60, hovers=True) on its badge). Every other grant is still only text, so a player using it has no Fly or Swim choice in the speed bar: Aasimar Heavenly Wings and Celestial Revelation, Dragonborn Draconic Flight, Draconic Sorcerer's wings, Path of the Wild Heart's aspects, Zealot's and Vengeance Paladin's flight, Circle of the Sea and of the Stars forms, Shadow Cleric, Genie Paladin, Psion Psykinetic, Elements Monk's and Ranger's Swim Speeds, Origin and General feats (OriginFeats.py:2714, GeneralFeats.py:4208), and spells such as Gaseous Form and Alter Self. A feature on all the time gives it from Feature.movement(); one used for a while gives it on its use's badge, as Fly does. 'A Fly Speed equal to twice your Speed' (Armorer, Psi Warrior) needs a field Movement doesn't have yet. For the spell-combat-effects and feature-combat-effects agents.

**History**
- 2026-11-18 main session (arena step 26): found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: now given by a Movement: Circle of the Sea's Aquatic Affinity (swim) and Stormborn (fly), Vengeance's Avenging Angel, Draconic Sorcerer's Dragon Wings, Freedom of Movement (swim) and Fly. The rest of the list is still text only.
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-099 · Battle map: light that spells and carried sources give (Light, Daylight, Flaming Sphere, Moonbeam, a torch) doesn't light painted Darkness
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/arena/senses.py obscured_cells`
- **Effort:** large
- **Criticality:** low

Sight (arena plan step 28) reads only the painted light layer and kept areas that make Darkness or a fog. A creature carrying a torch, or standing in a Daylight's 60-foot Sphere of Bright Light or a Flaming Sphere's light, in a painted dark room is still unseen to eyes without Darkvision; the GM must repaint the light. Fix: kept areas (and a light badge on a creature) whose text gives Bright or Dim Light out to N feet light those cells for obscured_cells, and the Darkness spell's 'nonmagical light can't illuminate it' wins over them.

**History**
- 2026-11-18 claude-opus-5-5: found
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality low

### DI-100 · Battle map: Devil's Sight (see normally in magical and nonmagical Darkness within 120 ft.) isn't a sense sight reads
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/classes/warlock/invocations`, `combat/arena/senses.py sense_ranges`
- **Effort:** medium
- **Criticality:** low

sense_ranges reads a sheet's Senses (Darkvision, Blindsight, Truesight) and badges' Vision. Devil's Sight is an invocation, not a sense grant, so a Warlock with it inside the Darkness spell is read as unseeing (DEEP_DARKNESS stops Darkvision). Fix: a Vision field for 'sees in Darkness, magical too, within N feet' (or a Sense) given by the invocation, read by _seen_in_light like Truesight for Darkness.

**History**
- 2026-11-18 claude-opus-5-5: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-101 · Combat UI: Invisible's 'Concealed' (effects that need their target seen) isn't warned about when a spell targets a creature the caster can't see
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/ui/arena_mixin.py`, `combat/arena/ranges.py spell_range_warning`
- **Effort:** medium
- **Criticality:** low

Step 28 counts sight in attack rolls and triggers' 'you can see it', but a spell that targets 'a creature you can see within range' (Hold Person, Command, Healing Word) cast at a creature the map says the caster doesn't see (Invisible, in Darkness) gets no warning, as a target past its range does. Fix: read 'you can see' in the spell's targeting text and warn like spell_range_warning from DamageMixin._sees.

**History**
- 2026-11-18 claude-opus-5-5: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-102 · Combat UI: the GM's Heavily Obscured and Darkness visibility states aren't read by the battle map's sight
- **Status:** open
- **Area:** combat-simulator
- **Where:** `engine/creatures/combatants.py Visibility`, `combat/arena/senses.py sees`
- **Effort:** medium
- **Criticality:** medium

Since step 28 the Invisible visibility state is the Invisible condition (DI-068), but a creature the GM marks 'Heavily Obscured' or 'Darkness' in the visibility combo is still seen by everyone on the map; only painted Darkness and kept areas hide it. Fix: count those states as its cells being DARKNESS (Darkness) or FOG (Heavily Obscured) in sees, or drop them from the combo in favour of the map.

**History**
- 2026-11-18 claude-opus-5-5: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality medium

### DI-105 · CombatArea can't say several things spells' areas do
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat_effects/area.py`
- **Effort:** large
- **Criticality:** low

Found writing explicit areas (explicit-attributes-plan R9). (1) Difficult Terrain outside a Wall: Dark Star, Grave Ground (enemies only), Spike Growth, Storm of Vengeance (turn 5+), Investiture of Ice, Guardian of Nature. (2) An Emanation from a creature other than the caster, or a Large source's 'within N feet of it': Detonate, Conjure Animals, Conjure Elemental, Guardian of Faith are written as a Sphere aimed at it. (3) An area that never acts: empty acts is DEFAULT_TIMING, so Detect Magic's or Hallow's kept area still gets enters/starts prompts. (4) Movement costing more than Difficult Terrain (Wall of Thorns 4 ft per foot, Wall of Sand 3). (5) A zone beside a wall on both sides that acts on entering it (Prismatic Wall's 20-foot blinding). (6) A Cube that blocks movement (Forcecage's box) or one that only dims light by a step (Shadow of Moil). (7) Several aimed copies of one shape (Fire Storm's ten Cubes, Grave Ground's four squares): written as one.

**History**
- 2026-11-19 main session (Claude Opus 5.5): found
- 2026-11-19 main session (Claude Opus 5.5): Plan written: Notes/backlog/combat-area-gaps-plan.md (7 steps, one per gap)
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality low

### DI-106 · Form-only speeds of summoned spirits are all granted, and their Fly Speed is lost
- **Status:** open
- **Area:** combat-simulator
- **Where:** `content/monsters/cr_0/monsters.py (Elemental Spirit, Draconic/Fiendish/Elemental-style spirits with 'X only' speeds)`
- **Effort:** medium
- **Criticality:** medium

Four CR_0 stat blocks scrape a per-form speed into speed_special_rules (e.g. 'Land only); Fly 60 ft. (Air only); Swim 30 ft. (Water only'; Elemental Spirit's 'burrow 40 ft.; Earth only); Fly 40 ft. (hover; Air only); Swim 40 ft.'; Swarm of Insects' 'Climb or Fly 20 ft. (DM's choice)'). Since Phase 4.1 of Notes/active/explicit-attributes-plan.md the fight reads speed_swim_ft / speed_burrow_ft / hover, so each such spirit always has its swim, burrow and hover whatever form it took, and no longer gets the Fly Speed the old speed-text regex gave it (speed_fly_ft is None). Needs speeds per chosen form (the summon's option), not one set.

**History**
- 2026-11-19 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality medium

### DI-109 · Homebrew abilities in older save prose have no save or damage effects, so their picker rows roll nothing
- **Status:** open
- **Area:** monster-ability-converter
- **Where:** `content/monsters/cr_1/monsters_homebrew.py`, `content/monsters/cr_15/monsters_homebrew.py`, `tests/content/monsters/test_effect_text.py`
- **Effort:** large
- **Criticality:** medium

Homebrew stat blocks written in older prose ("Each creature within 10 feet of it must make a DC 12 Dexterity saving throw, taking 10 (3d6) Force damage on a failed save, or half as much damage on a successful one") were never read by Phase 4.3's reader, which knows the 2024 wording ("Dexterity Saving Throw: DC 12, ..."). So their picker rows roll nothing: 14 have no combat_effects at all, and 8 have only an area effect (CombatEffect(area=...)) with no save, DC or damage. tests/content/monsters/test_effect_text.py::test_no_ability_with_a_roll_in_its_text_lacks_effects only checks what that reader finds, so it misses them.

No combat effects: Fresh Accursed "1 x Mumbling the Curse"; Accursed Group (3) and (5) "Grab"; Curse Body Broken "Scream of the Trapped"; Curse Mind Broken "Memory Shatter"; The Headless Dragon "Frightful Presence", "Wing Buffet", "Grasping Hands" (lair); The Bell Saint "Muffled Toll", "Toll of Rising"; Sister Lumen "Interrupting Chime"; Ser Caldus "Rite of Silence"; The Crown Without a King "Coronation"; The Road Choir "Directions to Salvation"; traits: Brain-Bloated Accursed "Curse-Feeding Mind", The Hunter "Unnerving Calm".
Only an area: Curse Cracked "Cracking Surge"; Curse Mind Broken "Curse Discharge"; The Headless Dragon "Sigil Breath"; Priest of the Black Tongues "Curse-Throat Wail"; Sister Lumen "Peal of Still Choirs"; The Choirmaster "Warding Rasp"; The Mouth That Walks "Noc'tra's Wail"; Elf Druid of the Land "Circle of the Land Magic".

Fix: write each one's CombatEffect by hand (save ability, dc, damage, half_on_success, conditions), and widen the test to flag a homebrew ability whose text names "DC <n> <Ability> saving throw" without a save effect. Since Phase 6.1 the More Info dialog's save table reads the effects too, so these show no table until then (before, extract_dc read the number from the text).

**History**
- 2026-11-19 main session (explicit-attributes Phase 6): found
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality medium

### DI-110 · Monster traits that roll a save (Death Burst, ...) have no combat effects: no picker row, no save table
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/tools/monster_effect_text.py`
- **Effort:** medium
- **Criticality:** medium

Phase 4.3 wrote combat_effects only for the action sections (actions, bonus actions, reactions, legendary actions), so a trait that rolls a save has none: the catalog's Death Burst (Dust, Ice, Magma, Mud, Smoke, Steam Mephit, Magmin, Gas Spore Fungus, ...) and others, 30 catalog traits in all. They get no picker row (a trait is listed only with effects) and, since Phase 6.1, no save-chance table in the More Info dialog (it read "DC 10" from the text before). Some traits' DCs aren't saves at all (Kenku's Mimicry is a DC 14 Wisdom (Insight) check), so the old table was wrong for those.

Fix (needs a decision: should a trait like Death Burst be a picker row?): give rolling traits combat_effects, with a trigger where there is one (Death Burst: when it drops to 0 Hit Points), via combat/tools/monster_effect_text.py's reader extended to traits, and insert them as Phase 4.3 did.

**History**
- 2026-11-19 main session (explicit-attributes Phase 6): found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality medium

### DI-115 · Combat UI: a reopened fight gives a healed-from-0 creature its conditions in another order (Bloodied before Prone)
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/fight/log.py`
- **Effort:** small
- **Criticality:** low

Heal a player at 0 HP to 5 HP (of a larger maximum): the live fight has conditions ['Prone', 'Bloodied'] (Unconscious ends, Prone stays, then Bloodied), and the reopened fight (explore.py replay_matches) has ['Bloodied', 'Prone']. Cosmetic (card badge order), but replay_matches reports it. Repro: probe on time_loop_pr_square: knock Maggie out with damage, _apply_heal 5, replay_matches. Older than step 5.4 (same on 6db2ccba).

**History**
- 2026-11-24 main-session: found
- 2026-12-10 main session (Claude Opus 5.5): Re-reproduced 2026-12-10 with the issue's probe: live ['Prone', 'Bloodied'], reopened ['Bloodied', 'Prone']. Left for after the clean-code plan's log steps.
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-147 · Homebrew attacks whose hit forces an old-style save carry it only as a note, with no save row
- **Status:** open
- **Area:** monster-ability-converter
- **Where:** `content/monsters/cr_4/monsters_homebrew.py`, `content/monsters/cr_3/monsters_homebrew.py`, `content/monsters/cr_2/monsters_homebrew.py`, `content/monsters/cr_0/monsters_homebrew.py`
- **Effort:** medium
- **Criticality:** medium

Found while moving structured attacks' effects into hit_notes/extra_effects (Notes/done/monster-ability-effects-plan.md, step 2). These additional_ruling texts use the old 'must succeed on a DC N <Ability> saving throw or ...' prose, which monster_effect_text's reader misses, so the attack's effects have only an 'Also: ...' note and the picker never rolls the save or applies its condition: Marshal Virel's Throat Strike (DC 13 Con, Silenced + no Reactions), Greypaw and Greypaw (Grown)'s Bite (DC 12 Str, Prone, Medium or smaller), the Curse-High Accursed's Clinging Euphoria (DC 11 Str or Dex, attaches). Fix: an extra_effects save row with trigger=CombatTrigger(TriggerEvent.HIT, optional=False, after=<attack>), spends_use=False, as Braud the Broad's Haymaker has; or rewrite the ruling in the 2024 'Strength Saving Throw: DC 12 ...' form.

**History**
- 2026-12-06 main-session: found
- 2026-12-17 main session (Claude Opus 5.5): 2026-12-17: Greypaw (Grown) (CR 2) and Greypaw (CR 3) Bites now have the extra_effects save row (HIT, after='Bite', largest_target Medium, Prone); Greypaw (Young) (CR 1) has no rider. Still open: Marshal Virel's Throat Strike and the Curse-High Accursed's Clinging Euphoria
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality medium

### DI-156 · generate_monsters.py no longer reproduces the committed monsters.py files
- **Status:** open
- **Area:** combat-simulator
- **Where:** `tools/monsters/generate_monsters.py`, `content/monsters/cr_*/monsters.py`
- **Effort:** large
- **Criticality:** medium

Running python -m tools.monsters.generate_monsters and then Black on the output (2026-12-10, HEAD a815ed72) changes all 29 CR_*/monsters.py: about +2,900/-1,500 lines, e.g. a description="" on every stat block, Ability imported on its own line and merged differently, other field differences. So the committed files were changed in place by later migrations, and any regeneration (needed for a reader change such as DI-107's) would bring all of that in. Fix: bring the generator up to what the files hold (diff a regenerated tree against HEAD until it's empty, Black included), then add a test that generating gives the committed files.

**History**
- 2026-12-10 main session (Claude Opus 5.5): found
- 2026-12-21 character-engine-dev: 2026-12-21, explicit-over-implicit Step 3: still true for all 27 tiers (compared generator output, LF and Black, with each file: none matches), so the MONSTERS tuples were added to every cr_*/monsters.py by hand, in exactly the generator's new format (checked: generator + Black gives the same tail). When this is fixed, regenerating must keep the MONSTERS tuple; a test that generating gives the committed files would cover it.
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality medium

### DI-159 · Combat UI: a Grappled creature dragged into a kept area is logged as entering it twice, the second time as 'moved onto'
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/fight/moves.py:188`
- **Effort:** small
- **Criticality:** low

relocate() takes the walker's 'before' (who_is_in) before drag() runs, and drag() calls relocate() for the held creature, which logs 'Goblin enters Clover's Moonbeam.' and records it (ENTERS). The walker's own 'after' then sees the dragged creature as newly in too, so the same line is logged again, put in the status again, and a second AreaEntered goes out as MOVED_ONTO (the window's _offer_area_prompt dedups the button, so only the log/status show it). Probe: Edmund at F6 grappling a Goblin at G6, Moonbeam (5-ft. Cylinder) on G9; move_combatant(step, edmund, Cell(5, 8)) logs 'Goblin enters Clover's Moonbeam.' twice. Same at HEAD 6d3b9b7d (ArenaMixin._relocate), so not caused by the R46 move. Fix: take the walker's 'before' after the drag, or leave out of the walker's entered() whoever drag() moved.

**History**
- 2026-12-13 code-reviewer: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-161 · SpellClassConverter's _IMPORTS has no gate names (CombatGates, CreatureType), so effects.py add can't write a gated effect into a module that doesn't import them yet
- **Status:** open
- **Area:** spell-combat-effects
- **Where:** `tools/spell_class_converter.py (_IMPORTS)`
- **Effort:** small
- **Criticality:** low

Same gap as DI-070 had for modifier names. Writing Mass Polymorph's effect (gates=CombatGates(creature_types=...)) into Level9.py failed with NameError: CombatGates; add rolled itself back, and the import had to be added by hand before rerunning add. Fix: add CombatGates and CreatureType (combat_effects.gates) to the names the converter imports when an effect uses them.

**History**
- 2026-12-15 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-165 · A FAILS_SAVE trigger fires only on the creature that failed, so an ally's reroll reaction can't be a combat_effects row
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/outcomes.py:307`, `combat_effects/combat_effect.py:691`
- **Effort:** medium
- **Criticality:** low

FailedSaveOutcome.sides returns Sides(char, char): only the failer's own rows answer. CR 1 Curse Channeler's reaction 'Whispered Defiance' (Trigger: Harald fails a saving throw within 60 ft of the channeler and it can see him; Harald rerolls) has no way to be offered when Harald fails a save, and reroll_save requires a FAILS_SAVE trigger, so the reaction is text-only for now. Fix: let a FAILS_SAVE row fire for another creature within within_ft (like REDUCES_TO_ZERO's others_within_ft), rerolling the failer's save.

**History**
- 2026-12-16 monster-designer: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-166 · Monster sheets always print 3 legendary-action boxes; no field for a monster's legendary action uses
- **Status:** open
- **Area:** combat-simulator
- **Where:** `sheets/monster_sheet_writer.py:657`, `engine/creatures/combatants.py:201`
- **Effort:** small
- **Criticality:** low

ExtendedCombatantData has legendary_actions (the options) but no count of uses per round; the count lives only in description text. MonsterSheetWriter draws LEGENDARY_ACTIONS_PER_ROUND (3) boxes for every monster with legendary actions. Scenario: HaraldCursed (CR 7) has 1 legendary action per round, but Output/MonsterSheets/cursed_harald/harald.html shows 3 boxes. Fix: add a legendary_action_uses field (default 3) to ExtendedCombatantData and draw that many boxes (also usable by the combat UI).

**History**
- 2026-12-17 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-170 · A counted CombatantSpec without a name is numbered by its class name
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/encounters/config.py:49`
- **Effort:** small
- **Criticality:** low

CombatantSpec.names() uses self.monster.__name__ when count > 1 and name is None, so CombatantSpec(MischievousChristmasElf, count=2) shows 'MischievousChristmasElf 1' in the combat window instead of 'Mischievous Christmas Elf 1'. ENCOUNTERS.md says leaving name out uses the stat block's own name (its combatant_type). summary() (line 67) does the same. Workaround: pass a name. Fix: number the stat block's combatant_type.

**History**
- 2026-12-20 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-172 · move_modules.py leaves a moved file's relative import pointing at its old package
- **Status:** open
- **Area:** tooling
- **Where:** `.claude/skills/coding-guidelines/move_modules.py:893`, `.claude/skills/coding-guidelines/move_modules.py:799`
- **Effort:** medium
- **Criticality:** low

A relative import is rewritten only when the module it names moves. Moving a/one.py (from .util import X) alone to c/one.py exits 0 and keeps 'from .util import X', which now means c.util (missing). Merging a/one.py and b/two.py, each 'from .util import X' with a different X, into c/both.py writes one 'from .util import X' with no conflict: _bindings compares the relative spelling, not the absolute module. No effect on the folder plan's moves (every relative import sat in a folder that moved whole). Fix: in _import_from (and the ImportStar branch) set changed when node.relative and self.new_package != self.package, so _spelled re-anchors or absolutizes it; resolve relative imports against each part's old package before merge_texts compares bindings; test with imports_cleanly.

**History**
- 2026-12-20 code-reviewer: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality low

### DI-175 · Two build classes are in no build list: MulticlassTestCharacterBuilder and Y2024FighterBardValorCloverCharacterBuilder
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `builds/test_characters/multiclass_test.py:125`, `builds/characters/y2024_fighter_bard_valor_clover.py`, `tests/builds/test_catalog.py`
- **Effort:** small
- **Criticality:** low

Found by explicit-over-implicit Step 2's tests/builds/test_catalog.py. Neither was in BuildSelector before, so neither is rendered, snapshot-tested (build_stats.json) or smoke-tested by test_all_builds. MulticlassTestCharacterBuilder is used directly by tests/building/test_character_builder.py and tests/engine/character/test_multiclass.py. The Clover one is a 'Fighter 1 / Bard Valor 3 comparison' next to the registered y2024_bard_valor_clover. Step 2 kept the 159 builds and the snapshots unchanged, so test_catalog.py lists both in NOT_IN_CATALOG. Fix: add each to builds/catalog.py (TEST_CHARACTERS / CHARACTERS) and regenerate the snapshots with UPDATE_SNAPSHOTS=1 after checking the diff, or delete the Clover comparison; then empty NOT_IN_CATALOG.

**History**
- 2026-12-21 main-session: found
- 2026-12-21 main-session: Until listed, multiclass_report.py (which now reads builds/catalog.py) can't report on them, though the multiclass-builds skill names both as reference builds.
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality low

### DI-178 · The Creator's generated build file isn't stable: reloading and regenerating 32 builds drops imports
- **Status:** open
- **Area:** character-creator-gui
- **Where:** `character_creator/code_gen.py`
- **Effort:** medium
- **Criticality:** medium

For 32 of the 158 registered builds, generate(load(build)) written to a file, loaded and generated again differs from the first output: the second drops import names (general_feats, epic_boons, DivineStrikeChoice, ...). The first generation imports names used only by level params above spec.level, which it doesn't write, so the second load never sees them. Harmless (unused imports) but the output isn't a fixed point. Same on HEAD 9e61a66d. Fix: collect identifiers only from the levels code_gen writes.

**History**
- 2026-12-21 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality medium

### DI-183 · 13 monster abilities still end at a colon: their list (eye rays, moods, Vampire Weaknesses, effect options) is in other HTML than loose text
- **Status:** open
- **Area:** content-scraper
- **Where:** `tools/monsters/scrape_monsters.py, content/monsters/monsters_raw.json`

After the DI-035 fix, these still stop at ':' because their lists are in another shape (likely <ul>/tables or nested paragraphs): beholder-zombie, death-tyrant, spectator Eye Rays; fey-spirit Fey Step; gibbering-mouther Gibbering; pirate-admiral Scimitar; satyr-revelmaster Fey Melody; sphinx-of-valor Roar; umber-hulk Confusing Gaze; vampire, vampire-spawn, vampire-umbral-lord Vampire Weakness; warrior-commander Greatsword. Also the Legendary Actions intro ('Legendary Action Uses: 3 ...') is dropped since no ability precedes it. Fix: look at one page's HTML, teach parse_ability_sections that shape, re-fetch these 13, sync monsters.py literals as for DI-035.

**History**
- 2026-12-22 main session (Claude Opus 5.5): found

### DI-184 · Casting a summon spell the caster doesn't know summons nothing: CharacterView has no calculate_attack_bonus()
- **Status:** open
- **Area:** combat-simulator
- **Where:** `content/spells/spell_summons.py`, `engine/character/view.py`
- **Effort:** small
- **Criticality:** low

spell_summoner (combat/fight/summoning.py) falls back to the game's copy (spell_casting_ability None) when the player doesn't know the spell. spell_summons() returns [] for that copy, so the cast goes through with no summon, because a spirit's attack bonus is the caster's spell attack modifier and CharacterView only offers calculate_attack_bonus_for_ability(ability). Fix: add calculate_attack_bonus() (Character already has it) to the CharacterView Protocol, and let SummoningSpell.ability be the character's own when the copy has none.

**History**
- 2026-12-23 combat-simulator (Claude Opus 5.5): found

### DI-187 · The CR 0 catalog still lists the 2024 spell-summon stat blocks (Bestial Spirit, Giant Insect, ...) with unparsed 'Bonus equals your spell attack modifier' attacks
- **Status:** open
- **Area:** monster-designer
- **Where:** `content/monsters/cr_0/monsters.py`
- **Effort:** small
- **Criticality:** low

Casting the spells now builds these from the caster (content/spells/spell_summons.py), so the catalog entries (AberrantSpirit, AnimatedObject, BestialSpirit, CelestialSpirit, ConstructSpirit, DraconicSpirit, ElementalSpirit, FeySpirit, FiendishSpirit, GiantInsect, OtherworldlySteed) are only reachable as plain monsters (Add Combatant), where their attacks have no to-hit and Giant Insect's reach counts as 5 ft. Decide whether generate_monsters.py should skip them (they're placeholders with HP 0 for some) or keep them.

**History**
- 2026-12-23 combat-simulator (Claude Opus 5.5): found

### DI-189 · A spell in a monster's Spellcasting list whose parenthetical holds commas is dropped (Shapechange on the Ancient Silver/... dragon)
- **Status:** open
- **Area:** monster-ability-converter
- **Where:** `engine/creatures/monster_ability_text.py:read_casts`
- **Effort:** small
- **Criticality:** low

'At Will: Detect Magic, Mind Spike (level 5 version), Minor Illusion, Shapechange (Beast or Humanoid form only, no Temporary Hit Points gained from the spell, ...)': _named_spells splits on the commas inside the parentheses, so Shapechange isn't read and gets no MonsterCast/picker row. Fix: split the list on commas outside parentheses only, then add the missing casts entries (DI-188's script approach).

**History**
- 2026-12-23 main session (Claude Opus 5.5): found

### DI-190 · The Psion class package (26 feature classes) is unreachable: no CharacterClass.PSION and no ClassEntry in content/classes/catalog.py
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/classes/psion/psion_features.py`, `content/classes/psion/subclasses`
- **Effort:** large
- **Criticality:** low

content/classes/psion/ defines the Psion's features and three subclasses (Metamorph, Psykinetic, Telepath), but rules.classes.CharacterClass has no PSION and catalog.CLASSES/SUBCLASSES list none of it, so no build, Creator or handout can grant them. Found by tests/content/classes/test_granted_features.py (KNOWN_GAPS). Fix: finish and register the class (CharacterClass member, CLASS/SUBCLASS entries, catalog), or move the draft out of content/.

**History**
- 2026-12-23 main-session: found

### DI-191 · Domain and Oath spell Feature classes are never granted: the level builders grant those spells with add_spell instead
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/classes/cleric/subclasses/cleric_life.py`, `content/classes/paladin/subclasses/paladin_devotion.py`
- **Effort:** small
- **Criticality:** low

GraveDomainSpells, KnowledgeDomainSpells, LifeDomainSpells, LightDomainSpells, TrickeryDomainSpells, WarDomainSpells (cleric subclasses) and OathOfTheAncientsSpells, OathOfDevotionSpells, GenieSpells, GlorySpells, OathOfVengeanceSpells (paladin subclasses) are defined but no level builder grants them: e.g. ClericLifeLevel3.add_features calls data.add_spell(Spells.Bless) directly. Dead code, or the sheet is missing their cards. Found by tests/content/classes/test_granted_features.py (KNOWN_GAPS). Fix: grant the feature (with its spells) or delete the class.

**History**
- 2026-12-23 main-session: found

### DI-192 · Seven class Feature classes no level builder grants (superseded or used only as text)
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/classes/bard/bard_features.py`, `content/classes/paladin/paladin_features.py`
- **Effort:** small
- **Criticality:** low

bard_features.ExpertiseLevel9, druid_features.AdditionalWildShapeForms, fighter_features.EpicBoon, fighter_battle_master.CombatSuperiority, monk_features.UnarmoredDefenseText (barbarian grants its own), paladin_features.FightingStyle (paladin grants fighting_styles.FightingStyle picks) and paladin_features.AbjureFoes (only read inside another feature's description) are defined but never granted. Found by tests/content/classes/test_granted_features.py (KNOWN_GAPS). Fix per class: grant it, delete it, or (AbjureFoes) make it a private helper.

**History**
- 2026-12-23 main-session: found

### DI-193 · Public, non-abstract base classes Maneuver, ArcaneShotOption and WildShapeBoost read as features nobody grants
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/classes/fighter/maneuvers.py:17`, `content/classes/fighter/subclasses/fighter_arcane_archer.py`, `content/classes/druid/wild_shape_forms.py`
- **Effort:** small
- **Criticality:** low

Each is only a base for the real options (maneuvers, arcane shots, Circle Forms) but is public and not abstract, so a sweep of the class packages counts it as a feature that is never granted. Found by tests/content/classes/test_granted_features.py (KNOWN_GAPS). Fix: make each abstract (an abstractmethod) or private (_Maneuver), updating the names CHOICES and annotations use.

**History**
- 2026-12-23 main-session: found

### DI-194 · The Creator's default Fighting Style is Arcane Warrior with Strength, which Arcane Warrior refuses
- **Status:** open
- **Area:** character-creator-gui
- **Where:** `character_creator/ui.py:1364`, `content/feats/fighting_styles.py:321`
- **Effort:** small
- **Criticality:** low

ClassPickerEditor defaults to the first choice by name (ArcaneWarrior), and its spellcasting_ability: Ability defaults to the first member, STRENGTH; ArcaneWarrior.__init__ raises ValueError for anything but INT/WIS/CHA, so a fresh Fighter, Paladin, Ranger or Swords Bard likely fails to build until the player changes it. Seen while writing content/classes/default_builds.py, which declares INTELLIGENCE in its _PICKS. Fix: declare the allowed abilities in the annotation (plan Step 8) so the default is a valid one.

**History**
- 2026-12-23 main-session: found

### DI-195 · test_more_info_unchanged fails for arcanaloth and sphinx since d8829799 gave their Spellcasting a casts field
- **Status:** open
- **Area:** combat-simulator
- **Where:** `tests/combat/ui/test_more_info.py`, `content/monsters/cr_12/monsters.py`
- **Effort:** small
- **Criticality:** low

Commit d8829799 (Give restored monster Spellcasting lists their casts field) changed the restored stat blocks, and the More Info golden for arcanaloth and sphinx wasn't regenerated, so ./run_tests.sh -q -x stops there on a clean HEAD. Fix: look at the More Info diff for the two, and if the casts lines are intended, regenerate their golden.

**History**
- 2026-12-23 main-session: found

### DI-196 · The Creator offers ManeuverWithSavingThrow, a nameless base class, as a Battle Master maneuver
- **Status:** open
- **Area:** character-creator-gui
- **Where:** `character_creator/registry.py:71`, `content/classes/fighter/maneuvers.py:34`
- **Effort:** small
- **Criticality:** medium

CHOICES[Maneuver] lists ManeuverWithSavingThrow between Lunging Attack and Maneuvering Attack. It is only the base of the saving-throw maneuvers, has no name, and its card is empty, so a player can pick a maneuver that does nothing. Found by the class handouts (explicit-over-implicit Step 7b), which skip it. Fix: drop it from CHOICES (and make the base abstract or private, as DI-193 says for Maneuver).

**History**
- 2026-12-23 content-scraper: found

### DI-197 · The Ambush maneuver is named "Ambush:" with a trailing colon
- **Status:** open
- **Area:** character-engine
- **Where:** `content/classes/fighter/maneuvers.py:47`
- **Effort:** small
- **Criticality:** low

Ambush passes name="Ambush:" to Feature.__init__, so the sheet, the Creator and the handouts show the card as "Ambush:". Fix: name="Ambush" (check snapshots: a Battle Master build that takes it changes).

**History**
- 2026-12-23 content-scraper: found

### DI-198 · An epic boon is granted as a class feature, while general feats are granted as feats
- **Status:** open
- **Area:** character-engine
- **Where:** `content/classes/fighter/fighter.py:200`
- **Effort:** small
- **Criticality:** low

Each class's level 19 calls data.add_feature(self.epic_boon), so the boon is stamped GrantKind.CLASS with the class's level, while the general feats at levels 4, 8, ... go through general_feat.grant_to(data) and are stamped as feats. A reader of a class's grants (default_builds, the handouts) sees the boon as a class feature. Found by the class handouts (explicit-over-implicit Step 7b), which leave EpicBoon out by name. Fix: grant the boon through the feat scope as the general feats are, if that is the intent.

**History**
- 2026-12-23 content-scraper: found

### DI-200 · A once-per-turn triggered row (Sneak Attack) is offered only for the first creature an Apply hits
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/triggers.py:252`
- **Effort:** small
- **Criticality:** low

Sneak Attack: 'Once per turn, you can deal an extra 1d6 damage to one creature you hit'. outcome_firings skips a once_per_turn row's later firings in the same collection, so a Shortsword Apply hitting the Orc and the Ogre offers Sneak Attack for the Orc alone and the GM can't pick the Ogre in the pop-up. Fix: offer it for every creature hit, and let the pop-up take at most one of them.

**History**
- 2026-12-24 main-session: found

### DI-201 · Combat UI: a summon spell's creature stays when its spell ends (Concentration broken or duration over)
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/fight/summons.py (bring_in), combat/fight/cascade.py (end_concentration_spells)`

Giant Insect (and the other Summon spells) say the creature disappears when the spell ends. Nothing reads SummonLifetime.DURATION when the spell's Concentration ends or its duration runs out, so the creature stays in the fight. Seen with a second cast of Giant Insect: Rowan's Concentration on the first ends, and the first insect leaves only because the new one replaces it. This was already the case before step 5.4's summon slice (R53), which only moved the code. Fix: when a summon spell ends, dismiss its owner's summons from that spell (Action.DISMISS), e.g. from end_concentration_spells / the duration tick.

**History**
- 2026-12-24 combat-simulator: found

### DI-202 · A lone creature in an area acting at turn start and end (Hunger of Hadar) gets only the end-of-turn button
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/fight/area_reminders.py:53`

remind_lasting_areas checks 'only once per turn' by area and creature across the ended and the starting turn of one Next. With one combatant (or all others dead and skipped), the same creature ends one turn and starts the next in the same call, so an area acting at both (Hunger of Hadar: Cold as its turn starts, Acid as it ends) offers only the ENDS button, though they are two turns. The window did the same before the move (it's kept for slice 5, a pure move). Fix: dedupe per turn (ended vs starting), not across the Next.

**History**
- 2026-12-24 combat-simulator: found

### DI-204 · A monster's picker rows carry no action_cost, so using one never spends its Action, Bonus Action or Reaction
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/fight/picker/effect_options.py:78 (monster_action_options); combat/fight/resources.py:242`

effect_options lists a stat block's Actions, Bonus Actions and Reactions with action_cost=None (only its section title tells them apart), so effect_lacks/counted_action_lack never checks the monster's action and paying for the row counts only a recharge, per-day use or legendary cost. The window and the core alike let a monster use two Actions in a turn. The simulator's first tactic (combat/simulation/tactics.py's takes_an_action) reads the stat block's 'actions' list to tell an Action; once monster rows carry their section's ActionCost, that check becomes row.action_cost and the action is spent by the core.

**History**
- 2026-12-25 main-session: found

### DI-205 · The sheets' weapon table and the combat window's to-hit table ignore a natural 1 and 20 (+10 against AC 10 shows 100%)
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `engine/items/weapon.py:42`, `combat/ui/dialogs_mixin.py:184`

Both build their chance to hit from rules/odds.py's probability_of_success, which has no rule for a 1 on the d20 always missing or a 20 always hitting (2024 PHB 'Rolling a 1'; Rules Glossary, Critical Hit). They should call rules/odds.py's attack_hit_chance (clamped to 1/20..19/20). Fixing it changes the weapon tables on the sheets: its own commit, with the golden snapshots regenerated after reading their diff.

**History**
- 2026-12-25 code-reviewer: found

### DI-206 · Flameskull's Spellcasting: Magic Missile picker row is a save with no ability or DC, but Magic Missile has no save
- **Status:** open
- **Area:** spell-combat-effects
- **Where:** `content/monsters (Flameskull)`

Its EffectOption has roll=SAVE, ability None, dc None. Magic Missile's darts hit automatically. The simulator's tactic skips the row as one it can't judge (no DC), so a simulated Flameskull never casts it; the window's dialog keeps its last DC. Probe: effect_options of Flameskull's combatant, the row named like 'Magic Missile'.

**History**
- 2026-12-25 code-reviewer: found

### DI-208 · Arcane Warrior fighting style's two chosen Wizard cantrips are never granted as spells
- **Status:** open
- **Area:** character-engine-dev
- **Where:** `content/feats/fighting_styles.py:308`
- **Effort:** small
- **Criticality:** medium

ArcaneWarrior(cantrip_1, cantrip_2, ability) only names the cantrips in its description; FightingStyle has no granted_spells, so the cantrips get no spell cards and validate() cannot check them (e.g. the wasted-pick check). Fix: grant them as chosen spells (FeatureSpell(..., chosen=True)) when the style is granted, the way a Feature's granted_spells() does.

**History**
- 2026-12-25 character-engine-dev: found

### DI-209 · Combat snapshots stale after the builds' spell swap: 9 test_combatant_unchanged and 1 test_a_party_members_rows fail
- **Status:** open
- **Area:** combat-simulator
- **Where:** `tests/combat/fight/test_combatant_snapshots.py`, `tests/combat/fight/picker/test_picker_rows.py`
- **Effort:** small
- **Criticality:** low

Commit d6e46ba8 (Swap the builds' wasted spell picks) changed the spells of Ranger Hunter PC4 and seven Wizards and regenerated the sheet hashes, but not the combat golden files. Failing at HEAD: test_combatant_unchanged for Y2024_Ranger_Hunter_PC4, Y2024_Wizard_Divination_PercivalFarsight, Aurelio Timeward, Orbeck Gravewell, Quillon Inkbound, Corvin Farsummon, Alistair Formbend, Elowen Fatereader, Seraphine Silvertongue (spells_with_level differs, e.g. Speak with Animals -> Fog Cloud); test_a_party_members_rows[a_christmas_guest-Y2024RangerHunterPC4CharacterBuilder]. Fix: check the diffs are only the swapped spells, then regenerate those goldens with UPDATE_SNAPSHOTS=1 (without xdist, DI-015).

**History**
- 2026-12-25 main-session: found

### DI-210 · set_up accepts a lineup that leaves one side empty; the simulator then reports a 100% win in 0 rounds
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/simulation/setup.py:64`
- **Effort:** small
- **Criticality:** medium

With --count LINE=0 on every monster line (or --leave-out for every member and ally), set_up returns a FightSetup with nobody on one side, and run_batch reports 'the party won 100%' (or the monsters) in 0 rounds with exit 0, which reads as a real balance result. Probe: python -m tools.simulate_encounter black_tongues_skirmish --runs 1 --count 'Common Cultist=0' --count Accursed=0. Fix: set_up raises ValueError when the counted encounter has no monsters, or when no member or ally takes part; tools/simulate_encounter.py already turns that into a one-line usage error. Test each case in tests/combat/simulation/test_setup.py.

**History**
- 2026-12-26 code-reviewer: found

### DI-211 · Divine Smite's trigger asks for a melee attack, not a Melee weapon or an Unarmed Strike
- **Status:** open
- **Area:** spells
- **Where:** `content/spells/spell_classes/level1.py:917`

DivineSmite's combat effect has CombatTrigger(TriggerEvent.HIT, attacks=AttackKind.MELEE). The 2024 spell says 'immediately after hitting a target with a Melee weapon or an Unarmed Strike'. So a thrown Handaxe or Javelin (a ranged attack made with a Melee weapon) should allow it, and a melee spell attack should not. AttackKind has no 'melee weapon' value, so the gate can't say this yet.

**History**
- 2026-12-26 main-session: found

### DI-212 · The smite spells (Searing, Thunderous, Wrathful, Blinding, Branding, Staggering, Banishing, Shining Smite) have no CombatTrigger, so the fight core never offers them on a hit
- **Status:** open
- **Area:** spell-combat-effects
- **Where:** `content/spells/spell_classes/level1.py:4647`
- **Effort:** medium
- **Criticality:** medium

Each is cast 'immediately after hitting a target with a Melee weapon or an Unarmed Strike' (Bonus Action), but its class has no combat_effects with CombatTrigger(TriggerEvent.HIT, ...), unlike Ensnaring Strike (level1.py:989). effect_options lists them with trigger None, so triggered_rows never builds a row: neither the window's trigger pop-up nor the simulator (SPENDING_TRIGGER_POLICY, which now judges a spell's row by its slots) meets them. Found listing every row accepts_trigger would accept over all builds: across Paladin and Ranger builds only Ensnaring Strike and Divine Smite (Paladin's Smite) are triggered spells. Fix: give each a combat_effects with its HIT trigger (melee weapon or Unarmed Strike), concentration where the spell has it.

**History**
- 2026-12-26 combat-simulation-R28: found
- 2026-12-26 combat-simulation-R28: The other seven smite classes are in content/spells/spell_classes/level1.py to level5.py (one file per spell level).

### DI-213 · Self-range Bonus Action rows (Expeditious Retreat, Swift Quiver, Bladesong) have no targets_self, so they go on the selected target
- **Status:** open
- **Area:** spell-combat-effects
- **Where:** `content/spells/spell_classes`
- **Effort:** small
- **Criticality:** low

A Bonus Action listing over every build (effect_options) shows Expeditious Retreat and Swift Quiver (Range: Self) and Bladesong (it affects you) with EffectOption.targets_self False, while Rage, Divine Favor and Armor of Agathys have it True. Picked with an enemy selected, the effect lands on the enemy. Fix: targets_self=True in their CombatEffects (spell classes; Bladesong's feature).

**History**
- 2026-12-26 main-session: found

### DI-216 · A monster's later step of a spell (Cultist Fanatic's Spiritual Weapon: attack again) spends another daily use
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/fight/effects_given.py:588`
- **Effort:** small
- **Criticality:** medium

A monster's row for a later step of a spell it casts from a limited action spends another daily use, and is offered with no casting up. Cultist Fanatic: "Spiritual Weapon (2/Day): Spiritual Weapon: attack again" (Bonus Action, its CombatEffect has spends_use=False) is an OptionKind.MONSTER_ACTION row, so is_later_step (combat/fight/effects_given.py), which asks for OptionKind.SPELL, is False for it, and applying it spends the monster action. Seen by applying it through the core twice with no Spiritual Weapon cast: both applied, uses left 1, then 0 (row unavailable), so the attack on a later turn can't be made after two. A player character's row spends nothing. Fix: a monster row whose effect has spends_use=False costs its Bonus Action and no use, and counts as a later step.

**History**
- 2026-12-29 Claude (simulator R31 listing): found

### DI-217 · Four Arcane Archer multiclass tests fail: their build picks Prestidigitation, which Rock Gnome already grants
- **Status:** open
- **Area:** test-bughunter
- **Where:** `tests/content/classes/fighter/subclasses/test_fighter_arcane_archer.py`
- **Effort:** small
- **Criticality:** low

test_multiclass_archer_features_follow_fighter_level_not_character_level (3 cases) and test_multiclass_archer_dc_uses_total_level_proficiency raise ValueError in engine/character/known_spells.py:177: 'Spell Prestidigitation is picked at Fighter level 3 but is also granted at Rock Gnome level 1, so the pick is wasted'. The build under test predates that check. Fix: pick Druidcraft (Arcane Archer Lore's other cantrip) or another species in the tests.

**History**
- 2026-12-29 Claude (simulator R31): found

### DI-218 · An upcast Armor of Agathys spends another slot each time its wearer is hit
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/fight/paying.py`, `combat/fight/picker/trigger_rows.py`
- **Effort:** small
- **Criticality:** medium

picker/trigger_rows.py's badge_trigger_row sets slot_level on the retaliation row only so its damage scales with the slot the spell was cast with ("It costs nothing: the casting paid"), but pay_for_effect (paying.py) spends a slot of that level whenever effect.slot_level is set. Failing scenario: Armor of Agathys cast at level 3, its wearer hit by an Ogre: level 3 slots go 2 -> 1. Only upcast castings are affected (levels_up > 0). Fix: in pay_for_effect, don't spend the slot when the pick is a SPELL row with counts_uses False.

**History**
- 2026-12-30 code-reviewer: found

### DI-219 · A hit that makes a summon vanish at 0 Hit Points gives no AttackOutcome
- **Status:** open
- **Area:** combat-simulator
- **Where:** `combat/fight/apply.py`
- **Effort:** small
- **Criticality:** low

_apply_to_target returns right after deal_hit when the target left the fight (a summon that vanishes at 0 HP), before after_attack, so the hit fires none of the attacker's HIT rows and the simulator's report (combat/simulation/tally.py) counts its damage and knockout but neither the attack nor the hit. Probe: a hit on a 1 HP vanishing summon gave damage_dealt 8, knockouts 1, no attack. Fix for the count: keep attacks made and hit in the source's stats where the roll is settled (STAT_KEYS), and let tally.py read them; whether HIT rows should fire there is a separate question.

**History**
- 2026-12-30 code-reviewer: found

## Fixed

### DI-001 · Temporary Hit Points stack instead of keeping one amount
- **Status:** fixed · 2026-10-28 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:_apply_temp_hp`, `combat/ui/logging_mixin.py:338`

_apply_temp_hp adds new temp HP to the old (5 + 8 = 13); replay does the same. 2024 rule (Playing the Game > Temporary Hit Points, not in the local glossary): temp HP don't stack; the creature keeps either the old or the new amount. Fix: max(old, amount) or a keep/replace prompt, in both places.

**History**
- 2026-10-28 rules-checker: found
- 2026-10-28 main-session: marked fixed; Temp HP keep max(old, new) live and on replay; log line says which amount was kept (uncommitted)
- 2026-10-28 main-session: Committed in ff16d3a1

### DI-002 · No instant death from massive damage
- **Status:** fixed · 2026-12-11 · 2f49220a
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:_do_apply_damage`

A 20/20 creature with 10 temp HP takes 70: it ends at 0 HP and 'dying'. 2024 rule (Playing the Game > Instant Death): if damage reduces you to 0 HP and the remainder equals or exceeds your HP maximum, you die. Fix: compute the overflow before clamping HP to 0; if overflow >= max_hp, set death_saves_fail = 3.

**History**
- 2026-10-28 rules-checker: found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: half done. Damage taken while already at 0 HP now kills when it is at least the HP maximum (combat/fight/health.py damage_at_zero_hp, 'massive'). Damage that drops a creature from above 0 with the remainder >= its maximum still leaves it dying: combat/fight/damage.py take_damage/damage_target, and drop_firings' docstring (combat/lasting_effects/damage_firings.py:90) says the simulator doesn't apply it.
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress
- 2026-12-10 main session (Claude Opus 5.5): marked fixed; deal_damage kills a dying creature whose damage past 0 is at least its HP maximum (health.dies_outright, damage.die_outright), logged as a massive DEATH_SAVE_FAIL so the replay agrees; tests in tests/combat/fight/test_damage_dealt.py.
- 2026-12-11 main session (Claude Opus 5.5): marked fixed in 2f49220a

### DI-003 · Damage at 0 HP adds no failed death save and doesn't end Stable
- **Status:** fixed · 2026-11-15 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:_do_apply_damage`

A dying creature at 0 HP takes 3 damage: failures stay 0. A stable creature that is hit stays stable. 2024 rule (Playing the Game > Damage at 0 Hit Points): 1 failed save, 2 on a Critical Hit, death if the damage >= HP maximum. The UI has no crit flag, so at least add 1 failure (and clear Stable) when pre_hp <= 0 and dmg > 0.

**History**
- 2026-10-28 rules-checker: found
- 2026-11-15 combat-ui-tester: Still reproduces on 2026-11-15 through the UI (combat-ui-explore): ashelm_church, Thum Schtock dropped to 0 (Unconscious, death saves 0/0), then 3 bludgeoning from Accursed Group of 3 via the Damage field + _apply_damage: hp 0, death saves stay 0/0, the log has only 'takes 3 Bludgeoning damage'. A crit flag is now available on the Use / Cast path (an attack roll of 'nat 20' / AttackRoll.is_critical), so the two-failure case could be done there.
- 2026-11-15 combat-simulator: marked in-progress; Fixing
- 2026-11-15 combat-simulator: marked fixed; _deal_damage takes critical= (the Damage field's typed/pending attack roll, the Use / Cast roll's is_critical); damage > 0 to a dying or Stable creature that makes death saves calls DamageMixin._damage_at_zero_hp: 1 failure, 2 on a crit, 3 (dead) if the hit's damage >= hit_point_maximum; Stable ends (both counts reset, then the failures). Logged as DEATH_SAVE_FAIL with a dict value {newly_dead, failures, ends_stable, massive}; _apply_replay_action and compute_player_log_stats (stats.death_save_fail_kills) read it, old bool values unchanged. Undo is the step's snapshot.

### DI-004 · Unconscious isn't applied at 0 HP
- **Status:** fixed · 2026-10-28 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:_do_apply_damage`

Knockout drops Concentration but never adds the Unconscious condition, so its effects (attackers have Advantage, hits within 5 ft are crits, auto-fail Str/Dex saves) aren't shown. Fix: add Unconscious at knockout for creatures that make death saves; remove it when HP is regained.

**History**
- 2026-10-28 rules-checker: found
- 2026-10-28 main-session: marked fixed; Knockout adds Unconscious to creatures that make death saves; healing/short rest/revive remove it (uncommitted)
- 2026-10-28 main-session: Committed in ff16d3a1

### DI-005 · No buttons for a natural 20 or natural 1 on a death save
- **Status:** fixed · 2026-12-11 · 2f49220a
- **Area:** combat-simulator
- **Where:** `combat/ui/cards_mixin.py`

A 20 should restore 1 HP; a 1 counts as two failures. Today the GM clicks Fail twice or heals 1 by hand.

**History**
- 2026-10-28 rules-checker: found
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress
- 2026-12-10 main session (Claude Opus 5.5): marked fixed; The dying card has Nat 1 (two failures, logged with failures=2 for the replay) and Nat 20 (regains 1 HP through heal_target) buttons; DamageMixin builds the row (_death_save_buttons), replacing two window-state stubs. Tests in test_combat_damage_rules.py.
- 2026-12-11 main session (Claude Opus 5.5): marked fixed in 2f49220a

### DI-006 · Healing brings a dead creature back to life
- **Status:** fixed · 2026-10-28 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:_apply_heal`, `combat/ui/rest.py:172`

Any heal on a creature with 3 failed death saves gives it HP, resets the saves and logs 'is resurrected'; healing a dying/stable creature is also logged as 'resurrected'. Dead.md: 'A dead creature has no Hit Points and can't regain them unless it is first revived by magic such as the Raise Dead or Revivify spell.' User deferred this on 2026-10-28 (may be a deliberate GM shortcut); confirm with them before fixing.

**History**
- 2026-10-28 rules-checker: found
- 2026-10-28 main-session: marked fixed; User confirmed: heal/short rest skip dead creatures; new Revive button on a dead card sets 1 HP (Action.REVIVE, replayed); downed heal logs 'regains consciousness' (uncommitted)
- 2026-10-28 main-session: Committed in ff16d3a1

### DI-008 · Negative damage or heal input isn't rejected
- **Status:** fixed · 2026-11-03 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:_do_apply_damage`, `combat/ui/damage_mixin.py:_apply_heal`

Typing -5 as damage adds 5 temp HP (temp_reduction = min(temp_hp, -5)); a negative heal deals damage. Reject values below 0 in both handlers.

**History**
- 2026-10-28 rules-checker: found
- 2026-11-03 main-session: marked in-progress
- 2026-11-03 main-session: marked fixed; Already fixed by 4ad8f4ab: parse_damage/parse_amount reject a leading '-' and totals below 0, so Damage, Heal and Temp HP refuse them with a 'Nothing applied' status. Added test_negative_amount_is_refused (tests/combat/fight/test_combat_damage_rules.py) covering all three handlers.

### DI-009 · Summons with hp=0 stat blocks show as dead in the combat simulator
- **Status:** fixed · 2026-10-28 · uncommitted
- **Area:** combat-simulator
- **Where:** `content/monsters/cr_0/monsters.py:DraconicSpirit`

Spell-summoned creatures (e.g. Draconic Spirit) have hp=0 in their generated stat block because the spell sets their HP. Since 03bcecb0 a monster at 0 HP without death_saves is dead, so they appear with the skull icon until the GM sets HP. Possible fix: prompt for HP when adding a 0-HP combatant, or treat max_hp == 0 as 'HP not set'. Don't hand-edit the generated monsters.py.

**History**
- 2026-10-28 main-session: found
- 2026-10-28 claude-main: marked in-progress; Main session working on it
- 2026-10-28 claude-main: marked fixed; Initiative screen now asks for HP for any combatant with max HP 0 (Start Combat stays disabled until it's a positive number) and _char_death_state treats max HP 0 as 'HP not set', not dead. Uncommitted in the working tree.
- 2026-10-28 claude-main: Committed in f6dbd2d2

### DI-010 · UPDATE_SNAPSHOTS with -n auto can lose golden updates
- **Status:** fixed · 2026-11-20 · uncommitted
- **Area:** test-bughunter
- **Where:** `tests/_snapshot_helpers.py`, `pytest.ini:7`

On 2026-10-28, 'UPDATE_SNAPSHOTS=1 ./run_tests.sh -q -k "<5 builds>"' rewrote only 4 of the 5 builds' sheet_hashes.json entries; rerunning for the missing build alone fixed it. Likely several xdist workers read-modify-write the same golden file at once. Fix: lock the golden file during updates, or have the update path run with -p no:xdist / -n 0.

**History**
- 2026-10-28 main-session: found
- 2026-10-28 claude-main: Also seen in tests/snapshots/combat_ui_cards.json (via tests/_combat_ui.py check_golden): the races left truncated, invalid JSON, not just lost entries
- 2026-11-03 main-session: Hit again 2026-11-03: UPDATE_SNAPSHOTS=1 pytest on test_combat_ui_cards/more_info/combatant_snapshots lost writes (combatants.json got 31 of 166 lines). -n 0 works. conftest's xdist_group only takes effect with --dist loadgroup, which pytest.ini doesn't pass.
- 2026-11-09 main-session: Hit again 2026-11-09 (S.4): an update over every build left JSONDecodeErrors and 27 builds unwritten. Cause confirmed: pytest.ini's addopts has -n auto but no --dist loadgroup, so conftest's xdist_group does nothing. Workaround: UPDATE_SNAPSHOTS=1 ./run_tests.sh -q -n 0 ... Fix: add --dist loadgroup to addopts.
- 2026-11-20 main session (Claude Opus 5.5): marked fixed; tests/conftest.py pytest_cmdline_main (tryfirst) turns -n off when UPDATE_SNAPSHOTS=1, so every golden update runs in one process. The old xdist_group marker did nothing without --dist loadgroup and missed goldens without 'snapshot' in the node id. Checked: an update run starts no workers; a normal run still starts 6

### DI-011 · Spell improved descriptions orphaned by the 2024 spell additions
- **Status:** fixed · 2026-10-28 · ea8a58f5
- **Area:** spell-improved-descriptions
- **Where:** `content/spells/spells_dnd5e_improved.json`, `content/spells/spells_dnd2024_improved.json`

a19d9d7e added 2024 versions of Catnap, Enervation, Negative Energy Flood and Power Word Pain, so their 2014 improved descriptions no longer loaded and Astral Flood's flavor stopped matching its rescraped text. This broke 20 tests (spell descriptions, 5 build snapshots, 10 order-invariance).

**History**
- 2026-10-28 main-session: found
- 2026-10-28 main-session: marked fixed; 2024 improved descriptions written, orphaned 2014 entries removed, 5 builds' goldens regenerated
- 2026-10-28 git-commit: marked fixed in ea8a58f5

### DI-012 · Epic boons can't grant spells, so boon spells are text only
- **Status:** fixed · 2026-10-28 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/classes/bard/bard.py:296`, `content/feats/epic_boons.py:955`, `content/feats/epic_boons.py:1275`, `content/feats/epic_boons.py:385`

Every class base adds the level-19 boon with data.add_feature(self.epic_boon) (ArtificerBase.py:264, BarbarianBase.py:204, BardBase.py:296, ... RogueBase.py:188), which has no spell path. So Boon of Revelry's Otto's Irresistible Dance, Boon of Siberys's chosen spell and Boon of Magic School Mastery's spells appear only in the description and are never added to the character's spell list or spell cards. Fix: give EpicBoon an optional grant_to(data) hook like GeneralFeat.grant_to (GeneralFeats.py:112) and have the class bases call it, then move the three boons' spells onto it.

**History**
- 2026-10-28 main-session: found
- 2026-10-28 main-session: marked in-progress; Starting: unified feature spell-grant hook in the engine
- 2026-10-28 main-session: marked fixed; Feature.granted_spells() (engine/character/known_spells.py FeatureSpell) is now the one way a feature grants spells; Character.spell_grants grants them with the feature, stamped like it. Boon of Revelry, Siberys and Magic School Mastery declare their spells (listed as '<boon> (<class> Level 19)'); feats, class and subclass features moved off their own grant paths. Tests in tests/engine/character/test_spell_grants.py.
- 2026-10-28 main-session: Committed in 5b7d6912

### DI-014 · tag_report.py misses usage_tags set as a class attribute
- **Status:** fixed · 2026-11-19 · uncommitted
- **Area:** main-session
- **Where:** `.claude/skills/usage-tags/tag_report.py:36`

tag_report.py finds tags only as a literal usage_tags=[...] keyword in a call inside the class. A class that sets _USAGE_TAGS = [...] and passes it via a base class's __init__ shows as untagged, although the card renders the tags. Found while adding the Faerun Epic Boons (the agent worked around it by passing the literal in each subclass's super().__init__). Fix: also read a class-level _USAGE_TAGS list, or fall back to instantiating the feature and reading .usage_tags.

**History**
- 2026-10-28 main-session: found
- 2026-11-19 main session (Claude Opus 5.5): marked in-progress
- 2026-11-19 main session (Claude Opus 5.5): marked fixed; tag_report.py also reads a class-body _USAGE_TAGS / USAGE_TAGS list or tuple literal; keyword matching stays list-only (spell classes pass tuples to SpellRules). Counts unchanged: 771 features, 662 spells, check OK

### DI-020 · tests/tooling/test_format_changed.py fails where format_changed.sh is checked out with CRLF (core.autocrlf=true)
- **Status:** fixed · 2026-11-10 · uncommitted
- **Area:** character-engine-dev
- **Where:** `format_changed.sh:13`, `tests/tooling/test_format_changed.py:38`

In worktree agent-af14d0d23a4dd92e0 (core.autocrlf=true) format_changed.sh is LF in the index but CRLF on disk, and 3 tests fail: test_formats_a_given_file, test_skips_format_sh_exclusions, test_staged_refuses_partly_staged_file, with bash errors "line 13: $'\r': command not found" and "set: pipefail: invalid option name". Suggested fix: a .gitattributes entry '*.sh text eol=lf' so shell scripts always check out with LF.

**History**
- 2026-10-28 character-engine-dev: found
- 2026-11-09 combat-simulator: Hit again 2026-11-09 in a worktree (combat effects 3.1): the same 3 tests fail, everything else passes.
- 2026-11-09 main-session: 2026-11-09: reproduces per checkout, not per branch. In .claude/worktrees/agent-a4cd6d9a2cf96ff85 git ls-files --eol showed format_changed.sh as i/lf w/crlf (autocrlf checkout) and the 3 tests failed; the main checkout has w/lf and they pass. Git Bash grep/od hide the CRs, so check with git ls-files --eol or Python read_bytes. rm + git -c core.autocrlf=false checkout -- format_changed.sh fixes a checkout without a content change.
- 2026-11-09 main-session: marked in-progress; Adding .gitattributes '*.sh text eol=lf' in the main checkout.
- 2026-11-10 main-session: marked fixed; .gitattributes '*.sh text eol=lf' committed with the combat effects 3.3 merge; git ls-files --eol shows attr/text eol=lf on all four .sh files

### DI-021 · Character Creator offers private _Base feat classes (e.g. _DragonmarkFeat, _GreaterPlanarPact) as pickable feats
- **Status:** fixed · 2026-11-19 · uncommitted
- **Area:** character-creator-gui
- **Where:** `character_creator/registry.py:425`

concrete_subclasses doesn't skip names starting with '_', so _DragonmarkFeat, _GreaterDragonmarkFeat, _GreaterPlanarPact (and older _SchoolAdept, _AbilityScoreFeat, _SpellcastingOriginFeat) appear in feat pickers; constructing them raises AttributeError (_NAME/_ABILITIES). Fix: filter cls.__name__.startswith('_') in Registry.

**History**
- 2026-10-28 code-reviewer: found
- 2026-11-19 main session (Claude Opus 5.5): marked in-progress
- 2026-11-19 main session (Claude Opus 5.5): marked fixed; Registry.concrete_subclasses skips names starting with '_'; OriginFeat and _AbilityScoreFeat pickers now list no private bases

### DI-023 · Improved descriptions of new feats drop 'you can' on optional, use-limited benefits
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/feats/epic_boons.py:817`, `content/feats/epic_boons.py:898`, `content/feats/epic_boons.py:939`, `content/feats/epic_boons.py:682`, `content/feats/general_feats.py:4644`, `content/feats/general_feats.py:3819`, `content/feats/origin_feats.py:2413`
- **Effort:** small
- **Criticality:** medium

wrong text (rules-checker, source = each feat's own get_description()). Several new improved descriptions turn an optional, use-limited benefit into one that always happens, so a player reading the card thinks the once-per-turn / once-per-rest use is spent automatically on the first qualifying roll. The branch already fixed this pattern for Grappler and Tavern Brawler ("use both" -> "can use both").
- EpicBoon.py:817 Boon of Exquisite Radiance, Powerful Radiance: card "use the highest number possible for each damage die"; source "you can instead use the highest number possible ... Once you use this benefit, you can't do so again until you finish a Long Rest."
- EpicBoon.py:898 Boon of Fortune's Favor: card "reroll it and use the new roll"; source "you can reroll it and must use the new roll. Once you use this benefit, you can't do so again until the start of your next turn."
- EpicBoon.py:939 Boon of Poison Mastery, Perfect Poisoner: card "use the highest number possible for each die"; source "you can instead use the highest number possible for each die" (once per turn).
- EpicBoon.py:682 Boon of Bloodshed, Power from Pain: card "deal extra damage ..."; source "you can deal extra damage to the target equal to your Proficiency Bonus" (once per turn).
- GeneralFeats.py:4644 Infernal Dragoon, Devil's Favor: card "When you make a D20 Test, add +2 to the roll. Once per Long Rest."; source "you can add a +2 bonus to the roll. Once you use this benefit, you can't do so again until you finish a Long Rest."
- GeneralFeats.py:3819 Greater Aberrant Mark, Mark of Inspiration: card "When you cast a cantrip, roll one or two unexpended Hit Point Dice, then expend them ... Proficiency Bonus times per Long Rest."; source "When you cast a cantrip, you can roll one or two of your unexpended Hit Point Dice" (each use spends HP dice and a use).
- OriginFeats.py:2413 Fey Pact, Honeyed Words: card "reroll it and use the new roll"; source "you can reroll the check, and you must use the new roll."
Fix: put the choice back in each row ("can use the highest number...", "can reroll it; must use the new roll", "can add +2", "can roll one or two..."). No mechanics change; text only.

**History**
- 2026-10-28 rules-checker: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality medium
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; you can restored on the 7 cards, plus Overwhelming Strike and Heavy Weapon Mastery

### DI-024 · Multiclass Monks who don't start as Monk get no Martial Arts die or Dexterity on Unarmed Strike (Kagen shows 1d4 -1 instead of 1d12 +5)
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/classes/monk/monk.py:225`, `content/classes/monk/monk_features.py:MartialArts`, `builds/characters/y2024_rogue_shadow_monk_kagen_voidstep.py:92`
- **Effort:** medium
- **Criticality:** high

contradicts (wrong number on a sheet). Source: SourceTexts/ClassTexts/monk.txt:85 "Martial Arts Die. You can roll 1d6 in place of the normal damage of your Unarmed Strike or Monk weapons. This die changes as you gain Monk levels" and :87 "Dexterous Attacks. You can use your Dexterity modifier instead of your Strength modifier for the attack and damage rolls of your Unarmed Strikes and Monk weapons."
The Martial Arts die and Dexterity reach the Unarmed Strike only through MonkCustomStarterClassArgs.default_equipment (MonkBase.py:225-237); MonkFeatures.MartialArts has no apply() that touches weapons. So a character who doesn't start as Monk keeps the plain 1d1 + Str strike at any Monk level.
Probe: builds/characters/y2024_rogue_shadow_monk_kagen_voidstep.py (Rogue 1 / Monk 19, Str -1, Dex +5, Tavern Brawler) shows Unarmed Strike "1d4 -1" (Tavern Brawler's 1d4 + Str now beats the 1d1). Per the rules it is 1d12 + 5 (Martial Arts d12 at Monk 17+, Dexterous Attacks). Without Tavern Brawler the same gap shows 1d1 -1. The new Tavern Brawler work makes it visible but didn't cause it.
Suggested fix (character-engine-dev): have MartialArts.apply() register a WeaponDamageDie for weapons with is_unarmed_strike (and Monk weapons) using the Martial Arts die for the character's Monk level, the same "used only where it beats the weapon's own die" mechanism Tavern Brawler uses (WeaponMinimumDamageDie, Improvements.py:370). It also needs Dexterity, or the better of Str/Dex, as the ability, since WeaponDamageDie holds a single ability. Then the starting-class default equipment no longer has to carry the die.

**History**
- 2026-10-28 rules-checker: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked in-progress
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; MartialArts.apply records a WeaponMinimumDamageDie for Monk weapons: the Martial Arts die for the Monk level (WeaponDamageDie.damage_roll is now a function of ClassLevels) + the better of Str/Dex, which the attack roll uses too. A die equal to the weapon's own now counts, so a d6 Spear still gets Dexterity. Kagen: Unarmed Strike 1d12 +5. Snapshots not yet regenerated; the unarmored/no-Shield requirement is still not modelled.

### DI-025 · Warlock pact magic slots aren't tracked in the combat UI
- **Status:** fixed · 2026-11-03 · cbf7e0ae
- **Area:** combat-simulator
- **Where:** `combat/PlayerCombatant.py:124`

combatant_from_character loads character.spell_slots only; character.pact_magic_slots never reaches the combatant dict, so a Warlock's card shows no slots, the 1-9 keys do nothing, and the Cast Spell dialog's slot picker says 'No slots tracked' and spends none. Fixing it needs pact slots kept apart from spell slots (a multiclass has both, a Short Rest restores only pact slots) plus their card row, rests and player-log replay. No Warlock in the Curse of the Lich party right now.

**History**
- 2026-10-31 main-session: found
- 2026-11-03 main-session: marked in-progress
- 2026-11-03 main-session: marked fixed; Players carry pact_slots apart from spell_slots, with their own add/remove_pact_slot log actions. Shown on the card, More Info and party view; spent by the 1-9 keys (once spell slots of that level run out), Cast Spell and Custom Effect (PactSlot choices); restored by Short Rest; replayed from the player log. Tests: tests/combat/ui/test_pact_slots.py.
- 2026-11-03 git-commit: marked fixed in cbf7e0ae

### DI-026 · Breaking concentration by casting another spell replays as an extra cast
- **Status:** fixed · 2026-10-31 · 97b31819
- **Area:** combat-simulator
- **Where:** `combat/ui/spells_mixin.py:_apply_cast_spell`

The 'ends (concentration broken by casting X)' log line carries action=CAST_SPELL with no value. _apply_replay_action counts every CAST_SPELL as a cast, so replaying the player log gives one spells_cast too many and a None key in spells_cast_by_name. Found by code-reviewer; existing bug, not fixed here.

**History**
- 2026-10-31 main-session: found
- 2026-10-31 main-session: marked fixed; New casts no longer tag the ended spell as a cast, and replay skips the valueless entries in older logs.
- 2026-10-31 main-session: marked fixed in 97b31819

### DI-027 · Cards read ability scores of 10 or less as modifiers
- **Status:** fixed · 2026-11-20 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/cards_mixin.py:_add_ability_rows`

_add_ability_rows treats scores as modifiers unless one is over 10, so a Commoner shows +10 on every ability on its card. No stat block or campaign log holds modifiers. Saves in saves.py no longer do this. The cards golden has a modifier_scores case that pins the old reading.

**History**
- 2026-10-31 main-session: found
- 2026-11-20 main session (Claude Opus 5.5): marked in-progress
- 2026-11-20 main session (Claude Opus 5.5): marked fixed; _add_ability_rows always reads scores (ability_modifier). Golden case modifier_scores replaced by low_scores (10/8/10/3/9 -> +0/-1/+0/-4/-1)

### DI-028 · Player timers and condition notes do not survive replaying the player log
- **Status:** fixed · 2026-10-31 · 5247bcd7
- **Area:** combat-simulator
- **Where:** `combat/ui/logging_mixin.py:_rebuild_players_from_log`

timed_conditions, custom_condition_descriptions and repeat_saves on a player are not restored, so after a restart the condition stays with no timer or note. Predates the Custom Effect dialog, which makes timed conditions on players more common.

**History**
- 2026-10-31 main-session: found
- 2026-10-31 main-session: marked fixed; A fight in progress now keeps each player's active spells, timers, notes, repeat saves and owed Concentration saves in its log (PLAYER_FIGHT_KEYS), restored when the fight is continued.
- 2026-10-31 git-commit: marked fixed in 5247bcd7

### DI-029 · End Encounter leaves the Player Screen on the last round
- **Status:** fixed · 2026-10-31 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/encounters_mixin.py:223`

_leave_encounter switches to the party view without calling _refresh_views or starting _views_timer, so an open Player Screen keeps showing the finished fight's round and rows (monsters included) until something else refreshes it. Reproduced offscreen: after _leave_encounter the window was last told 'Round 1' with 3 rows, while a manual refresh gives 'Waiting for the fight to start' with 0. Start combat, HP changes, next and previous turn, undo across a round and back to initiative all refresh correctly. Fix: call self._refresh_views() at the end of _leave_encounter. Part of Notes/active/player-web-view-plan.md.

**History**
- 2026-10-31 main-session: found
- 2026-10-31 main-session: marked in-progress; Being fixed as step 1 of Notes/active/player-web-view-plan.md
- 2026-10-31 combat-simulator: marked fixed; _leave_encounter now calls _refresh_views. The same gap existed in Load Encounter: _open_encounter_log now refreshes too, so a fresh encounter no longer leaves the last fight on the Player Screen or the link. Tests in tests/combat/ui/test_player_server.py.

### DI-030 · *.html in .gitignore hides combat/ui/player_page.html from git
- **Status:** fixed · 2026-10-31 · uncommitted
- **Area:** combat-simulator
- **Where:** `.gitignore:210`, `combat/ui/player_page.html`

The player link's page is a source file, but the repo-wide *.html rule ignores it: git status doesn't list it and a commit won't include it, so on a fresh checkout every start of the player link fails with 'The link couldn't start ... No such file or directory'. Reproduce: git check-ignore -v combat/ui/player_page.html. Fix: add the line !combat/ui/player_page.html after *.html in .gitignore. .gitignore was outside the player web view task's scope.

**History**
- 2026-10-31 combat-simulator: found
- 2026-10-31 main-session: marked fixed; Added !combat/ui/player_page.html after *.html in .gitignore; not committed yet

### DI-031 · Player Link can't offer a Tailscale address, though the plan recommends Tailscale for remote players
- **Status:** fixed · 2026-11-01 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/player_server.py:31`, `combat/ui/dialogs_mixin.py:875`, `Notes/active/player-web-view-plan.md:166`

rank_addresses keeps only 192.168/16, 10/8 and 172.16/12, but Tailscale uses 100.64.0.0/10, and the address combo isn't editable, so the dialog can't serve on a tailnet IP. The plan's 'Only the address in the link would differ' is therefore wrong. Fix: allow 100.64.0.0/10 in _PRIVATE_NETWORKS (ranked last), or correct the plan. Found by reading the code, not by running Tailscale.

**History**
- 2026-11-01 main-session: found
- 2026-11-01 main-session: marked in-progress
- 2026-11-01 main-session: marked fixed; rank_addresses now keeps 100.64.0.0/10, ranked last, with tests. Not tried with a real Tailscale connection.

### DI-033 · Monster action rolls ignore the target's Half or Three-Quarters Cover
- **Status:** fixed · 2026-11-09 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/turn_panel_mixin.py:299`

_attack_hits compares the total with the target's bare AC, though Half Cover (+2) and Three-Quarters Cover (+5) are tracked in the target's visibility_states and SourceTexts/RulesGlossary/Combat/Attacks/Cover.md adds them to AC. Example: a monster action rolling 14 against an AC 13 target with Half Cover (effective AC 15) shows HIT and fills the Damage field; by the rules it misses. The 'vs AC' text at line 260 shows the bare AC too. Fix: one helper for a target's effective AC (first_number plus the cover bonus, the highest grade only), used here and by any other attack check.

**History**
- 2026-11-01 code-reviewer: found
- 2026-11-09 main-session: marked fixed; Plan step 3.2: _roll_action checks the one target's AC with attack_rolls.armor_bonus (cover plus modifiers), and 'vs AC' shows that AC.

### DI-034 · Attack rolls don't count conditions: Advantage/Disadvantage from Restrained, Paralyzed, Blinded, Poisoned etc., and Paralyzed/Unconscious critical hits
- **Status:** fixed · 2026-11-09 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/saves.py:roll_attack`, `combat/ui/turn_panel_mixin.py:_roll_d20_for_attack`

Saving throws in the Custom Effect dialog count conditions per target (saves.py _with_conditions), but none of the three attack paths do: roll_attack (Custom Effect), the monster action buttons, and the Attack roll field. In the Custom Effect dialog one Advantage setting covers every target, so a +5 attack on a Paralyzed Tiger and a healthy Bandit can't be rolled correctly in one go. Attack rolls against Blinded, Paralyzed, Petrified, Restrained, Stunned or Unconscious creatures have Advantage; a Blinded, Poisoned, Prone or Restrained attacker has Disadvantage. Prone targets and the automatic critical hits on Paralyzed/Unconscious depend on being within 5 feet, which the UI doesn't know, so those need flagging for the GM rather than applying. Documented as not counted in KEYBOARD_SHORTCUTS.md.

**History**
- 2026-11-02 main-session: found
- 2026-11-09 main-session: marked in-progress; Plan step 3.2: conditions as data (combat/lasting_effects)
- 2026-11-09 main-session: marked fixed; Plan step 3.2 (R27): the Custom dialog's rolls and a monster's action buttons count the attacker's and target's conditions from combat_effects/rules_conditions.py; position/sight-dependent ones (Prone, Paralyzed/Unconscious crits, Invisible, Frightened, Grappled) are noted, not counted; a typed roll stays as typed.

### DI-035 · Monster Spellcasting entries have lost their spell lists: the text stops at the colon
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** content-scraper
- **Where:** `combat/monsters_raw.json`, `tools/monsters/generate_monsters.py`
- **Effort:** medium
- **Criticality:** high

109 of the 115 Spellcasting entries across the monster classes end at 'casts one of the following spells ...:' with no spell names, for example Pixie, Giant Owl and Priest Acolyte. combat/monsters_raw.json has the same cut text, so the loss is in the scrape, not in generate_monsters.py. Monsters also have no structured spell field. The combat UI therefore can't tell which spells a monster knows. Only hand-written entries such as PriestOfTheBlackTongues list them. Fix: rescrape the lists into monsters_raw.json, then regenerate.

**History**
- 2026-11-02 main-session: found
- 2026-11-07 main-session: The Custom Effect picker now offers the spells a monster's other abilities name ('casts Fear', 'uses Spellcasting to cast Mind Spike (level 3 version)') at the Spellcasting DC (effect_options.monster_action_options), but the Spellcasting row itself still has nothing to list until the scraped text has its spells again.
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; scrape_monsters.py now folds the loose text/<em>/<br> nodes after a </p> into the ability before them. Re-fetched the 121 monsters with a colon-ended ability: all 109 Spellcasting lists restored in monsters_raw.json and, as the same string literals the generator writes, in 23 cr_*/monsters.py (regenerating is blocked by DI-156). Text only: no casts= on these entries yet. The 13 other colon-ended lists are a new entry.

### DI-036 · Encounter difficulty treats 2024 XP budgets as floors, so it rates one tier too low
- **Status:** fixed · 2026-12-23 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/EncounterDifficulty.py:classify_difficulty`
- **Effort:** medium
- **Criticality:** medium

classify_difficulty uses the 2014 '>= threshold' convention: 800 XP against four level 3s (Low 600, Moderate 900) is rated Low. In the 2024 DMG the XP Budget per Character is the most XP you may spend for that difficulty, so 800 XP exceeds the Low budget and is a Moderate encounter; anything above the High budget is beyond High. Fix: classify by the lowest tier whose budget the XP does not exceed (and flag XP over the High budget), then update the --difficulty output, tests and campaign difficulty notes. Workaround used in TimeLoopPR: encounters sit exactly on a budget number, which is the same tier under both readings.

**History**
- 2026-11-02 main-session: found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: still open, unchanged; now combat/encounters/difficulty.py:182 classify_difficulty.
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality medium
- 2026-12-22 main session (Claude Opus 5.5): effort medium; Changes every encounter's rating, needs a tier above High, tests and campaign notes
- 2026-12-23 main session (Claude Opus 5.5): marked in-progress
- 2026-12-23 main session (Claude Opus 5.5): marked fixed; Fixed in 8f7598f6: budgets are ceilings, Beyond High past High, Trivial dropped; tests and campaign notes updated.

### DI-037 · Combat UI: features that spend a Wild Shape use don't take it from Wild Shape's count
- **Status:** fixed · 2026-12-11 · 69768e41
- **Area:** combat-simulator
- **Where:** `combat/ui/features_mixin.py`, `content/classes/druid/druid_features.py`

Uses are counted per feature name in char['feature_uses_used'], so Starry Form, Land's Aid, Wild Companion, Wildfire Spirit and similar features that cost 'a use of Wild Shape' count their own uses (if any) and leave Wild Shape's untouched. Scenario: a Stars Druid with 2 Wild Shape uses enables Starry Form twice, then can still Wild Shape twice (the card menu says '2 left'). Fix: let a feature declare that it spends another feature's uses, and have _count_feature_use charge that one.

**History**
- 2026-11-04 main session (Claude Opus 5.5): found
- 2026-11-28 feature-combat-effects: Land's Aid now has rows (thorns, healing) that would spend Wild Shape's use once content/classes/druid/subclasses/druid_land.py adds it with extends=DruidFeatures.WildShape (as Archdruid is); until then the picker counts no use. Nature's Sanctuary the same when described.
- 2026-11-28 feature-combat-effects: Correction to the note above: Land's Aid was left undescribed after all (its healing step is a spends_use=False row, which DI-121 makes cost a second Magic action). It still needs extends=DruidFeatures.WildShape in DruidLand.py when described.
- 2026-11-29 main session (Claude Opus 5.5): Land's Aid, Nature's Sanctuary, Wrath of the Sea and Starry Form are now extends=DruidFeatures.WildShape, so their described picker rows will spend Wild Shape's uses (Starry Form's text-read row, DI-119, is gone with it: an undescribed extension has no row). Left open for the card menu's Enable Feature path, which this didn't check.
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: mostly fixed. Starry Form, Land's Aid, Nature's Sanctuary and Wrath of the Sea are extends=WildShape, so their picker rows spend Wild Shape's uses; Summon Wildfire Spirit's summon costs SummonCost(feature_use='Wild Shape'). Enable Feature (_apply_feature) has no window caller any more, only tests. Left: Wild Companion (its row says to spend the slot or use by hand) and 2014 Spores' Symbiotic Entity (no uses, no Wild Shape cost).
- 2026-12-11 main session (Claude Opus 5.5): marked in-progress
- 2026-12-11 main session (Claude Opus 5.5): marked fixed; Wild Companion and Symbiotic Entity now extend Wild Shape. Wild Companion has two rows: 'Wild Shape' spends a use of it, 'Spell Slot' spends none (the slot by hand). Symbiotic Entity described: 4 x Druid level Temporary HP, a 10-minute badge with 1d6 Necrotic on melee weapon hits (noted, not counted: extra damage can't tell melee from ranged) and Halo of Spores' note. Druid sheets show both under Wild Shape. tests/combat/fight/test_wild_shape_costs.py.
- 2026-12-11 git-commit: marked fixed in 69768e41

### DI-040 · Combat UI: a Druid's weapons are still offered while in a Wild Shape form
- **Status:** fixed · 2026-12-11 · ad560221
- **Area:** combat-simulator
- **Where:** `combat/ui/effect_options.py`, `combat/WildShape.py`

Wild Shape: 'Your ability to handle objects is determined by the form's limbs rather than your own.' effect_options() lists char['_weapons_objects'] under Attacks whatever the form, so the Custom Effect dialog offers a Brown Bear's Druid a Quarterstaff attack with the Druid's own bonuses. Fix: hide the Attacks category while current_form(char) is set (the form's attacks are already listed from char['actions']).

**History**
- 2026-11-04 main session (Claude Opus 5.5): found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: still open; now combat/fight/effect_options.py:1628 (ATTACKS lists _weapons_objects whatever current_form says).
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress
- 2026-12-10 main session (Claude Opus 5.5): marked fixed; effect_options.wielded_weapons gives none in a form: the picker drops Attacks and opportunity_attack_row picks the form's attack; test in tests/combat/ui/test_wild_shape.py.
- 2026-12-11 main session (Claude Opus 5.5): marked fixed in ad560221

### DI-043 · Combat UI: Evergreen Wild Shape and Wild Resurgence don't give back Wild Shape uses
- **Status:** fixed · 2026-12-11 · 2c517997
- **Area:** combat-simulator
- **Where:** `content/classes/druid/druid_features.py`, `combat/ui/wild_shape_mixin.py`, `combat/ui/turns_mixin.py`

Archdruid (Druid 20), Evergreen Wild Shape: 'Whenever you roll Initiative and have no uses of Wild Shape left, you regain one expended use of it.' Nothing does this when combat starts. Wild Resurgence (Druid 5): 'Once on each of your turns, if you have no uses of Wild Shape left, you can give yourself one use by expending a spell slot'. Enabling it counts its own use and spends no slot, and Wild Shape stays at 0 left, so _assume_wild_shape refuses. Fix: at _start_combat, regain one Wild Shape use for an Archdruid at 0; give Wild Resurgence a handler that spends a slot and logs REGAIN_FEATURE_CHARGE for Wild Shape. Related: DI-037.

**History**
- 2026-11-04 main session (Claude Opus 5.5): found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: Evergreen Wild Shape is done: Archdruid.combat_effects has a ROLLS_INITIATIVE row with CombatRegain('Wild Shape', up_to=1) (1387cd28). Wild Resurgence is still open: it has no combat effects, so nothing trades a slot for a use.
- 2026-12-11 main session (Claude Opus 5.5): marked fixed; Wild Resurgence has picker rows: 'Spell Slot into Wild Shape' regains Wild Shape up to 1 (only with none left) and spends no use; the slot is spent by hand, as Wild Companion's is (a feature row can't spend a slot yet). 'Wild Shape into Spell Slot' spends a Wild Shape use, the level 1 slot added by hand. tests/combat/fight/test_wild_resurgence.py.
- 2026-12-11 git-commit: marked fixed in 2c517997

### DI-044 · Short Rest gave back every spent use of a feature that regains only one
- **Status:** fixed
- **Area:** combat-simulator
- **Where:** `combat/ui/rest.py`

_restore_feature_uses restored every spent use of each short-or-long-rest feature, ignoring FeatureUses.regain_x_on. Wild Shape, Rage, Channel Divinity (Cleric, Paladin), Second Wind, Psionic Energy and Soul Knife's energy all say to regain one use on a Short Rest. Fixed: a Short Rest now regains at most regain_x_on's count; tested in tests/combat/ui/test_wild_shape.py.

**History**
- 2026-11-04 main session (Claude Opus 5.5): found

### DI-045 · Combat UI: player companions roll their own initiative instead of acting on their owner's turn
- **Status:** fixed · 2026-11-04 · 8044cc59
- **Area:** combat-simulator
- **Where:** `combat/ui/turns_mixin.py:432`, `combat/PlayerCombatant.py`

Companions from Feature.companion() (Dessie's Reanimated Companion, Hanna's Drake Companion in Time Loop PR) get their own row on the initiative screen. Roll for Monsters and Roll for All roll them a fresh d20 like any monster (they aren't _is_player), so the drake can end up acting before Hanna or rounds away from her. Rules: the drake 'shares your initiative count, but it takes its turn immediately after yours'; the Reanimated Companion 'acts during your turn'. Today the GM has to type the owner's number by hand, and with equal initiative a stable sort puts the companion after every tied player, not right after its owner. Fix: companions_of() records the owner (e.g. char['companion_of'] = 'Hanna'); the initiative screen gives companions no row of their own, and _start_combat puts each one directly after its owner in initiative_order (or makes it part of its owner's turn).

**History**
- 2026-11-04 main-session: found
- 2026-11-04 main-session: marked in-progress
- 2026-11-04 main-session: marked fixed
- 2026-11-04 main-session: marked fixed in 8044cc59

### DI-046 · Combat UI: a player's companion comes back fresh in every encounter (HP, death, summon use not carried over)
- **Status:** fixed · 2026-11-04 · 8044cc59
- **Area:** combat-simulator
- **Where:** `combat/EncounterLogs.py:92`, `content/classes/artificer/subclasses/artificer_reanimator.py:241`, `content/classes/ranger/subclasses_2014/ranger_drakewarden.py:170`

prepared_log puts each companion in at full HP, hidden, in every encounter's log, and nothing links one encounter's companion to the next. Example: Hanna's drake drops to 5/20 HP in The Drunk Oxe, and The Square starts it at 20/20; a drake killed in one fight is back in the next one, although Drake Companion says it remains 'until it is reduced to 0 hit points' and can be summoned again only once per long rest (or with a spell slot). The Reanimated Companion lasts until a long rest, and if Dessie dies it drops to 0 HP and dies, triggering Death Burst, which isn't automated either. Neither feature has FeatureUses, so revealing (summoning) one spends nothing. Add Combatant only makes a free-text name/HP/AC combatant, so a fight started before a companion was in its log can't get the real stat block. Suggested fix: replay companion HP/death from the player log like player state, spend a summon use (or a slot) when the GM reveals it, and let Add Combatant offer the party's companions.

**History**
- 2026-11-04 main-session: found
- 2026-11-04 main-session: marked in-progress
- 2026-11-04 main-session: marked fixed
- 2026-11-04 main-session: Fixed per feature (Feature.companion_rules): a Reanimated Companion can't be re-made while out and ends at a long rest; a drake is replaced by a new summon and stays out past a long rest until 0 HP. Summon spends the use, else the lowest slot (no slot-level choice for the GM).
- 2026-11-04 main-session: marked fixed in 8044cc59

### DI-047 · Combat UI: Drake Companion's Draconic Essence type is fixed by the build, not chosen per summon
- **Status:** fixed · 2026-11-04 · 8044cc59
- **Area:** combat-simulator
- **Where:** `content/classes/ranger/subclasses_2014/ranger_drakewarden.py:228`

Drake Companion: 'Whenever you summon the drake, choose a damage type listed in its Draconic Essence trait' (Acid, Cold, Fire, Lightning or Poison). The companion card in the combat log is built once from the build's damage_type (Hanna: Fire), so its damage immunity and Infused Strikes always say Fire. If Hanna picks Cold against a fire monster, the drake still resists Fire and is hit by Cold for full damage, and damage applied through the UI is wrong. Fix: let the GM pick the essence when revealing the drake (rebuild immunity and Infused Strikes text), or at least note on the card that the type can change.

**History**
- 2026-11-04 main-session: found
- 2026-11-04 main-session: marked in-progress
- 2026-11-04 main-session: marked fixed
- 2026-11-04 main-session: marked fixed in 8044cc59

### DI-048 · run-apps screenshot.py combat prepares logs without the party, so players and companions never show
- **Status:** fixed · 2026-11-04 · e6fab83b
- **Area:** main-session
- **Where:** `.claude/skills/run-apps/screenshot.py:102`

The combat screenshot prepares the encounter log with players=[] and passes character_sheets=[] to CombatAppQt, so a screenshot of e.g. time_loop_pr_mira shows only Mira and the Warrior: no party, and none of the companions prepared_log adds from the party's sheets. Checking the companion change needed a scratch script instead. Fix: build the scenario's campaign party (campaign.players()), resolve_players for the encounter, and pass sheets= to prepare_log and the sheets to CombatAppQt.

**History**
- 2026-11-04 main-session: found
- 2026-11-04 main-session: marked in-progress
- 2026-11-04 main-session: marked fixed
- 2026-11-04 main-session: marked fixed in e6fab83b

### DI-049 · Player Screen overflows a 1080p TV in a large encounter (no scroll, rows squash)
- **Status:** fixed · 2026-11-05 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/player_view.py`

PlayerViewWindow lays its rows in a plain QVBoxLayout with no scroll area. time_loop_pr_square (4 players, 2 summons, 3 monster groups of 2) needs about 1130 px of rows at 1920x1080 before any summon card, so the window either grows past the screen or squashes word-wrapped labels (a summon card was cut off mid-line when the window was held at 1400 px). Fix idea: scale fonts down, or a two-column layout, when the rows don't fit the screen's height.

**History**
- 2026-11-05 combat-simulator: found
- 2026-11-05 combat-simulator: Seen with screenshot.py combat --scenario time_loop_pr_square --summon 'Drake Companion' --player-screen --size 1920x1080: the window grows to 1206 px tall and the drake's stat block loses its wrapped last line ('damage.'); at 1600x1300 it shows whole.
- 2026-11-05 main-session: marked fixed; PlayerViewWindow shrinks its style sheet's sizes (to 0.5 at most) until every row fits the window's height, and its layout no longer grows the window past the screen; refits on resize. Tests in tests/combat/ui/test_player_server.py. Not committed yet.

### DI-050 · Combat UI: summon menu entry reads "Summon Summon Wildfire Spirit"
- **Status:** fixed · 2026-11-05 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/summons_mixin.py (_add_spec_summon_actions)`

The card menu labels a summon's entry f"Summon {feature.name} (...)". The feature Summon Wildfire Spirit (Wildfire Druid) now has a SummonSpec named "Wildfire Spirit", so the entry reads "Summon Summon Wildfire Spirit (...)". Animating Performance reads "Summon Animating Performance" though it summons a Dancing Item. Label it from spec.name instead ("Summon Wildfire Spirit", "Summon Dancing Item"). Not fixed now: summons_mixin.py is being changed for S2.5-S2.9 of Notes/active/summon-framework-plan.md.

**History**
- 2026-11-05 main-session: found
- 2026-11-05 combat-simulator: marked in-progress; S2.11: menu labels by spec
- 2026-11-05 combat-simulator: marked fixed; S2.11: _summon_label(spec) labels entries 'Summon <spec.name>' (Summon Wildfire Spirit, Summon Dancing Item); uncommitted

### DI-051 · An Invisible player's summon attacking records nothing for the Limited player view
- **Status:** fixed · 2026-11-05 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:175`

damage_mixin only notes what players learn from an attack roll (known AC etc.) when _can_be_seen(source). Since S2.9 a player's summon is shown like a player even while Invisible, so the players see its roll, but an Invisible summon's attack notes nothing. Fix: use player_view's player-aware check (_is_known / _seen) for the source there.

**History**
- 2026-11-05 combat-simulator: found
- 2026-11-05 combat-simulator: marked in-progress
- 2026-11-05 combat-simulator: marked fixed; _resolve_attack_roll uses player_view._seen(source, _player_names(...)); test test_an_invisible_players_summons_attack_roll_shows_the_targets_ac; uncommitted

### DI-053 · Combat UI: a summon that vanishes on its own turn skips the next turn's start (and the new round when it was last)
- **Status:** fixed · 2026-12-23 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/summons_mixin.py:466`, `combat/ui/summons_mixin.py:395`
- **Effort:** medium
- **Criticality:** medium

When the combatant removed by _vanish_at_zero_hp (S2.10) is the current turn, _remove_from_fight only moves current_turn_idx (at %= len). Nothing Next does runs: no round_number += 1 and no '--- Round N ---' line, no _tick_active_features / _tick_timed_conditions / _tick_active_spells, the next combatant's action_uses isn't reset, _start_monster_turn (recharge) and _on_turn_changed don't run. Scenario (code-reviewer probe): order Tiger, Dessie, Hanna, drake; the drake drops to 0 HP on its round-1 turn (Fire Shield, Armor of Agathys, a reaction, a hazard): the turn goes to Tiger but the round stays 1, so Tiger acts twice in round 1 and every round-based duration is a round off. Mid-order, the next combatant keeps action_uses {'Action': 1}. Dismiss and 'replaced' have the same older flaw, but those are GM-chosen. Fix: in _remove_from_fight, when the current turn group is only the removed combatant, call self._advance_turn() first (nested @undoable, one undo step). Extend test_a_summon_vanishing_on_its_own_turn_passes_the_turn_on (it only checks the name) with the wrap case: round_number == 2 and the next combatant's action_uses == {}.

**History**
- 2026-11-05 main-session: found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: still open; the removal is now combat/fight/summons.py:232 remove_from_fight and combat/fight/fight.py:369 Fight.remove, which only moves current_turn_idx.
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality medium
- 2026-12-23 main session (Claude Opus 5.5): marked in-progress
- 2026-12-23 main session (Claude Opus 5.5): marked fixed; Fixed in e14cdbc6: a summon leaving on its own turn has the turn passed as Next does (round, ticks, action uses, turn start), then leaves; one undo step; reopening rebuilds it.

### DI-054 · Combat UI: conditions timed on a removed summon's turn never end
- **Status:** fixed · 2026-12-23 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/conditions_mixin.py:294`
- **Effort:** medium
- **Criticality:** medium

turns_left condition entries whose 'of' is a combatant that leaves the fight (a summon that vanished at 0 HP, or one dismissed), e.g. 'until the end of the drake's next turn', never count down, because that turn never comes. time_left entries already fall back to ticking at the start of a round when ticks_on is gone. Older for Dismiss; S2.10 makes it automatic. Fix: in _remove_from_fight, expire (or tick) entries with of == the removed combatant.

**History**
- 2026-11-05 main-session: found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: still open; combat/lasting_effects/active_effects.py:380 tick falls back for time_left entries but a turn-edge entry whose 'of' left the fight never counts down.
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality medium
- 2026-12-23 main session (Claude Opus 5.5): marked in-progress
- 2026-12-23 main session (Claude Opus 5.5): marked fixed; Fixed in b4b46c3f: a turn-edge duration whose combatant left the order counts down at each round's start.

### DI-055 · Test gap: no test drives _apply_custom_effect on a summon that vanishes
- **Status:** fixed · 2026-12-11 · 91b6a6c7
- **Area:** combat-simulator
- **Where:** `combat/ui/conditions_mixin.py:387`, `tests/combat/ui/test_summons.py`

S2.10 added a `continue` in the custom-effect path so a target that vanished from the damage isn't given the effect's condition or recorded in the caster's active_spells 'applied'. The code is right (code-reviewer probe), but test_a_damage_effect_skips_its_condition_on_a_summon_that_vanished calls _deal_damage directly, with no condition, so removing the `continue` fails nothing. Fix: drive _apply_custom_effect(CustomEffect(condition='Prone', damage=[(5, 'Bludgeoning')], concentration=True)) on [drake at 1 HP, another target]; assert the drake is gone and the caster's active_spells[0]['applied'] doesn't name it.

**History**
- 2026-11-05 main-session: found
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress
- 2026-12-10 main session (Claude Opus 5.5): marked fixed; test_an_effect_gives_its_condition_to_the_targets_left_not_a_vanished_one drives _apply_custom_effect on [drake at 1 HP, Tiger]. Mutation check: dropping the continue (conditions_mixin.py:441) still passes, because give_effect_condition already refuses a dead target (a vanished summon is at 0 HP without death saves); the test pins the behaviour, the continue is a second guard.
- 2026-12-11 main session (Claude Opus 5.5): marked fixed in 91b6a6c7

### DI-058 · Pyright: 18 errors in tests/combat/ui/test_summons.py around lines 830-864
- **Status:** fixed · 2026-11-21 · uncommitted
- **Area:** combat-simulator
- **Where:** `tests/combat/ui/test_summons.py:830`

./typecheck.sh tests/combat/ui/test_summons.py reports 18 errors, all in older code at lines ~805-870 (not in the S2.10-S2.12 hunks). Found by combat-simulator and code-reviewer on 2026-11-05; not looked into.

**History**
- 2026-11-05 main-session: found
- 2026-11-21 main session (Claude Opus 5.5): marked in-progress
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; All 18 came from _drake_owner's tuple[dict, object, object, object]; it, _sheet and _spec_of now return Character / Feature / SummonSpec. 0 errors

### DI-060 · pyright errors in two combat-effects test files (test doubles not typed as CharacterView / Combatant)
- **Status:** fixed · 2026-11-21 · uncommitted
- **Area:** test-bughunter
- **Where:** `tests/combat/fight/picker/test_feature_combat_effects.py:204`, `tests/combat/fight/picker/test_monster_combat_effects.py:349`

./typecheck.sh on these files reports: _ArtificerAt passed where Feature.combat_effects expects a CharacterView (a duck-typed stub), and a Combatant constructed without combatant_type/hp/ac/temp_hp/conditions. Both predate the combat-effects refactor (2026-11-08) and the tests pass. Fix: give the stubs the type the call expects (a Protocol, or cast in the test), or build a real object.

**History**
- 2026-11-08 main-session: found
- 2026-11-08 main-session: Also about 30 errors of the same kind (Optional Qt accessors, QTest.keyClick overloads) in tests/combat/ui/test_custom_effect.py and tests/combat/ui/test_player_server.py, outside the lines changed on 2026-11-09.
- 2026-11-21 main session (Claude Opus 5.5): marked in-progress
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; 0 errors in all four files: cast the _ArtificerAt stub to CharacterView; narrowed Optionals (until, Bless's effects, Qt layout/items/badges/clipboard, the handler timeout); typed helpers _height, _repeat_save, _categories. QTest.keyClick/keyClicks go through _key: PyQt6's stub declares them without @staticmethod, so that is the one pyright ignore (plus the reflective cls() in the all-monsters sweep)
- 2026-11-21 main session (Claude Opus 5.5): Correction: the _ArtificerAt stub gets a pyright ignore, not typing.cast, which tests/codebase/test_layering.py's test_no_cast forbids

### DI-062 · Five spell records have malformed components text, so SpellClassConverter leaves them as JSON
- **Status:** fixed · 2026-11-09 · cfc58eaa
- **Area:** content-scraper
- **Where:** `content/spells/spells_dnd2024.json`, `content/spells/spells_dnd5e.json`

SpellRules stores components as Component flags plus a material (Notes/active/combat-effects-plan/, Spells as classes), so a record's components must read 'V, S, M (...)'. These don't: Ashardalon's Stride 'V,S'; Gate 'V, S, M(a diamond worth 5,000+ GP)'; Imprisonment 'V, S, M(a statuette of the target worth 5,000+ GP)'; Yolande's Regal Presence 'Component: V, S, M (a miniature tiara)'; Gate Seal None. They're scrape errors: fix them in the scraper (never by hand in the source JSON), re-scrape, and the converter takes them.

**History**
- 2026-11-08 main-session: found
- 2026-11-08 main-session: SpellFields (R20) reads 'V,S', 'M(...)' and a stray 'Component: ', so the converter now converts all but Gate Seal (no components). The records themselves still want the scraper fix.
- 2026-11-09 main-session: 2026-11-09: Gate Seal (no components) is now the only spell left as JSON, so it alone keeps DataSpell's companion handling and spells_dnd5e_extended/_improved.json alive (combat-effects plan S.4).
- 2026-11-09 main-session: Gate Seal fixed at the source: dnd5e.wikidot.com writes its label as '<strong>Components</strong>:' (colon outside the tag), which DnD5eSpellScraper's exact 'Components:' match missed. The scraper now matches a label with or without the colon (all four stat lines); Gate Seal's record was re-scraped alone (only components changed: 'V, S, M (a broken portal key, which the spell consumes)') and converted, so every spell is a class. Still open: the other four records' slips (2024 and 2014 sources), which SpellFields already reads; they want a scraper fix and re-scrape.
- 2026-11-09 main-session: marked fixed in cfc58eaa; Closed. Gate Seal was the only scraper bug (fixed in cfc58eaa). The other four are typos on the wiki pages themselves, checked 2026-11-09: dnd2024.wikidot.com has 'V, S, M(a diamond ...)' (Gate), 'V, S, M(a statuette ...)' (Imprisonment) and 'Component: V, S, M (a miniature tiara)' (Yolande's Regal Presence) inside the Components line; dnd5e.wikidot.com has 'V,S' (Ashardalon's Stride). The records copy the source faithfully, SpellFields reads all four (R20), and each spell is a class with the right Components, so no card is wrong. Normalizing them in the scraper would only change the records' stamps (drift) for no gain.

### DI-063 · Wildemount Dunamancy spells have a school or class with a note, which SpellRules' enums can't hold
- **Status:** fixed · 2026-11-09 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/spells/spell_factory/ClassSpell.py`

15 spells (Dark Star, Fortune's Favor, Gift of Alacrity, Gravity Fissure, Gravity Sinkhole, Immovable Object, Magnify Gravity, Pulse Wave, Ravenous Void, Reality Break, Sapping Sting, Temporal Shunt, Tether Essence, Time Ravage, Wristpocket) have a school like 'Evocation (Dunamancy:Graviturgy)' or a class 'Wizard (Dunamancy)'. SpellRules.school is a School and classes are CharacterClass, so SpellClassConverter leaves them as JSON. Fix: a SpellRules note field (e.g. school_note='Dunamancy: Graviturgy', and the Dunamancy classes as a note too), shown on the card as the JSON shows it now.

**History**
- 2026-11-08 main-session: found
- 2026-11-09 main-session: marked fixed; SpellRules.school_note (Q15): the converter reads the note off the school, and 'Wizard (Dunamancy)' as Wizard with that note (the school's when it has none: Sapping Sting). The card shows the school as before. All 15 are classes now.

### DI-064 · Shield's casting time is cut off in the scraped spell JSON ('...or targeted by the')
- **Status:** fixed · 2026-11-21 · uncommitted
- **Area:** content-scraper
- **Where:** `content/spells/spells_dnd2024.json`, `content/spells/spells_dnd5e.json`

Both dnd2024 and dnd5e records for Shield end their casting_time at 'targeted by the'; spells_aidedd.json has the full text '...targeted by the Magic Missile spell'. The wikidot scraper likely stops at a link inside the trigger. Fix in the scraper (not by hand-editing the scraped JSON), then re-scrape.

**History**
- 2026-11-08 main-session: found
- 2026-11-21 main session (Claude Opus 5.5): marked in-progress
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; Both wikidot spell scrapers read a stat line through line_after (every sibling up to the next <br> or label, links included), not just the text node before the first link. Re-fetching Shield plus 46 sample spells (every reaction spell among them) changed only Shield. Its casting_time in spells_dnd2024.json and spells_dnd5e.json is the scraper's new output; Level1.Shield's trigger merged and --accept'ed (no drift). Sheets: only the Shield line changed (58 pages)

### DI-065 · 2014 spell records' "ritual": true is ignored, so 2014-only ritual spells don't show as rituals
- **Status:** fixed · 2026-11-09 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/spells/spell_factory/data_spell.py`, `tools/spell_class_converter.py`

33 records in spells_dnd5e.json have "ritual": true but a casting time without 'or Ritual' (the 2014 card puts it after the name). Spell.is_ritual reads only the casting time (CastingTime.ritual), so a 2014-only ritual spell (one no 2024/aidedd record overrides) loses the Ritual tag on cards and in the combat UI; the converter's _IGNORED_KEYS drops the key with the comment that the casting time says it too, which is wrong for these. Fix: DataSpell.casting_time_spec sets ritual=True when the record's key does, and the converter keeps it (CastingTime(..., ritual=True)); expect snapshot changes for builds with such spells.

**History**
- 2026-11-08 main-session: found
- 2026-11-09 main-session: marked fixed; DataSpell.casting_time_spec is a ritual when the record's ritual key or a '(Ritual)' in its school says so, and the converter writes that. Ceremony and Skywrite (2014-only, converted before the fix) got ritual=True by hand; Wristpocket's school '(Ritual)' became its casting time. Three builds' sheets gained Ceremony's Ritual tag.

### DI-066 · Saving throws ignore cover's +2/+5 to Dexterity saves
- **Status:** fixed · 2026-11-09 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/saves.py:roll_save`

Cover.md: Half Cover gives +2 to AC and Dexterity saving throws, Three-Quarters Cover +5. attack_rolls.cover_bonus counts it in AC only; roll_save adds save_modifier alone, so a Fireball against a monster behind Half Cover rolls its DEX save 2 low, and the dialog's 'DEX +3' row doesn't show it. Fix: add cover_bonus to rolled DEX saves (and show it in _save_text); natural fit for plan step 3.3's D20Bonus, with cover as a modifier source.

**History**
- 2026-11-09 main-session: found
- 2026-11-09 combat-simulator: marked in-progress; Plan step 3.3: cover as a source of modifiers (ArmorClass and a D20Bonus on Dexterity saves)
- 2026-11-09 combat-simulator: marked fixed; Plan step 3.3 (R38), uncommitted in worktree agent-a30cb9221e9d3c056: COVER_RULES in combat/lasting_effects/modifiers.py gives each cover an ArmorClass and a D20Bonus on Dexterity saves (most protective only); roll_save adds it ('Half Cover: +2'), the dialog's row reads 'DEX +5 (cover)'.

### DI-067 · Combat UI: a creature whose Unconscious ends isn't left Prone
- **Status:** fixed · 2026-11-21 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:535, combat/ui/damage_mixin.py:567, combat/ui/rest.py:204`

Unconscious.md: 'When this condition ends, you remain Prone.' Unconscious now gives Prone through HasConditions (combat/lasting_effects/modifiers.py held_conditions), so removing Unconscious (healing from 0 HP, Revive, Short Rest healing) also removes the Prone it gave, and nothing adds a Prone of its own. The healed creature's attack rolls then lose Prone's Disadvantage, and attacks against it lose the Prone notes, until the GM adds Prone by hand. Fix: when Unconscious is removed, add Prone unless the creature already holds it (and it isn't immune), logged like any other condition.

**History**
- 2026-11-09 rules-checker: found
- 2026-11-21 main session (Claude Opus 5.5): marked in-progress
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; _remove_condition_from gives a logged Prone (not counted in stats) when Unconscious ends, unless the creature already has Prone, is immune or is dead, so healing, Revive and Short Rest all leave it Prone. Undo takes it back off. Full suite passed with this change

### DI-068 · Combat UI: Invisible is a visibility state, so the Invisible condition's rules never reach the attack notes
- **Status:** fixed · 2026-11-18 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/modifiers.py:44 held_conditions, engine/creatures/combatants.py:71 Visibility.INVISIBLE`

The GM marks a creature Invisible through the visibility combo (char['visibility_states']), and the spells add an 'Invisibility'/'Greater Invisibility' badge; held_conditions only reads char['conditions'] and matches 'Invisible' or 'Invisible ...'. So attack_plan never shows Invisible.md's 'Attack rolls against you have Disadvantage, and your attack rolls have Advantage. If a creature can somehow see you, you don't gain this benefit against that creature.' for the usual way a creature becomes Invisible. Fix: have held_conditions also read the Invisible visibility state (or the UI add the condition with it).

**History**
- 2026-11-09 rules-checker: found
- 2026-11-18 claude-opus-5-5: marked fixed; arena plan step 28: held_conditions reads the Invisible visibility state as the condition, and the battle map's sight (combat/arena/senses.py) settles its 'can't see it' whens

### DI-069 · A monster ability's combat effects are written to the encounter log with dataclasses.asdict, which drops a badge modifier's type, so one with modifiers can't be read back
- **Status:** fixed · 2026-11-11 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/EncounterLogs.py:73 LogJSONEncoder.default`, `combat/ui/monster_actions.py:124`

Plan step 3.3 gave CombatCondition a modifiers tuple (combat_effects/modifiers.py types). CombatEffect.to_dict writes each as {'type': 'D20Bonus', ...}; LogJSONEncoder asdict()s a MonsterAbility, so its combat_effects' modifiers lose 'type', and CombatEffect.from_dict (monster_actions.py:124) refuses them ('type None is not one of ...'). No monster ability gives a badge with modifiers yet, so nothing fails today. Fix: in LogJSONEncoder, write a MonsterAbility's combat_effects as [e.to_dict() for e in o.combat_effects] (from_dict reads both forms). Reproduce: CombatEffect.from_dict(dataclasses.asdict(Bless().combat_effects()[0])).

**History**
- 2026-11-09 combat-simulator: found
- 2026-11-11 claude-opus-5-5: marked fixed; LogJSONEncoder writes a MonsterAbility's combat_effects with CombatEffect.to_dict at any depth (combat/EncounterLogs.py _encode); test_a_badge_with_modifiers_comes_back_from_the_log

### DI-070 · SpellClassConverter's _IMPORTS has no modifier names (D20Bonus, D20Test, ArmorClass, ...), so spell_mechanics.py add can't write a badge with modifiers into a module that doesn't import them yet
- **Status:** fixed · 2026-11-20 · uncommitted
- **Area:** spell-mechanics
- **Where:** `tools/spell_class_converter.py:80 _IMPORTS`

Plan step 3.3: CombatCondition.modifiers holds combat_effects.modifiers types. source_of() writes them (CombatCondition('Bless', modifiers=(D20Bonus(...),))), but module_with() only adds imports for names in _IMPORTS, so a module without 'from combat_effects.modifiers import ...' gets no import and add's fresh-import check fails. Level1.py has the import by hand (Bless, Shield of Faith). Fix: add the CombatModifiers names (ArmorClass, AttacksAgainst, AutoFail, D20Bonus, D20Mode, D20Test, Resistance, RollMode, ...) to _IMPORTS, and a rubric line for modifiers in the spell-mechanics skill.

**History**
- 2026-11-09 combat-simulator: found
- 2026-11-20 main session (Claude Opus 5.5): marked in-progress
- 2026-11-20 main session (Claude Opus 5.5): marked fixed; _IMPORTS now has every public CombatModifiers name and TriggerAim; module_with never imports a name the module defines itself (the Resistance cantrip vs the Resistance modifier). Output for every existing SpellClasses module is identical to before. There is no spell-mechanics skill any more, so no rubric line was added

### DI-071 · A monster's Concentration save rolled by the simulator ignores its modifiers (Bless's 1d4, Exhaustion's note)
- **Status:** fixed · 2026-11-10 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/damage_mixin.py:431`

_roll_concentration (monsters_roll_concentration on) rolls random.randint(1, 20) + _con_save_mod(char) directly, bypassing save_plan/roll_save. Concentration is a Constitution saving throw, so Bless ("the target adds 1d4 to the attack roll or save") applies, and Exhaustion's -2/level note should show. Probe on the 3.3 worktree: a blessed Pirate concentrating on Bless, d20 10, CON +1, logged 'keeps concentration (DC 10, rolled 11)' with no 1d4. Fix: roll it with roll_save(char, 'CON', dc, 'Neutral') and log its note (Bless: +n (1d4)); the card's concentration check for a player could show the save_reminder too.

**History**
- 2026-11-10 code-reviewer: found
- 2026-11-10 combat-simulator: marked in-progress; Concentration roll through roll_save
- 2026-11-10 combat-simulator: marked fixed; Plan step 3.3, R40 (uncommitted, worktree agent-a30cb9221e9d3c056): _roll_concentration calls roll_save(char, 'CON', dc, 'Neutral', one_die_if_straight=True), so its modifiers count (Bless's 1d4 rolled after the d20, a mode, notes) and _settle_concentration adds the note to the keeps/loses line; a straight roll still throws one d20, so fights without bonuses roll the same dice.

### DI-074 · Re-adding a badge by hand overwrites its record's caster, so Hunter's Mark's extra damage follows whoever re-adds it
- **Status:** fixed · 2026-11-21 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/conditions_mixin.py:495`

_add_custom_condition calls note_origin(target, cond, caster=source_name), overwriting caster on an existing record; give_modifiers keeps the modifiers. Hanna marks the Tiger, then with the Pirate selected 'Hunter's Mark' is re-added from the combo: caster='Pirate', and the Pirate's hits get the 1d6. Same when a second caster marks the same target (one record per badge name). Fix: only set caster when the record has none.

**History**
- 2026-11-10 code-reviewer: found
- 2026-11-21 main session (Claude Opus 5.5): marked in-progress
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; _add_custom_condition sets the record's caster only when it has none; a fresh cast (spells_mixin, features_mixin) still sets it. Test: test_re_adding_a_badge_by_hand_keeps_its_caster (fails on the old code)

### DI-075 · Monster action button's extra damage makes the extra's type the monster's remembered damage type
- **Status:** fixed · 2026-11-21 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/turn_panel_mixin.py:369`, `combat/ui/damage_mixin.py:244`

The button appends the extra last ('3 Piercing + 4 Force'); _do_apply_damage stores parts[-1][1] as source['_last_damage_type'], so the monster's next hit defaults to Force in both damage-type dropdowns. Only when the monster is itself the caster of an extra. Fix: remember parts[0][1], or have the button store the weapon's own type.

**History**
- 2026-11-10 code-reviewer: found
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; damage_mixin and conditions_mixin remember the first damage part's type, not the last (an extra's). Test: test_the_type_remembered_is_the_first_not_an_extras (fails on the old code)

### DI-076 · A Divine Favor (Self) pick in the Custom Effect dialog puts its badge on the selected target, not the caster
- **Status:** fixed · 2026-11-21 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/conditions_mixin.py:839`

The dialog never redirects a Self spell's badge to the caster (R47 documents it). If the enemy is still selected, the enemy gets ExtraDamageOnHit. Fix: send a pick whose spell target is Self to the source, as Cast Spell does.

**History**
- 2026-11-10 code-reviewer: found
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; The picker already sends a targets_self effect to its user; Divine Favor was the only one of the 85 SELF-target spells whose badge effect lacked targets_self=True. Added it. Test: test_divine_favor_picked_with_an_enemy_targeted_goes_on_its_caster (fails on the old code)

### DI-077 · Extra-damage test gaps: monster button on a Critical Hit; a weapon pick's damage edited to other dice
- **Status:** fixed · 2026-12-11 · 003235ad
- **Area:** test-bughunter
- **Where:** `tests/combat/fight/test_extra_damage.py`

No test covers roll_extra_damage(plan, critical) from turn_panel_mixin.py:368 (passing False survives), nor the not _DICELESS.search(...) half of typed_damage at conditions_mixin.py:1753 (probe: Longsword edited to '1d8 + 6 Slashing' correctly still got +2 Radiant). Add one test each.

**History**
- 2026-11-10 code-reviewer: found
- 2026-12-11 main session (Claude Opus 5.5): marked in-progress
- 2026-12-11 main session (Claude Opus 5.5): marked fixed; Tests added in tests/combat/fight/test_extra_damage.py: a monster button's Critical Hit doubles the mark's dice (fails if turn_panel_mixin passes False), and a weapon pick's damage edited to other dice keeps Divine Favor (fails without the DICELESS check in use_cast/form.py).
- 2026-12-11 git-commit: marked fixed in 003235ad

### DI-079 · Cast Spell gives a hand-given badge its spell's modifiers, which then outlive the concentration
- **Status:** fixed · 2026-12-11 · f8aeeb1d
- **Area:** combat-simulator
- **Where:** `combat/ui/spells_mixin.py`

A target with a Bless badge typed by hand (Custom Condition) that is then Blessed with Cast Spell isn't in the active spell's applied (the cast didn't put the badge on), so it isn't linked to the caster's concentration; but give_modifiers still gives it Bless's 1d4 and describe the spell's tooltip. When the caster's concentration ends the badge stays and keeps adding 1d4 forever. Fix: either count the badge as the spell's (applied + link) when the cast gives it modifiers, or give modifiers only to badges the cast put on. Plan Q32.

**History**
- 2026-11-10 claude (combat effects 3.6): found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: Cast Spell is test-only now (see DI-073), but the Use / Cast path has the same flaw: combat/fight/effects_given.py give_effect_conditions leaves a badge the target already had (and nobody holds) out of applied/linked, while give_effect_condition still gives it give_badge_modifiers.
- 2026-12-11 main session (Claude Opus 5.5): marked in-progress
- 2026-12-11 main session (Claude Opus 5.5): marked fixed; Plan Q32 built (R188): give_effect_conditions counts a badge the target already had as the effect's (applied + link) when the pick gives it modifiers, so a hand-typed Bless then cast loses its 1d4 with the concentration. A condition it gives no modifiers stays whoever gave it. tests/combat/fight/test_effects_given.py.
- 2026-12-11 git-commit: marked fixed in f8aeeb1d

### DI-080 · A magic weapon didn't count its kind's Weapon Mastery
- **Status:** fixed · 2026-11-12 · uncommitted
- **Area:** character-engine
- **Where:** `engine/items/weapon.py:has_mastery`

has_mastery compared exact types (type(self) is type(mastery)), so a magic weapon that subclasses its kind (Halfling's Trick, a Shortsword) wasn't mastered by a Shortsword mastery: Thum's sheet showed Vex unchecked on it. Found in combat-effects step 6.9.

**History**
- 2026-11-12 main-session: found
- 2026-11-12 main-session: marked fixed; isinstance(self, type(mastery)): a weapon of the mastered kind, magic or not, is mastered; Thum's sheet snapshot updated (Halfling's Trick: Vex checked)

### DI-081 · Legendary action named after the attack it makes has nothing to roll in the Custom Effect picker
- **Status:** fixed · 2026-11-21 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/effect_options.py:1718`

effect_options builds by_name keyed by the name with '(Costs N Actions)' stripped, so a legendary NamedAttackAction like 'Molten Strike (Costs 3 Actions)' (Manifestation of Durmor) or 'Chain Lash (Costs 1 Action)' (The Bell Saint) overwrites the action it makes in by_name. _action_it_uses then finds itself (other.name == action.name) and returns None, so the picker row is a plain 'Saving throw' row with no attack or damage: Apply only spends the legendary actions. Fix: build by_name from non-legendary sections first, or skip keys already present. Workaround at the table: spend with the turn-panel legendary button, then pick the attack's own row.

**History**
- 2026-11-12 main-session: found
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; Three causes: NamedAttackAction never set uses_ability (now defaults to attack_name); MonsterAbilityText.read_uses treated 'Chain Lash (Costs 1 Action)' as itself (a legendary cost now makes it another ability; '(Recharge 6)' still is itself); effect_options' by_name let the legendary entry overwrite the attack (first of a name now wins). Bell Saint's Chain Lash and Durmor's Molten Strike legendary rows now roll their attack (Molten Strike with its Prone)
- 2026-12-17 main session (Claude Opus 5.5): 2026-12-17: the turn column's button for such an action now rolls the attack it makes too (turn_panel_mixin _rolled_as), so the workaround is no longer needed

### DI-082 · Turn-panel button of a monster action with combat_effects drops the effect's condition and notes
- **Status:** fixed · 2026-11-21 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/monster_actions.py:290`

parse_action's combat_effects path builds the MonsterAction from effects[0] (to_hit, damage) but sets no rider/riders, so the button's hit neither applies nor mentions the effect's conditions or notes. Manifestation of Durmor's Molten Strike button rolls the Slam numbers, but a hit gives no Prone and no 'Also:' reminder (Prone / lava), while the picker's 'Molten Strike: Slam' row applies Prone. GMs using the button lose the rider silently.

**History**
- 2026-11-12 main-session: found
- 2026-11-21 main session (Claude Opus 5.5): marked in-progress
- 2026-11-21 main session (Claude Opus 5.5): marked fixed; The notes half was already shown. Now MonsterAction.conditions holds its attack's conditions, the button's hit line says 'On a hit: Prone', and its PendingAttack carries a dice-free rider CustomEffect (conditions_mixin.hit_rider from its picker row) that _do_apply_damage gives each target hit through the picker's own _give_effect_conditions. Test: test_an_action_buttons_hit_gives_what_its_row_does

### DI-083 · An encounter's own allies (EncounterSpec.allies) count as enemies for enemy_only triggers
- **Status:** fixed · 2026-11-21 · 697f9832
- **Area:** combat-simulator
- **Where:** `combat/EncounterLogs.py:145`

prepared_log marks only the campaign's party allies (PartyAllies.mark); an encounter's allies= (Greypaw and Harat in Wrath of Durmor and Goblin Scouting Party) are logged exactly like its monsters, so combat/lasting_effects/triggers.py on_party_side() is False for them. enemy_only triggers then treat them as enemies: Gabriel's Warding Flare is offered every time Greypaw or Harat makes an attack roll against the Goblin King or Durmor (seen in a headless run of wrath_of_durmor). Fix: mark encounter allies too (a key on_party_side reads), or have on_party_side read it.

**History**
- 2026-11-12 main-session: found
- 2026-11-21 main session (Claude Opus 5.5): marked fixed in 697f9832; Already fixed by 697f9832 (logged as DI-092): on_party_side reads is_encounter_ally, and the enemy_only check goes through on_party_side

### DI-084 · speed_in_use ignores the conditions' Speed 0 (Grappled, Restrained, Paralyzed, Petrified, Unconscious)
- **Status:** fixed · 2026-11-13 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat_effects/rules_conditions.py:30, combat/lasting_effects/modifiers.py:655`

The rules conditions give Speed 0 as a Note (_SPEED_0 = Note('Speed 0: its Speed is 0 and can't increase.')), not as the Speed(set_to=0) modifier Phase 7.3 added, so speed_in_use and _speed_text never see it: speed_in_use({'conditions': ['Grappled']}, 30) is 30, and a Grappled or Restrained creature's card and More Info show its full Speed. 'can't increase' also means a Speed bonus (Longstrider, Haste) must not lift it, which _speed_steps already does for a set_to (the lowest set_to wins and no other step counts). Fix: Speed(set_to=0) beside (or in place of) the Note in RulesConditions for the five conditions. Found while planning the arena (Notes/done/combat-arena-plan.md), whose movement reach reads speed_in_use.

**History**
- 2026-11-13 main-session: found
- 2026-11-13 main-session: marked fixed; RulesConditions gives the five conditions Speed(set_to=0) beside their Speed 0 note; speed_in_use and the arena's reach read it (arena plan step 2).

### DI-085 · Combat UI doesn't know where anyone is: rules that depend on distance are noted, never counted
- **Status:** fixed · 2026-11-18 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/modifiers.py:17, combat/lasting_effects/modifiers.py:392, combat_effects/rules_conditions.py:31`

With no positions, every modifier with a distance in its 'when' is only a note for the GM: Paralyzed's and Unconscious's automatic Critical Hits and Prone's Advantage 'within 5 feet' (Disadvantage farther), triggers whose 'when' names a distance (Fire Shield 'within 5 feet', Dark One's Blessing's '10 feet', plan Q63), auras (Spirit Guardians), a spell's range and Opportunity Attacks. A gap, not a bug: the arena (Notes/done/combat-arena-plan.md, 'Later: using distance in the rules') is what gives the simulator positions; until a rule reads them, nothing changes.

**History**
- 2026-11-13 main-session: found
- 2026-11-16 combat-simulator: Arena step 16 (2026-11-16): Prone's Advantage/Disadvantage and Paralyzed's and Unconscious's Critical Hits now count from the map's distance when both creatures are on it (modifiers.settled_by_distance); other distance rules (Fire Shield, Dark One's Blessing, spell range, auras) are still notes, so it stays open.
- 2026-11-18 main session (arena step 27): marked fixed; Step 27 counts the triggers' distances from the map once it's in use: a when ending in 'within N feet' (Fire Shield, Hellish Rebuke, Warding Flare, Storm's Thunder) is settled by combat/lasting_effects/triggers.py's settle_when in every firing path, and Dark One's Blessing answers another creature's knockout within 10 feet (CombatTrigger.others_within_ft). With steps 16 (conditions), 20 (reach and range), 23 (Opportunity Attacks) and 24 (Spirit Guardians' area), every distance rule in content is counted; only a distance to something that isn't a creature (a homebrew manifestation) stays a question.

### DI-086 · new-content-check marks Demon Hunter (Ranger) as implemented via RangerHunter.py
- **Status:** fixed · 2026-11-19 · uncommitted
- **Area:** new-content-check
- **Where:** `.claude/skills/new-content-check/check_new_content.py:303`

subclass_code() matches when the file's significant words are a substring of the subclass name: 'hunter' (RangerHunter.py) is in 'demonhunter', so ranger:demon-hunter gets status have with code RangerHunter.py. Substring matching should compare whole words (or require equality after filler removal) so a shorter subclass name can't claim a longer one.

**History**
- 2026-11-14 main-session: found
- 2026-11-19 main session (Claude Opus 5.5): marked in-progress
- 2026-11-19 main session (Claude Opus 5.5): marked fixed; subclass_code prefers an exact name match and won't loosely match a file that is exactly another wiki subclass (LocalIndex.know_subclasses). Demon Hunter already had RangerDemonHunter.py; the same bug had mapped Hunter to RangerDemonHunter.py, corrected in baseline_2024.json

### DI-087 · Assassin 2024 re-grants base Cunning Strike at Rogue subclass levels 13 and 17
- **Status:** fixed · 2026-11-19 · uncommitted
- **Area:** subclass-implementer
- **Where:** `content/classes/rogue/subclasses/rogue_assassin.py:44`, `content/classes/rogue/subclasses/rogue_assassin.py:59`

RogueAssassinLevel13 and RogueAssassinLevel17 each add RogueFeatures.CunningStrike() (extends SneakAttack) again, although the 2024 Assassin grants only Envenom Weapons (13) and Death Strike (17). The base class already grants Cunning Strike at Rogue 5, so a level-17 Assassin likely shows three Cunning Strike cards. Probably drop those two add_feature calls (check the Assassin snapshot diff), unless the duplicate is intentional.

**History**
- 2026-11-14 subclass-implementer: found
- 2026-11-19 main session (Claude Opus 5.5): marked in-progress
- 2026-11-19 main session (Claude Opus 5.5): marked fixed; Dropped the CunningStrike re-grants from RogueAssassinLevel13/17; they now add only Envenom Weapons and Death Strike. No snapshot covers a level 13+ Assassin

### DI-088 · World of Warcraft spells (Prayer of Mending, Shadow Word: Pain, Psychic Horror, Void Eruption, ...) aren't in the spell data, so domain spell grants omit them
- **Status:** fixed · 2026-11-14 · uncommitted
- **Area:** spell-scraper
- **Where:** `content/classes/cleric/subclasses/cleric_discipline.py`, `content/classes/cleric/subclasses/cleric_shadow.py`

The World of Warcraft source (dnd2024.wikidot.com) adds new spells that aren't scraped into spells_dnd2024.json / SpellLists. Discipline Domain lacks Prayer of Mending (Cleric 5); Shadow Domain lacks Shadow Word: Pain (3), Psychic Horror (7), Void Eruption (9). Their builders leave them out with a comment; the DomainSpells feature card still lists them. Fix: scrape the WoW spells, add SpellLists enum members, then add the data.add_spell(...) lines where the comments are. Other WoW subclasses (e.g. Holy Nova) may be affected too.

**History**
- 2026-11-14 subclass-implementer: found
- 2026-11-14 subclass-implementer: Oath of the Ebon Blade (content/classes/paladin/subclasses/paladin_ebon_blade.py) also lacks Rune Strike (Runic Smite's always-prepared spell, so RunicSmite has no granted_spells), Death Grip (Paladin 3) and Death and Decay (Paladin 5); its rune-column spells Vampiric Blood, Chains of Ice, Scourge Strike, Frostscythe, Leeching Strike, Remorseless Winter and Bonestorm are missing too. Comments mark where the grants go.
- 2026-11-14 subclass-implementer: Ranger Demon Hunter (RangerDemonHunter.py) also omits 13: Throw Glaive (Ranger 3, also Illidari Knowledge's Warglaive Mastery), Sigil of Flame, Metamorphosis, Chaos Nova, Consume Soul, Soul Reap, Collapsing Star, Fel Rush, Eye Beam, Infernal Strike, Fiery Brand, Demon Spikes, Sigil of Chains
- 2026-11-14 content-scraper: 68 of the 69 World of Warcraft spells are now in spells_dnd2024.json, SpellLists.py and SpellClasses (tagged), so the grants can be wired. Mass Polymorph is held out: its name is the XGE spell's existing class, see the content-scraper report. Subclass-only spells ('Paladin [Death Knight]', 'Ranger [Demon Hunter]') have classes [] and are on no class list.
- 2026-11-14 subclass-implementer: marked in-progress; Wiring the scraped spells into Discipline, Shadow, Ebon Blade and Demon Hunter
- 2026-11-14 subclass-implementer: marked fixed; All WoW spells now granted: Discipline (Prayer of Mending), Shadow (Shadow Word: Pain, Psychic Horror, Void Eruption), Ebon Blade (Rune Strike via RunicSmite.granted_spells, Death Grip, Death and Decay, and the rune columns through a new PaladinEbonBladeRune parameter on levels 3/5/9/13/17), Demon Hunter (all 13). Warglaive Mastery doesn't re-grant Throw Glaive: the table grants it at Ranger 3 and resolve_spells forbids a second grant by the same class. Uncommitted.

### DI-090 · Regenerating SpellLists.py adds 6 'Wizard (Dunamancy)' spells to the Wizard enums, which test_class_spell_list_membership_matches_spell_json_classes rejects
- **Status:** fixed · 2026-11-14 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/spells/SpellGenerator.py`, `tests/content/spells/test_spell_lists_invocations.py:196`

The committed SpellLists.py predates the DI-063 fix: since then the Dunamancy classes read 'Wizard (Dunamancy)' as CharacterClass.WIZARD, so SpellFactory.all_spells() gives them classes ['Wizard'] and any 'python -m content.spells.SpellGenerator' run adds Sapping Sting (WizardLevel0), Gift of Alacrity, Magnify Gravity (L1), Fortune's Favor, Immovable Object, Wristpocket (L2) to the Wizard enums. TestSpellListDataIntegrity::test_class_spell_list_membership_matches_spell_json_classes compares against the raw JSON 'classes' text ('Wizard (Dunamancy)' != 'Wizard') and fails. Decide whether Dunamancy spells belong on the Wizard list (Wildemount: yes, optionally) and either strip the note in the test's comparison or have the generator skip noted classes. Hit while adding the World of Warcraft spells (2026-11-14); no snapshot changed.

**History**
- 2026-11-14 content-scraper: found
- 2026-11-14 main-session: marked fixed; The test now reads 'Wizard (Dunamancy)' as Wizard, as DI-063 decided; the 6 Dunamancy spells belong on the Wizard lists.

### DI-092 · An encounter's own allies (EncounterSpec.allies) counted as enemies by on_party_side
- **Status:** fixed · 2026-11-14 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/lasting_effects/triggers.py:87 (on_party_side), combat/EncounterLogs.py prepared_log`

Allies such as Greypaw and Harat in Wrath of Durmor had no marker in their log's combatant dict, so on_party_side was False for them: the battle map started them on the enemies' edge in red, and enemy_only / enemy-turn triggers treated them as the party's enemies. Fixed by marking them encounter_ally in prepared_log (PartyAllies.ENCOUNTER_ALLY_KEY), and by name from the encounter's config when an older log is loaded.

**History**
- 2026-11-14 main session (Claude Opus 5.5): found
- 2026-11-14 main session (Claude Opus 5.5): marked fixed; Fixed in the arena plan's R9 (not yet committed)

### DI-093 · Combat UI: continuing a fight mid-turn forgets a player's spent action and their damage-dealt stats
- **Status:** fixed · 2026-11-15 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/logging_mixin.py:245`, `combat/EncounterLogs.py:57`

Not yet triaged: may be intended. Repro (combat-ui-explore harness, temp encounter + party log): Session('ashelm_church'), start, Obmar casts Fire Bolt (use_cast) on Accursed Group of 3 and hits for 7, then replay_matches() (a fresh CombatAppQt continuing the same log, as the next launch does). The reopened Obmar has action_uses {} instead of {'Action': 1} (he can act again on the turn he already acted), and stats.damage_dealt / damage_dealt_fire 0 instead of 7. Monsters come back from the log's combatants snapshot; players from PLAYER_FIGHT_KEYS (active_spells, concentration_checks, active effects, position, moved_ft) plus the party-log replay, and neither carries action_uses or the in-fight stats. Check whether the Statistics dialog after reopening undercounts, and whether the spent action should be saved with the turn. Fix if real: add the keys to PLAYER_FIGHT_KEYS or rebuild them from the round's events.

**History**
- 2026-11-15 main session (combat-ui-explore harness): found
- 2026-11-15 combat-ui-tester: Triaged: real bug, not intended. Players and monsters disagree: a monster's action_uses (and stats, ac_at_most/ac_above) come back from the log's combatants snapshot (_write_log keeps every non-_ key), a player's only through PLAYER_FIGHT_KEYS (EncounterLogs.py:57), which omits action_uses, ac_at_most/ac_above and stats; _take_combatants_from (logging_mixin.py:288) restores nothing else, and _replay_player_log only replays entries whose 'character' is a player, so damage a player deals to a monster never reaches the player's stats. Minimal repro (fixed dice d20=15, others max): ashelm_church, start with Obmar first, Fire Bolt on Accursed Group of 3 (hit, 10 fire), advance to the Group's turn, _add_action_use('Action', group) and _add_action_use('Reaction', obmar). Live: Obmar action_uses {'Action': 1, 'Reaction': 1}, action_lack(obmar,'Reaction') = 'Reaction: already used'; group {'Action': 1}. Reopened (fresh CombatAppQt on the same encounter + party log): group still {'Action': 1} and 'already used', Obmar action_uses None and action_lack None (Shield / an opportunity attack would go through without the 'already used' question); Obmar stats.damage_dealt 10 -> 0, damage_dealt_fire 10 -> 0; ac_at_most 19 (from a monster hit) gone. Contract broken: conditions_mixin.py _add_action_use's docstring 'Tallies reset when it becomes that combatant's turn again'. Statistics: the Encounter tabs read char['stats'] (dialogs_mixin.py _show_statistics/_stats_for), so after a reopen they show Obmar Damage Dealt 0; the Players (lifetime) tabs recompute from the logs (_compute_player_log_stats) and stay right (Obmar damage_dealt 10). Fix: add 'action_uses', 'ac_above', 'ac_at_most' to PLAYER_FIGHT_KEYS; for stats, either keep a player's in-fight stats in player_fight_state too, or rebuild a player's source-side stats (damage_dealt, healing_done, conditions_given, temp_hp_granted, knockouts) in _replay_player_log from entries whose source_name is a player even when 'character' isn't one (stats.py compute_player_log_stats already does this).
- 2026-11-15 combat-simulator: marked in-progress; Fixing
- 2026-11-15 combat-simulator: marked fixed; PLAYER_FIGHT_KEYS (EncounterLogs.py) now also keeps action_uses, ac_above, ac_at_most. _replay_player_log credits a player's source-side stats (damage_dealt and per type, knockouts, healing_done, temp_hp_granted, conditions_given) for every event whose source_name is a player, whoever it's on, through stats.credit_source, which compute_player_log_stats now uses too. _apply_replay_action no longer credits sources (it credited any character found by name, monsters included, whose stats already come from the combatants snapshot). Stats are not saved in player_fight_state. Tests: tests/combat/ui/test_reopen_state.py.

### DI-094 · Combat UI: a spell's badge (counted=False) is counted as a condition once the log is replayed: reopened fight and lifetime stats disagree with the live count
- **Status:** fixed · 2026-11-15 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/conditions_mixin.py:514`, `combat/ui/conditions_mixin.py:1335`, `combat/ui/logging_mixin.py:538`, `combat/ui/stats.py:163`

Repro (combat-ui-explore, fixed dice d20=2, others max): Session('ashelm_church'), start, '(1) Accursed Group of 5' Use / Cast 'Hold Person' on Clover (she fails, gets Paralyzed + the 'Hold Person' badge). Live: Clover stats conditions_received 1 {'Paralyzed': 1}; the caster's conditions_given_by_name {'Concentrating': 1, 'Paralyzed': 1}. Reopened (fresh CombatAppQt on the same logs): Clover conditions_received 2 {'Paralyzed': 1, 'Hold Person': 1}. Statistics' Players (lifetime) tab, _compute_player_log_stats: Clover 2 incl. 'Hold Person', the caster conditions_given 3 incl. 'Hold Person'. Expected (the code's contract, _add_condition_to's docstring): a spell's badge beside the conditions it gave 'aren't one more condition' and isn't counted; the replay must agree with the live count. Cause: _add_condition_to(counted=False) skips the stats but logs the same Action.ADD_CONDITION value ({'condition','source_name','target_name'}) as a counted one, and both _apply_replay_action and stats.compute_player_log_stats count every ADD_CONDITION. Fix: put 'counted': False in cond_value when not counted and skip the counting for it in both replays (old logs: no key = counted). Side note for whoever fixes it: Concentrating is counted as a condition given to and received by the caster itself (live and replayed); probably not meant as a 'condition given' either.

**History**
- 2026-11-15 combat-ui-tester: found
- 2026-11-15 combat-simulator: marked in-progress; Fixing
- 2026-11-15 combat-simulator: marked fixed; _add_condition_to(counted=False) logs 'counted': False; stats.is_counted_condition skips it in _apply_replay_action and compute_player_log_stats (no key = counted, old logs). Concentrating still counts as a condition the caster gives itself and receives (live and replayed): left as is, it's a live-behaviour change, not this fix.

### DI-096 · Flaming Sphere's area is read as a 20-foot Sphere, from its light
- **Status:** fixed · 2026-11-18 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/arena/areas.py`

parse_area(Flaming Sphere's text) gives AreaOfEffect(SPHERE, 20): the first area-like phrase is the light it sheds ('Bright Light in a 20-foot radius'), not the sphere. The sphere is 5 feet across and burns 'any creature that ends its turn within 5 feet of the sphere', so the area to keep is about a 5-foot-radius Sphere on the cell aimed at (its cell and the cells beside it). Step 24 makes the kept area's turn-end button go to whoever stands in it, so with 20 feet it offers the save to creatures 20 ft. away. Fix: skip light radii in parse_area ('Bright Light in', 'Dim Light for'), or give the spell an area on its CombatEffect (the arena plan's Q10). The GM can set 5 ft. in the area bar meanwhile.

**History**
- 2026-11-18 main session (arena step 24): found
- 2026-11-18 main session (arena step 25): marked fixed; parse_area skips a radius after 'Light in a'/'Light for' and reads 'within N feet of the sphere' as an N-foot Sphere: Flaming Sphere is a 5-foot Sphere (its cell and the four beside it). Light, Continual Flame and other light-only spells now read no area; Holy Weapon, Combustion and Investiture of Flame read the area their text states after the light.

### DI-103 · test_the_target_label_says_when_a_target_is_obscured fails on HEAD: the label now adds the viewer's Darkvision
- **Status:** fixed · 2026-11-20 · uncommitted
- **Area:** combat-simulator
- **Where:** `tests/combat/ui/arena/test_map_painter.py:371`

On HEAD (dbf889cd) the target label reads 'Target: Pirate (30 ft., Heavily Obscured, Tiger sees it by Darkvision 60 ft.)' but the test expects 'Target: Pirate (30 ft., Heavily Obscured)'. The Tiger's Darkvision sees into the painted Darkness, so either the label is right and the test is stale, or the Darkness cell should be out of the Tiger's Darkvision. Found while running the suite for explicit-attributes Phase 3; not caused by it (fails on a clean export of HEAD).

**History**
- 2026-11-19 main-session: found
- 2026-11-20 main session (Claude Opus 5.5): marked fixed; The label is right: Darkvision 60 ft. sees the painted Darkness 30 ft. away as Dim Light, and step 28 deliberately added 'X sees it by ...'. The test now expects that note.

### DI-104 · test_a_spells_area_and_range_are_its_classs uses Lightning Lure's false area as its from-source Sphere
- **Status:** fixed · 2026-11-19 · uncommitted
- **Area:** test-bughunter
- **Where:** `tests/combat/ui/arena/test_areas.py:296`, `content/spells/spell_classes/cantrips.py`

Lightning Lure (2014) targets one creature within 15 feet; its 'Self (15-foot radius)' is a range, and the one-off text reading made it CombatArea(SPHERE, 15, from_source=True). Booming Blade and Green-Flame Blade lost the same false 5-foot area (explicit-attributes-plan R9), but Lightning Lure's stays because this test asserts it. Fix: assert Investiture of Stone instead (SPHERE 15, from_source=True, the same AreaOfEffect), then remove Lightning Lure's area=.

**History**
- 2026-11-19 main session (Claude Opus 5.5): found
- 2026-11-19 main session (Claude Opus 5.5): marked in-progress
- 2026-11-19 main session (Claude Opus 5.5): marked fixed; Test asserts Investiture of Stone's SPHERE 15 from-source area and that Lightning Lure has none; removed Lightning Lure's area=. explicit-attributes-plan updated

### DI-107 · Combat UI: monster abilities that recharge after a rest aren't spent (no per_day)
- **Status:** fixed · 2026-12-23 · uncommitted
- **Area:** combat-simulator
- **Where:** `engine/creatures/monster_ability_text.py read_costs; content/monsters/cr_0/monsters.py, CR_5/monsters.py`
- **Effort:** medium
- **Criticality:** medium

Four catalog abilities say '(... Recharges after a Long Rest)' or '(Recharge after a Short or Long Rest)' in their name (Fell Glare, Fey Step, Healing Touch: the CR 0 spirits' forms; Phantasms). read_costs takes only 'Recharge N-6' and 'N/Day', so they get neither recharge nor per_day and the turn column never marks them spent. Within one fight they are once per fight: per_day=1 would track them. Found writing Phase 4.2 of Notes/active/explicit-attributes-plan.md; left as before (parity).

**History**
- 2026-11-19 main session (Opus 5.5): found
- 2026-11-19 main session (Opus 5.5): Where: the three spirit forms are in the files listed by grep 'Recharges after a Long Rest' content/monsters; Phantasms is CR_8/monsters.py (not CR_5).
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress
- 2026-12-10 main session (Claude Opus 5.5): marked open; Not done: the fix belongs in read_costs plus a regeneration, and regenerating doesn't reproduce today's files (DI-156). Do it after DI-156.
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality medium
- 2026-12-22 main session (Claude Opus 5.5): effort medium; per_day is an explicit field in generated monsters.py: needs read_costs plus a regeneration, blocked by DI-156
- 2026-12-23 main session (Claude Opus 5.5): marked in-progress
- 2026-12-23 main session (Claude Opus 5.5): marked fixed; Fixed in fcd4117e: rest recharges read as per_day=1; the four catalog entries and Find Steed's Bonus Action carry it.

### DI-108 · Combat UI: the catalog's 2024 spell-summon stat blocks (Giant Insect, Aberrant Spirit, ...) have no combat effects, so their attacks don't roll and their reach isn't known
- **Status:** fixed · 2026-12-23 · uncommitted
- **Area:** combat-simulator
- **Where:** `content/monsters/cr_0/monsters.py`
- **Effort:** large
- **Criticality:** high

The CR_0 catalog has the 2024 summon spells' stat blocks (Aberrant, Bestial, Celestial, Construct, Elemental, Fey, Fiendish, Undead Spirit, Giant Insect, Animated Object, Otherworldly Steed). Their attacks say 'Melee Attack Roll: Bonus equals your spell attack modifier, reach 5 ft. Hit: 1d8 + 3 + the spell's level ...', which the reader (combat/tools/monster_effect_text.py) can't turn into numbers, so they have no combat_effects: the turn column shows no to-hit, and since Phase 4.5 the map reads reach only from an attack effect's reach_ft, so Giant Insect's Poison Jab (reach 10 ft.) now counts as 5 ft. for opportunity attacks and grapples (before, its text was read). Fix: build these from the caster like the feature summons (model/content/summons, dice_plus), with attack effects that give reach_ft/range_ft; or give the catalog entries effects with a placeholder bonus. The Accursed Group's Grab ('reach 5 ft.' fragment, no effects) is the same gap at the default 5 ft.

**History**
- 2026-11-19 main session (explicit-attributes plan 4.5): found
- 2026-12-22 main session (Claude Opus 5.5): effort large; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked in-progress; handed to combat-simulator
- 2026-12-22 combat-simulator (Claude Opus 5.5): marked open; Investigated, not built: the caster-built route is blocked on shared summon code. The combat UI creates no spell summons at all (summon framework plan S4.3 undone): combat/fight/summoning.py's SummonSource holds a Feature, SOURCE_KEY is 'feature:<name>', source_for/feature_summons and summons_mixin read Feature.summons only, and no Spell overrides Spell.summons. CharacterView (engine/character/view.py) has no spell attack bonus. Needs S4.3 (spell source in SummonSource + log key + replay, slot paid by the cast), a view method for the spell attack bonus, then S4.6's scaling helper and one SummonSpec per spell in content/spells/spell_summons.py. Options reported to the main session.
- 2026-12-22 combat-simulator (Claude Opus 5.5): marked in-progress; Started S4.3: spell summons in the combat UI
- 2026-12-23 combat-simulator (Claude Opus 5.5): S4.3 first slice: a summon's source is a Summoner (FeatureSummoner/SpellSummoner, combat/fight/summoning.py); Spell.summons(character, slot_level); Cast Spell (_apply_cast_spell) summons via SummonsMixin._summon_from_spell, logged as spell:<name> + slot, undone with the cast, rebuilt on reopen (tests/combat/ui/test_spell_summons.py). Left: the Use / Cast dialog's cast (ConditionsMixin._apply_effect_to_targets, out of that slice's scope; it also stops with no living target, and the summon spells' target is ALLY) doesn't call _summon_from_spell; then the SummonSpecs per spell.
- 2026-12-23 combat-simulator (Claude Opus 5.5): S4.3 done: the Use / Cast dialog's cast summons too (ConditionsMixin._apply_effect_to_targets via effect_summoner/_summon_from_spell, costs moved to _pay_for_effect), with no target needed; a summoning cast lands on nobody in both cast paths, so the spells' ALLY target puts no badge on an ally. Left for DI-108: one SummonSpec per 2024 summon spell (content/spells/spell_summons.py + summons() overrides) with attack effects giving reach_ft.
- 2026-12-23 combat-simulator (Claude Opus 5.5): marked fixed; S4.6: Summon Aberration, Beast, Celestial, Construct, Dragon, Elemental, Fey, Fiend, Undead, Giant Insect, Animate Objects and Find Steed summon a stat block built from the caster (content/spells/spell_summons.py, overrides in spell_classes level2-6): attacks are MeleeAttack/RangedAttack/MeleeOrRangedAttack with the caster's spell attack bonus, damage + the slot level, reach/range (Poison Jab reach 10). Follow-ups: DI-184 (unknown-spell cast), DI-185, DI-186, DI-187 (catalog entries; the Accursed Group's Grab gap is left there).

### DI-111 · test_imports_point_down and test_with_the_setting_off_a_recharge_is_a_reminder failed on HEAD since Phase 4.2 (R14)
- **Status:** fixed
- **Area:** combat-simulator
- **Where:** `engine/creatures/monster_ability_text.py`, `tests/combat/fight/test_table_rolls.py`

MonsterAbilityText.py (Model layer) imported CharacterContent lazily for its spell list; spell_name_in_list moved to combat/tools/monster_effect_text.py and read_ability takes spell_named as required. The recharge test's BREATH dict had no recharge field, which the fight reads since R14; it has recharge=5 now.

**History**
- 2026-11-19 main session (explicit-attributes Phase 6): found

### DI-112 · pyright error in test_roll_sites: visit_AsyncFunctionDef = visit_FunctionDef
- **Status:** fixed · 2026-12-11 · 91b6a6c7
- **Area:** test-bughunter
- **Where:** `tests/codebase/test_roll_sites.py:135`

pyright (standard) rejects assigning Visitor.visit_FunctionDef (node: FunctionDef) to visit_AsyncFunctionDef (node: AsyncFunctionDef). Pre-existing; seen when the file was type-checked during step 3c. Fix: define visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) that does the same push/visit/pop (or type node as FunctionDef | AsyncFunctionDef in a shared helper).

**History**
- 2026-11-22 main session (combat-ui-refactor-plan step 3c): found
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress
- 2026-12-10 main session (Claude Opus 5.5): marked fixed; Visitor has typed visit_FunctionDef/visit_AsyncFunctionDef sharing _visit_function; pyright clean.
- 2026-12-11 main session (Claude Opus 5.5): marked fixed in 91b6a6c7

### DI-113 · Combat UI: a Wild Shape badge's source and caster aren't saved until the next logged event
- **Status:** fixed · 2026-12-11 · ad560221
- **Area:** combat-simulator
- **Where:** `combat/ui/wild_shape_mixin.py:127`

_assume_wild_shape gives the badge with _add_condition_to (which logs, and so writes the encounter log with the players' fight state) and only then calls note_origin(char, badge, source='Wild Shape', caster=<druid>). Nothing writes the log after that, so a fight reopened right after a Wild Shape (or after the app closes) has the badge's active_effects record with source and caster None. Repro: combat-ui-explore Session('time_loop_pr_square'), start, ui._assume_wild_shape(Maggie, 'Brown Bear'), s.replay_matches() -> combatants.Maggie.active_effects[0].source 'Wild Shape' -> None, .caster 'Maggie' -> None. Same order before the refactor (1e01a850), so not caused by it. Fix: call note_origin before _add_condition_to (as describe() is), or _save_fight_state() after it.

**History**
- 2026-11-23 main session (combat-ui-explore probe, refactor step 5 review): found
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress
- 2026-12-10 main session (Claude Opus 5.5): marked fixed; note_origin now runs before _add_condition_to; the issue's repro (replay_matches after _assume_wild_shape) passes.
- 2026-12-11 main session (Claude Opus 5.5): marked fixed in ad560221

### DI-114 · Combat UI: a grappler that leaves the fight (a summon vanishing at 0 HP, dismissed) leaves its target Grappled
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/summons_mixin.py:351`
- **Effort:** small
- **Criticality:** medium

Rules Glossary, Grappling: the condition ends if the distance between the Grappled target and the grappler exceeds the grapple's range. _remove_from_fight ends what the leaver concentrates on but not its grapples, so a target it held keeps Grappled (and its grappler key) naming a creature no longer in the fight. Repro (time_loop_pr_square): Hanna summons her Drake Companion, the drake grapples Guard Dog 1 (_add_condition_to(dog, 'Grappled', drake)), deal the drake more than its HP: it vanishes, and the dog is still Grappled. Fix: in _remove_from_fight, remove Grappled from grappled_by(char, characters) as Incapacitated does (combat/fight/cascade.py add_condition). Older than step 5.4 (same on 6db2ccba).

**History**
- 2026-11-24 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality medium
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; remove_from_fight ends the leaver's grapples; test in test_damage_dealt.py

### DI-116 · generate_monster_cr_distributions.py needs a template that .gitignore keeps out of git
- **Status:** fixed · 2026-12-11 · 91b6a6c7
- **Area:** combat-simulator
- **Where:** `tools/monsters/generate_monster_cr_distributions.py:37`, `.gitignore:210`

The script reads tools/monsters/monster_cr_distributions_template.html (TEMPLATE_HTML) and fills its placeholder, but .gitignore's '*.html' (line 210) ignores the template, so it exists only on the machine that wrote it: on a fresh clone the script fails with FileNotFoundError. Fix: track the template (a '!' line in .gitignore, as for player_page.html, or rename it to a non-.html extension) and write the generated reports somewhere ignored (combat-ui-refactor-plan Q15). Found while surveying combat/ for the plan's step 11, 2026-11-24.

**History**
- 2026-11-24 main session (claude-opus-5-5): found
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress
- 2026-12-10 main session (Claude Opus 5.5): marked fixed; .gitignore now keeps tools/monsters/monster_cr_distributions_template.html (the filled report stays ignored); the template still has to be committed.
- 2026-12-11 main session (Claude Opus 5.5): marked fixed in 91b6a6c7

### DI-117 · commit_plan.py can't record a case-only rename on Windows
- **Status:** fixed · 2026-12-20 · dee739e5
- **Area:** git-commit
- **Where:** `.claude/skills/commit-plans/commit_plan.py`

On a case-insensitive filesystem, --path campaigns/X/Campaign.py resolves to the renamed campaign.py, so the plan says 'no change against HEAD' and the old-case path's deletion can't be recorded. Also, a file that is a staged rename plus a working-tree edit (RM) blocks apply. Seen 2026-11-24 committing combat-ui-refactor-plan step 10c (commit 0d66e265), which was made by hand in a private index instead. Fix: let 'new' take an explicit --delete PATH compared case-sensitively against HEAD's tree (git ls-tree), and take content for an RM path from the working tree.

**History**
- 2026-11-24 main session (claude-opus-5-5): found
- 2026-12-20 main session (claude-opus-5-5): Hit again 2026-12-20 committing the naming plan's Core/ -> rules/ (ff28825e): git-commit planned the six Core/*.py deletions through a scratchpad driver that patched worktree_blob/index_blob in memory. Every Step 3 area of Notes/done/naming-convention-plan.md is a case-only folder rename, so each will hit this until it is fixed.
- 2026-12-20 main session (claude-opus-5-5): marked fixed in dee739e5; worktree_blob checks exact case per path part (is_file_exactly), and a path whose staged blob is the HEAD content of a file the same plan deletes (git mv plus an edit) is accepted by evaluate and synced by sync_real_index. Plan a move as --path OLD --path NEW.

### DI-118 · Deflect Attacks tests patch turn_panel.roll_dice, but the roll moved to combat/fight/attacks.py, so they roll real dice and fail at random
- **Status:** fixed · 2026-11-30 · uncommitted
- **Area:** combat-simulator
- **Where:** `tests/combat/lasting_effects/test_hit_by_triggers.py:410`, `combat/fight/attacks.py:177`

test_deflect_attacks_takes_its_roll_off_the_damage and test_deflect_attacks_can_take_it_all monkeypatch turn_panel_mixin.roll_dice. Since 22c5b7bd (step 5.4, answered hits into combat/fight) the reduction is rolled by settle_answered_hit in combat/fight/attacks.py with its own imported roll_dice, so the patch misses it: both fail on a clean HEAD (hp 26 != 27, 27 != 23) depending on the d10. Fix: monkeypatch combat.fight.attacks.roll_dice (or both) in those tests.

**History**
- 2026-11-25 main session (combat-effects plan 9.2): found
- 2026-11-30 main-session: marked fixed; Tests patch combat.fight.attacks.roll_dice now (plan R186)

### DI-119 · Starry Form's text-read picker row gives its druid Incapacitated
- **Status:** fixed · 2026-11-29 · uncommitted
- **Area:** combat-simulator
- **Where:** `content/classes/druid/subclasses/druid_stars.py (StarryForm)`

Starry Form has no combat_effects yet (needs a Wild Shape extension link, CASTS_SPELL for Chalice, a d20 floor for Dragon; plan 9.12/9.14). Its row read from the text comes out as '+5 1d8 Radiant, Incapacitated' because the text says the form ends when you're Incapacitated; a GM picking it would make the druid Incapacitated. Fix: describe it once those exist, or give it [] with a reason meanwhile.

**History**
- 2026-11-28 main-session: found
- 2026-11-29 main session (Claude Opus 5.5): marked fixed; Starry Form is now granted as an extension of Wild Shape (DI-037's wiring); an extension with no combat_effects has no picker row, so the text-read Incapacitated row is gone (checked on Celestine). Its own rows still wait for plan 9.12.

### DI-120 · Quivering Palm and Vow of Enmity aren't granted as extensions of the pool they spend
- **Status:** fixed · 2026-11-29 · uncommitted
- **Area:** character-engine
- **Where:** `content/classes/monk/subclasses/monk_open_hand.py:50, content/classes/paladin/subclasses/paladin_vengeance.py:30`

Quivering Palm costs 4 Focus Points and Vow of Enmity a use of Channel Divinity, but both are added with data.add_feature(...) and no extends=, unlike Stunning Strike (extends=MonksFocus) and Sacred Weapon (extends=ChannelDivinity; ChannelDivinity.combat_effects' comment even names Vow of Enmity as an extension). Their combat rows (uses_spent=4; a Channel Divinity use) would spend nothing, so both were left without combat_effects. Fix: extends=MonkFeatures.MonksFocus / extends=PaladinFeatures.ChannelDivinity, then describe them.

**History**
- 2026-11-28 feature-combat-effects: found
- 2026-11-29 main session (Claude Opus 5.5): marked fixed; Quivering Palm extends=MonkFeatures.MonksFocus, Vow of Enmity extends=PaladinFeatures.ChannelDivinity; sheet goldens regenerated (the cards move under their parents).

### DI-121 · A feature row with spends_use=False still costs its feature's (or parent's) action
- **Status:** fixed · 2026-11-29 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/fight/effect_options.py:1304-1308 (_described_feature_option)`

Spell rows with spends_use=False get action_cost None (_described_spell_option), but a feature's row takes feature_action_cost(feature), or its parent's for an extension, whatever spends_use says, and triggered_rows / _apply_row spend it (effect_lacks refuses when it's used). Seen: Frenzy, an extension of Rage, showed action_cost Bonus Action. Same for Rage's extensions Relentless Rage (DROPS_TO_ZERO) and Persistent Rage (ROLLS_INITIATIVE, spends_use=False): firing them would spend or need a Bonus Action. The skill says spends_use=False spends no action. Blocks Frenzy and Avenging Angel's Frightful Aura (an AtTurnStart row on enemies' turns), left undescribed.

**History**
- 2026-11-28 feature-combat-effects: found
- 2026-11-28 feature-combat-effects: Also blocks Land's Aid (Circle of the Land): its one-creature healing is a spends_use=False second step after the thorns' save, and the picker gives it Land's Aid's Magic action again. Left undescribed.
- 2026-11-28 feature-combat-effects: Also blocks Zealot's Fanatical Focus (FAILS_SAVE reroll) and Divine Fury (HIT damage), both extensions of Rage: their free rows would cost Rage's Bonus Action. Left undescribed (subclass sweep).
- 2026-11-29 main session (Claude Opus 5.5): marked fixed; An extension's spends_use=False row no longer takes its parent's action (effect_options._described_feature_options); its own action, or action_type, still applies. A plain feature's free row (Uncanny Dodge, Deflect Attacks, Patient Defense: Disengage) keeps its feature's action, as those need it; a second step that costs nothing says action_type=NO_ACTION (R181). tests/combat/fight/picker/test_extension_rows.py

### DI-122 · A triggered row's damage type to choose takes the hit weapon's type even when it isn't one of its choices
- **Status:** fixed · 2026-11-29 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/fight/picked.py:55`

_typed_like_the_hit fills every roll whose damage_type is None with the hit's weapon's type (R172: right for Sneak Attack and Colossus Slayer, whose choices are Bludgeoning/Piercing/Slashing). It doesn't look at the CombatDamage's choices, so a HIT row like Zealot's Divine Fury (1d6 + half Barbarian level, Necrotic or Radiant, chosen each time) would deal Slashing on a longsword hit. Writing one row per type instead doesn't help: the trigger pop-up (combat/ui/trigger_prompt.py) checks every firing to start with, so Apply would deal both. Fix: fill the weapon's type only when it's among the roll's choices (or when it has none), else leave the type for the GM to give. Divine Fury is left None until then (subclass sweep).

**History**
- 2026-11-28 feature-combat-effects: found
- 2026-11-29 main session (Claude Opus 5.5): marked fixed; EffectOption.type_choices keeps a chosen-type roll's choices; _typed_like_the_hit fills the hit weapon's type only when it's among them. A fired Divine Fury row on a longsword hit is then 'not used' in the pop-up and given its type with Edit. tests/combat/fight/picker/test_extension_rows.py

### DI-123 · Mantle of Inspiration isn't granted as an extension of Bardic Inspiration
- **Status:** fixed · 2026-11-29 · uncommitted
- **Area:** character-engine
- **Where:** `content/classes/bard/subclasses/bard_glamour.py:26`

Mantle of Inspiration expends a use of Bardic Inspiration, but BardGlamourLevel3 adds it with data.add_feature(BardGlamourFeatures.MantleOfInspiration()) and no extends=, so a combat row for it would spend nothing (DI-120's family). Mantle of Majesty, which has uses of its own and is restored by a level 3+ slot, is the one added with extends=BardFeatures.BardicInspiration. Fix: extends=BardFeatures.BardicInspiration on Mantle of Inspiration (check whether Mantle of Majesty's extends= is intended). Mantle of Inspiration was left without combat_effects.

**History**
- 2026-11-28 feature-combat-effects: found
- 2026-11-29 main session (Claude Opus 5.5): marked fixed; Mantle of Inspiration extends=BardFeatures.BardicInspiration. Mantle of Majesty's extends= left as is: it has uses of its own (FeatureUses 1/Long Rest), so its rows count those, not Bardic Inspiration's; only its sheet placement is debatable.

### DI-124 · Mercy Monk's Hand of Harm, Hand of Healing and Hand of Ultimate Mercy aren't granted as extensions of Monk's Focus
- **Status:** fixed · 2026-11-29 · uncommitted
- **Area:** character-engine
- **Where:** `content/classes/monk/subclasses/monk_mercy.py:21`, `content/classes/monk/subclasses/monk_mercy.py:54`

Hand of Harm and Hand of Healing expend 1 Focus Point and Hand of Ultimate Mercy 5, but MonkMercyLevel3 and MonkMercyLevel17 add them with data.add_feature(...) and no extends=, so a combat row for them would spend no Focus Point (DI-123's family; Shadow Arts is added with extends=MonkFeatures.MonksFocus). Physician's Touch is added with extends=HandOfHarm, though it changes Hand of Healing too. Fix: extends=MonkFeatures.MonksFocus on Hand of Harm and Hand of Healing (Hand of Ultimate Mercy has its own once-per-Long-Rest use as well as the 5 Focus Points, so it needs both). All of Mercy's Hand features were left without combat_effects (plan 9.17, subclass sweep).

**History**
- 2026-11-28 feature-combat-effects: found
- 2026-11-29 main session (Claude Opus 5.5): marked fixed; Hand of Harm, Hand of Healing, Hand of Ultimate Mercy extends=MonkFeatures.MonksFocus. Physician's Touch (extends=HandOfHarm by type) now resolves to an extension: model/feature_grants._find_parent falls back to extensions when no plain feature is of the type, and the sheet nests an extension's extensions (sheets/feature_cards._write_extension_blocks, FeatureOrder.ordered_descendants).

### DI-125 · College of Dance's Bardic Damage isn't on the sheet's Unarmed Strike (no Dexterity, no Bardic Inspiration die)
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/classes/bard/subclasses/bard_dance.py:9`, `content/items/weapons/unarmed.py:10`
- **Effort:** medium
- **Criticality:** high

Dazzling Footwork says an Unarmed Strike can use Dexterity for its attack rolls and deal Bludgeoning equal to the Bardic Inspiration die + Dexterity modifier (while unarmored and without a Shield). The sheet's Unarmed Strike (building/starting_equipment.py) stays Strength and 1 + Str, so the sheet and the combat picker's weapon row are wrong for a Dance Bard. Monks get theirs from MonkBase. A feature's adjust_combat_effect doesn't reach weapon rows, so combat effects can't fix it; Dazzling Footwork's combat_effects is left None (plan 9.11).

**History**
- 2026-11-28 feature-combat-effects: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked in-progress
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; Dazzling Footwork records Bardic Damage through the same WeaponMinimumDamageDie: Bardic Inspiration die for the Bard level + Dex, Dex on the attack. Sable Quickstep: Unarmed Strike 1d6 +4, +6 to hit. Snapshots not yet regenerated.

### DI-126 · Dance's Inspiring Movement and Tandem Footwork spend Bardic Inspiration but aren't wired as its extensions
- **Status:** fixed · 2026-11-29 · uncommitted
- **Area:** subclass-implementer
- **Where:** `content/classes/bard/subclasses/bard_dance.py:30`

Both texts say 'expend one use of your Bardic Inspiration', but BardDance.py adds them with data.add_feature(X()) rather than extends=BardFeatures.BardicInspiration (as Lore's Cutting Words and Valor's Combat Inspiration are). A combat row of theirs can't spend Bardic Inspiration's uses until they're extensions. Both are left None in the subclass sweep (plan 9.3, 9.14).

**History**
- 2026-11-28 feature-combat-effects: found
- 2026-11-29 main session (Claude Opus 5.5): marked fixed; Inspiring Movement and Tandem Footwork extends=BardFeatures.BardicInspiration.

### DI-127 · Tests left stale by R177's EndsWhen: Armor of Agathys and Turn Undead
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** combat-simulator
- **Where:** `tests/combat/lasting_effects/test_badge_hit_triggers.py (test_the_two_spells_are_described, test_the_ogre_takes_5_cold_damage_as_its_greatclub_hits); tests/combat/fight/test_linked_badges.py::test_turn_undead_gives_its_badge_with_the_features_card`

Fail on a clean HEAD (8e730238 and after): Armor of Agathys' badge modifiers now also hold EndsWhen(NO_TEMP_HP), which the test's expected tuple lacks; the ogre test's HP counts and the Turn Undead badge test also disagree (68 vs 63, 3 vs 2). Look at whether the tests or the EndsWhen change are right, then fix the one that's wrong.

**History**
- 2026-11-28 main-session: found
- 2026-11-29 main-session: Still failing on d518718a (2026-11-29, seen while building plan step 9.10); DI-129 was a duplicate
- 2026-12-04 claude-main-session: marked fixed; Two code bugs and one stale test. (1) A WhenHit badge that the hit's damage ends (Armor of Agathys, whose EndsWhen(NO_TEMP_HP) fires as the hit strips its Temporary Hit Points) never answered the hit: badge_hit_firings read the bearer's badges after the damage. The damage path now takes them before (combat/lasting_effects/hit_badges.py, AttackOutcome.badges_at_hit), so the ogre takes its 5 Cold. (2) Turn Undead's badge, written among its own conditions for its EndsWhen, was counted as a third condition received; a pick's own badge given beside rules conditions isn't counted (effects_given.is_badge_beside_conditions), like the badge give_pick_badge adds. (3) test_the_two_spells_are_described now expects Armor of Agathys' EndsWhen(NO_TEMP_HP), which the spell's text says.

### DI-128 · effects.py check/draft/add crash: SpellFactory._spell_classes no longer exists
- **Status:** fixed · 2026-11-29 · uncommitted
- **Area:** combat-effects-tooling
- **Where:** `.claude/skills/combat-effects/effects.py:171`, `.claude/skills/combat-effects/effects.py:356`, `.claude/skills/combat-effects/effects.py:416`

Since ae0f82cf (spell classes imported by name: SpellFactory uses ClassSpell.find/all_classes), 'python .claude/skills/combat-effects/effects.py check' fails with AttributeError: type object 'SpellFactory' has no attribute '_spell_classes'. Lines 171, 356 and 416 still call SpellFactory._spell_classes(). Fix: build the name->class dict from ClassSpell.all_classes() (or use ClassSpell.find). Until then the check step of the combat-effects procedure can't run; feature_problems() alone still works.

**History**
- 2026-11-29 feature-combat-effects: found
- 2026-11-29 main session (Claude Opus 5.5): marked fixed; effects.py builds its name->class dict from ClassSpell.all_classes() (_spell_classes helper); check runs OK.

### DI-130 · test_layering fails on a clean HEAD: CombatAdjustments.py's TYPE_CHECKING import and layer, and typing.cast in six Phase 9 test files
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** combat-simulator
- **Where:** `tests/codebase/test_layering.py (test_imports_point_down, test_no_type_checking_blocks, test_no_cast); engine/features/combat_adjustments.py; tests/combat/lasting_effects/test_always_on_modifiers.py, test_attack_action.py, test_damage_outcomes.py, test_items.py, test_now_rows.py, test_strike_triggers.py`

Fails on 77f56228 (clean tree, seen 2026-11-29 while building plan step 9.11). engine/features/combat_adjustments.py (R180) has a TYPE_CHECKING block and imports a layer above content; six test files added in Phase 9 use typing.cast, which test_no_cast forbids (use a pyright ignore or a typed stub instead). Fix the imports and the casts, or list them with a reason.

**History**
- 2026-11-29 main-session: found
- 2026-12-02 claude-main-session: Same as DI-134 (duplicate): the CombatAdjustments part is fixed by spell-identity-plan step 2; the typing.cast part remains.
- 2026-12-04 claude-main-session: marked fixed; Same as DI-134, fixed together: CombatAdjustments by spell-identity-plan step 2, the six typing.cast tests by a blank Character(CharacterSources()). tests/codebase/test_layering.py passes in full.

### DI-131 · Combatant snapshots: 11 builds lose subclass features from their combatant (Mantle of Inspiration, Land's Aid, Quivering Palm, Hand of Harm, Starry Form, ...)
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** combat-simulator
- **Where:** `tests/combat/fight/test_combatant_snapshots.py::test_combatant_unchanged`

Fails on a clean HEAD (3b6c175b, a git archive export, 2026-11-30): 11 of 154 combatants' feature lists miss features the golden has, e.g. Y2024BardGlamourFaelanSilvertongue drops Mantle of Inspiration, Y2024DruidLandRowanThistledown drops Land's Aid and Nature's Sanctuary, Y2024MonkOpenHandWeiStonefist drops Quivering Palm, Y2024MonkMercyAmritaSofthand drops Hand of Harm, Hand of Healing and Hand of Ultimate Mercy, Y2024FighterPsiWarriorKestrelMindshard drops Guarded Mind, Druid Sea drops Wrath of the Sea, Druid Stars drops Starry Form, plus both Paladin Vengeance builds. The sheet snapshots (test_build_snapshots) pass, so it is the combatant conversion or a stale golden. Decide which with the snapshot-diffs skill before regenerating.

**History**
- 2026-11-30 main-session: found
- 2026-12-04 claude-main-session: marked fixed; Stale goldens, not a conversion bug: every missing name (14 across the 11 builds: Mantle of Inspiration, Land's Aid, Quivering Palm, ...) is a feature the extension audit rewired as extends=Parent, and a combatant's "features" / "_feature_objects" hold only the features with a card of their own (the picker lists extensions' rows under their parent). Regenerated those 11 combatants; the diff is only those 14 names. It led to a real bug, logged separately: lookups by name in _feature_objects missed extensions.

### DI-132 · tests/combat/lasting_effects/test_combat_modifiers.py can't be collected: it imports save_plan from combat.lasting_effects.modifiers
- **Status:** fixed · 2026-11-30 · uncommitted
- **Area:** tests
- **Where:** `tests/combat/lasting_effects/test_combat_modifiers.py:9`

save_plan moved to combat/lasting_effects/roll_plans.py in 5e710eb2; the test still imports it from combat.lasting_effects.modifiers, so the whole file errors at collection on a clean HEAD (b1e29dc6). Fix: import save_plan from combat.lasting_effects.roll_plans.

**History**
- 2026-11-30 main-session: found
- 2026-11-30 main-session: marked fixed; Import save_plan from combat.lasting_effects.roll_plans (with dice plan step 3)

### DI-134 · tests/codebase/test_layering.py fails on HEAD: CombatAdjustments imports content behind TYPE_CHECKING; six tests use typing.cast
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** character-engine-dev
- **Where:** `engine/features/combat_adjustments.py`, `tests/codebase/test_layering.py`

On HEAD ce1251ab (checked on a clean git archive export) three layering tests fail: test_imports_point_down (engine/features/combat_adjustments.py imports the content layer), test_no_type_checking_blocks (CombatAdjustments.py has a TYPE_CHECKING block) and test_no_cast (typing.cast in tests/combat/lasting_effects/test_always_on_modifiers.py, test_attack_action.py, test_damage_outcomes.py, test_items.py, test_now_rows.py, test_strike_triggers.py). Likely from the recent dice-plan commits. Fix: move the content import out of Model (or pass the value in), and replace the casts with typed fixtures or isinstance asserts.

**History**
- 2026-12-02 claude-main-session: found
- 2026-12-02 claude-main-session: CombatAdjustments part fixed by spell-identity-plan step 2: School moved to engine/spells/spell_enums.py, so CombatAdjustments imports it plainly (test_imports_point_down and test_no_type_checking_blocks pass). test_no_cast still fails on the six tests.
- 2026-12-04 claude-main-session: marked fixed; The typing.cast part: the six tests' cast(CharacterView, None) is a blank Character(CharacterSources()), a real CharacterView (their features read nothing of it). tests/codebase/test_layering.py passes in full; pyright clean on the six files.

### DI-136 · SpellLists.py's school enums miss the 15 Dunamancy spells (school text carries the note)
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/spells/SpellGenerator.py:91`, `tests/content/spells/test_spell_list.py`

SpellGenerator files each spell under (spell.school, level), and ClassSpell.school is the text with the note ('Evocation (Dunamancy:Graviturgy)'), which isn't in SCHOOL_ORDER, so the school enums never list Wristpocket, Pulse Wave, Gravity Sinkhole, Sapping Sting and 11 more (the Wizard enums do have them, DI-090). Effect: a Conjurer/Evoker/... savant table or school-typed choice can't pick them. Fix: group by spell.school_enum.value. The spell-identity plan replaces these enums with SpellList, which reads rules.school and has them; tests/content/spells/test_spell_list.py's ENUMS_MISS lists the 15 as the known difference until then. No sheet changes.

**History**
- 2026-12-02 claude-main-session: found
- 2026-12-04 claude-main-session: marked fixed; SpellLists.py and SpellGenerator.py are deleted (spell-identity-plan step 6). SpellList reads rules.school, so the 15 Dunamancy spells are on their school lists; tests/content/spells/test_spell_list.py checks each.

### DI-137 · test_linked_badges: Turn Undead counts 3 conditions received, the test expects 2
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** combat-simulator
- **Where:** `tests/combat/fight/test_linked_badges.py`

tests/combat/fight/test_linked_badges.py::test_turn_undead_gives_its_badge_with_the_features_card fails: tiger['stats']['conditions_received'] == 3, expected 2 (Frightened and Incapacitated; the Turn Undead badge itself seems to be counted too). Seen 2026-12-02 on the index tree (HEAD aa9ba7aa plus the staged getattr-cleanup changes to combat/), without the spell-identity step 2 changes, so it comes from that work or from HEAD. Check whether a linked badge should count as a received condition, then fix the counter or the test.

**History**
- 2026-12-02 claude-main-session: found
- 2026-12-04 claude-main-session: marked fixed; Duplicate of DI-127, fixed there.

### DI-138 · test_badge_hit_triggers: a when-hit badge gains an EndsWhen(NO_TEMP_HP) the test doesn't expect; the ogre's cold damage is off by 5
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** combat-simulator
- **Where:** `tests/combat/lasting_effects/test_badge_hit_triggers.py`

test_the_two_spells_are_described: the triggers tuple has an extra EndsWhen(events=(EndEvent.NO_TEMP_HP,)) (Armor of Agathys-style 'has no Temporary Hit Points left'). test_the_ogre_takes_5_cold_damage_as_its_greatclub_hits: 68 == 68 - 5 (no damage taken). Seen 2026-12-02 on the index tree (HEAD aa9ba7aa plus the staged getattr-cleanup changes), without the spell-identity plan's changes. Decide whether the new EndsWhen belongs (then update the test) or the staged combat changes broke the trigger.

**History**
- 2026-12-02 claude-main-session: found
- 2026-12-04 claude-main-session: marked fixed; Duplicate of DI-127, fixed there.

### DI-139 · Feature 'Right now' text glues a modifier onto dice: '1d8 + -1', '2d6 + 0'
- **Status:** fixed · 2026-12-03 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/classes/cleric/cleric_features.py:218`, `content/classes/druid/subclasses/druid_stars.py:214`, `content/species/goliath.py:250`, `content/species/shifter.py:152`

About 15 descriptions print a computed amount as f"{dice} + {modifier}" or f"1d8 + {modifier}" with an ability modifier that can be 0 or negative, so a sheet reads '1d8 + -1' or '2d6 + 0'. The fix is to print a Dice: f"{Dice(1, Die.D8) + modifier}" gives '1d8 - 1' and '2d6'. It changes the sheets of builds with such a modifier, so it waits on the user (Notes/done/dice-object-plan.md, step 9, Open question 6). Lines whose bonus can't be below 1 (level, Proficiency Bonus, max(1, ...)) read correctly already.

**History**
- 2026-12-03 main-session: found
- 2026-12-03 main-session: marked fixed

### DI-140 · Wizard Savant picks are checked against the whole school, not Wizard spells of it; Alistair Formbend's Transmutation Savant pick is Regenerate (not a Wizard spell)
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/classes/wizard/subclasses/wizard_transmuter.py`, `builds/examples/y2024_wizard_transmutation_alistair_formbend.py`

The 2024 Savant features say 'Choose two Wizard spells from the <School> school' (SourceTexts/SubclassTexts2024). The eight Wizard school subclasses' Savant fields use Lists.<SCHOOL>.up_to(N), which (like the SpellLists.py school enums before them) holds every class's spells of that school. With SpellList(classes={CharacterClass.WIZARD}, schools={School.<SCHOOL>}) the only build that fails is Y2024_Wizard_Transmutation_AlistairFormbend: WizardTransmuterLevel13.spell is Regenerate, a Bard/Cleric/Druid spell. Fix: narrow the eight lists and give Alistair a level 1-7 Wizard Transmutation spell (a sheet change, so update that build's snapshot).

**History**
- 2026-12-04 main-session: found
- 2026-12-04 claude-main-session: marked fixed; Lists.WIZARD_<SCHOOL> (Wizard spells of the school) back the 72 Savant fields of the eight 2024 school subclasses. Alistair Formbend had three off-list picks, not one: Regenerate (13) -> Reverse Gravity, Animal Shapes (15) -> Control Weather, Earthquake (17) -> True Polymorph; his sheet snapshot changes on those three spells only.

### DI-141 · Combat: an extension's own uses never came back on a rest, and its spent uses were lost on reopening a fight
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/fight/rests.py:regain_feature_uses, combat/fight/resources.py:feature_uses_left, combat/fight/log.py (ENABLE_FEATURE), combat/fight/effects_given.py:picked_feature, combat/ui/cards_mixin.py`

These looked a feature up in the combatant's _feature_objects, which holds only features with a card of their own, so a feature granted as an extension (extends=Parent) with uses of its own was invisible: Sorcerous Restoration, Perfected Bond, Lunar Boons, Lunar Phenomenon, Dreaded Appearance, Undead Steed and Wails from the Grave regained nothing on a rest; replaying ENABLE_FEATURE didn't count their spent uses; an extension's badge card fell back to its parent. 14 extensions in the builds have their own uses.

**History**
- 2026-12-04 claude-main-session: found
- 2026-12-04 claude-main-session: marked fixed; always_on.feature_named(char, name) looks among features_of (the sheet's features with their extensions); rests, feature_uses_left, the log replay, picked_feature and the badge card tooltip use it. tests/combat/fight/test_rests.py::test_an_extension_with_its_own_uses_gets_them_back.

### DI-142 · A player's own senses never reached the battle map
- **Status:** fixed · 2026-12-04 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/arena/senses.py:128`

sense_ranges read getattr(char['_stat_block'], 'senses', None) and kept it only if it was a dict, but Character.senses is a method, so a player's Darkvision (and other sheet senses) was always skipped; only the test's fake sheet, with a senses dict, worked. Found while removing the probe (getattr-cleanup-plan R5).

**History**
- 2026-12-04 claude-main-session: found
- 2026-12-04 claude-main-session: marked fixed; sense_ranges reads sheet.senses() when the sheet is a Character; test_arena_senses uses a real build's sheet

### DI-143 · Combat UI: Roll / Roll for All initiative adds only the Dexterity modifier (no Alert Proficiency Bonus, no stat block initiative_bonus)
- **Status:** fixed · 2026-12-11 · b72535bd
- **Area:** combat-simulator
- **Where:** `combat/ui/turns_mixin.py:446`, `combat/ui/turns_mixin.py:244`, `combat/ui/turns_mixin.py:302`

The initiative screen's Roll button (_add_initiative_row's _roll), Roll for All (_roll_initiative, which also rolls for players) and _roll_into_turn_order (a summon joining mid-fight) all roll randint(1, 20) + _dex_mod(char). A player's Initiative is Character.calculate_initiative() (Alert's Initiative Proficiency adds the Proficiency Bonus), and ExtendedCombatantData has initiative_bonus (set by the Warlock Vestige stat block), but the combatant dict carries neither, so a character with Alert gets an initiative roll short by their Proficiency Bonus when the GM uses Roll for All. Fix: put the combatant's initiative modifier on the dict where PlayerCombatant builds it (calculate_initiative() for a player, initiative_bonus or the Dex modifier for a stat block) and have one roll_initiative(char) helper used by all three sites. Found during a code-smell sweep; not reproduced in the running UI.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-11 main session (Claude Opus 5.5): marked fixed; Combatants carry initiative_extra (what they add beyond Dexterity: calculate_initiative() minus the Dex modifier for a player, a stat block's initiative_bonus minus its Dex modifier); fight.initiative_modifier adds the current Dex modifier (a Wild Shape form's in one), used by Roll, Roll for All and _roll_into_turn_order. tests/combat/fight/test_initiative.py; combatants.json gains the key only.
- 2026-12-11 git-commit: marked fixed in b72535bd

### DI-144 · Character Creator drops a loaded build's subclass starter arguments (Monk unarmed_strike reverts to Strength)
- **Status:** fixed · 2026-12-05 · uncommitted
- **Area:** character-creator-gui
- **Where:** `character_creator/ui.py:2324`

What: CreatorApp.apply_spec (character_creator/ui.py:2324) looks the subclass up with `self.registry.subclasses().get(self.subclass_combo.currentText())`. The combo's text is the display name ('Shadow', from _subclass_display_name); the registry is keyed by module stem ('MonkShadow', the combo's itemData). The lookup is always None, so args_param_names stays empty and every spec.starter_args_extra entry is skipped when the level cache is filled; the starter-argument editors then show their defaults.

Failing scenario (checked offscreen): load builds/characters/y2024_monk_shadow_umbra_silentfang.py. Loader gives starter_args_extra {'monk_level': '3', 'unarmed_strike': 'Ability.DEXTERITY'}; after apply_spec, to_spec() gives {'monk_level': '3', 'unarmed_strike': 'Ability.STRENGTH'}. Generating from the loaded build silently switches the Monk's Unarmed Strike to Strength. Affects the 11 subclasses whose *CustomStarterClassArgs take more than `skills` (every Monk subclass, ...).

Fix: use the key, `self.registry.subclasses().get(self.current_subclass_key())`. apply_spec also re-implements on_class_changed's subclass-combo filling (Ui.py:2279-2297 vs 1849-1864); sharing one `_fill_subclass_combo(class_key)` keeps the two from drifting again. A round-trip test (load -> apply_spec -> to_spec equals the loaded spec) over the registered builds would catch it.

**History**
- 2026-12-05 code-smell-hunter: found
- 2026-12-05 main session (Claude Opus 5.5): marked fixed; apply_spec looks the subclass up by current_subclass_key(); tests/character_creator/test_window_roundtrip.py loads every build with starter args through the window (14 pass, Kagen xfail)

### DI-145 · Combat rests never refill 44 features whose uses say when they come back (regained_on left None)
- **Status:** fixed · 2026-12-11 · 25e42b07
- **Area:** character-engine-dev
- **Where:** `engine/features/feature.py:503`, `combat/fight/rests.py`

Feature.regained_on() defaults to None, and the combat rests (combat/fight/rests.py regain_feature_uses, combat/ui/rest.py) only refill a feature whose regained_on returns a cadence. A feature that sets uses=FeatureUses(..., regain_all=RegainedOn.LONG_REST) but doesn't also override regained_on is never refilled by a Short or Long Rest in the combat UI.

Measured over every registered build (scratch probe): 44 feature classes, e.g. PaladinFeatures.PaladinsSmite, OrcFeatures.RelentlessEndurance, WarlockHexbladeFeatures.HexbladesCurse (short or long rest), RangerHorizonWalkerFeatures.EtherealStep, WizardChronurgyFeatures.ArcaneAbeyance, MonkMercyFeatures.HandOfUltimateMercy, the Genie/Fathomless/Undying/Scribes subclass features. Scenario: a Paladin spends Paladin's Smite's free cast, takes a Long Rest in the combat UI: the use stays spent.

The cadence is now typed (CS-007), so the duplication is also a smell: uses.regain_all and regained_on() say the same thing twice. Fix: Feature.regained_on defaults to `self.uses.regain_all if self.uses else None` (overrides stay for features whose resource isn't `uses`, e.g. hit points), then delete the overrides that just repeat uses.regain_all. Behaviour change by design: check tests/combat/fight/test_combatant_snapshots.py and the rest tests, and explain each golden change.

**History**
- 2026-12-05 main session (Claude Opus 5.5): found
- 2026-12-11 main session (Claude Opus 5.5): marked fixed; Feature.regained_on defaults to uses.regain_all. A Long Rest already refilled everything (the party log replays from it), so the change that shows is 10 Short-or-Long-Rest features now refilled on a Short Rest (Hexblade's Curse, Fathomless Plunge, ...). 92 overrides that only repeated uses.regain_all were deleted, separately; regained_on is identical for all 749 feature classes of the registered builds before and after.
- 2026-12-11 git-commit: marked fixed in 25e42b07

### DI-146 · Start-of-turn reader misses proper-name monsters ("each of his turns", "Harald's turns")
- **Status:** fixed · 2026-12-11 · bffff5ee
- **Area:** combat-simulator
- **Where:** `engine/creatures/monster_ability_text.py:43`

_START_OF_TURN only matches 'start of (each of) its turns' or 'the X's turns'. A named homebrew boss written in prose ('Harald regains 10 Hit Points at the start of each of his turns') gets no at_turn_start, and test_every_abilitys_fields_say_what_its_text_says fails if the field is set by hand. Workaround used in HaraldCursed (CR_8 homebrew): 'the clan leader's turns'. Fix: also accept his/her/their and '<Proper Name>'s'.

**History**
- 2026-12-06 monster-designer: found
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress
- 2026-12-10 main session (Claude Opus 5.5): marked fixed; _START_OF_TURN also reads his/her/their and a capitalised name's ('Harald's'); it then found Marshal Virel's Wordless Coordination and the Choirmaster's Throat-Strain ('each of his turns') without at_turn_start, now set. Harald's 'clan leader's turns' workaround can stay.
- 2026-12-11 main session (Claude Opus 5.5): marked fixed in bffff5ee

### DI-148 · Clover's picker-row golden is stale since the Obsidian Emberblade was added (test_picker_rows fails)
- **Status:** fixed · 2026-12-07 · uncommitted
- **Area:** test-bughunter
- **Where:** `tests/snapshots/picker_rows/curse_of_the_lich_Y2024BardValorCloverCharacterBuilder.json`, `tests/combat/fight/picker/test_picker_rows.py`

test_a_party_members_rows[curse_of_the_lich-Y2024BardValorCloverCharacterBuilder] fails: the rows now include 'Green-Flame Blade (Obsidian Emberblade)' (and other Emberblade rows) that the golden lacks. Came with d939b9ba (Add Obsidian Emberblade, Burning Cape and Durmor's Broken Heart items). Check the new rows are right, then UPDATE_SNAPSHOTS=1 for that test.

**History**
- 2026-12-06 combat-simulator: found
- 2026-12-07 main-session: marked fixed; Golden regenerated: only 3 added rows (Obsidian Emberblade attack, Booming Blade and Green-Flame Blade with it), +7 = Shortsword +5 plus the item's +2 to attack rolls only, damage 1d6 + 3 as the Shortsword's.

### DI-149 · pyright: turn_panel_mixin._use_trigger passes firing.outcome (typed object) as _apply_row's Outcome | None
- **Status:** fixed · 2026-12-09 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/turn_panel_mixin.py:1052`

./typecheck.sh combat/ui reports 1 error (reportArgumentType): HitFiring.outcome is typed object, _apply_row's answers is Outcome | None. Not from the lean-logs work; the file is unchanged in it. Type HitFiring.outcome as Outcome | None (combat/lasting_effects/triggers.py) or narrow it.

**History**
- 2026-12-06 combat-simulator: found
- 2026-12-09 claude: marked fixed; clean-code plan Effects Step 4: HitFiring.outcome is TriggerOutcome and the answers: parameters take TriggerOutcome | None; pyright on combat/ is clean

### DI-150 · A structured attack with a negative attack bonus writes '+-1' in its stat-block text
- **Status:** fixed · 2026-12-07 · uncommitted
- **Area:** combat-simulator
- **Where:** `engine/creatures/monster_abilities.py:332`, `engine/creatures/monster_abilities.py:371`, `engine/creatures/monster_abilities.py:419`

MeleeAttack(attack_bonus=-1, ...).description is 'Melee Attack Roll: +-1, reach 5 ft. ...'. The three _roll_text methods glue '+' before the number. Fix: format with {bonus:+d}. Step 4 of Notes/done/monster-abilities-cleanup-plan.md.

**History**
- 2026-12-07 main-session: found
- 2026-12-07 main-session: MonsterAbilities.py is now the engine/creatures/monster_abilities/ package (cleanup plan step 1); the code is in Attacks.py, Traits.py and Actions.py
- 2026-12-07 main-session: marked fixed; Cleanup plan step 4: AttackAbility writes the bonus with StatBlockText.signed; test_an_attack_writes_a_negative_bonus_with_its_own_sign

### DI-151 · MonsterAbility.replace() keeps a derived at_turn_start / uses_ability from the old arguments
- **Status:** fixed · 2026-12-07 · uncommitted
- **Area:** combat-simulator
- **Where:** `engine/creatures/monster_abilities.py:604`, `engine/creatures/monster_abilities.py:967`

Regeneration and NamedAttackAction fill at_turn_start / uses_ability after super().__init__ when not given, then store them as if they were arguments. replace() passes them back explicitly, so Regeneration(hp=5).replace(hp=10).at_turn_start still says 5 Hit Points, and NamedAttackAction(attack_name='Bite').replace(attack_name='Claw').uses_ability is still 'Bite'. Fix: a derived option is not an argument (Step 6 of Notes/done/monster-abilities-cleanup-plan.md).

**History**
- 2026-12-07 main-session: found
- 2026-12-07 main-session: MonsterAbilities.py is now the engine/creatures/monster_abilities/ package (cleanup plan step 1); the code is in Attacks.py, Traits.py and Actions.py
- 2026-12-07 main-session: marked fixed; Cleanup plan step 6: derived_options (at_turn_start, uses_ability) aren't arguments, so replace() works them out again; LegendaryResistance and Rampage build their name from per_day itself. test_what_an_ability_works_out_is_worked_out_again_by_replace

### DI-152 · LegendaryResistance(uses=N) and Rampage(uses_per_day=N) leave per_day None unless it is passed again
- **Status:** fixed · 2026-12-07 · uncommitted
- **Area:** combat-simulator
- **Where:** `engine/creatures/monster_abilities.py:553`, `engine/creatures/monster_abilities.py:665`

The name says '(3/Day)' but per_day, which the combat UI counts uses by, stays None unless the caller also writes per_day=3, so every catalog entry states the count twice (uses=3, per_day=3) and a hand-written one that forgets it is never spent. Fix: derive per_day from the count (Step 6 of Notes/done/monster-abilities-cleanup-plan.md).

**History**
- 2026-12-07 main-session: found
- 2026-12-07 main-session: MonsterAbilities.py is now the engine/creatures/monster_abilities/ package (cleanup plan step 1); the code is in Attacks.py, Traits.py and Actions.py
- 2026-12-07 main-session: marked fixed; Cleanup plan step 6: derived_options (at_turn_start, uses_ability) aren't arguments, so replace() works them out again; LegendaryResistance and Rampage build their name from per_day itself. test_what_an_ability_works_out_is_worked_out_again_by_replace

### DI-153 · --difficulty crashes on an encounter with a basic stat block (no CR): yellow_capes_patrol
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/encounters/difficulty.py:267`
- **Effort:** small
- **Criticality:** high

python run_combat_simulator.py --scenario yellow_capes_patrol --difficulty raises ValueError from combatant_cr: the encounter's Yellow Cape Enforcers are Priest, a BasicCombatantData from combat/encounters/basic_stat_blocks.py, which has no cr. The ten basic stat blocks are 2014-style NPCs (Priest, Pirate, ...) without a challenge rating, so any encounter that uses one can't be rated. Fix: give the basic stat blocks their CR (the 2024 Monster Manual's for the NPCs that have one), or have the report say which combatant has no CR instead of a traceback.

**History**
- 2026-12-10 main session (loose Step 6): found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; print_difficulty names the stat blocks without a CR via parser.error instead of a traceback; basic stat blocks still have no CR
- 2026-12-22 main session (Claude Opus 5.5): Correction: the parser.error check was overwritten by the folder-plan session; its basic-stat-block change gives Priest a CR, and yellow_capes_patrol --difficulty now rates Low

### DI-154 · combat-ui-explore and run-apps screenshot crash: prepare_log no longer takes sheets=
- **Status:** fixed · 2026-12-10 · a815ed72
- **Area:** combat-simulator
- **Where:** `.claude/skills/combat-ui-explore/explore.py:186`, `.claude/skills/run-apps/screenshot.py:115`

74f57e06 (clean-code loose step 5, L16) dropped the unused sheets parameter from combat/fight/encounter_log.py prepare_log, but both skill scripts still pass sheets=sheets, so Session('time_loop_pr_square').__enter__ raises TypeError: prepare_log() got an unexpected keyword argument 'sheets' and no exploratory probe or combat screenshot can run. Fix: drop sheets=sheets from both calls (scripted edits skip .claude/, which is likely why they were missed).

**History**
- 2026-12-10 main session (Claude Opus 5.5): found
- 2026-12-10 main session (Claude Opus 5.5): marked in-progress; Fixing: the two skill scripts stop passing sheets=
- 2026-12-10 main session (Claude Opus 5.5): marked fixed in a815ed72; Both skill scripts stop passing sheets=; effects.py's party_spec, the same miss, reads config.party

### DI-155 · pyright errors in test_fight_damage_dealt: step.logger.texts on a Logger
- **Status:** fixed · 2026-12-11 · 003235ad
- **Area:** test-bughunter
- **Where:** `tests/combat/fight/test_damage_dealt.py:69`, `tests/combat/fight/test_damage_dealt.py:149`

Step.logger is typed Logger, which has no texts; the tests read step.logger.texts from a RecordingLogger. Fix: have _step return the RecordingLogger too (or a helper that asserts isinstance), as the instant-death test does at :104.

**History**
- 2026-12-10 main session (Claude Opus 5.5): found
- 2026-12-11 main session (Claude Opus 5.5): marked in-progress
- 2026-12-11 main session (Claude Opus 5.5): marked fixed; A typed _logged(step) helper asserts the RecordingLogger; tests/combat/fight/test_damage_dealt.py is pyright-clean.
- 2026-12-11 git-commit: marked fixed in 003235ad

### DI-157 · run-apps screenshot.py --summon crashes: it unpacks feature_summons' SummonSource records as tuples
- **Status:** fixed · 2026-12-13 · uncommitted
- **Area:** run-apps
- **Where:** `.claude/skills/run-apps/screenshot.py:174`

Since 32ed44fc (clean-code loose step 4a) feature_summons returns SummonSource(feature, spec) records, but find_summon still did 'for feature, spec in feature_summons(sheet)', so every 'screenshot.py combat --summon <label>' run raised TypeError: cannot unpack non-iterable SummonSource object. Fix: read source.feature and source.spec. Tests and pyright don't cover .claude/skills scripts, which is why it slipped.

**History**
- 2026-12-13 code-reviewer: found
- 2026-12-13 main-session: marked fixed; find_summon reads source.feature and source.spec; fixed in 'run-apps screenshot --summon reads SummonSource by field (DI-157)'

### DI-158 · effects.py draft crashes on an upcast Dice: draft_entry tests upcast[index] for truth
- **Status:** fixed · 2026-12-15 · uncommitted
- **Area:** spell-combat-effects
- **Where:** `.claude/skills/combat-effects/effects.py:254`

python .claude/skills/combat-effects/effects.py draft --level 1 --out <dir> raises TypeError: Dice('1d6') has no truth value (rules/dice.py __bool__), at 'if upcast and upcast[index]:'. eo._upcast_dice returns Dice (or None) per damage roll, and Dice refuses bool(). Same at HEAD 15bce80c; found while checking clean-code Tools step 7. Fix: 'if upcast and upcast[index] is not None:' (check what _upcast_dice gives for a roll that doesn't scale: None, or a zero Dice, then .is_zero).

**History**
- 2026-12-13 main-session: found
- 2026-12-14 code-reviewer: Also crashes for a cantrip, before the upcast check: 'draft --name "Ray of Frost"' raises AttributeError: 'Dice' object has no attribute 'split' at draft_entry's 'part["dice"].split()[0]' (effects.py:304 at 5409803c, 299 at 2bda19df). Same at both refs, so not the Picker clean-up's.
- 2026-12-15 main-session: A second crash, before the upcast one: 'draft --name "Color Spray"' raises KeyError: <Ability.CONSTITUTION> at draft_entry's _SHORT_ABILITY[text.ability] (effects.py:248): EffectText.ability is an Ability since 1ff54429, and _SHORT_ABILITY is keyed by short name. Fix: text.ability.value.
- 2026-12-15 main-session: marked in-progress
- 2026-12-15 main-session: marked fixed; draft_entry fixed: save_ability is text.ability.value; damage and Hit Point amounts go into the to_dict() data as text (str(Dice)), and an upcast or a gain's upcast is tested 'is not None'. 'draft --level N' runs for every level 0-9, and the level-1 draft file compiles (60 drafts).

### DI-160 · test_picker_rows' described-spells golden lacks the three spells 79287db7 added, so test_every_described_spell fails
- **Status:** fixed · 2026-12-17 · uncommitted
- **Area:** spell-combat-effects
- **Where:** `tests/snapshots/picker_rows/caster_described_spells.json`, `tests/combat/fight/picker/test_picker_rows.py`

At 79287db7 ('Add Bolster from Death, Chilling Fog and Conjure Vermin spells') tests/combat/fight/picker/test_picker_rows.py::test_every_described_spell fails: the picker now lists rows for the three new spells, and the golden has none. Regenerating it (UPDATE_SNAPSHOTS=1 python -m pytest tests/combat/fight/picker/test_picker_rows.py -k test_every_described_spell) only adds their rows (+117 lines, Bolster from Death's starts at 'All spells | Bolster from Death'); nothing else changes. Fix: whoever owns those spells reviews the new rows and commits the regenerated golden.

**History**
- 2026-12-15 main-session: found
- 2026-12-17 main session (Claude Opus 5.5): marked fixed; Stale: the golden already has the rows of Bolster from Death, Chilling Fog and Conjure Vermin; regenerating it on 2026-12-17 added only Bane and Blindness/Deafness (commit ec706ec9)

### DI-162 · PHB Human is always Medium; the 2024 Human chooses Medium or Small
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/species/human.py`, `content/species/human.py:9`
- **Effort:** small
- **Criticality:** medium

species.txt (Human Traits): 'Size: Medium (about 4-7 feet tall) or Small (about 2-4 feet tall), chosen when you select this species'. HumanSpeciesBuilder sets data.size = HumanFeatures.SIZE (MEDIUM) and takes no size choice, so a Small Human can't be built. Fix: a size: CreatureSize = MEDIUM parameter validated to Medium/Small, as HumanWarcraftSpeciesBuilder (content/species/human_warcraft.py) does. Also the comment above OriginFeats.ArathiHeritage ('there is no World of Warcraft Human species') is stale now that HumanWarcraft.py exists.

**History**
- 2026-12-15 character-engine-dev: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality medium
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; HumanSpeciesBuilder takes size (Medium/Small), shared HUMAN_SIZES with HumanWarcraft

### DI-163 · Non-Humanoid species never declare their creature type, so combat gates treat the player as a Humanoid (Forsaken Undead, Mechagnome Construct, Dracthyr Dragon, ...)
- **Status:** fixed · 2026-12-15 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/species/forsaken.py`, `content/species/gnome_warcraft.py`, `content/species/dracthyr.py`, `combat/fight/gates.py:37`

species.txt gives Forsaken 'Creature Type: Undead', Mechagnome 'Construct', Dracthyr 'Dragon' (also, untested: Warforged 'Construct', Changeling and Hexblood 'Fey'). The engine's way to say a creature type is Feature.creature_type (engine/features/feature.py:340), which combat/fight/gates.py creature_type_of reads before defaulting a player to Humanoid. No species feature sets it, so in combat Hold Person (2024: 'Choose a Humanoid') holds a Forsaken/Mechagnome/Dracthyr player and Turn Undead skips a Forsaken. Fix: set creature_type on one trait per species (e.g. a species-level trait) or give the species a creature type the gate reads. Strict xfail: tests/content/species/test_species.py::TestWarcraftCreatureType::test_non_humanoid_species_declare_their_type (asserts the character's features declare exactly that type).

**History**
- 2026-12-15 test-bughunter: found
- 2026-12-15 main-session: marked in-progress; Fixing all seven: the three Warcraft species plus Changeling and Hexblood (Fey), Warforged (Construct) and Kalashtar (Aberration, missing from the list above).
- 2026-12-15 main-session: marked fixed; creature_type set on Everlasting (Forsaken, Undead), Mechanical Nature (Mechagnome, Construct), Visage (Dracthyr, Dragon), Shape-Shifter (Changeling, Fey), Eerie Token (Hexblood, Fey), Dual Mind (Kalashtar, Aberration) and Construct Resilience (Warforged, Construct). The xfails pass now; tests for the four older species added.

### DI-164 · A Barbarian or Monk build with add_default_equipment=False has no Unarmed Strike
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** character-engine-dev
- **Where:** `building/starting_equipment.py:38`, `content/classes/barbarian/barbarian.py:225`
- **Effort:** small
- **Criticality:** medium

set_starting_equipment makes an Unarmed Strike only when the class's default_equipment doesn't list one, but the default one is kept only with add_default_equipment=True. Barbarian and Monk list Weapons.UnarmedStrike() in default_equipment, so with add_default_equipment=False the character has no Unarmed Strike at all: builds/examples/y2024_barbarian_berserker_rurik_bloodfang.py's weapons are [Maul] only, character.unarmed_strike_dc() is None, the sheet and the combat picker have no Unarmed Strike row, and features built on it (Punch and Grab, the Unarmed Strike's Grapple/Shove rows) give nothing. Every creature can make an Unarmed Strike (Rules Glossary). Fix: keep the default Unarmed Strike (or make one) whatever add_default_equipment says.

**History**
- 2026-12-15 feature-combat-effects: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality medium
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; The class's own Unarmed Strike is kept with add_default_equipment=False unless the build lists one; Barbarian goldens gain it

### DI-167 · A triggered row with reaction=True but no Reaction action never spends its owner's Reaction
- **Status:** fixed · 2026-12-17 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/ui/turn_panel_mixin.py (_use_trigger), combat/fight/picked.py:138`

CombatTrigger.reaction's docstring says the row is 'not offered once it's used, and spent as the row is', and TriggerRow.takes_reaction gates it (reaction_lack), but _use_trigger -> _apply_row spends only what option.action_cost says. A monster row has no action_cost unless its effect sets action_type, so a reaction=True row (Black Mending, Shield of Stonehill before 2026-12-17) was offered again at every attack roll in the same round. Workaround used: action_type=ActionType.REACTION on the effect (no content uses reaction=True now). Fix: spend the Reaction in _use_trigger when row.trigger.reaction and the option's action_cost isn't REACTION, or drop the field.

**History**
- 2026-12-17 main session (Claude Opus 5.5): found
- 2026-12-17 main session (Claude Opus 5.5): marked in-progress
- 2026-12-17 main session (Claude Opus 5.5): marked fixed; TriggerRow.reaction_unsaid (a reaction=True row whose action isn't a Reaction): TurnPanelMixin._use_trigger spends the Reaction once the row is applied, and _use_turn_prompt opens the dialog with cost=Reaction for it. Test: tests/combat/lasting_effects/test_death_burst_triggers.py::test_a_reaction_only_its_trigger_says_is_spent_as_its_used

### DI-168 · The trigger pop-up's Apply leaves out a row's damage for some targets (Divine Smite's Fiend or Undead 1d8)
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/fight/picked.py:107 (picked_effect)`
- **Effort:** medium
- **Criticality:** high

A triggered row whose CombatEffect has CombatDamage.when (Divine Smite's 1d8 Radiant more if the target is a Fiend or an Undead, Colossus Slayer-style riders on monster attacks) applied from the trigger pop-up's Apply goes through picked_effect, which builds the CustomEffect with no conditional_damage: the extra dice are silently dropped, and since R190 the row has no note about them either. The Use / Cast dialog asks per target (EffectOption.conditional, R190), so Edit works. Fix: in TriggerPrompt, a box under a firing for each ConditionalRoll (unticked), passed through TriggerChoice and picked_effect into CustomEffect.conditional_damage with form.roll_conditional.

**History**
- 2026-12-17 claude: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked in-progress; started
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; The trigger pop-up has an unchecked box per conditional part under a firing (triggerConditional); TriggerChoice.conditional carries the ticked indexes through _use_trigger and _apply_row to picked_effect(ticked=, target=), which rolls them for that target alone (twice over on a Critical Hit; an attack row's crit dice too). A firing aimed at other creatures (TriggerAim) gets no boxes: Edit still asks per target. Tests: tests/combat/fight/test_picked.py, tests/combat/ui/test_trigger_prompt.py.

### DI-169 · Combat UI structure ratchets fail at HEAD: use_cast/dialog.py, CombatWindowState methods, inline styles
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** combat-simulator
- **Where:** `tests/codebase/test_combat_ui_structure.py:173`
- **Effort:** medium
- **Criticality:** high

At 9872e73f three ratchet tests in tests/codebase/test_combat_ui_structure.py fail with no working-tree changes under combat/: test_long_files_do_not_grow (combat/ui/use_cast/dialog.py is 2041 lines, limit 1908), test_window_state_stubs_do_not_grow (CombatWindowState has 208 methods, limit 207), test_inline_styles_do_not_grow (24 setStyleSheet calls outside styles.py, limit 23). Recent combat UI commits grew them without moving the new code out or lowering the ratchet. Found while running the full suite for Notes/done/test-layout-plan.md Step 1.

**History**
- 2026-12-19 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked in-progress; started
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; use_cast/dialog.py's text helpers moved to use_cast/texts.py (ratchet 1908 -> 1852); _remove_all_conditions_from moved to CardsMixin, its only caller, so its CombatWindowState stub is gone (207); the Remove condition submenu's own setStyleSheet(QSS) dropped, it inherits its parent menu's (checked offscreen; 23)

### DI-171 · Two Swashbucklers share the module name rogue_swashbuckler (2014 and 2024), so the creator's name map resolves rogue_swashbuckler to the 2024 one only
- **Status:** fixed · 2026-12-21 · uncommitted
- **Area:** character-creator-gui
- **Where:** `content/classes/rogue/subclasses_2014/rogue_swashbuckler.py (Step 6d: content/classes/rogue/subclasses_2014/rogue_swashbuckler.py); character_creator/registry.py name_to_import`

Both editions of the Swashbuckler exist, with the same module name. Registry.name_to_import keys modules by bare name with setdefault, so an expression naming the module resolves to whichever is walked first (the 2024 one). Before Step 6d the same was true of their rogue_swashbuckler_features modules. A creator-generated 2014 Swashbuckler build whose level params name one of its feature classes would import the 2024 module. Also check the house rule: a 2014 subclass is not added when a 2024 reprint exists; if the 2024 Swashbuckler is that reprint, the 2014 one (and builds/examples/y2014_rogue_swashbuckler_cosimo_duelaire.py) goes; if both stay, give the 2014 module a distinct name.

**History**
- 2026-12-20 main-session: found
- 2026-12-21 main-session: marked fixed; The 2014 Swashbuckler went (741fcb36); explicit-over-implicit Step 6: name_to_import() is built from the catalogs and raises when two objects want one name (one known clash left, DI-177).

### DI-173 · A Christmas Guest party has no combat goldens: 10 picker-row and combatant snapshot tests fail
- **Status:** fixed · 2026-12-22 · e5db81c6
- **Area:** combat-simulator
- **Where:** `tests/combat/fight/picker/test_picker_rows.py`, `tests/combat/fight/test_combatant_snapshots.py`
- **Effort:** small
- **Criticality:** high

Commit 0bc5b84e added campaigns/a_christmas_guest (five template characters: Erik, Astrid, Linnea, Saga, Olle) without golden files. test_a_party_members_rows[a_christmas_guest-*] fails with "No golden 'a_christmas_guest/<Builder>'" and test_combatant_unchanged[Y2024_*] fails for the same five. This was already so before the folder-structure plan started (its first commit, e9a07daf, comes right after 0bc5b84e). Fix: run the two test files with UPDATE_SNAPSHOTS=1, read the new rows and combatants, and commit them.

**History**
- 2026-12-20 main session (Opus 5.5): found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked fixed in e5db81c6; Goldens committed with the PC 1-5 party; both test files pass (180 passed)

### DI-174 · The Character Creator silently doesn't offer the 2024 Swashbuckler: its module has no RogueSwashbucklerCustomStarterClassArgs, so discovery skips it
- **Status:** fixed · 2026-12-21 · uncommitted
- **Area:** character-creator-gui
- **Where:** `content/classes/rogue/subclasses/rogue_swashbuckler.py`, `character_creator/registry.py:442`

registry.subclasses() keeps only subclass modules that define exactly one *CustomStarterClassArgs class extending a class's args class. rogue_swashbuckler.py (2024) defines level classes RogueSwashbucklerLevel3/9/13/17 but no args class, so the Creator's subclass list for Rogue lacks it with no warning (found 2026-12-20: 140 subclass modules, 136 offered; the other three are the Psion subclasses, whose class has no class module yet). Fix: add RogueSwashbucklerCustomStarterClassArgs like the other Rogue subclasses. Notes/active/explicit-over-implicit-plan.md Step 5's completeness test would catch this kind of drop. See also DI-171.

**History**
- 2026-12-20 main-session: found
- 2026-12-21 main-session: Diagnosis corrected (explicit-over-implicit Step 5): the 2024 module has defined RogueSwashbucklerCustomStarterClassArgs since 163c5e52. The cause is a name clash: subclasses_2014/rogue_swashbuckler.py defines a class with the same name, the registry keys subclasses by args-class name, and the 2014 module (later in path order) overwrites the 2024 one under key RogueSwashbuckler. Both modules now have their own SUBCLASS entry. The fix (rename the 2014 args class, key the registry by entry in Step 6, or drop the 2014 reprint per CLAUDE.md) is open.
- 2026-12-21 main-session: marked fixed; Fixed by removing the 2014 Swashbuckler (user decision, CLAUDE.md's reprint rule). What it really was: subclasses_2014/rogue_swashbuckler.py defined an args class with the 2024 one's name, RogueSwashbucklerCustomStarterClassArgs; the registry keys subclasses by that name, so the 2014 module overwrote the 2024 one under RogueSwashbuckler. Cosimo Duelaire's example now uses the 2024 subclass (y2024_rogue_swashbuckler_cosimo_duelaire), stats unchanged.

### DI-176 · Character Creator's weapon, armor, item and tool pickers offer nothing to pick (only «code»)
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** character-creator-gui
- **Where:** `character_creator/registry.py`, `character_creator/ui.py`
- **Effort:** medium
- **Criticality:** high

The equipment tab's Weapons/Armor lists (AbstractWeapon, AbstractArmor), the items list (Item) and the tool proficiency pickers (ToolProficiency, also gnome_warcraft's tools: list[ToolProficiency]) offer no real choices: the old concrete_subclasses() looked for subclasses in the base's own module, and these bases moved to engine/ while the choices are in content/items/ and content/tool_proficiencies.py. Item and ToolProficiency offer only the base class itself; the armor and weapon pickers offer only «code». Step 4 kept that behavior in CHOICES. Fix: give content/items/armor, weapons, gear and content/tool_proficiencies.py explicit lists (as ORIGIN_FEATS) and point their CHOICES entries at them.

**History**
- 2026-12-21 main session (explicit-over-implicit Step 4): found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked in-progress
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; Explicit ARMOR/WEAPONS/GEAR tuples in content/items packages and TOOL_PROFICIENCIES in content/tool_proficiencies.py; CHOICES points at them; registry.CHOICE_MODULES names the module a picker writes (gear.Rope(), not item.Rope()) and keeps these choices out of the bare-name index (gear and tools share names). Tests not yet run.

### DI-177 · The Creator imports the Cleric's PotentSpellcastingChoice into Druid builds: two different enums share the name
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** character-creator-gui
- **Where:** `content/classes/cleric/cleric.py`, `content/classes/druid/druid.py`, `character_creator/registry.py`
- **Effort:** medium
- **Criticality:** high

name_to_import() maps a name to one import. content.classes.cleric.cleric and content.classes.druid.druid each define their own PotentSpellcastingChoice enum; the index keeps the first (the Cleric's), so a Druid build the Creator writes or rewrites imports the Cleric's enum for DruidLevel7's parameter. Registry._KNOWN_NAME_CLASHES lists it so the index keeps the old behaviour instead of raising (explicit-over-implicit Step 6). Fix: one shared enum, or rename one (DruidPotentSpellcastingChoice), then drop it from _KNOWN_NAME_CLASHES.

**History**
- 2026-12-21 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort medium; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked in-progress
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; Renamed the Cleric's enum to ClericPotentSpellcastingChoice; removed _KNOWN_NAME_CLASHES, so any name clash now raises

### DI-179 · Printable Items page labels the running gold total 'Starting Gold' and lists the deltas again
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** sheets
- **Where:** `sheets/character_sheet_writers.py:1050`
- **Effort:** small
- **Criticality:** medium

_write_wallet_and_carrying prints character.current_gold under the label 'Starting Gold', but Inventory.current_gold is starting gold plus every entry's gold minus every purchase. The page then lists each entry's gold delta again below it, so the deltas read as if still to be applied. Fix: print inventory.starting_gold as Starting Gold, or label current_gold as the current total and drop the delta lines.

**History**
- 2026-12-21 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality medium
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; Items page shows inventory.starting_gold as Starting Gold, then the deltas

### DI-180 · Interactive sheet's Features tab drops features whose action_type is NO_ACTION
- **Status:** fixed · 2026-12-21 · ad4d63a3
- **Area:** sheets
- **Where:** `sheets/interactive_sheet_writer.py:1147`

_write_features_tab groups by _ACTION_GROUPS (Action, Bonus Action, Reaction), then 'Other'/'Passive' only for action_type None. A feature with ActionType.NO_ACTION falls in no group and isn't listed: Action Surge, Lucky (both now NO_ACTION for the No Action trigger) and Worgen's NO_ACTION trait. Fix: group by Feature.trigger (FeatureTrigger, engine/features/feature.py) instead, one group per trigger plus 'Other' for None.

**History**
- 2026-12-21 main-session: found
- 2026-12-21 main-session: marked fixed in ad4d63a3; Features tab groups and chips come from Feature.trigger

### DI-181 · Danger Sense (trigger PASSIVE) is missing from the combat picker's Features list
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** combat-simulator
- **Where:** `content/classes/barbarian/barbarian_features.py`, `combat/fight/picker/effect_options.py`, `tests/combat/ui/test_effect_options.py:295`
- **Effort:** small
- **Criticality:** high

DangerSenseText now has trigger=FeatureTrigger.PASSIVE, and effect_options() leaves it out of a Barbarian's FEATURES options, so test_rage_and_danger_sense_have_no_save fails with StopIteration (Ymira's options: Rage, Frenzy, Reckless Attack, Primal Knowledge, Darkvision, Adrenaline Rush: Dash, Relentless Endurance). Decide whether passive features with a combat badge/modifier belong in the picker; fix the filter or the test.

**History**
- 2026-12-22 main-session: found
- 2026-12-22 main session (Claude Opus 5.5): effort small; criticality high
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; Passive features get no picker row by design (feature_rows.py:119); the test now checks Danger Sense isn't offered

### DI-182 · Layering tests fail at HEAD: engine/ledger/weapon_bonuses.py imports engine.character.class_levels and uses a TYPE_CHECKING block
- **Status:** fixed · 2026-12-22 · uncommitted
- **Area:** character-engine-dev
- **Where:** `engine/ledger/weapon_bonuses.py:1-8`
- **Effort:** small
- **Criticality:** medium

Since 1fca676e (Monk and Dance Bard weapon dice) tests/codebase/test_layering.py fails twice: test_ledger_parts_record_facts_only (ledger parts may import only rules, engine.records, engine.character.view, engine.ledger.bonuses; weapon_bonuses.py now imports ClassLevels from engine.character.class_levels) and test_no_type_checking_blocks (new 'if TYPE_CHECKING: from engine.character.view import CharacterView'). Fix: import CharacterView at module level (check for a cycle) and type damage_roll as Callable[[CharacterView], ...] or move ClassLevels where the ledger may import it.

**History**
- 2026-12-22 main session (Claude Opus 5.5): found
- 2026-12-22 main session (Claude Opus 5.5): marked in-progress; started
- 2026-12-22 main session (Claude Opus 5.5): marked fixed; WeaponDamageDie.damage_roll now takes the CharacterView (the ledger's Formula pattern), imported at module level: no ClassLevels import, no TYPE_CHECKING block. Also fixed the Tavern Brawler tests 1fca676e left stale (Martial Arts now applies, so a Monk's strike is the Martial Arts die + Dex).

### DI-185 · Summon Celestial: the repo's text gives the Celestial Spirit AC 11 + the spell's level for both kinds; check the Defender's +2 against the 2024 PHB
- **Status:** fixed · 2026-12-23 · uncommitted
- **Area:** spells
- **Where:** `content/spells/spell_classes/level5.py`, `content/spells/spell_summons.py`
- **Effort:** small
- **Criticality:** medium

SummonCelestial's text, the CR 0 catalog and monsters_raw.json all say AC 11 (+ the spell's level). The 2024 PHB's Celestial Spirit is remembered as 'AC 11 + the spell's level + 2 (Defender only)', a parenthetical the scraper may have dropped (it dropped Animated Object's Large/Huge HP the same way). _celestial_spirit follows the repo's text; if the book has the +2, fix the spell text and add it there.

**History**
- 2026-12-23 combat-simulator (Claude Opus 5.5): found
- 2026-12-23 main session (Claude Opus 5.5): marked fixed; 2024 Summon Celestial: AC 11 + the spell's level + 2 (Defender only). Defender at slot 6 now AC 19.

### DI-186 · Animate Objects: the repo's spell text lacks the Large and Huge Animated Object Hit Points
- **Status:** fixed · 2026-12-23 · uncommitted
- **Area:** spells
- **Where:** `content/spells/spell_classes/level5.py`, `content/spells/spell_summons.py`
- **Effort:** small
- **Criticality:** low

The scraped Animated Object stat block keeps only 'HP 10 (Medium or smaller)' (its improved_description says the Large and Huge values aren't included). _OBJECT_SIZES in spell_summons.py uses the 2024 PHB's 20 (Large) and 40 (Huge), noted in a comment. Check them against the book and add them to the spell's text.

**History**
- 2026-12-23 combat-simulator (Claude Opus 5.5): found
- 2026-12-23 main session (Claude Opus 5.5): marked fixed; Checked: 2024 Animate Objects gives HP 20 (Large) and 40 (Huge); the code's numbers are right.

### DI-188 · Restored monster Spellcasting lists have no casts= field, so test_every_abilitys_fields_say_what_its_text_says fails on main
- **Status:** fixed · 2026-12-23 · uncommitted
- **Area:** monster-ability-converter
- **Where:** `content/monsters/cr_0/monsters.py`, `tests/content/monsters/test_ability_text.py`
- **Effort:** medium
- **Criticality:** medium

DI-035 (bff7c4a8) put the spell lists back into ~109 Spellcasting descriptions in 23 cr_*/monsters.py as text only. read_costs/read_casts now read casts from that text, but the entries still have casts=(), so the parity test fails for every one (Giant Owl, Pixie, Lich, ...). The picker's Spellcasting row also offers no spells. Fix: add the casts= tuple generate_monsters.py would write (tools/monsters/monster_enum_format.py format_ability_list, read_ability_fields) to each entry, as string edits, since regenerating is blocked by DI-156. Check: the parity test passes.

**History**
- 2026-12-23 main session (Claude Opus 5.5): found
- 2026-12-23 main session (Claude Opus 5.5): marked in-progress
- 2026-12-23 main session (Claude Opus 5.5): marked fixed; Fixed in d8829799: casts= added to every catalog Spellcasting entry whose text lists spells; the list reader matches At Will / N/day each in any case. Shapechange-style parentheticals: DI-189.

### DI-199 · A Christmas Guest builds pc2-pc5 end with negative gold (cleric -98, ranger -880, rogue -29, warlock -103)
- **Status:** fixed · 2026-12-24 · uncommitted
- **Area:** equipment-inventory
- **Where:** `builds/characters/y2024_ranger_hunter_pc4.py`, `builds/characters/y2024_cleric_life_pc2.py`
- **Effort:** small
- **Criticality:** medium

character.current_gold is negative after their gear (likely priced purchases beyond starting gold, or gear meant as free). The interactive sheet's Gold counter starts at 0 for them. Fix: add the gear as free/starting equipment or give the gold.

**History**
- 2026-12-23 main-session: found
- 2026-12-24 main-session: marked fixed; Party items moved to a free 'Grabbed from home' gear entry; full class starting gold

### DI-203 · A headless fight never rolls a player's Concentration save: the core only owes it on the card
- **Status:** fixed · 2026-12-25 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/fight/concentration_saves.py:18`
- **Effort:** small
- **Criticality:** medium

ask_concentration_save rolls only for a monster (monsters_roll and not _is_player); a player's DC goes to concentration_checks for the table. The headless simulator has no table, so a concentrating player who takes damage keeps Concentration for the whole fight. Fix: a DamageSettings field (players roll here) or a core roll_owed_concentration the simulator calls; until then the runner should count owed checks as not simulated.

**History**
- 2026-12-25 combat-simulator: found
- 2026-12-25 main-session: marked in-progress; players_roll_concentration setting, on in the simulator
- 2026-12-25 main-session: marked fixed; players_roll_concentration, on in the simulator's SETTINGS

### DI-207 · Invocation text: inject_newline glues a subheading onto the end of the sentence before it
- **Status:** fixed · 2026-12-25 · uncommitted
- **Area:** character-engine-dev
- **Where:** `content/classes/warlock/invocations/invocation_factory.py:9`

inject_newline turns ' . ' into a line break, but the subheading (e.g. 'Your Save DC', 'Quick Attack', 'Spellcasting Focus') stays on the previous line: Investment of the Chain Master renders '...instead. Your Save DC:' and Gift of the Protectors/Book of Shadows similar. Both sheets show invocation text split on these newlines, so the headings read as part of the previous paragraph. Fix: split before the heading (the text after the last '. ' preceding ' . ') so it starts its own line, and check every invocation's description.

**History**
- 2026-12-25 main-session: found
- 2026-12-25 main-session: marked in-progress
- 2026-12-25 main-session: marked fixed; inject_newline rewritten: every named paragraph gets its own line; a ' . ' after more than 6 words is a full stop after a link; ' ,' link spaces dropped. Tests in tests/content/classes/warlock/invocations/test_invocations.py

### DI-214 · A potion's picker row spends nothing (counts_uses False): drinking it never uses it up
- **Status:** fixed · 2026-12-29 · uncommitted
- **Area:** combat-simulator
- **Where:** `combat/fight/picker`
- **Effort:** medium
- **Criticality:** medium

Potion of Speed, of Invisibility and of Resistance rows (Bonus Action, targets_self) have counts_uses False and no counted uses, so the core lets them be used again and again; the window leaves taking the potion out of the inventory to the GM. A simulated fight with no GM can't count them. Fix: count a carried potion as the row's uses (how many the inventory holds), spent by using it.

**History**
- 2026-12-26 main-session: found
- 2026-12-28 main-session: criticality medium; Worse than first written: Potion of Invisibility ends when its drinker attacks, so a simulated Kivi drinks it again on later turns (8 drinks in a 16-turn probe); the simulator's Bonus Action rule takes it, since it spends nothing counted. Batches with a potion carrier are inflated until it's counted.
- 2026-12-29 Claude (simulator R32): marked fixed; A fight counts the consumables used up in it (items_used), of those the sheet carries; the sheet stays the record between fights (Decision 24, changed by the user)

### DI-215 · The fight core lets a creature expend two spell slots on one turn (a Bonus Action spell, then an Action spell)
- **Status:** fixed · 2026-12-30 · 46bb940b
- **Area:** combat-simulator
- **Where:** `combat/fight/resources.py`
- **Effort:** medium
- **Criticality:** low

2024 Player's Handbook, Casting Spells: 'One Spell with a Spell Slot per Turn: On a turn, you can expend only one spell slot to cast a spell.' Nothing in combat/fight checks it: effect_lacks (resources.py) checks the action and the slot level only. Now that the simulator casts a Bonus Action spell (Divine Favor, Armor of Agathys) before its Action, a caster whose best Action is a levelled spell casts both on one turn. Fix: count the slots expended this turn (beside action_uses, reset as the turn starts) and add a lack for a second, which the window would ask about and the simulator would refuse (OUT_OF_POLICY).

**History**
- 2026-12-28 main-session: found
- 2026-12-30 main-session: marked fixed; Counted per turn (anyone's), not beside action_uses: slot_spent_this_turn, set in paying.py, cleared for everyone as each turn starts, asked about by effect_lacks
- 2026-12-30 main-session: marked fixed in 46bb940b

## Won't fix

### DI-015 · UPDATE_SNAPSHOTS=1 under xdist corrupts shared golden JSON files
- **Status:** wontfix
- **Area:** tests
- **Where:** `tests/_combat_ui.py:check_golden`

run_tests.sh runs pytest with xdist workers; with UPDATE_SNAPSHOTS=1 each worker does load/modify/save on the same golden file (e.g. tests/snapshots/combat_ui_cards.json), so the writes race and leave truncated/garbled JSON (seen while fixing DI-009). Workaround: add -n0. Possible fix: lock the file in save(), or have run_tests.sh force -n0 when UPDATE_SNAPSHOTS is set.

**History**
- 2026-10-28 claude-main: found
- 2026-10-28 claude-main: marked wontfix; Duplicate of DI-010

### DI-032 · Player link server doesn't check the Host header (DNS rebinding)
- **Status:** wontfix
- **Area:** combat-simulator
- **Where:** `combat/ui/player_server.py:93`

A malicious website opened by someone on the same Wi-Fi could rebind its domain to the PC's address and read /state from their browser while the link runs. It would get only what the page already shows, and the server takes no input, so this adds nothing beyond the plan's accepted 'no login' decision. A Host check would also reject hostnames such as a Tailscale MagicDNS name. Revisit if /state ever carries anything private or the server starts accepting input.

**History**
- 2026-11-01 main-session: found

### DI-061 · Homebrew Mira, Princess of the Loop has 6 MonsterAbility entries; the house rule is at most 4
- **Status:** wontfix
- **Area:** monster-balancer
- **Where:** `content/monsters/cr_5/monsters_homebrew.py:MiraPrincessOfTheLoop`

check_monster.py 'Mira, Princess of the Loop': score 0.55 OK, implied CR 5.15 OK, but 'abilities 6/4 FAIL house rule is at most 4 (1 trait)'. Present since the monster was added (c1a7b8aa); not caused by the combat-effects refactor (2026-11-08), which only changed Rewind's temp_hp to CombatHitPoints('10'). Fix: merge or drop abilities to 4 and rebalance to 0.4-0.6, or record an explicit exception if the campaign needs all six.

**History**
- 2026-11-08 main-session: found
- 2026-11-21 main session (Claude Opus 5.5): marked wontfix; The user, 2026-11-21: Mira keeps her 6 abilities; this one should not be fixed

### DI-073 · Combat UI: a non-concentration spell cast with Cast Spell keeps its badge after its duration runs out (Divine Favor, Mage Armor)
- **Status:** wontfix
- **Area:** combat-simulator
- **Where:** `combat/ui/spells_mixin.py:580 (_apply_cast_spell: applied is filled only for concentration spells)`

Cast Spell starts a timer on the caster's active_spells for any spell with a duration, but its applied rows (what _end_spell_effects takes off) are only filled for concentration spells. So when a 1-minute Divine Favor expires the log says it expires, yet the Divine Favor badge (and since step 3.4 its ExtraDamageOnHit) stays on the caster until taken off by hand. Reproduced 2026-11-10: Pirate casts Divine Favor, 12 rounds pass, active_spells is empty and conditions still holds Divine Favor. The Custom Effect dialog's pick of the same spell gives the badge its own timer, which does end it. Fix idea: record applied rows for non-concentration spells too (without linking concentration), or give their badges a duration_entry as the dialog does.

**History**
- 2026-11-10 combat-simulator: found
- 2026-12-10 main session (Claude Opus 5.5): Rechecked 2026-12-10: likely outdated. Cast Spell (_apply_cast_spell, spells_mixin.py:211) has no window path any more; its docstring says only tests call it, kept until step 5.4's Use / Cast slice (plan R43). The Use / Cast dialog, the only way to cast now, gives the badge its own timer. Close or won't-fix is the user's call.
- 2026-12-10 main session (Claude Opus 5.5): marked wontfix; User, 2026-12-10, asked whether to won't-fix it since Cast Spell is test-only and going away: 'Start fixing and tagging issues appropriately'. The Use / Cast dialog, the only cast path, times the badge.

### DI-129 · Combat UI: Turn Undead's own badge is counted in conditions_received (3, not 2); test_linked_badges fails on main
- **Status:** wontfix
- **Area:** combat-simulator
- **Where:** `tests/combat/fight/test_linked_badges.py:234`

test_turn_undead_gives_its_badge_with_the_features_card fails on HEAD d518718a (checked with the 9.10 work stashed): tiger['stats']['conditions_received'] is 3 after Turn Undead lands, Frightened + Incapacitated + the 'Turn Undead' badge. R126 / DI-094 say a source's own badge (counted=False) isn't counted. Likely the badge added by R177's EndsWhen(TAKES_DAMAGE) CombatCondition('Turn Undead', modifiers=...) is now an effect condition rather than the pick badge, so it's counted. Decide which is right and fix the count or the test.

**History**
- 2026-11-29 main-session: found
- 2026-11-29 main-session: marked wontfix; Duplicate of DI-127 (same failure), logged before searching by name; track it there

## Moved

### DI-072 · combat_effects/combat_effect.py's _is_rules_condition duplicates combat/lasting_effects/modifiers.py's rules_condition (a rules condition's name, or one under a longer name)
- **Status:** moved · 2026-12-05 · CS-001

A code smell, not a bug: moved to CS-001 in [code-smells.md](code-smells.md) with its text and history.

**History**
- 2026-12-05 main session (Claude Opus 5.5): moved to CS-001

### DI-133 · Design smell: Feature hooks get None where a CharacterView is declared
- **Status:** moved · 2026-12-05 · CS-002

A code smell, not a bug: moved to CS-002 in [code-smells.md](code-smells.md) with its text and history.

**History**
- 2026-12-05 main session (Claude Opus 5.5): moved to CS-002

### DI-135 · Design smell: feat spell choices typed str instead of the spell enums they allow
- **Status:** moved · 2026-12-05 · CS-003

A code smell, not a bug: moved to CS-003 in [code-smells.md](code-smells.md) with its text and history.

**History**
- 2026-12-05 main session (Claude Opus 5.5): moved to CS-003
