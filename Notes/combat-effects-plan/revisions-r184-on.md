# Revisions R184 onwards (phases 9-10; add new ones here)

Part of the [combat effects plan](README.md).

Better solutions found while building, numbered R1 onwards across four files: [R1-R65](revisions-r001-r065.md), [R66-R124](revisions-r066-r124.md), [R125-R183](revisions-r125-r183.md), [R184 onwards](revisions-r184-on.md). New revisions go at the end of the last one.

- **R184. Saves at other times** (2026-11-29, step 9.10). The plan listed
  a **Field** per pattern; built as one value in the field that was there:
  `repeat_save` is `True` or a `RepeatSave(on_damage, on_fail)`
  (`combat_effects/combat_effect.py`), so no new `CombatEffect` or
  `EffectOption` field (`effect_options.py` is at its line cap) and an old
  log's `true` reads as it did; the picker's golden shows a RepeatSave as
  its dict. The target's repeat save record keeps `on_damage` (a mode) and
  `on_fail` (condition names) only when set, so older records are
  unchanged. The rolling moved out of `ConditionsMixin._roll_repeat_save`
  (the mixin was at 997 of its 1000 lines) into a Qt-free
  `combat/fight/repeat_saves.py` (`roll_repeat`, `escalate`, `reminder`,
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
  (`combat_effects/combat_effect.py`), for an `attack` with no
  `attack_bonus`. The picker doesn't take the weapon row itself: the
  spell's row (its cost, Concentration, badge and later steps) is made
  once per weapon of the caster's that fits, with that weapon's attack
  bonus and damage (`combat/fight/weapon_rows.py`, `with_weapon_rows`),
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
- **R186. Answers before the damage** (2026-11-30, step 9.11). The plan
  said "a before-damage `TAKES_DAMAGE` with a damage-type gate"; built as
  an event of its own, `TriggerEvent.WOULD_TAKE_DAMAGE`, since it fires
  somewhere else (before the damage, on the creature damaged, with no
  other creature needed) and `TAKES_DAMAGE` keeps its "after, against the
  one that dealt it" (Hellish Rebuke). The gate is
  `CombatTrigger.damage_types` (`combat_effects/triggers.py`),
  refused on any other event; a part of no type (a total typed with none)
  asks "if it's Fire damage" instead of passing over the row.
  - **Where it's asked.** In `DamageMixin._deal_damage`, the one place
    every damage goes through (the Damage field, the Custom Effect
    dialog's attacks and saves, a monster's button), before
    `_drops_to_instead`, so a Resistance it gives can also keep its owner
    off 0. `_before_damage` asks in a pop-up of its own (AUTO rows
    applied), inside the hit's undo step; with `ask_triggers` off, a
    turn-column button, and the damage lands as it is (as
    DROPS_TO_ZERO's). A hit's `HIT_BY` answers still come first, so Shield
    spends the Reaction and Absorb Elements isn't asked after it.
  - **The rows are found Qt-free** (`coming_damage_firings`, on a
    `ComingDamage` outcome: the damage halved if saved, the types it would
    deal, leaving out an Immunity), in a new
    `combat/lasting_effects/damage_firings.py`; `drop_firings` moved there too,
    keeping `triggers.py` under its cap (1143, now 1120).
  - **One reduction for both.** `damage_reduction` goes with `HIT_BY` or
    `WOULD_TAKE_DAMAGE` now; `settle_answered_hit`'s rolling loop is
    `answered_reduction` (`combat/fight/attacks.py`), used by the hit's
    answers and the damage's, with the pop-up's box for a roll made at the
    table (`tests/codebase/test_roll_sites.py` lists it under its new name).
  - **Content.** Absorb Elements: each type's row is gated by that type,
    and its "give back what it would have halved" note is gone. Stone's
    Endurance ("When you take damage") moved from `HIT_BY` to the new
    event, so it answers a failed save's damage too, and its "pick it by
    hand" note is gone. Superior Hunter's Defense described: a row per
    damage type, a Resistance badge until the end of the current turn.
    The picker goldens changed only for Absorb Elements (the caster and
    Hanna).
  - **Found and fixed:** DI-118 (the Deflect Attacks tests patched
    `turn_panel.roll_dice`; they patch `attacks.roll_dice` now), and the
    two Green-Flame Blade tests in `tests/combat/lasting_effects/test_spell_step_triggers.py`,
    left stale by R185: the attack row deals the Shortsword's hit now.
    DI-127's two Armor of Agathys failures are still there.
  - Not built: Protective Field's "you or another creature you can see
    within 30 feet of you takes damage" (an ally's row answering damage to
    another creature), which waits with Psionic Power.
- **R187. Attacks with the weapon just used** (2026-11-30, step 9.11).
  The plan said "an attack with the weapon just used (as Green-Flame
  Blade's), fired after the weapon attack hits *or* misses"; built on
  R185's `WeaponAttack` rather than beside it, with two flags:
  `just_used` (the weapon of the attack that triggers the row) and
  `unarmed` (an Unarmed Strike will do too), and one event,
  `TriggerEvent.HIT_OR_MISS`, since HIT and MISS are one trigger each and
  two rows per weapon would double the picker's.
  - **A feature's weapon rows.** `_described_feature_options` makes a
    row per weapon as a spell's does (`with_weapon_rows`). For
    `just_used`, each weapon's row gets that weapon as its trigger's
    `after`, so the gate that was there (`after` matches the attack's row
    or weapon, R185) does the "same weapon": a Longbow shot offers Horde
    Breaker (Longbow), a Booming Blade with the Shortsword Horde Breaker
    (Shortsword). The effect itself names no `after` (`CombatEffect`
    refuses one, and a trigger that isn't the owner's own attack), so
    `trigger_problems` has nothing to check. An attack typed in, whose
    weapon isn't known, offers none (`picked_only`, as a mastery's), and
    the Unarmed Strike's row is no weapon attack.
  - **Asked as itself, counted as its feature.** Every row per weapon had
    the feature's name, so `outcome_firings` kept only the first weapon's
    (Retaliation's Greataxe, never its Handaxe). A triggered weapon row of
    a feature is now named by its shown name ("Retaliation (Handaxe)"),
    with `TriggerRow.counted_as` the feature, which a once-per-turn use
    counts (`once_name`); the dialog's pick matches a row's shown name
    too, for Edit.
  - **Found and fixed while building:** a row never fires after its own
    attack (Horde Breaker's attack is made with the same weapon, and its
    once-a-turn use is only marked after it's applied); a row aimed at
    another creature (Cleave too) is asked though the hit dropped the
    first target, which only says where it starts from.
  - **Moved, not grown.** `effect_options.py` was at its cap (1982):
    `free_castings_first` and `trigger_row_what` moved to a new
    `combat/fight/trigger_rows.py`; the cap is 1941 now.
  - **Content.** Horde Breaker (`HIT_OR_MISS`, `attacks=WEAPON`,
    `once_per_turn`, `when` "it's your turn", `aim=ANOTHER`; the 5 feet
    and "not attacked this turn" a note, 9.14) and Retaliation
    (`TAKES_DAMAGE`, `within_ft=5`, its activation's Reaction, a row per
    melee weapon and the Unarmed Strike). No party member has either, so
    no golden changed.
  - Not built: Stalker's Flurry's Sudden Strike (writable but for its
    `after` Dreadful Strike, another feature's row; 9.17), Soul of
    Vengeance (an answer to another creature's attack roll, gated by its
    owner's badge on it).
- **R188. A cast takes over a hand-typed badge it gives modifiers to**
  (2026-12-11, Q32, DI-079). `give_effect_conditions`
  (`combat/fight/effects_given.py`) counts a badge the target already had
  as the effect's own, an `applied` row and a badge link, when the pick
  gives that badge modifiers: a hand-typed Bless then Blessed by a cast
  loses its 1d4 when the caster's concentration ends. A condition with no
  modifiers it gives (a Paralyzed from elsewhere before Hold Person) stays
  whoever gave it, as before (`tests/combat/fight/test_effects_given.py`).
- **R189. The Cursed Harald fight's stat blocks, a Death Burst aimed at
  others** (2026-12-17). Going through the Curse of the Lich encounter
  `cursed_harald` in the cards view:
  - **`TriggerAim.OTHERS`**: the creatures near it the GM picks, and not
    it. Curse Burst (Curse Channeler of the Black Tongues) was a
    `DROPS_TO_ZERO` save row, and `drop_firings` aims every such row at its
    owner, so it rolled the save for the dying channeler itself. OTHERS
    needs no other creature in the event (`CombatTrigger` allows it on any
    event), always asks, and offers everyone alive but the owner, as
    ANOTHER does. `drop_firings` now leaves out only a row that keeps its
    owner up (`drops_to`) when it's killed outright: a Death Burst goes off
    either way. Picked by nobody, it isn't used (the status line says so).
    This is the trigger DI-110 asks for once catalog Death Bursts get
    effects.
  - **The turn column's button for an ability that makes another attack**
    (a legendary "Lightning (Costs 1 Action)", "Guard the Black Tongues")
    spent the legendary action and rolled nothing (DI-081's workaround). It
    now rolls the attack it makes (`action_it_uses`, the picker's own
    lookup) and shows that attack's numbers.
  - **A damage type to choose in a stat block** (`CombatDamage(dice, None,
    choices)`): `damage_text` writes "Bludgeoning or Lightning damage"
    instead of refusing it. Harald's Lightning and Harat's Thunder use it in
    place of a note.
  - **`SavingThrowEffect.push`**, passed to its row: Harat's Thunderclap
    pushes on the battle map.
  - **A monster's Reaction row** says `action_type=ActionType.REACTION`
    (Black Mending, Shield of Stonehill): `reaction=True` alone gated the
    row but nothing spent the Reaction, so it was offered again and again
    in one round. That gap is closed too (DI-167): a row whose Reaction
    only its trigger says (`TriggerRow.reaction_unsaid`) has it spent as
    it's applied from the pop-up, and its turn-column button opens the
    dialog costing the Reaction.
  - **Content.** Vold's Warlord's Fury (a `BLOODIED` self badge with
    Advantage on attack rolls), Greypaw's Bite Prone save (`HIT`,
    `after="Bite"`, Medium or smaller; Greypaw at CR 3 too, DI-147), Harat's Too Stubborn to Fall
    (`drops_to=1`) and Shield of Stonehill (`ATTACKS`, a badge of
    Disadvantage on that roll), and the spells Vold casts: Bane (a `-1d4`
    `D20Bonus`) and Blindness/Deafness (a row per condition, repeat save).
  - Not built: Black Mending's "an attack roll against Harald" and Shield
    of Stonehill's "against an ally within 5 feet of him" are `when`s, so
    they ask at every enemy attack roll the simulator makes (no gate on
    the attack's target yet); Guard the Black Tongues' Advantage and
    Greypaw's Stonehill Guardian (taking an ally's damage) are the GM's.
- **R190. The Use / Cast dialog keeps up with the model** (2026-12-17).
  A sweep of every described row of the Cursed Harald and Black Tongues
  ritual fights, and every described spell, through the real dialog
  (pick, Apply) found two fields the form still left to the GM:
  - **A damage type to choose** (`CombatDamage.choices`,
    `EffectOption.type_choices`) reached only a triggered row
    (`picked.py`); the dialog emptied its type box and listed all 13
    types, so Chromatic Orb, Sneak Attack, Divine Spark's harm, Deflect
    Attacks' redirect and Harald's and Harat's hammers were each refused
    with "Damage needs a type". The type box now offers only the row's
    choices (every type again once the GM types another name). Choosing
    stays the GM's: nothing is preselected.
  - **Damage only some targets take** (`CombatDamage.when`: Divine
    Smite's 1d8 more for a Fiend or an Undead, a charge's or "if the
    target is a Humanoid" rider) was a note ("Add it for those
    targets"), added by hand after Apply. It is a row's
    `EffectOption.conditional` now (`ConditionalRoll`: when, roll,
    upcast; cast at a stat block's level like the rest). The dialog shows
    a line per part under Damage, "+1d8 Radiant if the target is a Fiend
    or an Undead:", with a box per target, none ticked; the preview
    names who gets it. Apply rolls it once for the ticked
    (`form.roll_conditional`, twice over for an attack, again for each
    of the Times) and adds it to their damage before a hit's extras,
    Deflect Attacks' reduction and the save's halving
    (`CustomEffect.conditional_on`).
  - Not changed: a row the trigger pop-up applies straight away still
    leaves its conditional damage out (it has no per-target question);
    Edit opens the dialog, which asks. A monster's at-will action with
    nothing to apply (Spellcasting: Thaumaturgy) is still refused, as
    using it spends nothing the dialog tracks (the turn panel spends a
    monster's Action).
- **R191. Skipping a Reaction does nothing** (2026-12-17, Decision 28).
  `_answer_firings`, which every pop-up goes through (a hit, an attack
  roll about to be made, damage about to land, a drop to 0, a failed
  save), no longer logs "X didn't use Y on Z" for a declined row that
  takes a Reaction (`TriggerRow.takes_reaction`: its action, or
  `CombatTrigger.reaction`). Checked that a Reaction can always be
  skipped: the rule-based firings never make one AUTO (`_mode`,
  `_firing`); the pop-up has Skip, Esc and a box per row; with
  ask_triggers off, and for Opportunity Attacks, it's a turn-column
  button, which logs nothing and goes as the turn moves on. The one
  path that could have applied one unasked, a badge's WhenHit row
  (Armor of Agathys, Fire Shield: neither a Reaction), now asks if its
  row takes a Reaction.
