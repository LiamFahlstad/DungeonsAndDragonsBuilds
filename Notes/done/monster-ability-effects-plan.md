# Plan: a structured monster ability builds its own combat effects

## How to use this document

This is a living plan, like [explicit-attributes-plan.md](../active/explicit-attributes-plan.md)
and [dice-object-plan.md](dice-object-plan.md). Tick **Status** in the same
change as the step it records. Write better solutions into **Revisions**,
move answered **Open questions** to **Decisions**, and log bugs with the
`discovered-issues` skill. Keep the overhead low: run only the test files a
step lists, and skip the character-creation tests (no step here changes a
character sheet).

More steps will be added to this plan later; the steps below are the start.

## Goal

The user (2026-12-06): "ExtendedCombatantData can have MeleeAttack and
MultiAttack for example. I want to clean up how these relate to
CombatEffect. Maybe the combat effect be constructed within MeleeAttack
init?"

**Principle.** A structured `MonsterAbility` (`MeleeAttack`, `RangedAttack`,
`MeleeOrRangedAttack`, later maybe `SavingThrowEffect`) states each number
once. Its fields are the single source of truth for both of its outputs:

| Output | Built from the fields | Read by |
|---|---|---|
| `description` | `__post_init__` (already) | the stat block, the More Info dialog |
| `combat_effects` | `__post_init__` (this plan) | the Custom Effect picker, the turn column, the arena |

The author adds what the fields can't say (a condition on a hit, a save the
hit forces, a variant row), and never restates what they can.

## Inventory (2026-12-06)

### The duplication

`MonsterAbility.combat_effects`
([MonsterAbilities.py:62](../engine/creatures/monster_abilities.py)) is what
the fight reads; the fight never reads the description (explicit-attributes
plan, Phase 4.3). The structured attack classes build only their
`description` from their fields, so every hand-written one also carries a
`combat_effects=(CombatEffect(...),)` that repeats its attack bonus, damage
dice and damage type. Example: Harald's Clanbreaker Axe in
[CR_8/monsters_homebrew.py](../content/monsters/cr_8/monsters_homebrew.py)
gives `attack_bonus=8` and `1d12 + 5` Slashing twice. Nothing checks that
the two agree.

`tests/content/monsters/test_effect_text.py::test_no_ability_with_a_roll_in_its_text_lacks_effects`
fails an ability whose text has a roll and no effects, so the repetition is
currently required.

| Class | Calls (Combat, CharacterContent, Builds) | Files |
|---|---|---|
| `MeleeAttack` | 133 | 12 |
| `RangedAttack` | 20 | 6 |
| `MeleeOrRangedAttack` | 9 | 3 |
| `SavingThrowEffect` | 47 | 10 |

Generated `monsters.py` files use plain `MonsterAbility` with effects
written by `generate_monsters.py`, so they are out of scope (and never
hand-edited).

### Code that exists because the effect may not match the fields

- `own_reach_and_range` and `stated_reach_and_range`
  ([MonsterAbilities.py:189-222](../engine/creatures/monster_abilities.py)):
  fall back to a structured attack's own `reach_ft`/`range_ft` when its
  effect states none. Used by `combat/arena/arena.py:689` and
  `combat/fight/monster_actions.py:188, 286`.
- `upgrade_ability_keys` and `_with_reach_and_range`
  ([monster_actions.py:250-311](../../combat/fight/monster_actions.py)):
  fill in effects and reach for a log written before they existed.

### Three near-copies

`MeleeAttack`, `RangedAttack` and `MeleeOrRangedAttack` each have their own
`__post_init__` with the same damage, secondary-damage and ruling logic;
only the reach/range wording differs. Building effects three times over
would add a fourth copy of that logic.

### Not in scope (yet)

- `Multiattack` and `NamedAttackAction`: they have no effect of their own.
  `uses_ability` points to the attack, and the picker fills the row from
  it.
- Plain `MonsterAbility` traits with hand-written effects (Vessel of
  Noc'tra): there are no fields to build them from.

## Design

### The built effect

Each structured attack gets one method that builds its attack row from its
fields:

```python
def attack_effect(self) -> CombatEffect:
    return CombatEffect(
        name=self.name,
        roll=EffectRoll.ATTACK,
        attack_bonus=self.attack_bonus,
        damage=self._damage(),          # primary, plus secondary when set
        reach_ft=..., range_ft=..., long_range_ft=...,
        conditions=self.hit_conditions,
        notes=self.hit_notes,
    )
```

### Always built, added to, never replaced

`combat_effects` on a structured attack is `init=False` and always
`(self.attack_effect(), *self.extra_effects)`. "Build it only when the author
gave none" would be easier, but it gives the field two meanings, and a
hand-written override can drift from the fields exactly as today.

What the fields can't say goes in new fields:

| Field | For | Example |
|---|---|---|
| `hit_conditions: tuple[CombatCondition, ...]` | a condition the hit gives | Prone, Grappled (escape DC 13) |
| `hit_notes: tuple[str, ...]` | a rider the picker can't apply | "can make one Bite attack against it" |
| `extra_effects: tuple[CombatEffect, ...]` | another row after the attack | a save the hit forces (with its `trigger`), Harald's "Vessel active" variant |

### Saving and loading

- `MonsterAbility.from_dict` passes only `init=True` fields, so a loaded
  structured attack rebuilds its effects from its fields. That is the
  intended behaviour: the fields are the truth.
- `to_dict` must write `extra_effects` (and `hit_conditions`) itself:
  `_plain` doesn't know `CombatEffect` or `CombatCondition`.
- `dataclasses.replace(ability, combat_effects=...)` raises on an
  `init=False` field. `upgrade_ability_keys`
  ([monster_actions.py:285](../../combat/fight/monster_actions.py)) calls it for
  every old log entry without `combat_effects`, even when the new value is
  `()`. It needs a guard for structured attacks.

## Steps

| # | Step | State |
|---|---|---|
| 1 | Build the effect in the attack classes | done |
| 2 | A parity test: built effect vs. hand-written | done |
| 3 | Remove the hand-written duplicates | done |
| 4 | Drop the reach/range fallback | done |
| 5 | Damage as `CombatDamage`, not dice triples | done |
| 6 | `SavingThrowEffect` builds its save row (Q2) | done |

### 1. Build the effect in the attack classes

- One shared helper (or base class) for `MeleeAttack`, `RangedAttack` and
  `MeleeOrRangedAttack`: `attack_effect()`, the damage tuple and the
  description's damage clause, so the three classes stop being near-copies.
- Add `hit_conditions`, `hit_notes` and `extra_effects`; make
  `combat_effects` `init=False` on these classes.
- Transition: while step 3 is not done, a call that still passes
  `combat_effects=` must keep working. Either keep the field `init=True` for
  now and replace it in `__post_init__` only when it equals the built
  effect, or do steps 1-3 in one change. Decide in Q1.
- `to_dict` writes the new fields; guard `dataclasses.replace` in
  `upgrade_ability_keys`.

Tests: `tests/content/monsters/test_effect_text.py`, `tests/content/monsters/test_ability_text.py`,
and a new round trip `to_dict` → `from_dict` of a structured attack with each new
field.

### 2. A parity test

Before deleting anything, a test (or a scratch script) compares each
structured attack's built `attack_effect()` with its hand-written first
effect, field by field. Every mismatch is either a bug in the hand-written
effect (log it with `discovered-issues`) or something the new fields must
carry. Nothing is removed until the list is empty or explained.

### 3. Remove the hand-written duplicates

Across the 12 + 6 + 3 files: delete each `combat_effects=` that equals the
built effect; move conditions and notes into `hit_conditions`/`hit_notes`,
and other rows into `extra_effects`. Hand-maintained files only (homebrew
monsters, summons, companions); never a generated `monsters.py`. Good fit
for `monster-ability-converter` once step 1 is in.

### 4. Drop the reach/range fallback

With every structured attack's effect stating its reach and range,
`own_reach_and_range` and the structured branch of `stated_reach_and_range`
have no work left. Remove them and simplify their callers in `arena.py` and
`monster_actions.py`.

### 5. Damage as `CombatDamage`, not dice triples

`dice_count` / `dice_type` / `damage_bonus` and the `secondary_*` triple go
against the "amounts are `Dice`" rule in CLAUDE.md. Replace them with
`damage: tuple[CombatDamage, ...]`, the same type the effect uses, so
building the effect is a copy. This touches every call site again, so it is
its own migration, after step 3.

### 6. `SavingThrowEffect` builds its save row (Q2)

The same pattern as steps 1-5 for the save: `combat_effects` `init=False`,
built by `save_effect()` from `ability`, `dc` (a prose one gives `None`, its
source's), `damage` (a `CombatDamage` tuple, replacing the dice triple) and
`half_on_success`, which also writes the Success text ("Half damage." or
"Half damage only." when `failure_effect` says more, the stat-block
convention every one followed). Added: `failure_conditions`, `save_notes`,
`area`, `repeat_save`.

## Status

| Step | State | Notes |
|---|---|---|
| 1 | done (2026-12-06) | `AttackAbility` base in `MonsterAbilities.py`: one `__post_init__` builds the description and `combat_effects = (attack_effect(), *extra_effects)`; subclasses give only `_roll_text()` and `_distances()`. `combat_effects` is `init=False`. `MeleeOrRangedAttack` gained the `secondary_*` fields. Log round trip: `_plain`/`_decoded` handle `hit_conditions` and `extra_effects`; `to_dict` leaves built effects out; `upgrade_ability_keys` skips an `AttackAbility`. Test: `test_a_structured_attack_builds_its_effects_from_its_fields`. |
| 2 | done (2026-12-06) | A scratch script, not a kept test (Revisions R4): all 162 structured attacks compared field by field before and after. Differences: first row's `name` ("" in 160 of them), 39 with no reach or range (now filled in from the fields), conditions and notes (moved to `hit_conditions`/`hit_notes`), 13 with extra rows. One real mismatch: Molten Strike (step 3 notes). Found DI-147 (old-style saves carried only as notes). |
| 3 | done (2026-12-06) | A scratch AST script rewrote 161 call sites in 13 files (CR_0, CR_10, CR_17 `monsters.py` are the hand-edited ones; the rest `monsters_homebrew.py`). The first effect's `conditions`/`notes` became `hit_conditions`/`hit_notes`, the rows after it became `extra_effects`. Before/after compare: identical apart from row name and reach. Molten Strike was done by hand: Fire is now its `secondary_*` damage (text now "... Bludgeoning damage plus 3 (1d6) Fire damage"), Lava Lob in `hit_notes`, Prone as an `extra_effects` row triggered by a melee hit on a Large or smaller target, so the GM is asked whether it was a Slam (`test_an_action_buttons_hit_gives_what_its_row_does` updated). Score still 0.50. |
| 4 | done (2026-12-06) | `own_reach_and_range` removed; `stated_reach_and_range` reads only effects; `upgrade_ability_keys` no longer asks for it. `arena.py` needed no change. |
| 5 | done (2026-12-06, 051e74c4) | `AttackAbility.damage: tuple[CombatDamage, ...]`, required and keyword-only, replaces `dice_count`/`dice_type`/`damage_bonus`/`damage_type` and the `secondary_*` four; `__post_init__` refuses an empty one or one without a `damage_type`. A scratch AST script rewrote all 162 call sites (class defaults filled in where a keyword was missing); before/after compare: text and effects identical. Old logs: `_with_damage` folds an untyped log's dice fields into `damage` before its class is matched (all 36 such attacks in the campaign logs load, text unchanged). Also changed: `generate_monster_cr_distributions.py` (reads `damage[0]`), the `monster-stat-blocks` skill doc and its `abilities.py` (a sample `damage` for the example; a base class says so). `SavingThrowEffect` keeps its dice triple (Q2). Test: `test_an_old_logs_attack_dice_come_back_as_its_damage`. |
| 6 | done (2026-12-06) | A scratch AST script rewrote 45 calls in 10 files; before/after compare of the 43 in action sections: text and effects identical except Eruption's row name ("Eruption" to "", as R1). The Draconic Spirit's Breath Weapon (damage type to choose, its dice in the Failure prose) became a plain `MonsterAbility` with its text and effects as they were (a lossy fit). Two traits had no effects before and now have their save row: the Troglodyte's Stench and the Undead Spirit's Festering Aura, given the condition, notes and area their text reads. `DiceType` (now unused) is gone. Old logs: `upgrade_ability_keys` brings an ability whose class now builds its effects back as a plain `MonsterAbility` with the text and effects it had then (logged, or read from that text), untyped or typed with logged effects; this also fixed a step 1-3 regression for old attacks' riders (Molten Strike's Prone). All 161 logged abilities in the campaign logs upgrade with their text and row count unchanged. Tests: `test_a_saving_throw_effect_builds_its_row_from_its_fields`, `test_an_old_logs_structured_attack_keeps_what_it_did_then`. |

## Risks

- **Old logs.** A saved fight's structured attack is rebuilt from its
  fields on load. If an old log carried hand-tuned effects that differed
  from the fields, the reloaded fight shows the built ones. Step 2's parity
  list shows whether any shipped content differs.
- **Summons and companions.** Their attacks' numbers come from the owner
  (Steel Defender's Rend uses the owner's modifier). Building the effect from
  fields set at construction keeps that working, but
  `test_a_summons_effects_follow_its_owner` must still pass.
- **Old logs' dice fields (step 5).** Logs from before `type` hold an
  attack's `dice_count`, ... . `MonsterAbility.from_dict` converts them
  (`_with_damage`) so the attack can be built at all; `upgrade_ability_keys`
  then keeps what it had then (R6). Remove both once no kept log has them.
- **Hidden replace() calls.** Anything else that calls
  `dataclasses.replace(..., combat_effects=...)` on an ability breaks once
  the field is `init=False`. Two known today (`monster_actions.py:285,
  311`).

## Open questions

None.

## Decisions

- **Q1 (2026-12-06): steps 1-3 (and 4) in one change**, `combat_effects`
  `init=False` from the start, call sites rewritten by a script. No
  temporary shape. Taken from the plan's own suggestion when the user said
  "start working" on it.
- **Q3 (2026-12-06): a shared base, `AttackAbility`**; the three names stay.
- **Q2 (2026-12-06): in scope, as step 6** (the user: "start on Q2"),
  with `half_on_success` and `failure_conditions` as fields as suggested.
  `failure_effect`/`success_effect` stay text for what the fields don't
  say.

## Revisions

- **R1. The attack row has no name.** The design had `name=self.name`. The
  reader (`read_effects`) and `generate_monsters.py` leave the first row's
  name empty, and the picker shows the ability's name for it
  (`effect.name or action.name`). An empty name keeps the hand-edited
  `monsters.py` attacks equal to what their text reads
  (`test_every_catalog_abilitys_effects_are_what_its_text_says`).
- **R2. The "Also: ..." notes are not built from `additional_ruling`.**
  The reader's note is the rider minus the sentences it turned into rows
  (a grapple sentence gives a row, not a note), so it isn't the ruling
  text. It goes in `hit_notes` as written.
- **R3. Old untyped logs.** `_logged_type` matched an untyped log to the
  class whose own fields *equal* its keys. New fields broke that, so now it
  takes the class with the fewest own fields that *holds* all its keys.
- **R4. The parity check is a one-off script, not a test.** Once every
  call site was rewritten there is no hand-written effect left to compare.
  The catalog test above still holds the hand-edited `monsters.py` attacks
  to their text.
- **R6. Old logs come back as they were, not rebuilt.** Steps 1-3 rebuilt
  an old log's structured attack from its fields, which lost its riders
  (Molten Strike's Prone row in `wrath_of_durmor` logs). Now such an
  ability is a plain `MonsterAbility` with the effects it had then.
- **R5. Step 4 done in the same change.** Every built row states its reach
  and range, so the fallback had no work left.
