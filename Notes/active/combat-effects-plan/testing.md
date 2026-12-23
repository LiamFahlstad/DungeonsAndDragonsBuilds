# Testing strategy and checklist

Part of the [combat effects plan](README.md).

## Testing strategy

Per step, run only the files listed here for that step, not the whole suite
and not the character-creation tests (see **Keep the overhead low** at the
top). The full suite runs later, when the user asks.

- **Model:** invalid combinations raise; `to_dict`/`from_dict` round-trips; old
  logs still read (`test_monster_combat_effects.py`,
  `test_spell_combat_effects.py`).
- **Data:** every spell entry reads and is exactly what `to_dict()` writes;
  conditions are rules conditions or the spell's own badge; cantrip steps only
  on cantrips (`spell_mechanics.py check` too).
- **Picker:** expected values from the rules text, per spell and feature
  (`test_spell_combat_effects.py`, `test_feature_combat_effects.py`).
- **Dialog:** several conditions and one repeat save, Times with one cost and
  one undo, variant rows spending the right thing, an extension spending its
  parent's uses (`tests/combat/ui/test_effect_steps.py`).
- **Golden picker rows:** `test_picker_rows.py`. Read the diff before
  `UPDATE_SNAPSHOTS=1`.
- **Phase 3:** rules tests take expected values from the Rules Glossary, and
  the `rules-checker` agent reviews the condition table. 3.1:
  `tests/combat/lasting_effects/test_active_effects.py` (the helpers; the old keys converted; an
  old-format log and the same log in the new format continued and played
  two turns, compared with each other and with what the old code showed).
  3.3: `tests/combat/lasting_effects/test_effect_modifiers.py` (the JSON form; a condition's
  modifiers; Bless, Shield of Faith and cover from their rules text, in the
  plans, the rolls, the log, the dialog's reminders; the badge ending by
  hand, timer and Concentration) and a 3.1 log replaying as a new one in
  `tests/combat/lasting_effects/test_active_effects.py`. 3.4: `tests/combat/fight/test_extra_damage.py` (the
  JSON form and its strict errors; `hit_plan` for the caster, another
  attacker, a weapon attack, one that isn't and one not known, a `when`;
  in the window a hit, a miss, a save effect, a Critical Hit, Resistance to
  Force, Times, a typed total, the monster buttons, the log lines and the
  player link, the dialog's reminders and its weapon picks; the badge
  ending by hand, timer and Concentration; the same dice without extras)
  and a 3.1 and a 3.3 log's Hunter's Mark adding nothing in
  `tests/combat/lasting_effects/test_active_effects.py`. 3.5: `tests/combat/lasting_effects/test_turn_triggers.py` (the
  JSON form and its strict errors; Heroism's and Spirit Guardians' badges
  and the rows they name; `firings` for a bearer's turn, an enemy's, an
  ally's, the caster's, a summon's, a badge on two enemies, a badge off, a
  caster gone; in the window Heroism's temp HP on its target's turns only,
  not stacking, from another's caster, undone, ended by hand and by
  Concentration; Spirit Guardians' prompts and buttons, nothing rolled by
  itself, a prompt opening the dialog picked and spending no slot, its
  Wisdom save, a creature gone or dead).
- **Phase 6:** `tests/combat/lasting_effects/test_hit_triggers.py` (new). The JSON form and its
  strict errors. `outcome_firings`' gates and modes, with expected values
  from the rules text (Hill's Tumble, Tree Club, Shield). In the window,
  each of the three hit paths fires once; Apply and Skip; one undo for
  the hit and what it triggered; one pop-up per Apply; `ask_triggers`
  off. Plus `test_turn_triggers.py`, to show 3.5's triggers didn't change,
  and the picker goldens' diff read before `UPDATE_SNAPSHOTS=1`.
- **Phase 7:** `tests/combat/lasting_effects/test_stat_changes.py` (new). The JSON form and its
  strict errors for each new modifier. Expected values from the rules text
  and the glossary's Combining Game Effects and Damage Resistance and
  Vulnerability: Mage Armor, Barkskin with and without Shield of Faith,
  two Shields of Faith, Rage, Enlarge's size in a Phase 6 gate; 7.4: Aid's
  maximum and current HP given (level 2 and 3) and taken back (above and
  below the new maximum), Bloodied by the maximum in use, one undo, Aid
  again, a dying creature coming to, Heroes' Feast's 2d10 rolled once, and
  the drop replayed. Also `tests/combat/ui/test_effect_options.py` (R89).
  7.5: the AC, Hit Point maximum and defense texts, a player's AC
  sentence, and a card before and after its badges end; the card golden
  (`tests/combat/ui/test_cards.py`) read before `UPDATE_SNAPSHOTS=1`. Each badge
  ending by hand, timer and Concentration; one undo; an old log replaying
  the same. Plus `test_effect_modifiers.py` and `test_extra_damage.py`,
  to show what Phase 3 built didn't change.
- **Phase 8:** `tests/combat/fight/test_table_rolls.py`. Each roll typed in is used as
  typed and nothing else is rolled (a stand-in `randint` fails on any die
  but the d20s expected); blank still rolls; the boxes show only where
  their roll happens; the Custom Effect and Settings dialogs still fit
  600 high (eight targets under Divine Favor; two extras on one target).
  Plus `test_extra_damage.py`, `test_hit_by_triggers.py`,
  `tests/combat/ui/test_settings.py` and `tests/combat/ui/test_fast_play.py`. 8.4-8.6
  in the same file (Set initiative and its undo, a roll per Times copy, a
  typed Hit Point maximum, dice Hit Points left to a button);
  `tests/codebase/test_roll_sites.py` keeps principle 13 for new code (8.7).
- **Phase 9:** per step, the tests of the sources it changes, with
  expected values from their rules text (not the code's output),
  `effects.py check`, and the picker goldens' diff read before
  `UPDATE_SNAPSHOTS=1`. A step that adds a field follows the checklist
  below. 9.2, 9.4 and 9.5 also run `test_effect_modifiers.py`, to show
  the badges' modifiers didn't change. After a step,
  `effects.py coverage` gives the new counts for "Coverage".
  9.2: `tests/combat/lasting_effects/test_always_on_modifiers.py` (the gates' JSON form and
  refusals; each feature and Magic Resistance from its rules text; the
  dialog's, a repeat and a Concentration save in the window), plus
  `test_roll_sites.py` and `test_combat_ui_structure.py`. 9.3:
  `tests/combat/fight/test_attack_action.py` (each Extra Attack's count, an extension's
  through a built Fighter 18, the weapon rows before and after the Action,
  Action Surge before and after acting and through the dialog). 9.1:
  `tests/combat/lasting_effects/test_strike_triggers.py` (each strike's trigger and rows; Thum's
  Sneak Attack in the window: its dice, twice on a Critical Hit, once a
  turn; Kivi's Push and Punch and Grab, once a turn), plus
  `test_weapon_mastery.py`, `test_hit_triggers.py` and the picker goldens;
  `tests/combat/fight/picker/test_now_rows.py` (R174's rows through the picker). 9.4:
  `tests/combat/fight/test_auras.py` (Aura of Protection's distance, owner, enemies,
  Incapacitated, two Paladins, Aura Expansion; Pack Tactics' allies; both
  through Fight on the map). 9.5: `tests/combat/fight/test_damage_outcomes.py`
  (Evasion's save outcomes and exception, Uncanny Dodge's halving, a
  structured Regeneration's reminder). 9.6: `tests/combat/fight/test_ends_early.py`
  (each source's ending in the window, casting Invisibility on oneself
  keeping it, a badge without EndsWhen staying). 9.7:
  `tests/combat/fight/picker/test_later_steps.py` (the later rows' cost and badges; a moved
  mark held by, and ended with, the casting's concentration). 9.8:
  `tests/combat/fight/picker/test_items.py` (each potion from its text; Kivi's potions as
  picker rows; drinking one in the window). 9.11:
  `tests/combat/fight/picker/test_weapon_cantrips.py` (WeaponAttack's JSON form and
  refusals; a row per melee weapon with its bonus and damage; the extra
  dice and the leaping fire at levels 4, 5, 11, 17; True Strike's
  spellcasting modifier; the row with no weapon known; Thum's Booming
  Blade in the window giving Vex and asking Sneak Attack), plus the
  picker goldens, `test_weapon_mastery.py` and `test_strike_triggers.py`.

## Checklist: adding a field to the model

1. The field on the dataclass, with `__post_init__` checks.
2. `to_dict` / `from_dict` (strict, and tolerant of older logs if it replaces
   something).
3. The picker: what `_described_option` / `_effect_amounts` do with it, or the
   note it makes.
4. The dialog, if it changes what Apply does.
5. The rubric in the skill, with an example.
6. Tests: validation, round-trip, one real source using it, and the golden
   rows diff read.
7. If notes said this before: update those sources.
8. Update this plan's Status and, if the design moved, Revisions.
