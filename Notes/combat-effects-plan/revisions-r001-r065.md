# Revisions R1-R65 (phases 1-5 and spells as classes)

Part of the [combat effects plan](README.md).

Better solutions found while building, numbered R1 onwards across four files: [R1-R65](revisions-r001-r065.md), [R66-R124](revisions-r066-r124.md), [R125-R183](revisions-r125-r183.md), [R184 onwards](revisions-r184-on.md). New revisions go at the end of the last one.

- **R1. `CombatEffect` stays in `combat_effects/combat_effect.py`**, not a new
  `model/content/Combat/` package with a shim.
- **R2. No `Amount` wrapper:** scaling fields on `CombatDamage`, and
  `CombatHitPoints` for healing and temp HP.
- **R3. Badges are explicit** (principle 10); a row doesn't repeat a badge
  named like itself in its summary.
- **R4. The text reading stays its own path** (`EffectText`), the shrinking
  legacy fallback.
- **R5. No `sources.py` / `resolve.py` yet:** `_described_option` with the
  source's defaults is the resolve step.
- **R6. A use that casts a spell takes the feature's action first** (Wild
  Companion).
- **R7. `spell=` keeps its name** (no rename to `casts=`).
- **R8. `[]` entries carry no notes** (Fog Cloud's was dropped).
- **R9. No second amount box, and still one of damage / healing / temp HP per
  effect.** Looking for real cases: damage and healing *to the same targets*
  from independent dice almost never happens. What happens is damage to the
  targets plus Hit Points *to the caster* worked out from it (Vampiric Touch's
  half the damage, Life Transference). That needs "to the caster, from the
  damage dealt", a Phase 3 trigger, not a second box. The one-amount rule
  stays in the model, which is true to the rules for every effect described.
- **R10. Extensions list their own uses under their parent.** Radiance of the
  Dawn is granted as an extension of Channel Divinity, and extensions never
  reached the picker. The alternatives were Channel Divinity checking for its
  subclass (the backward reach the hook removed) or a hook that adds rows.
  Treating an extension's `combat_effects()` as more uses of its parent fits
  the existing `extends=` model, and the hook stays for "changes the parent"
  (Combat Inspiration).
- **R11. Golden picker rows: one file per test, keyed by category and name.**
  The tests run in parallel, so one shared golden file was corrupted by
  concurrent rewrites; index-based keys made every insertion look like a
  rewrite of every later row.
- **R12. Several conditions in the dialog are one text, joined by " + ".**
  The plan left the UI open. A list widget would be more code and more clicks;
  the text is visible, editable and matches how the GM already types custom
  conditions. `CustomEffect.conditions` splits it.
- **R13. One repeat save per effect, not per condition.** Tasha's ends on one
  successful save; two entries would have rolled two saves. The entry keeps
  `condition` (the first) for older readers and adds `also`.
- **R14. A replacement isn't a `when`.** Toll the Dead's d12s *replace* its
  d8s for a hurt target, so it's a second row ("Toll the Dead (hurt target)"),
  not conditional extra damage. `when` is only for damage added on top.
- **R15. Spell rows count their cast through `counts_uses`, like features.**
  It was only meaningful for features; now every spell row sets it, and a
  later step of one casting (`spends_use=False`) clears it.
- **R16. A spell class holds its rules in one `SpellRules` record, not ten
  overridden properties.** Features take their metadata as constructor
  keywords, but a spell's constructor already belongs to its grant (casting
  ability, ruling). A class-level record keeps the two apart, reads like the
  JSON it came from, and lets the converter write it in one call.
- **R17. Spell classes live in one module per level, not one file per spell.**
  900 files would bury the folder, and features are grouped by class too.
  The converter appends to a module safely (it parses it, keeps hand-written
  classes and imports, and rebuilds only the import block and `SPELLS`).
- **R18. Rules tests follow the spell, not the file.** The improved-description
  and combat-effects rules tests were parametrized over the JSON entries, so
  converting 57 spells silently dropped ~460 test cases. They now run over
  every spell that has one, class or JSON; only the tests about the files
  themselves stay on JSON entries.
- **R19. Enums where the values are a fixed set, text where they aren't.**
  School, classes, components, usage tags and rules conditions are closed
  sets that code filters and checks on, so a typo should fail when the class
  is imported, not show up as a missing chip. Casting time, range and
  duration are not: the sources word them differently ("Action" / "1
  action"), attach triggers and notes ("Reaction, which you take when..."),
  and `casting_time_type`, `range_feet` and `duration_seconds` already read
  what code needs from them; a structured form would have to reproduce every
  wording to keep the cards unchanged. Source names are a closed set in
  principle but the data has duplicate spellings (Q14). The converter
  refuses a record that doesn't fit rather than normalizing it: changing a
  card's text is a decision for a person, and the parity check would have to
  allow it. *Casting time, range, components and duration: superseded by
  R20.*
- **R20. The card's top lines are dataclasses after all, written in the 2024
  wording.** R19 overrated the variety: a ~30-line grammar per line reads
  every record of all three sources (two exceptions in a first try, both
  covered now: Plant Growth's labelled alternatives become `note`s, and
  Shield's cut-off trigger, DI-064, is still a trigger). One parser replaces
  `Spell`'s regexes and the converter's components regex, a class can't hold
  a malformed line, and code gets what the text only implied (a trigger, an
  area, alternatives, "until dispelled"). The card text is built from the
  fields, not stored beside them, so a class can't say two things; the
  price is that a class writes the 2024 wording ("1 action" -> "Action",
  "60ft" -> "60 feet"), which suits the 2024 engine. A JSON spell keeps its
  record's wording. The converter now compares these lines by meaning, and
  converts the components slips of DI-062 (only a record with no components
  stays JSON). Material cost and consumption are not fields yet: nothing
  reads them; `Components.material` is the place to parse them from.
- **R21. A combat effect's `roll` and `until` are enums too** (2026-11-09):
  `EffectRoll` (SAVE, ATTACK, NONE) and `until=(TurnEdge, TurnOf)`, in
  `combat_effects/combat_effect.py`. They are `StrEnum`s, so the JSON, old logs
  and every `== "save"` / `("end", "target")` comparison are unchanged; text
  is still accepted and kept as the member. Left as they were, on purpose:
  dice stay text ("2d8", "1d4 + 1": not a closed set, and already checked by
  a pattern when built), as do `when`, `noun`, `notes` and `spell`.
  `damage_type`, `save_ability`, `action_type` and condition names already
  were enums.
- **R22. Describing a spell is one scripted step that writes its class**
  (S.3, 2026-11-09). The plan said "convert, then edit `combat_effects()`";
  done by hand that is two steps, the second an unchecked edit in a
  2,000-line module. Instead the draft is a Python module
  (`EFFECTS = {"Fireball": [CombatEffect(...)]}`, with enums and the checks
  as comments), so the reviewer already works in the class's own language,
  and `add` does the rest: the rubric checks, then the converter writes the
  class with those effects (or replaces / adds the method on a class that
  exists, by its AST span, then refreshes the module's imports), Black, a
  fresh import and a parity check, and every file put back on a problem.
  So describing a spell also converts it, moving its improved description
  and tags into the class: Q11's "as they're described" happens on its own.
  A draft the model refuses (a damage type to choose, no choices yet) stays
  a dict so `add` refuses it. The spells that can't be classes (DI-062,
  DI-063) still get JSON entries from `add`, so the JSON reader stays until
  Q15 is decided.
- **R23. The stamp names its source file, and drift comes with a report**
  (S.5). Q12 suggested `rules_from = "sha1:..."`. The stamp is a small
  dataclass instead, `RecordStamp("spells_dnd2024.json", "<16 hex>")`, of
  the record as the scraped file has it (no companions, keys sorted): a new
  2024 record winning over the 2014 one a class came from is drift too, and
  the hash alone couldn't say which file to look in. A hash says only *that*
  something changed, so `--drift` also compares the class's rules with the
  new record by meaning (the converter's own `differences`, companions
  left out) and prints what to merge; a re-scrape that only reformats
  still shows up, as "the rules still agree", and `--accept` clears it.
  A class without a record (homebrew) has no stamp and is never drift; one
  with a record and no stamp is.

- **R24. Converting a level also means the tools stop sending that level to
  JSON** (S.4). `tag_report.py` (the usage-tags skill) read only the JSON
  files, so it called every class spell untagged and `set-spell` would have
  written a JSON entry that `test_spell_classes` rejects: wrong since S.2,
  unnoticed while only 58 spells were classes. It now reads `SPELL_CLASSES`
  (a class wins over its record, a class-only spell is listed), reports the
  `SpellRules` line, and `set-spell` refuses a class spell with that line.
  The `spell-improved-descriptions` agent's work list names the class to
  edit instead of failing on `_data`. The JSON paths stay for the spells
  not converted yet.

- **R25. A school's note is a field; a ritual the record says only
  elsewhere is the casting time's** (S.4, Q15, DI-065). `SpellRules.school_note`
  holds Wildemount's "Dunamancy" / "Dunamancy:Graviturgy" and `ClassSpell.school`
  shows it in brackets, so the card is unchanged. A class "Wizard
  (Dunamancy)" is the Wizard class, and its note is the school's when the school
  has none (Sapping Sting, whose card now says "Necromancy (Dunamancy)"). The
  converter's parity check compares the school, the classes without notes and
  the set of note parts, not the text. Q15 suggested reading the class note "as
  Wizard plus that note": a separate class note would only have repeated the
  school's in every record. Converting the 2014 records also showed DI-065 was
  about to be baked into classes: the converter dropped `"ritual": true`.
  `DataSpell.casting_time_spec` now reads that key and a "(Ritual)" written into
  the school (Wristpocket) as `ritual=True`, the converter writes that spec, and
  Ceremony and Skywrite, converted just before, got it by hand.

- **R26. A scraped record is only the rules; everything else is the
  class's** (S.4's end, 2026-11-09). Gate Seal's components were missing
  because dnd5e.wikidot.com writes that label as
  `<strong>Components</strong>:`, colon outside the tag, and
  `DnD5eSpellScraper` matched only `Components:`. It now matches all four
  stat-line labels with or without the colon. Only Gate Seal's record was
  re-scraped (a full re-scrape would have been drift for hundreds of
  classes to merge); only its components changed. With it converted, the
  plan's leftovers went: `spells_dnd5e_extended.json` / `_improved.json`;
  `SpellFactory`'s companion merging (`_load_json` reads the three sources
  only; `improved_path`, `combat_effects_path` and their loaders are gone);
  `DataSpell`'s `usage_tags`, `target`, `improved_description` and
  `combat_effects`, so a record falls back to `Spell`'s defaults; the
  converter's companion removal (`remove_entry`, `companion_paths`,
  `--keep-json`); `spell_mechanics.py`'s JSON half (`format`, JSON entries in
  `check`, JSON writes in `add`, which now refuses a spell that can't be a
  class); `tag_report.py set-spell`'s JSON writes (it says where to edit);
  and `FeatureText.blocks_from_json`, which only `DataSpell` used. Better
  than the plan: instead of a JSON path for "a spell that can't be a class",
  there is none. A spell scraped later is converted first, and the tools
  say so. Tests: `test_every_spell_the_sources_have_is_a_class` and
  `test_no_companion_file_is_left` (a companion file written now would be
  silently ignored) replace the companion-entry tests; the converter's
  parity test checks a record against its class's rules only. The agents,
  the skills, HOWTO and IMPROVED_DESCRIPTIONS.md say "every spell is a
  class".

- **R27. 3.2 before 3.1: the modifiers come from the conditions a combatant
  already has** (2026-11-09). 3.2 doesn't need `ActiveEffect`: the rules
  conditions live in `char["conditions"]` by name, so the interpreter
  (`combat/lasting_effects/modifiers.py`, `modifiers_on(char)`) reads them there,
  a longer custom name counting as before. 3.1 adds `active_effects` as a
  second source of the same `(source, modifier)` pairs, and nothing that
  reads them changes. (In the end 3.1 gave the records no `modifiers` key;
  3.3 adds it, see R28.) What the plan didn't foresee:
  - **The table is its own module**, `combat_effects/rules_conditions.py`
    (`CONDITION_RULES`, one entry per glossary sentence), beside the
    vocabulary in `combat_effects/modifiers.py` (R1).
  - **More modifier types than the plan's list**, each one a sentence the
    conditions say: `AutoFail` (STR and DEX saves), `CriticalHitsAgainst`,
    `ConditionImmunity` (Petrified's Poisoned), `HasConditions` (Paralyzed
    is Incapacitated; Unconscious, Incapacitated and Prone), and `Note` for
    every sentence that changes no roll, AC or damage. `D20Mode`'s rolls
    are a `D20Test` (attack roll, saving throw, ability check, initiative).
  - **`when` on a modifier, as on `CombatDamage`** (R14): what depends on
    where creatures are or what they see (Prone, Invisible, Frightened,
    Grappled, the Critical Hit from within 5 feet) is never counted, only
    noted ("Tiger is Prone (not counted): Advantage if the attacker is
    within 5 feet of it, Disadvantage if ..."). Principle 8 says prompt; a
    note is the prompt until the dialog knows distances.
  - **Attack rolls changed, on purpose.** "Behave as before" held for saves
    (same rolls, same notes, one reworded: "Restrained: Disadvantage,
    cancelling Advantage"), but "attack resolution reads modifiers" meant
    attacks gain what they never had (DI-034): the Custom dialog's rolls
    and a monster's action buttons count the attacker's and the target's
    conditions per target, with the dialog's mode, cancelling as the rules
    say. The log line says why (", Tiger is Restrained: Advantage"; the
    player link's parser drops it).
  - **A typed total is used as it is** (Decision 4): only an automatic
    failure overrides it, and a hit still says to check for a Critical
    Hit. The reminder comes before the roll instead, in the dialog's
    target rows ("DEX +3, Disadvantage", "DEX fails", "AC 15, Advantage",
    the reasons in the tooltip).
  - **AC reads modifiers** through `attack_rolls.armor_bonus` (cover plus
    `ArmorClass`), used by the dialog, the Attack roll field and now the
    monster action buttons, which ignored cover (DI-033). No condition has
    one; Shield of Faith will (3.3). A note about AC takes the whole bonus
    off, so it stays true when the effect ends.
  - **The other hard-coded rules went too:** Petrified's Resistance and
    Poisoned immunity (damage, `is_immune_to`, the player view's "says
    nothing about it") and `INCAPACITATING_CONDITIONS` (now the conditions
    that give Incapacitated) come from the table.
  - **`D20Bonus` is in the vocabulary but not counted yet:** Exhaustion's
    is per level, which isn't tracked, so it is noted as before. Counting
    it is 3.3 (done: R37; Exhaustion's stays a note).
  - **The rules-checker's fixes:** an uncounted mode that would cancel the
    counted one says so (an Unconscious target from farther than 5 feet:
    "..., a straight roll then"); a monster's action counts its own
    conditions with no target or several; a condition another makes it
    immune to does nothing (Petrified's Poisoned, Immunity: "doesn't affect
    you in any way"); a longer name ("Stunned by Stunning Strike") breaks
    Concentration and blocks Wild Shape (`incapacitates`); Invisible's
    Concealed note has the equipment sentence.
- **R28. The record is a `TypedDict` of plain values, with every key
  always there** (3.1, 2026-11-09). `ActiveEffect` in
  `combat/lasting_effects/active_effects.py`: `name` (the badge), `source` (the
  spell, feature or action), `caster`, `concentration` (who concentrates on
  it), `duration` (a timer, `time_left`/`duration`/`ticks_on`, or a turn
  edge, `until`/`of`/`turns_left`/`text`: the old entries' keys, so nothing
  that read them changed meaning), `repeat_save` (`ability`, `dc`, `mode`,
  `use_legendary_resistance`, `also`), `tooltip`, `tooltip_from`, `color`.
  A `TypedDict` keeps Decision 5's plain dict (undo's copy, the log's JSON)
  while pyright checks the keys. **No `modifiers` or `triggers` key yet:**
  nothing would read them, every log, undo point and expected record in the
  tests would carry an empty list, and adding one later is two lines
  (`new_effect` and the converter), with readers taking `.get(..., ())` for
  records written before. 3.2 landed first and reads modifiers only from
  `char["conditions"]`, through `modifiers_on(char)` in
  `combat/lasting_effects/modifiers.py`; 3.3 adds `modifiers` to the record (Bless,
  Shield of Faith), and `modifiers_on` then reads it as a second source
  beside the conditions (done in 3.3, with the key always there: R35).
  Today's repeat save is the one trigger; 3.5 can
  turn it into `AtTurnEnd(save)` in the same converter (Q19).
- **R29. One record per badge, not per application.** A repeat save that
  ends several conditions (R13) lives on its first condition's record with
  `also`, as before. Each badge comes off on its own (right-click, a timer,
  a save), and every old key was per badge name; a record per application
  would need a badge-to-record lookup on every removal. 3.6 still gets "every
  effect a concentration holds" from the `concentration` link on each
  record. A record lasts while it holds a tooltip, colour, duration, repeat
  save or link (`says_something`), and goes with its badge
  (`_remove_condition_from`); a badge with none of them has no record (Q17,
  kept so in 3.3: Decision 10, R39; modifiers are one more thing it holds).
- **R30. One tooltip, with what wrote it.** The three tooltip maps were read
  spell, then feature, then custom note, and two colour maps spell then
  feature. One `tooltip` keeps `tooltip_from` (`TOOLTIP_FROM`), and
  `describe` never lets a lower kind replace a higher one (the notes
  `_add_custom_condition` writes after a picked spell's card no longer win by
  being written last); the same kind without a colour keeps the colour (a
  monster action's text over a feature badge). That gives exactly what the
  maps showed, as no map was ever emptied on its own.
- **R31. A duration given again puts its record last; a repeat save doesn't
  move it.** The card's Timed Conditions list keeps its order (the old list
  put a re-given timer last). The order of turn-end saves now follows the
  records too; it differs from before only on one combatant with two repeat
  saves when one's condition gets a new timer from the Custom Condition
  dialog (the two save lines are then logged in the other order).
- **R32. A player's whole effects are kept with a fight in progress.**
  `PLAYER_FIGHT_KEYS` was `custom_condition_descriptions`, `repeat_saves`,
  `timed_conditions` (DI-028's fix) and is now `active_effects`. So a
  player's spell and feature badges keep their tooltip and colour when the
  fight is continued; before, the card rebuilt them from the badge's name
  (the same text, without notes typed in the dialog, and a feature's Uses
  Left as they are now, not as when it was used). Loading a log replaces a
  player's effects as a whole, as it did their timers.
- **R33. The converter runs where logs are read, not on every access.**
  `upgrade_old_keys` turns the seven old keys (`OLD_KEYS`) into records in
  `_take_combatants_from` (now `combat/fight/log.py`'s
  `take_combatants_from`: each combatant, and each player's saved fight
  state) and in `ending_conditions` (Summons and PartyAllies read earlier
  logs' combatants directly, on a copy). It reads as leniently as the old
  readers (`test_party_allies` gave entries with only a name). Nothing else
  knows the old keys.
- **R34. What moved and was renamed.** `_timed_condition_entry` is
  `duration_entry` (names instead of dicts), the timer arithmetic is
  `tick`, `_drop_repeat_save` is `drop_repeat_save`; `_tick_timed_conditions`
  is `_tick_effect_durations` and `_repeat_saves` `_end_of_turn_saves`;
  `_roll_repeat_save` takes the record. `source`, `caster` and
  `concentration` are filled in by the Custom Effect dialog, Cast Spell,
  Enable Feature and Wild Shape, but nothing reads them yet (3.6 will read
  `concentration`). `active_spells` stays: it is the caster's list of what it
  holds (the duration bar, `applied`), not an effect on a target, and 3.6
  joins the two through the link.
- **R35. The record's `modifiers` is always there, like its other keys**
  (3.3, 2026-11-09). R28 suggested readers take `.get("modifiers", ())`
  for records written before. Instead `new_effect` gives `[]` and
  `upgrade_old_keys` gives a 3.1 record without the key `[]` (on a copy, so
  `ending_conditions` still leaves a log alone), keeping R28's "every key
  always there"; the readers use `.get` anyway, for a dict built elsewhere.
  A record with only modifiers says something (`says_something`), so a
  badge whose spell gives modifiers always has one. An effect's modifiers
  count only while its badge is in `char["conditions"]`, so a record left
  behind by a path that takes the badge off directly can't keep counting.
  Records come from the three places that give a badge: the Custom Effect
  dialog copies its pick's (`EffectOption.badge_modifiers`, by badge name,
  so a badge typed over in the dialog gets none), Cast Spell and Enable
  Feature read the spell's or feature's own `combat_effects()`
  (`badge_modifiers`). Giving none keeps what a record has: a badge given
  again by hand keeps its spell's. A Bless from a 3.1 log has no modifiers
  and adds nothing, as it didn't then.
- **R36. A modifier as JSON is its type's name and its non-default fields**
  (`{"type": "D20Bonus", "tests": ["attack roll", "saving throw"],
  "amount": "1d4"}`), enums as their values: `modifier_to_dict` /
  `modifier_from_dict` in `combat_effects/modifiers.py`, strict as
  step 1.2 (an unknown type or key, a bool for a number, a missing field:
  `ValueError` naming where). `CombatCondition.modifiers` uses it in
  `to_dict` / `from_dict`, and older data without it reads as `()`. A
  condition refuses modifiers on a rules condition (also under a longer
  name: its modifiers are the table's) and `HasConditions` (a badge gives a
  condition through `conditions`, and `held_conditions` reads only those).
  `D20Bonus`'s amount is now checked as dice or a number (`BONUS_AMOUNT`).
  The picker goldens show `badge_modifiers` only on the rows that have
  them, so no other row changed.
- **R37. `modifiers_on`'s source is a `Condition` or a name**
  (`Source = Condition | str`): a rules condition, a cover ("Half Cover") or
  an effect's badge ("Bless"). Saves label it by its text ("Bless: +3
  (1d4)"), attacks by whose it is ("Pirate's Bless: +3 (1d4)", as
  "Pirate's Exhaustion"). The plan stays free of dice: `RollPlan.bonuses`
  lists (label, amount), and the code that makes the roll rolls them
  (`saves.roll_bonuses`, used by `roll_save`, `roll_planned_attack` and a
  monster's action buttons, "rolled 15 (8+5+2)"), always after the d20, so
  a fight without bonuses throws exactly the dice it did. A typed total
  gets none (Decision 4). Exhaustion's `per_level` bonus and a bonus with a
  `when` stay notes.
- **R38. Cover is a source of modifiers too** (DI-066). The glossary gives
  both halves in one sentence ("+2 bonus to AC and Dexterity saving
  throws"), so `COVER_RULES` in `combat/lasting_effects/modifiers.py` holds an
  `ArmorClass` and a `D20Bonus` per degree, the most protective counting.
  So `attack_rolls.armor_bonus` is `armor_class_bonus` (cover included)
  and `cover_bonus` reads cover's part, for the "(cover)" texts.
  The dialog's reminders: a number folded into the bonus, dice after it
  ("DEX +5 (cover)", "WIS +1 +1d4", "AC 17 (cover), +1d4 to hit"), each
  source in the tooltip ("Bless: +1d4", "Half Cover: +2", "Shield of
  Faith: +2 AC").
- **R39. Q17 decided: no record for every badge** (Decision 10). The
  suggestion was yes once effects carry modifiers. But a rules condition's
  modifiers come from its name, so a record adds nothing to a plain Prone;
  `char["conditions"]` is written directly in about ten places (Bloodied,
  log replay, Summons, PartyAllies, Concentrating) that would all have to
  make and drop records; and every log and undo point would grow, which a
  parity check against the code before would see. A record still lasts
  while it says something, and modifiers are one more thing it can say;
  the card already reads every badge through `find_effect`, taking None as
  nothing to show.
- **R40. A monster's Concentration save is a save like any other** (3.3,
  after review; DI-071). With "monsters roll concentration" on,
  `_roll_concentration` threw `randint(1, 20)` plus the CON save itself, so
  a Blessed monster got no 1d4 and an Exhausted one no note. It now calls
  `roll_save(char, "CON", dc, "Neutral", one_die_if_straight=True)` and the
  keeps/loses line carries its note ("Tiger keeps concentration (DC 10,
  rolled 11, Bless: +3 (1d4))"). `one_die_if_straight` keeps the one d20 a
  straight Concentration roll always threw (`roll_save` otherwise throws
  two, keeping the first), so a fight without bonuses rolls the same dice.
  The other d20s the window rolls are not saves or attacks: initiative (the
  turn order's Roll buttons, a summon's `_roll_into_turn_order`) and the
  d20 Roll button with no roller; initiative modifiers (Incapacitated,
  Invisible) aren't in 3.3's scope.
- **R41. The two extra-damage modifiers have the same fields** (3.4,
  2026-11-10): `amount` (dice or a number, never signed or 0:
  `EXTRA_DAMAGE_AMOUNT`), `damage_type` (a `DamageType`), `attacks` (an
  `AttackKind`: `ANY`, "attack roll", the default, or `WEAPON`, "weapon
  attack") and `when`. The plan's `ExtraDamageFrom(source, ...)` has no
  `source`: whose hits count is the record's `caster` (R42), so the
  modifier stays what the spell says and the record says who cast it. As
  JSON (R36) `damage_type` and `attacks` are enum values
  (`{"type": "ExtraDamageOnHit", "amount": "1d4", "damage_type": "Radiant",
  "attacks": "weapon attack"}`). The names stay apart from a weapon's
  `model/content/extra_damage.ExtraDamage`, which is untouched. Rage's
  damage needs more than these fields (Q26), so it isn't in the vocabulary
  yet.
- **R42. A mark's caster is matched by name.** `caster` is a combatant's
  name, as `concentration` is: Cast Spell and Enable Feature write their
  source's, the dialog its source's (the card selected, or the one whose
  turn it is), Wild Shape the druid's. Names are what the window already
  finds combatants by (`_find_character_by_name`, the concentration links),
  and a fight's are unique (a second summon of a name is numbered). The
  dialog noted the caster only on a record that existed before the pick's
  modifiers made one (`_add_custom_condition` runs first); it now notes
  source and caster again after `give_modifiers`, with the same values, so
  a badge with only modifiers knows its caster too. `hit_extras` takes the
  attacker's `ExtraDamageOnHit` and the target's `ExtraDamageFrom` whose
  record's caster is the attacker, only while each badge is on (R35).
- **R43. Where the extra dice are rolled.** The dialog rolls an effect's
  damage when Apply is pressed, before any d20; that stays. A hit's extra
  is rolled per target and per Times copy in `_apply_custom_effect`, right
  after its attack roll and Bless's d4 (`hit_plan`, `roll_extra_damage`),
  so a fight without extras throws the same dice (the parity run, and
  `test_a_fight_without_extra_damage_rolls_the_same_dice`). A Critical Hit
  rolls the extra's dice twice ("Roll all of the attack's damage dice
  twice"), a number once. The extra joins the hit's part of its type, or is
  a part of its own (`with_extra_damage`), and `_deal_damage` takes each
  type in turn, so Resistance, Immunity and Vulnerability apply per type
  and once to an instance, and the Concentration DC is the hit's whole
  damage. A monster's action button rolls the extra after its own dice into
  the Damage field ("3 Piercing + 4 Force"), with the line in the result
  label, as Bless's notes there (that path logs the damage when Enter
  applies it); a target's `ExtraDamageFrom` only with one target. The main
  window's Attack roll and Damage fields take totals typed at the table,
  so they add nothing (Decision 4; Q27). Every other `roll_dice` /
  `randint` in the window was checked: initiative, a recharge's d6 and the
  d20 Roll button roll no damage.
- **R44. A typed damage total.** A Damage box with no dice that isn't the
  pick's own text was rolled at the table (`CustomEffect.typed_damage`):
  the extra isn't added to it, as a typed attack roll gets no Bless. A
  pick's own flat damage (an Unarmed Strike's "5 Bludgeoning") is the
  simulator's and gets it. The reminder is in the dialog's attack target
  rows, whatever was typed: "AC 15, +1d6 Force on a hit", "+1d4 Radiant on
  a weapon hit", each source in the tooltip ("Pirate's Hunter's Mark: +1d6
  Force on a hit") with "Rolled and added to a hit's damage, not to a
  total typed in".
- **R45. A weapon attack is known only from a weapon pick.**
  `EffectOption.weapon_attack` is True on a weapon's row and False on an
  Unarmed Strike's ("instead of using a weapon"; `is_unarmed_strike`), and
  None elsewhere: a spell can grant a weapon attack (True Strike), a 2024
  monster's "Melee Attack Roll" doesn't say, and a typed effect has no
  pick. `CustomEffect.weapon_attack` carries it, kept on the Times box's
  copies (which drop the pick). `WEAPON` extra damage adds nothing to an
  attack that isn't one, and is noted, not counted, when that isn't known
  ("Pirate's Divine Favor (not counted): +1d4 Radiant on a weapon hit");
  one with a `when` too.
- **R46. The extra's log line is the GM's.** "Pirate's Hunter's Mark: +4
  Force (1d6)" ("(2d6, critical hit)" on a crit) comes after the hit's line
  and before its damage lines, with `public=False`: the player link joins
  a hit's damage lines to its line, and any other public line between them
  would stop that. The players read "Hits Tiger (20) 5 Slashing + 4
  Force". The damage lines themselves are unchanged ("Tiger takes 4 Force
  damage from Pirate"), so replay and stats need nothing new.
- **R47. Divine Favor gained its combat effects** (Decision 9: one of the
  two spells 3.4 names). It had none, so its row was read from the text
  ("Its text states damage that isn't filled in: check it."). Its badge
  goes on the caster (Cast Spell already puts a Self spell's there; in the
  dialog the GM targets the caster's card), with one note saying so, as the
  rubric asks when the caster gets what the dialog gives its targets.
  Hunter's Mark's two notes stay as they were (Q21). Hanna's Favored Enemy
  row, a use that casts Hunter's Mark (2.5), carries the badge's modifier
  too. Divine Favor lasts a minute without Concentration: from the dialog
  its badge has a timer that ends it, but from Cast Spell it outlives its
  duration (DI-073).

- **R48. Triggers are modifiers** (3.5, 2026-11-10): `AtTurnStart` and
  `AtTurnEnd` are in `combat_effects/modifiers.py`, in a badge's
  `CombatCondition.modifiers`, not a `triggers` key of their own. R28 kept
  room for a key; but the modifiers list already goes everywhere a trigger
  must (`to_dict`/`from_dict`, `give_modifiers`, `badge_modifiers`, Cast
  Spell, Enable Feature, the dialog's pick, the record's JSON), and ends
  with its badge (R35), so no log, undo point or expected record changed.
  Every reader of modifiers picks its own types by `isinstance`, so nothing
  that counts a roll sees a trigger. `WhoseTurn` says whose turns: the
  badge's bearer's (`BEARER`) or each creature not on the caster's side
  (`ENEMY`). As JSON: `{"type": "AtTurnEnd", "effect": "Spirit Guardians:
  damage", "whose": "enemy", "when": "it ends its turn in the Emanation"}`.
- **R49. A trigger names a row, not an effect inside it.** `effect` is the
  name of another of its source's combat effects, one with
  `spends_use=False` (Heroism's "Heroism: Temporary Hit Points", Spirit
  Guardians' "Spirit Guardians: damage"). A `CombatEffect` inside a
  condition inside a `CombatEffect` would need its own JSON and checks; a
  row is also what the GM uses by hand (a creature entering the
  Emanation), and it is worked out when used (principle 5):
  `effect_options.trigger_option(caster, source, name)` builds that row for
  the record's caster, from the record's `source` spell or feature. A test
  checks each trigger names a row of its spell that spends nothing.
- **R50. What the simulator does itself, and what it asks.** A trigger's
  row that only gives Hit Points (no save, no attack, no damage, an amount
  known) is given at once, logged as any other ("Edmund gains 2 temp HP
  from Edmund") and noted for the turn ("Heroism: 2 temp HP for Edmund").
  Anything else, and any trigger with a `when`, is a prompt (principle 8):
  a button under the turn's reminders ("Tiger: if it ends its turn in the
  Emanation, Edmund's Spirit Guardians: damage"). Clicking it makes the
  caster the source and the creature the target, and opens the Custom
  Effect dialog with the row picked (`_show_custom_condition_dialog(pick=)`);
  the prompt then goes, and the GM applies or cancels. End triggers come
  after the end-of-turn saves, start triggers after durations tick (an
  effect that ran out gives nothing), both inside `_advance_turn`'s undo
  point. Prompts last the turn, like its notes: an undo clears them.
- **R51. An enemy-turn trigger counts from its caster, once.** Spirit
  Guardians' spell `target` is ENEMY (sheet data, left as it is), so Cast
  Spell puts its badge on the enemies it's aimed at, while the dialog puts
  it on whoever is targeted (the caster, say). `WhoseTurn.ENEMY` asks about
  every creature not on the caster's side, wherever the badge is, and once
  per creature however many have it. Sides: the party is the players,
  party allies and players' summons (`triggers.on_party_side`); a caster
  not in the fight asks nothing.
- **R52. Q19 decided: repeat saves stay `repeat_save`.** They hold what one
  casting set (DC, mode, `also`, Legendary Resistance), PartyAllies,
  Summons and `ending_conditions` read them, and a monster rolls them
  itself; as an `AtTurnEnd` they would need all that in a trigger row and
  change every log for no new behaviour. Revisit if a second kind of
  turn-end save needs it.
- **R53. Hit Points of the modifier alone.** `CombatHitPoints(add_modifier=
  True)` with no dice is the spellcasting modifier alone (Heroism), filled
  in when the caster's is known, else a note to type it in. A spell's later
  step can only upcast by spending a slot in the dialog (DI-078, Q29), so
  Spirit Guardians' damage row says to type the higher dice in.

- **R54. The link is read, not only written** (3.6, 2026-11-10). The
  caster's active spell's `applied` already ended what it put on whom, so
  dropping Bless already took it off every target by every path; 3.6 makes
  the record's `concentration` link a second, sufficient source:
  `_end_concentration_spells` and `_start_concentration` end, after the
  active spells' `applied` rows, every record still linked to the caster
  (`held_by_concentration`, `_end_linked_effects`), not Unconscious at 0
  HP. (The ending is now `combat/fight/cascade.py`'s
  `end_concentration_spells` and `end_linked_effects`:
  combat-ui-refactor-plan R34.) `applied` stays: it also says which badges a cast put on (so a badge
  already there isn't taken off, `_held_by_effect`), and a non-concentration
  effect's `ends_with_conditions` reads it.
- **R55. A creature leaving the fight ends its concentration first.**
  `_remove_from_fight` (a summon dismissed, vanishing at 0 HP or replaced)
  took the caster and its active spells away but left what they held on
  their targets, linked to a creature no longer there (and a replacing
  summon can take the same name). It now calls `_end_concentration_spells`
  with the reason "X leaves the fight" when the creature is Concentrating
  or anything is linked to it, inside its callers' undo points.
- **R56. A badge two effects hold names the one still running.** Two
  casters' Bless on one target: the link named whichever cast last, so when
  that one dropped the badge rightly stayed (the other's `applied` holds
  it) but the link still named the caster who had stopped.
  `_end_spell_effects` and `_end_linked_effects` now relink such a badge to
  the holder's caster (`_holder_of`, `_relink`; now `combat/fight/cascade.py`'s
  `holder_of` and `relink`, combat-ui-refactor-plan R34 and R40), or unlink it when the
  holder needs no Concentration (`unlink_concentration`).
- **R57. One skill, two agents** (4.1/4.2, 2026-11-10). The skill is
  `combat-effects` (`.claude/skills/combat-effects/`, script
  `effects.py`), as Q2 said. The agents are `spell-combat-effects`
  (the old spell-mechanics agent, sonnet: a draft and `compare` check each
  spell) and `feature-combat-effects` (opus: a feature has no draft or text
  reading to compare with, and deciding rows, `[]` or a hook is judgment),
  rather than an agent called `combat-effects` beside a
  `feature-combat-effects`, which would read as if the first covered both.
- **R58. Features are listed party by party, not drafted.** `features
  --campaign X [--member Y]` walks each member's features and their
  extensions (`sheet.extensions_of`, as the picker does) and says what the
  picker makes of each: described, nothing to apply, read from its text, a
  passive one with no row, or an extension without effects (no row), with
  the class's file and line. There's no `draft`/`add` for features: a
  feature's effects are worked out from `character` in Python, which a
  regex reading can't draft. `check` now also builds every party feature's
  effects and hooks, and refuses a `spell=` that isn't a spell.
- **R59. `notes` groups by a note's first words.** Notes are written in
  each source's words, so exact matches would miss most repeats; the first
  four words, lowercased, numbers and dice as `#`, catch "One more target
  per slot level above 1" (Command's five rows, Heroism, Tasha's Hideous
  Laughter: Q34) and nothing else at three sources; `--words` and `--min`
  widen it. It reads every spell class and every party feature (each class
  once), not monster abilities yet.
- **R60. `is_described` everywhere.** `EffectOption.is_curated` and every
  reader, test and picker golden key; the goldens changed by that key
  alone (checked line by line).
- **R61. A feature's free casting is a row, as Paladin's Smite's** (4.3,
  2026-11-11). Fey Touched, Fiendish Legacy and Mapping Magic's
  Illuminated Cartography give one row per spell they let their owner cast
  without a slot (`spell=`, "Without a spell slot, once per Long Rest."),
  so the GM casts it from the picker without spending a slot. Magic
  Initiate (Time Loop PR) still says `[]`, from before; it should follow
  when its party is next looked at. A cantrip's free casting (Fiendish
  Legacy's Chill Touch) gets none. Mapping Magic has `FeatureUses`, so its
  row counts them; the others have none (Q36).
- **R62. A feature's own attack works out its bonus.** The picker fills a
  feature's attack with the spell attack bonus unless the effect sets
  `attack_bonus`, and `CharacterView` has no weapons. So Monk's Martial Arts,
  Flurry of Blows and Deflect Attacks' redirect use a module helper,
  `MonkFeatures.unarmed_strike(character)`: the Martial Arts die and the
  better of Strength and Dexterity (Dexterous Attacks), the same numbers as
  the build's Unarmed Strike row (+6, 1d6 + 4 for Kivi).
- **R63. A pool's rows are its uses.** Monk's Focus returns `[]`: its
  extensions are the ways to spend Focus Points, each with its own rows,
  spending the parent's uses (principle 11). Paladin's Channel Divinity gives
  Divine Sense a notes-only row (a sense, but it spends the pool Sacred
  Weapon draws on) and Abjure Foes one from Paladin level 9; Stonecunning,
  a sense with its own uses, stays `[]` as the rubric says.
- **R64. A badge on its owner, with a `when` for what the GM judges.**
  Dodge (Patient Defense), Steady Aim, Sacred Weapon, Elemental Attunement,
  Large Form and See Invisibility are badges the owner puts on itself
  ("pick yourself as the target"). What they do only some of the time is a
  `when`, so it's a reminder, not counted: Dodge's Disadvantage "if it can
  see the attacker" (as Invisible's, Q16), Sacred Weapon's +CHA "if the
  attack is made with the imbued weapon" (Edmund also throws a Handaxe),
  Steady Aim's Advantage on "its next attack roll this turn", Protection
  from Evil and Good's Disadvantage for the six creature types. Dodge's
  Advantage on Dexterity saves is counted. A duration with "or until ..."
  (Sacred Weapon's, Elemental Attunement's) doesn't read as seconds, so
  their badges set `duration_seconds=10 * 60`.
- **R65. Damage that is the modifier alone is dice "0".** Green-Flame
  Blade's leaping fire is "equal to your spellcasting ability modifier"
  until level 5, then 1d8 + it. `CombatDamage("0", FIRE, cantrip=..., add_modifier=True)`
  says that, and `_with_modifier` writes "0" plus a modifier as the
  modifier alone ("4 Fire", not "0 + 4 Fire"). A spell's weapon attack
  (Booming Blade, Green-Flame Blade) is written as True Strike's: an attack
  row whose note says to give the weapon's own bonus and damage, as the
  spell can't know the weapon.
