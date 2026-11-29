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
