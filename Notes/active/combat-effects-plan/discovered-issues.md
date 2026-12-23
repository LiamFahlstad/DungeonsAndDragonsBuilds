# Discovered issues

Part of the [combat effects plan](README.md).

- **DI-060** (open): pre-existing pyright errors in the combat-effects tests;
  the Qt dialog test files (`tests/combat/ui/test_custom_effect.py`,
  `tests/combat/ui/test_player_server.py`) have about 30 more of the same kind
  (Optional Qt accessors, `QTest.keyClick` overloads). All tests pass.
- **DI-061** (open): homebrew Mira, Princess of the Loop has 6 abilities; the
  house rule is at most 4.
- **DI-062** (fixed): five spell records had malformed components ('V,S',
  'M(a diamond ...)', a stray 'Component: ', none at all). Since R20 the
  converter reads the first four. Gate Seal's (none) was a scraper bug,
  fixed and re-scraped (R26). The other four are typos on the wiki itself,
  copied faithfully; their classes have the right components.
- **DI-063** (fixed, R25): 15 Dunamancy spells had a school or class with a
  note; they are classes with a `school_note`.
- **DI-064** (open): Shield's casting time is cut off in the 2024 and 2014
  records ("...or targeted by the"); aidedd has the whole trigger.
- **DI-065** (fixed, R25): the 2014 records' `"ritual": true` was ignored, so
  2014-only ritual spells didn't show as rituals; Ceremony now does.
- **DI-033** (fixed, 3.2): a monster's action buttons ignored the target's
  cover; `_target_armor` adds `armor_bonus` (cover and modifiers).
- **DI-034** (fixed, 3.2): attack rolls didn't count conditions.
- **DI-067** (open, rules-checker, 3.2): Unconscious ends without leaving
  Prone ("When this condition ends, you remain Prone"); since Prone is now
  given through `HasConditions`, it goes with it.
- **DI-068** (open, rules-checker, 3.2): Invisible as a visibility state or
  spell badge isn't read by `held_conditions`, so its notes never show.
- **DI-066** (fixed, 3.3, R38): saving throws ignored cover's +2/+5 to
  Dexterity saves; cover is a source of a `D20Bonus` (and its `ArmorClass`).
- **DI-069** (open, found in 3.3): the encounter log writes a monster
  ability's combat effects with `dataclasses.asdict`, which drops a badge
  modifier's `type`, so `CombatEffect.from_dict` would refuse one. No
  monster ability has one yet (Q23). `combat/EncounterLogs.py` was outside
  3.3's scope.
- **DI-071** (fixed, 3.3 review, R40): a monster's own Concentration save
  was rolled outside `roll_save`, so Bless's 1d4 and Exhaustion's note
  were missing from it.
- **DI-072** (open, 3.3 review): `CombatEffect.py`'s `_is_rules_condition`
  repeats `modifiers.rules_condition`'s name rule, as Model can't import
  Combat; the fix moves it into `RulesConditions.py`, off-limits for 3.3.
- **DI-073** (open, found in 3.4): a spell without Concentration cast with
  Cast Spell keeps its badge after its duration runs out (its active spell's
  `applied` is filled only for concentration spells), so Divine Favor's
  extra damage outlasts its minute unless the badge is taken off by hand.
  The dialog's pick gives the badge a timer, which ends it.
- **DI-078** (open, found in 3.5): the dialog's slot box is both cost and
  upcast level, so a later step of a casting (`spends_use=False`) can only
  upcast by spending a slot; nothing remembers the slot a spell was cast
  with (Q29).
- **DI-080** (fixed in 6.9, R148): `AbstractWeapon.has_mastery` compared
  exact types, so a magic weapon didn't count its kind's mastery.
- **DI-079** (fixed in R188, found in 3.6): a badge typed by hand and then given by
  Cast Spell gets the spell's modifiers without a concentration link, so
  Bless's 1d4 outlives the concentration on it (Q32).
- **DI-070** (open, found in 3.3): `SpellClassConverter`'s `_IMPORTS` has no
  modifier names, so `spell_mechanics.py add` can't write a badge with
  modifiers into a module that doesn't import them; Bless and Shield of
  Faith were written by hand (Level1.py imports them). Phase 4 tooling.
- **DI-010** (open, hit again twice in S.4): `UPDATE_SNAPSHOTS=1` over many
  builds loses writes (JSONDecodeErrors, 27 builds unwritten), because
  `pytest.ini` runs `-n auto` without `--dist loadgroup`, so conftest's
  `xdist_group` does nothing. Until that's fixed, update with
  `UPDATE_SNAPSHOTS=1 ./run_tests.sh -q -n 0 ...`.
- **DI-020** (open, hit again in 3.1): `tests/tooling/test_format_changed.py`'s three
  tests fail in a checkout with CRLF shell scripts (`core.autocrlf=true`);
  unrelated to the combat code.
- **DI-095** (open, Phase 9 step 9.1): pushes and pulls still written only
  in text, not as `CombatPush`.
- **DI-098** (open, 9.14): Fly and Swim Speeds given by features and spells
  other than Fly are text only, so the battle map can't move by them.
- **DI-099** (open, 9.14): light that spells and carried sources give
  (Light, Daylight, Flaming Sphere, Moonbeam, a torch) doesn't light
  painted Darkness.
- **DI-101** (open, 9.14): Invisible's Concealed (effects that need their
  target seen) isn't warned about when a spell targets a creature the
  caster can't see.
- **DI-108** (open, 9.9): the catalog's 2024 spell-summon stat blocks
  (Giant Insect, Aberrant Spirit, ...) have no combat effects, so their
  attacks don't roll and their reach isn't known.
- **DI-109** (open, 9.13): homebrew abilities in older save prose have no
  save or damage effects, so their picker rows roll nothing.
- **DI-118** (**fixed**, R186): the two Deflect Attacks tests in
  `tests/combat/lasting_effects/test_hit_by_triggers.py` patch `turn_panel.roll_dice`, but since
  the refactor's step 5.4 the roll is in `combat/fight/attacks.py`, so they
  roll real dice and fail at random, on a clean HEAD too.
- **DI-110** (open, 9.13): monster traits that roll a save (Death Burst,
  ...) have no combat effects: no picker row, no save table.
- **DI-119** (**fixed**, R182: Starry Form is an extension of Wild Shape now, and an undescribed extension has no row; 9.12, found in the subclass sweep): Starry Form has no
  combat effects yet, and its row read from the text gives its druid
  Incapacitated (the text says the form ends when you're Incapacitated).
- **DI-120** (**fixed**, R182; 9.17, subclass sweep): Vow of Enmity and Quivering Palm
  aren't granted with `extends=` their parent (Channel Divinity, Monk's
  Focus), so their rows can't spend its uses.
- **DI-121** (**fixed**, R182, for an extension's free row; a plain feature's keeps its action; 9.17, subclass sweep): a feature row with
  `spends_use=False` still takes its feature's or parent's action cost
  (`_described_feature_option`); Relentless Rage and Persistent Rage cost a
  Bonus Action today, and Frenzy and Avenging Angel wait for the fix.
- **DI-122** (**fixed**, R182; 9.17, subclass sweep): a triggered row's damage type
  left to choose takes the hit weapon's type even when it isn't one of its
  choices (`_typed_like_the_hit`, `combat/fight/picked.py`). Divine Fury
  (Necrotic or Radiant) is left `None` until it fills the type only when
  it's among the choices.
- **DI-123** (**fixed**, R182; 9.12, subclass sweep): Mantle of Inspiration expends a
  Bardic Inspiration use but isn't granted with `extends=` it
  (`BardGlamour.py`); its row would spend nothing. Left `None`.
- **DI-124** (**fixed**, R182, with nested extensions by type; 9.17, subclass sweep): Mercy's Hand of Harm, Hand of
  Healing and Hand of Ultimate Mercy spend Focus Points but aren't granted
  with `extends=` Monk's Focus (`MonkMercy.py`); Physician's Touch extends
  Hand of Harm only. All left `None`.
- **DI-125** (open, 9.17, subclass sweep): Dance's Dazzling Footwork
  (Dexterity and the Bardic Inspiration die on an Unarmed Strike) isn't on
  the sheet's Unarmed Strike, so the sheet and the picker's weapon row are
  wrong for a Dance Bard; adjustments don't reach weapon rows (Phase 10).
- **DI-126** (**fixed**, R182; 9.3, 9.14, subclass sweep): Dance's Inspiring Movement
  and Tandem Footwork expend Bardic Inspiration but aren't wired as its
  extensions (`BardDance.py`). Both left `None`.
- **DI-130** (open, seen in 9.11): `tests/codebase/test_layering.py` fails on a
  clean HEAD: `engine/features/combat_adjustments.py` (R180) has a
  `TYPE_CHECKING` block and imports a layer above content, and six Phase 9
  test files use `typing.cast`. DI-127's two `test_badge_hit_triggers.py`
  failures are still there too.
- **DI-168** (open, seen in R190): a triggered row applied from the trigger
  pop-up's Apply (`picked_effect`) leaves out its damage for some targets
  (`CombatDamage.when`: Divine Smite's 1d8 for a Fiend or an Undead); the
  pop-up's Edit opens the dialog, which asks per target.
- Found and fixed: `test_an_entry_rides_only_on_its_own_sources_record` found
  no subject once every spell in both sources was a class; it hides the
  classes now (S.4). `tag_report.py` ignored class spells (R24); the text-reading tests dropped a spell's data by its old
  key name; the single golden file broke under parallel test runs (R11);
  `draft`'s cross-check with the improved description kept only the last
  "Damage" row (the "+1d6 per slot level" one), so nearly every levelled
  spell's draft said "Improved description DIFFERS" (S.3).
