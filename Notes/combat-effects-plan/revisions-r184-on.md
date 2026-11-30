# Revisions R184 onwards (phases 9-10; add new ones here)

Part of the [combat effects plan](README.md).

Better solutions found while building, numbered R1 onwards across four files: [R1-R65](revisions-r001-r065.md), [R66-R124](revisions-r066-r124.md), [R125-R183](revisions-r125-r183.md), [R184 onwards](revisions-r184-on.md). New revisions go at the end of the last one.

- **R184. Saves at other times** (2026-11-29, step 9.10). The plan listed
  a **Field** per pattern; built as one value in the field that was there:
  `repeat_save` is `True` or a `RepeatSave(on_damage, on_fail)`
  (`Model/Content/CombatEffect.py`), so no new `CombatEffect` or
  `EffectOption` field (`effect_options.py` is at its line cap) and an old
  log's `true` reads as it did; the picker's golden shows a RepeatSave as
  its dict. The target's repeat save record keeps `on_damage` (a mode) and
  `on_fail` (condition names) only when set, so older records are
  unchanged. The rolling moved out of `ConditionsMixin._roll_repeat_save`
  (the mixin was at 997 of its 1000 lines) into a Qt-free
  `Combat/Fight/repeat_saves.py` (`roll_repeat`, `escalate`, `reminder`,
  `spend_legendary_resistance`), run as a Step; `roll_repeat_save` takes
  `on_damage` and combines the modes (Advantage and Disadvantage cancel,
  `combined_mode`).
  - **Sleep** (`on_fail=(UNCONSCIOUS,)`). Its Incapacitated lasts until
    the end of the target's next turn, and the second save is "at which
    point", but the turn's timers tick before its saves, so the
    Incapacitated was gone (and the Sleep badge, left standing for
    nothing, with it) before any save. So `_pass_turn` rolls the
    *escalating* saves (`escalates`) before the timers tick, and the rest
    after, as before. The Sleep badge lost its `until`: it lasts until
    something ends it (damage, its caster's Concentration, the GM), and on
    a failure it stands for the Unconscious too (`escalate` links the
    on_fail conditions to every badge that stood for the record's
    conditions), so waking takes Unconscious off and leaves the target
    Prone, as the condition's rules say. A success ends Incapacitated and
    Sleep. The record is dropped after the one save either way.
  - **Tasha's Hideous Laughter** (`on_damage=ADVANTAGE`). `deal_damage`
    lists the badges whose save the damage asks for
    (`DamageDealt.damage_saves`, from `active_effects.damage_saves`), and
    `DamageMixin._damage_saves` rolls each after the Concentration save, in
    the hit's undo step; the roll isn't cached as a turn's is.
  - **Players and the setting.** A player's save (or a monster's with
    `monsters_roll_turn_dice` off) is a reminder: at the turn's end in the
    turn column ("DC 15 Wisdom save to end Incapacitated, or
    Unconscious"), and on damage a GM-only log line, since the hit's own
    status line comes after it and would hide a status reminder. What the
    GM does with the result is by hand (Q72).
  - Not built: the escape checks (Entangle, Ensnaring Strike: an action of
    the bearer's against the giver's DC), a gate on a repeat save (R183),
    and saves counted over several turns (Contagion's three, Flesh to
    Stone's).
- **R185. Attacks with the weapon used in the casting** (2026-11-29,
  step 9.11). The plan's **Field** "an attack with the weapon used in the
  casting, taking the wielder's weapon row" is `CombatEffect.weapon`, a
  `WeaponAttack(melee, proficient, spellcasting, damage_type)`
  (`Model/Content/CombatEffect.py`), for an `attack` with no
  `attack_bonus`. The picker doesn't take the weapon row itself: the
  spell's row (its cost, Concentration, badge and later steps) is made
  once per weapon of the caster's that fits, with that weapon's attack
  bonus and damage (`Combat/Fight/weapon_rows.py`, `with_weapon_rows`),
  "Booming Blade (Shortsword)" in `row_name` while `name` stays the
  spell's, so a later step's `after="Green-Flame Blade"` still finds it.
  The cantrip's extra dice are the effect's own `damage`
  (`CombatDamage("0", FIRE, cantrip=...)`), added after the weapon's and
  left off while "0". `spellcasting` swaps the sheet's ability part
  (the first, "Str Mod" or "Dex Mod", of the weapon's attack and damage
  breakdowns) for the spellcasting modifier, so a magic weapon's +1 and a
  Fighting Style's bonus stay. `damage_type` (True Strike's Radiant) is a
  note to retype the Damage box, not a type choice the dialog would
  insist on.
  - **What comes after a weapon's attack follows the spell's.** An
    `EffectOption.weapon` (a weapon's own row too) goes on the hit's
    `AttackOutcome.weapon` (`picked.attack_made_with`, which also took the
    kind and row out of `_apply_effect_to_targets`, at its line cap), and
    a trigger's `after` matches the row or the weapon: Thum's Booming
    Blade with his Shortsword gives Vex and asks Sneak Attack, whose
    damage takes the Shortsword's type (`_hit_weapon_type` reads the
    weapon first). The row's range is the weapon's
    (`pick_attack_range`). A Times copy drops the pick, so it keeps the
    row but not the weapon (rare: a cantrip's one attack).
  - **Moved, not grown.** The weapon rows' code (`weapon_rolls`,
    `weapon_option`, `has_mastery`) moved from `effect_options.py` into
    `weapon_rows.py` beside the new rows; `effect_options.py`'s cap is
    1982 now (2031).
  - **Found and fixed:** `_at_cantrip_level` swapped the first die for the
    step's, and dice `"0"` has none, so Green-Flame Blade's leaping fire
    stayed at the modifier alone past level 5 (now 1d8 + modifier, 2d8,
    3d8). No party member is level 5 yet, so no golden showed it.
  - Not built: Telekinetic Master (waits for Telekinesis and its
    feature), and "an attack with the weapon just used" (Horde Breaker,
    Sudden Strike, Retaliation), a trigger's row that could take the hit's
    `weapon` now.
