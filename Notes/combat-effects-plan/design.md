# Goal, principles and the design as built

Part of the [combat effects plan](README.md).

## Goal

The Custom Effect dialog is what the GM uses for almost everything in a fight.
Whatever is picked in it (a spell, a feature, a monster's ability, a weapon)
should be filled in **by one model, through one code path**, so that:

1. a spell and a feature that do the same kind of thing are written the same
   way and fill the form the same way;
2. adding a new kind of mechanic means changing one model, one validator and
   one adapter, not three of each;
3. the same descriptions can later drive **mechanical effects**: Bless adding
   1d4 to the saves the simulator rolls, Shield raising AC until the caster's
   next turn, Rage halving damage, Hunter's Mark adding 1d6 to hits.

## Design principles

1. **One vocabulary.** `CombatEffect` and its parts describe what a use does.
   Spells, features, monster abilities (and later weapons) all produce it.
2. **Python first, one format.** Features and spells with a class write it in
   Python; a spell not converted yet can still have a JSON entry, exactly
   what `to_dict()` writes and `from_dict()` reads, and fight logs store the
   same fields. One validator checks all of them. (Was "features in Python,
   spells in JSON" until Decision 6.)
3. **The model describes the rules, not the form.** The adapter that fills the
   dialog decides what fits and turns the rest into notes.
4. **Content never imports Combat.** The vocabulary lives in `model/content/`.
5. **Caster numbers are worked out when used** (DC, attack bonus, spellcasting
   modifier, slot and character level). A feature may work out its own.
6. **`None`, `[]` and a list mean the same everywhere.** Not described yet /
   nothing to apply / one picker row per item.
7. **Notes are the escape hatch, and a repeated note is a missing field.**
8. **The simulator never guesses positions or table decisions:** it prompts
   with a pre-filled form.
9. **Order doesn't matter** for adjustments (Phase 10): DROP, SET, ADD in a
   fixed order, each change deciding from the row as its phase found it.
   (Before R180, `adjust_combat_effect` hooks kept it by only adding.)
10. **Nothing lands on a target unless the effect says so.** No implicit
    badges.
11. **An extension's uses are its parent's** (R10): an extension that describes
    combat effects adds rows under its parent and spends the parent's uses
    unless it has its own; one that only changes the parent uses the hook.
12. **A row says what, a trigger says when** (Phase 6). "Right after you
    hit ..." in a note is a trigger that wasn't written down. The simulator
    applies a triggered row itself only when the rules say it happens and
    it can check every gate. Otherwise it asks; it never decides for the
    GM.
13. **Every roll can be made at the table** (Decision 15, Phase 8). The
    simulator rolling is a shortcut, never the only way. Wherever it rolls,
    the GM can give it the number rolled at the table instead: a box by
    the roll in the form or pop-up it happens in (blank rolls it here), or,
    for a roll made with no form open (as a turn starts or ends), a setting
    that turns it into a turn reminder. A number typed in counts as typed:
    it isn't doubled on a Critical Hit, and no gate overrules it. A new
    place that rolls comes with its way to type the roll in, in the same
    change.

## The design as built

**Where the code lives now** ([combat-ui-refactor-plan.md](../combat-ui-refactor-plan.md),
2026-11-22 to 24). The fight's rules are leaving `combat/combat_ui_qt/`'s
mixins for the Qt-free `combat/fight/`: the picker (`picker/`),
damage (`damage.py`), Hit Points and Death Saving Throws (`health.py`),
attack rolls (`attacks.py`), slots and recipients (`spells.py`), gaining
and losing a condition (`conditions.py`) and what it sets off: ending
Concentration, Bloodied, healing, leaving Wild Shape (`cascade.py`, run on
a `Step`), the turn order (`fight.py`), the log (`log.py`), resources
(`resources.py`) and what players know (`player_knowledge.py`). The Use /
Cast dialog is `combat/combat_ui_qt/use_cast/dialog.py`, with its Qt-free
form reading in `use_cast/form.py`. A window method named in the
Revisions below (`_add_condition_to`, `_remove_condition_from`,
`_heal_target`, `_end_concentration_spells`, ...) mostly still exists as a
wrapper of the same name that calls the core (that plan's Decision 2), so
a search for the name still finds it. The Use / Cast apply path
(`_apply_row`, `_apply_effect_to_targets`, `_give_badge_modifiers`) and
the triggers are what that plan moves next. Until it's done, a step here
that edits `combat/combat_ui_qt/` or `combat/fight/` checks that plan's
Status first: two changes never edit one file at once.

### The model (`model/content/combat_effect.py`)

```python
CombatDamage(dice, damage_type, choices=(), upcast="", cantrip=(), add_modifier=False, when="")
CombatHitPoints(dice="", upcast="", add_modifier=False)   # dice "": the user types it
CombatCondition(name, until=None, duration_seconds=None)  # a rules condition or a badge
                                    # until=(TurnEdge.END, TurnOf.TARGET): "until the end of its next turn"
CombatInstances(count, upcast=0, cantrip=(), noun="")     # Scorching Ray: 3, +1 per slot, "ray"
CombatEffect(
    name="", roll=EffectRoll.NONE, save_ability=None, dc=None, half_on_success=False,
    repeat_save=False, attack_bonus=None,
    damage=(), healing=None, temp_hp=None, conditions=(), instances=None,
    action_type=None, concentration=False, spends_use=True, spell=None, notes=(),
    trigger=None,   # a CombatTrigger (Phase 6, model/content/combat_triggers.py)
)
Dice(1, Die.D8) + 4 == Dice.parse("1d8 + 4")   # was with_bonus("1d8", 4), removed after the dice plan
```

- `from_dict` still reads logs from before: hit points as plain dice text,
  cantrip steps as pairs, and one `"condition"` (read as `conditions`).
- `spends_use=False` on a spell's effect: a later step of one casting (Ice
  Knife's explosion), which spends no slot, action or cast.

### A spell's entry

```json
"Scorching Ray": [
  {"roll": "attack", "damage": [{"dice": "2d6", "damage_type": "Fire"}],
   "instances": {"count": 3, "upcast": 1, "noun": "ray"}}
],
"Command": [
  {"name": "Command: Grovel", "roll": "save", "save_ability": "Wisdom",
   "conditions": [{"name": "Prone"}]},
  ...
],
"Divine Smite": [
  {"damage": [{"dice": "2d8", "damage_type": "Radiant", "upcast": "1d8"},
              {"dice": "1d8", "damage_type": "Radiant", "when": "the target is a Fiend or an Undead"}]}
],
"Alarm": []
```

### The picker (`combat/fight/picker/`)

- `spell_options(spell, char)`: `None` → the text reading; `[]` → a row that
  only spends the cast; else one row per effect. Every spell row carries
  `spell_name`; `counts_uses` says whether it spends a cast. `spell_option` is
  the first row.
- `feature_options(char, feature)`: its own rows (or the text reading), then
  `_extension_options`: each described extension's rows, spending the parent's
  uses unless the extension has its own.
- `described_feature_options` (`feature_rows.py`): a use with `spell=` takes
  that spell's effect (`spell_named`); defaults come from the effect, then the
  feature (or its parent), then the spell. Then the hooks (`adjusted`, in
  `model/content/combat_adjustments.py`).
- `described_option` (`described.py`) fills the `EffectOption`. Several conditions are joined
  with `CONDITION_JOINER` (" + ") into its `condition`; `instances` and
  `instances_upcast` give the Times count (`instances_at(slot)`); damage with a
  `when` becomes a note ("If the target is a Fiend or an Undead: 1d8 Radiant
  more (1d8 more per slot level above 1). Add it for those targets.").
- A monster's spells: a row per way to cast each (`_monster_spell_options`).

### The dialog (`combat/combat_ui_qt/use_cast/dialog.py`, applied through `conditions_mixin.py`)

- **Condition box:** "Frightened + Incapacitated" gives both; each is matched
  to a rules condition by name. One repeat-save entry per effect holds the
  first condition and `"also"` the rest; a successful save ends them all
  (`PartyAllies.py` and `Summons.py` read `also` too).
- **Times box** (Damage section): filled from the pick, and from the slot as
  it changes; Apply repeats the effect that many times against each target,
  each with its own attack roll, save and damage roll, named "Scorching Ray
  (2 of 3)" in the log. Only the first costs anything; it's one undo step
  (`_apply_custom_effects`).
- **Spending a spell row** uses `spell_name`, not the row's name.
- **A spell's or feature's own badge** (Decision 17, R125-R126): a picked
  spell or feature that gives a rules condition also gives a badge of its
  name ("Charmed" and "Friends", "Prone" and "Hill's Tumble"), with its
  card, which stands for those conditions (the record's `linked`). Taking
  it off takes them off; taking the last of them off takes it off. A
  weapon's or a monster's action gives none.
