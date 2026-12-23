# Revisions R125-R183 (phases 6-10)

Part of the [combat effects plan](README.md).

Better solutions found while building, numbered R1 onwards across four files: [R1-R65](revisions-r001-r065.md), [R66-R124](revisions-r066-r124.md), [R125-R183](revisions-r125-r183.md), [R184 onwards](revisions-r184-on.md). New revisions go at the end of the last one.

- **R125. A spell's badge stands for the conditions it gave** (Decision 17).
  `_give_spell_badge` runs after a target's conditions are given in
  `_apply_effect_to_targets`: for a pick with a `spell_name` (a feature's
  use that casts a spell too) whose conditions include a rules condition
  and not the spell's own name (Bless's badge already is the spell), it
  gives the spell's badge with its card (`describe(..., SPELL)`), not
  counted in the fight's condition stats (`_add_condition_to(counted=
  False)`), and `link_badge` writes the conditions on its record as
  `linked` (`NotRequired`, so older records and logs read as linking
  nothing). `_remove_condition_from` (both now in `combat/fight/cascade.py`,
  `add_condition` and `remove_condition`) does the rest both ways: a badge taken
  off takes off what it stood for, unless another badge stands for it too
  (Friends and Charm Person both on a Charmed target) or it's Unconscious
  at 0 HP; a condition taken off is struck from every badge's `linked`
  (`linked_badges_left_without`), and a badge left standing for nothing
  goes. So a failed repeat save, a timer, a concentration ending and a
  right-click all take both, in one undo step, each logged as it goes. Only
  conditions the spell newly gave are linked, as `applied` does for
  concentration: a Charmed given by hand before stays when the spell's
  badge goes, so it gets no badge. The condition's own badge keeps the
  spell's card as its tooltip, and its click still shows the rule.
  A log replayed into a new window restores both badges but not the link
  (the replay restores conditions, as with other records); the saved fight
  state keeps it. `tests/combat/fight/test_linked_badges.py`.
- **R126. A feature's badge too** (Decision 17, Q62). `_give_spell_badge`
  is `_give_pick_badge`: a pick of kind FEATURE that isn't casting a spell
  gives a badge of the row's name (`option.name`: "Turn Undead", "Hill's
  Tumble", an extension's own name rather than the parent whose uses it
  spends) with the feature's card (`_feature_condition_tooltip`,
  `FEATURE_BADGE_COLOR`), linked the same way. `_picked_feature` finds the
  feature object by the row's name, then by `feature_name`; the badge
  card lookup in `_describe_effect_condition` uses it too, so an
  extension's condition badge now shows the extension's card, not its
  parent's. A trigger's Apply goes through the same path, so Hill's
  Tumble's Prone from a hit logs one more line ("Ogre gains Hill's Tumble
  from Kivi Jätti"; `tests/combat/lasting_effects/test_hit_triggers.py` updated). A weapon's or a
  monster's action (Tree Club's Prone rider) gets none: its rider is plain
  in the log.
- **R127. `DROPS_TO_ZERO` is asked before the damage, not after** (6.6).
  "Drop to 1 Hit Point instead" means the creature never reaches 0: no
  Unconscious, Concentration kept (its save from the damage still asked),
  no knockout in the stats or on the player link. So `_deal_damage` first
  works out whether the whole hit (every damage type, after the save's
  half, Immunity, Resistance and Vulnerability, then Temporary Hit Points)
  would drop its target to 0 (`_drops_to_instead`, with the pure
  `_damage_after_defenses`, now `combat/fight/damage.py`'s
  `damage_after_defenses`), and asks then, in a pop-up of its own as
  `_before_hit` does; what it applies goes through `_apply_row` (the use is
  spent and logged), inside the hit's undo step. The damage is then dealt
  with a `floor` (`_damage_target(floor=)`): Hit Points don't go below it,
  so the damage lines log the real `hp_delta` and `knockout: false` and
  replay as they are, with no new log action. A line "Ymira drops to 1 Hit
  Point instead of 0" follows. Asked once per hit: its other damage types
  are held at the floor too. A floor higher than the creature's Hit Points
  (Relentless Rage's twice the Barbarian level) raises them, as its text
  says ("your Hit Points instead change to").
- **R128. `CombatEffect.drops_to`, a number, with a `DROPS_TO_ZERO`
  trigger only.** The feature works out its own number (principle 5):
  Relentless Endurance's 1, Relentless Rage's `2 * level`. Picked by hand
  (the setting off, so it was a turn-column button, or the GM noticed
  late) for an owner at 0 Hit Points that isn't dead, it brings them back
  up to that many through `_heal_target` (logged as regaining
  consciousness); its row's note says so. Relentless Rage's DC 10
  Constitution save, 5 higher per use since a rest, is its trigger's
  `when`: nothing counts the uses, so the GM rolls it.
- **R129. Killed outright is a gate, though the simulator doesn't kill
  outright** (DI-002). The damage past 0 is known before it's dealt, so a
  `drop_firings` row isn't offered when it's at least the Hit Point
  maximum in use, and the status line says why ("Relentless Endurance: not
  when killed outright (45 damage past 0, Hit Point maximum 45)"). The
  creature still drops to 0 and dying, as before; DI-002 stays open.
- **R130. `REDUCES_TO_ZERO` is a `KnockoutOutcome(source, target)` from
  `_deal_damage`, collected with the Apply's other outcomes** (after its
  `DamageOutcome`), its rows the source's. Its target is usually dead, so
  the dead-target gate doesn't apply to it. A new gate,
  `CombatTrigger.enemy_only` (for the events with another creature in
  them), checks the two are on different sides (`on_party_side`): Dark
  One's Blessing's "you reduce an enemy to 0". Its row is
  `optional=False`, `spends_use=False`, `targets_self` with its
  `temp_hp`, so it's AUTO: Wrenna's 6 Temporary Hit Points are given as the
  Apply ends, in its undo step. Its "someone else reduces an enemy within
  10 feet of you" is a note for now (Q63). The pop-up says what a row
  gives in words ("6 Temporary Hit Points", "Drops to 1 Hit Point
  instead"; `_trigger_row_what`).
- **R131. `BLOODIED` is a `BloodiedOutcome(target, source)` from
  `_deal_damage`**: damage that leaves its target Bloodied, when it wasn't
  before the hit, and not at 0 Hit Points ("become Bloodied but aren't
  reduced to 0 Hit Points from taking damage"), collected with the Apply's
  outcomes. Its rows are the target's own and fire on itself, so the
  "its own damage" check doesn't apply to it. Not from healing or a
  maximum that rises (Bloodied then goes, not comes), nor from a log being
  replayed. The one source here is the Necromancer's Harvest Undead
  (level 10: a Reaction, healing the Wizard level, `targets_self`; the
  Undead it drains is a `when` and a note, dealt by hand). The homebrew
  monsters' "While Bloodied" traits (Bloodied Frenzy) are a state, not a
  trigger: they'd be a badge modifier, not this.
- **R132. `ROLLS_INITIATIVE` is an `InitiativeOutcome(char)` per combatant,
  resolved once as `_start_combat` ends** (6.7), through the same
  `_resolve_attack_triggers` as a hit's: AUTO rows applied, the ASKs in one
  pop-up headed "Rolling Initiative can trigger:", or turn-column buttons
  with the setting off. Its rows fire on their owner (with Bloodied's and a
  failed save's, `_OWN`). A row that only heals or gives uses back isn't
  offered when it would give nothing (full Hit Points and no use spent),
  so a rested party is asked nothing and Uncanny Metabolism's once-a-day
  use isn't spent for nothing. Not from a fight continued from a log (no
  one rolls), nor a summon's own roll mid-fight (nothing here needs it).
- **R133. `CombatEffect.regains: tuple[CombatRegain, ...]`, on a
  `targets_self` row.** `CombatRegain(feature, up_to=None, count=None)`
  covers every "regain on Initiative" here: all (Uncanny Metabolism,
  Persistent Rage), until N are left (Superior Inspiration 2, Perfect
  Focus 4, Evergreen Wild Shape 1: "if you have no uses left, one"), at
  most N (Ever-Ready Shot 1). `regained_uses(char, regain)` counts what it
  would give now; the dialog gives each back with a
  `REGAIN_FEATURE_CHARGE` line, as a rest does, so the party's history
  replays it. Psionic Reserves isn't described: Psionic Power has no uses
  counted to give back.
- **R134. A use-free extension row says `spends_use=False`.** Ever-Ready
  Shot, Superior Inspiration and Persistent Rage are extensions of the
  feature they give uses back to, and an extension without uses spends its
  parent's: applied, Ever-Ready Shot spent an Arcane Shot and gave it
  back (found by its window test). The rubric says so now.
- **R135. `USES` is a `UsesOutcome(owner, target, row)` from the dialog's
  apply**, for every living target of a described pick, hit or miss,
  collected with the Apply's outcomes: a row whose `after` names the row
  picked fires against that target. `USES` joins the events with another
  creature in them (`largest_target`, `aim`).
- **R136. `CombatTrigger.aim` (`TriggerAim`: TARGET, ANOTHER,
  ALSO_OTHERS).** Green-Flame Blade's fire goes on a different creature,
  Ice Knife's explosion on its target and those near it: the simulator
  doesn't know who's near, so a row aimed past its target always asks,
  and the pop-up lists everyone else alive but its owner under its line
  (`HitFiring.others`, filled by `_answer_firings`): one to pick for
  ANOTHER (checking one unchecks the rest), any to add for ALSO_OTHERS.
  Apply applies the row to each (`_use_trigger(targets=)`); ANOTHER with
  none picked isn't used and the status line says so. A turn-column
  button for ANOTHER opens the dialog on the creatures right-clicked
  (not the one hit), or asks for one first.
- **R137. A spell's `after=` row follows only the casting picked**
  (`TriggerRow.spell`). A hit typed in has no row, and a monster's rider
  asks "if it was Tree Club" then (R74); a spell's later step would have
  asked about Green-Flame Blade on every hit Clover or Thum typed in. The
  casting is always picked in the dialog, which knows the row.
- **R138. `FAILS_SAVE` is asked from `_roll_effect_save`, before Legendary
  Resistance**, in a pop-up of its own (the answer decides the save), for a
  save the dialog rolled (a typed total was rolled at the table, so its
  reroll is too) that wasn't an automatic failure.
  `CombatEffect.reroll_save` is the bonus: the window rolls the save again
  (its modifiers count) and adds it, or takes the new total typed in the
  pop-up's box, logs "Sylvaine rerolls the save with Indomitable: 5 + 18 =
  23, makes it", and the save is what the new roll says. Saves rolled
  elsewhere (a monster's end-of-turn repeat save, a monster's
  Concentration save) don't ask: no monster here has such a row.
- **R139. What 6.7 leaves.** Booming Blade's "if the target willingly
  moves" stays a row picked by hand (position, principle 8). Weapon
  Mastery (Q38) is its own step, 6.9: eight properties, each a `HIT` or
  `MISS` row on the weapon. `CASTS_SPELL` has no source in the parties
  (Arcane Ward, Disciple of Life are for other builds). Diamond Soul's
  reroll spends a Focus Point, another feature's use (Q64).
- **R140. "A stated reason not to" is `Feature.untriggered`**, a class
  attribute beside the feature's code (6.8), not a list in the tool: the
  reason travels with the feature, and an agent writing its
  `combat_effects()` sees it. It isn't shown in the picker: the row's
  notes already say when to pick it by hand.
- **R141. `effects.py triggers --campaign X`** lists the party's
  features (each class once, extensions too) whose improved description
  has a fact whose key starts with "Trigger" (an option's too: "Hill's
  Tumble: Trigger") and that have neither a row with a trigger nor
  `untriggered`, and exits 1 if any; `--all` shows the triggered and the
  reasoned ones as well. `coverage` adds the feature rows with a trigger
  and the Trigger facts triggered, left to the GM and to do.
  `tests/tooling/test_skill_scripts.py` runs `triggers` for both parties. Features
  that say "When you ..." only in their plain text, with no improved
  description, aren't seen: a feature agent writing one's facts then sees
  it.
- **R142. The parties' eight were all left to the GM**, each for a reason
  the rubric now lists: Sacred Weapon (the Attack action isn't an event),
  Combat Inspiration (twice: the die is spent by the creature with the
  badge, Q57), Warding Flare (before an attack is rolled; Q65), Slow Fall
  (falling), Jolt to Life (changes a casting of Spare the Dying), Luck (a
  natural 1, rerolled at the table) and Lethargy Resilience (the player's
  own end-of-turn save). The three with a trigger were already built
  (6.3, 6.5, 6.7). No `feature-combat-effects` run was needed for eight.
- **R143. A mastery is the weapon's, not a feature's** (6.9). The eight
  properties are written once, in `engine/items/weapon_mastery_effects.py`
  (`mastery_effects(weapon, character)`, Qt-free, the 2024 Player's
  Handbook text as `MASTERY_RULES`: the Rules Glossary has no entry), and
  the picker adds the row under each weapon its wielder has the mastery of
  (`AbstractWeapon.has_mastery`): "Longsword: Sap", kind WEAPON, `after=`
  the weapon, spending nothing, its tooltip the rules text (the badge's
  card). The Weapon Mastery class feature stays `[]`: it grants, the
  weapon does. Numbers come from the weapon and its wielder: Topple's DC 8
  + the attack's ability modifier (`AbstractWeapon.attack_ability_modifier`,
  new) + Proficiency Bonus, Graze's modifier (no row at 0 or less),
  Cleave's attack bonus and its die with the weapon's other damage bonuses
  but not the modifier.
- **R144. A mastery follows only the weapon picked** (as R137 for a
  spell's later step: `TriggerRow.spell` is `picked_only`, for SPELL and
  WEAPON rows). A hit typed in the main window doesn't say which weapon:
  asking "if it was Longsword" and "if it was Handaxe" on every hit Edmund
  types was the Green-Flame Blade problem again, and broke every older
  test that typed a hit for a party member with a mastery (a modal pop-up
  no test answers). Pick the weapon in the dialog (its roll can be typed
  in there) and the mastery comes.
- **R145. `once` and `by_caster`, two modifier fields, not a new
  modifier** (principle 5: "the next attack roll" was a note on Guiding
  Bolt and Vicious Mockery, and Sap and Vex made four). `D20Mode(once=True)`
  (attack rolls only) is "its next attack roll" (Sap, Vicious Mockery);
  `AttacksAgainst(once=True)` "the next attack roll against it" (Guiding
  Bolt), with `by_caster=True` "your next attack roll against that
  creature" (Vex): only the creature that gave it gets it (a `when`, "the
  attacker is Thum", with no attacker known). `used_up_by_attack(attacker,
  target)` names the badges a roll uses up, and the window ends them
  ("Ogre's Sap is used up", then the usual loss line) as each roll is made:
  in `_resolve_attack_roll` (the dialog's loop and the Attack roll field,
  rolled or typed) and a monster's button, inside that roll's undo step.
  One with a `when` isn't used up (it may not have counted). Guiding Bolt
  and Vicious Mockery have their badge now, their notes gone.
- **R146. Slow's "doesn't exceed 10 feet" is the one-badge-per-name rule**:
  a second Slow on the same creature renews the badge, so Speed stays -10.
  Vex from two wielders on one creature is one badge too, the last
  wielder's; the first's Advantage goes (Q66).
- **R147. Push and Cleave ask, Nick is a note.** Push moves nothing the
  simulator tracks: its row is a reminder (Large or smaller, `largest_target`),
  and applied it logs "Obmar uses Sulvesburg's Folly: Push on Ogre"
  (`_use_trigger` logs a row that applies nothing). Cleave is an attack
  roll aimed at ANOTHER creature (the GM picks it in the pop-up),
  once per turn; its own hit fires nothing more (no row comes after
  "Greataxe: Cleave"). Nick changes when the Light extra attack is made,
  which isn't an event: a note on the weapon's row.
- **R148. A magic weapon is a weapon of its kind** (DI-080): `has_mastery`
  compared exact types, so Thum's Halfling's Trick (a Shortsword) had no
  Vex; `isinstance` now. Thum's sheet shows "Mastery: Vex ✓" on it.
- **R149. Warding Flare's answer is a badge, not a roll mode** (6.10,
  Q65). The suggestion had the answer "set the roll's mode". A badge on the
  attacker with `D20Mode((ATTACK_ROLL,), DISADVANTAGE, once=True)` (Sap's,
  R145) does it with nothing new: `attack_plan` counts it with whatever
  else the roll has (Advantage cancels it, as the rules say), and
  `_use_up_badges` ends it as the roll is made, inside its undo step. It
  lasts until the end of the attacker's turn, for a roll that never comes.
  Picked by hand on the attacker before its roll, it works the same.
- **R150. `ATTACKS` is asked of everyone else, not of the creature
  attacked** (`attack_roll_firings(attacker, target, others, rows_of)`):
  Warding Flare is "a creature you can see within 30 feet of yourself", so
  the owner is anyone, and `AttackRollOutcome` carries the owner it's made
  for (one per creature), the attacker as the firing's target. Only owners
  with a Reaction left are looked at, and a row with no uses left is left
  out without a status line: Q42's line on every enemy roll would be noise.
  `enemy_only` keeps it to the attacks of the owner's enemies. It's in
  `TARGET_EVENTS` (the attacker is the other creature), not in
  `ATTACK_EVENTS`: the roll isn't made, so its kind and a Critical Hit
  aren't gates.
- **R151. Asked only where the simulator rolls**: the dialog's attack loop
  for a roll it makes (not one typed in its box) and a monster's action
  button, both right before `attack_plan`. The main window's Attack roll
  field holds a roll made already. With `ask_triggers` off nothing is
  asked: a turn-column button would come after the roll. Every attack
  roll now builds the picker rows of every creature with a Reaction left
  (about 35 ms for three party members): fine at the table's pace.
- **R152. `CombatEffect.uses_per_long_rest`** (Q56): a named row's own
  count of free castings, in `feature_uses_used` under the row's name
  ("Misty Step (Fey Touched)"), so Fey Touched's two castings are counted
  one by one and the sheet's cards don't change. `row_uses_most` finds the
  most from the character's features' rows, for the out-of-uses question
  (`feature_uses_left`), a triggered row's uses and the party replay
  (`ENABLE_FEATURE` counts it as it counts a feature with uses). A Long
  Rest gives them back because the replay starts after the last one;
  a Short Rest doesn't touch them. Picking the row spends no slot.
- **R153. Magic Initiate's free spell too** (not in Q56, the same text):
  "Shield (Magic Initiate)" for Clover and Dessie. Its `HIT_BY` trigger
  comes from Shield's own effect, so it is asked as she's hit.
- **R154. A free casting is asked before the spell's own**
  (`_free_castings_first` in `triggered_rows`): with both rows triggered,
  the pop-up would offer "Shield" and "Shield (Magic Initiate)" together,
  and both could be applied. While the free one has a use left it's the
  one asked; once it's spent the slot's Shield is, and the spent free row
  isn't said ("no uses left") since Shield is still offered. The picker
  keeps both.
- **R155. Warding Flare loses its `untriggered`**, and the skill's rubric
  its "before an attack is rolled" reason; it gains the `ATTACKS` row and
  `uses_per_long_rest` an entry.
- **R156. AUTO rows are applied as their hit lands** (Q67). While an
  Apply collects its outcomes (`_one_trigger_prompt`), `_after_attack` now
  also runs `outcome_firings` on the one outcome and applies its AUTO
  firings at once (`_apply_auto_firings_now`), so Thum's Shortsword with
  Times 2 rolls its second attack with the first hit's Vex and uses it up.
  The pass at the Apply's end skips the firings already applied (their
  (owner, target, row) keys, `_auto_fired`) and asks about the ASKs in one
  pop-up, as before (Q41). The status line keeps the hit's text first.
  What an AUTO row's own use triggers is resolved by itself, as it was when
  applied at the end (the collection is set aside while it's applied).
- **R157. A second hit's AUTO row is applied again when its gates let
  it**, not once per Apply as the end-of-Apply pass did: the Vex the second
  roll used up is given anew by the second hit (rules: "the next attack
  roll"), while a Sap still on the Ogre isn't given twice (the "already has
  every condition the row gives" gate) and a once-per-turn row is used once
  (`used_this_turn`, which `_use_trigger` fills as it goes).
- **R158. Q64 is a count, not another feature** (`CombatEffect.uses_spent:
  int = 1`). Every row the question named that spends a pool not its own
  (Elemental Burst, Stunning Strike, Superior Defense, Quivering Palm, the
  Battle Master's maneuvers) is, or should be, an extension of that pool's
  feature, and an extension already spends its parent's uses (R10); what
  was missing was spending more than one. `CombatCost(feature, count)`
  would have been a second way to say "whose uses". Diamond Soul isn't
  written yet; it'll be an extension of Monk's Focus too. `uses_spent` > 1
  is refused with `spends_use=False` or `uses_per_long_rest`.
- **R159. Where the count goes.** `EffectOption.uses_spent`;
  `_count_feature_use(..., count)` adds it to `feature_uses_used` and logs
  "Kaida uses Monk's Focus (2 uses)" with `{"feature_name", "count": 2}`,
  which the party replay reads (an older line without `count` is one use);
  `feature_lack(char, name, needed)` says "Monk's Focus: 1 left, 2 needed",
  so Apply asks first (`_go_ahead_anyway`); the row's lead is "17/17, 2 a
  use", its tooltip "2 needed, 1 left."; a triggered row's `uses` are the
  times it can still be used (left // count), so Q42's "no uses left" holds.
- **R160. Elemental Burst described** (Warrior of the Elements Monk 6, for
  Kivi at 6): a Dexterity save, half on a success, three rolls of the
  Martial Arts die of a type to choose (Acid, Cold, Fire, Lightning,
  Thunder, as Chromatic Orb's), the Focus save DC of its parent,
  `uses_spent=2`.
- **R161. `WhenHit(effect, attacks=MELEE, when, levels_up)`, not
  `OnTrigger(trigger, effect)`** (Q57). Both sources answer a hit on the
  bearer, and nothing in the content answers any other event from a badge;
  a general `OnTrigger` would have needed every event's gates read from a
  badge, for no source. `effect` names a `spends_use=False` row of the
  badge's spell, as `AtTurnStart` does (R49).
- **R162. Fired after the hit's damage, from the outcomes `_after_attack`
  already gets** (`badge_hit_firings(outcome, row_of)`, in
  `combat/lasting_effects/triggers.py`), not from `_before_hit`'s `HIT_BY` pass:
  it answers nothing about the hit, so it needs no modal question before
  the damage. `TurnPanelMixin._hit_firings` puts them beside
  `outcome_firings`' for both the per-hit AUTO pass (R156) and the end of
  the Apply, each once per (owner, target, row) as Q41 has it, so a Times
  2 attack's two hits deal Armor of Agathys twice (AUTO, per hit) but ask
  Fire Shield once. The owner is the bearer, the target the attacker; the
  row is the caster's (`badge_trigger_row`, through `trigger_option`), or
  the bearer's when the caster has left. AUTO when the attack is surely of
  the kind and there's no `when`; ASK otherwise ("Check: if it was a
  melee attack", "if it's within 5 feet of you").
- **R163. The slot is kept on the badge** (`levels_up`, set by
  `rolled_modifiers` as `HitPointMaximum`'s roll is, R85), because nothing
  else remembers what slot a spell was cast with (DI-078). The fired row is
  the spell's row with `slot_level` the spell's level plus `levels_up`, so
  its upcast counts: "5 + 10 Cold" with a level 3 slot.
- **R164. `CombatDamage.upcast` can be a number** ("5"), as
  `CombatHitPoints.upcast` could: `with_dice` already added a flat number.
- **R165. A monster's button says melee or ranged**
  (`MonsterAction.attack_kind`, from "Melee Attack Roll" / "Ranged Attack
  Roll"; "Melee or Ranged" is unknown), passed in its `PendingAttack` and
  its miss's `AttackOutcome`. Before this a monster's hit had no kind, so
  every melee gate asked (Q43); now only a "Melee or Ranged" one does. The
  dialog's weapon rows still say weapon or Unarmed Strike, not melee or
  ranged, so a party member's weapon hit on a bearer asks; no party member
  has a reason to hit one yet. The 2014 "Melee Weapon Attack: +4 to hit"
  wording isn't parsed as an attack at all (`to_hit` None), outside this
  step.
- **R166. Armor of Agathys and Fire Shield described.** Armor of Agathys:
  5 Temporary Hit Points (5 more per level) on its caster and a badge with
  `WhenHit("Armor of Agathys: Cold damage")`, whose row deals 5 Cold (5
  more per level); its ending with the last Temporary Hit Point is a note
  (the plan's suggestion). Fire Shield: a row per shield ("Fire Shield:
  warm" with Resistance to Cold, "chill" with Resistance to Fire), each
  with a `WhenHit` of its flames' row (2d8 Fire, 2d8 Cold) and `when="it's
  within 5 feet of you"`. Cast Spell gives the first row's badge (warm), as
  for Protection from Energy; the dialog's pick gives the one picked. 87
  spells have combat effects.
- **R167. Cast Spell and Enable Feature removed; the dialog is "Use / Cast"**
  (2026-11-15, the user: the Custom Effect dialog is what's used, since its
  picker loads attacks, spells and features). Their buttons, the S / F keys
  and both dialogs are gone; the Custom Effect dialog is titled "Use / Cast"
  and its button ("Use / Cast... (Shift+C)") sits beside More Info, the
  card menu's entry renamed to match. Summons and Wild Shape stay on the
  card menu. `_apply_cast_spell` and `_apply_feature` are kept: no window
  path calls them now, but many tests use them to put a spell's or a
  feature's badge on. Where the entries above say "Cast Spell" or "Enable
  Feature", that is history.

- **R168. The standard actions, in one place** (2026-11-15, the user: "add
  actions like dodge, dash, disengage, etc. Consolidate the rules").
  `combat_effects/standard_action_effects.py` has each action's Rules Glossary text
  and its effect: Dodge, Dash and Disengage badges, Help on an enemy
  (`AttacksAgainst(ADVANTAGE, once=True, by_allies=True)`: the new
  `by_allies`, the reverse of `by_caster`, counts only for an attacker
  that isn't the helper nor on the enemy's side) or an ally (an ability check's
  Advantage, a `when`), Hide as a Hidden badge standing for Invisible
  (linked like a spell's badge; its `once` Advantage on its next attack
  roll ends both), Ready, and Influence, Search, Study and Utilize with
  nothing to give. The picker lists them for everyone under "Standard
  Actions" (a `STANDARD_ACTION` row, tracked, so one with nothing to give
  still spends its Action and logs "takes the Search action"). Patient
  Defense, Step of the Wind and Cunning Action give the same badges, now a
  row per way to use them (Patient Defense: Disengage free, Disengage and
  Dodge for a Focus Point). Dodge's "if you can see the attacker" is a new
  `AttacksAgainst.seen_attacker`: counted, except against an Invisible
  attacker or for a Blinded dodger, where it's the `when` it was; this
  replaces Patient Defense's uncounted `when`. Its "you lose these benefits
  if Incapacitated or Speed 0" is `loses_dodge`: its modifiers don't count
  then, and the UI ends the badge when such a condition lands. A row
  giving several conditions that each end at a turn keeps each one's own
  (`EffectOption.condition_untils`, while the dialog's Duration is left as
  picked): Patient Defense's Disengage ends with the turn, its Dodge at the
  start of the next. Found in review: Help counted for the helper itself,
  Patient Defense's Disengage outlasted its turn. The map's
  side (Dash movement, Opportunity Attack reminders) is combat-arena-plan
  step 13.

- **R169. A standard action some other way than with an Action** (2026-11-15,
  the user: "many effects, for example Patient Defense, let you disengage
  as a bonus action. Make sure such support exists"). `take_actions(row,
  *actions, action_type=..., **fields)` in StandardActions.py is a
  feature's row that takes Dash, Disengage, Dodge and/or Hide as a Bonus
  Action, a Reaction or as part of something else (no `action_type`: the
  feature's own cost). It gives the actions' own badges, so the fight
  treats them as the action itself (a Dash's movement, a Disengage's
  missing Opportunity Attack reminders). Wired: Boon of Speed (Escape
  Artist, also ends Grappled), Arcane Infiltrator (Cunning Diversion),
  Vampire's Plaything (Timely Retreat), Adrenaline Rush (with its
  Temporary Hit Points), Elusive Brawler (Reactive Dodge, a Reaction as its
  owner takes damage), Spell Subterfuge (Shrouding Spells: Dash and Hide),
  Evasive Footwork, Lunging Attack, Battlerager Charge (spends no Rage, whose
  extension it is) and the 2014 Drunken Technique (free, with Flurry of
  Blows). A row's badge that lasts until removed beside one that ends with
  a turn now keeps no duration (`condition_untils` holds None for it):
  Shrouding Spells' Hidden stays after its Dash ends. Left to the dialog's
  action chips (a Standard Actions row with Bonus Action picked), as their
  benefit is one option of several not described yet: Rage of the Wilds'
  Eagle, Improved Mutable Form's Superior Stride, Wondrous Alteration's
  Aquatic Adaptation, Exceptional Training's beast commands.

- **R170. Always-on modifiers, the saves** (2026-11-25, step 9.2,
  Decision 21). Q68's hook, shaped like the always-on Movement already
  is (`Feature.movement`, `TRAIT_MOVEMENT`): `Feature.combat_modifiers(
  character)` beside `movement()`, and `TRAIT_MODIFIERS` for stat-block
  traits by name, so the 61 generated Magic Resistances count as the 13
  structured ones do (generated `monsters.py` can't carry a field). Both
  in a new Qt-free `combat/lasting_effects/always_on.py`, which `modifiers_on`
  reads beside the conditions, cover and badges. Instead of Q68's two
  gates, `D20Mode` got four fields: `against_spells`, `against_conditions`,
  `concentration` (saving throws only) and `unless_conditions` (Danger
  Sense's "unless Incapacitated", checked against the held conditions, so
  Stunned's Incapacitated counts). A save is told what it's against,
  `SaveAgainst(spell, conditions, concentration)`, which settles them the
  way a distance settles Prone's: it holds and counts, doesn't and is left
  out, or can't be told and is a note (principle 8). What tells it: the
  dialog's picker row (`spell_name` set: a spell, a monster's or a
  feature's casting; another row: not a spell; none: unknown) and the
  Condition box (`save_against`); a repeat save's badge source
  (`is_spell_name`) and the conditions it ends; a Concentration save is
  `KEEPS_CONCENTRATION`. Magic Resistance against a non-spell is a note
  ("Advantage if the effect is magical"), because "other magical effects"
  is the GM's call; that includes a Concentration save after a spell's
  damage, left to the GM rather than ruled here. The sheet's
  `SavingThrowAdvantage` (Danger Sense, Gnomish Cunning, Dual Mind) was
  never read by the fight, so those features say it again in
  `combat_modifiers`; nothing is counted twice. Shown: the save's log line
  ("Magic Resistance: Advantage"), the dialog's per-target save row and
  tooltip (now refreshed as the Condition box changes), and the card's
  Concentration check ("DC 10 CON (+3, Advantage)"). The long-file
  ratchet (`tests/codebase/test_combat_ui_structure.py`) shaped where the code
  went: `save_plan` moved to a new `combat/lasting_effects/roll_plans.py` (the
  refactor plan's 9a name for it; the attack plan is still in
  `modifiers.py`), the dialog's two save-row helpers became one
  `_save_row`, and the dialog's, repeat and reroll saves call
  `roll_effect_save` / `roll_repeat_save` in `combat/fight/saves.py`;
  every long file is at or under its cap. Not built: Grappler, Improved
  Critical, Sunlight Sensitivity (its `when` would note every attack),
  magic armor (9.8). Tests: `tests/combat/lasting_effects/test_always_on_modifiers.py`.

- **R171. The Attack action's attacks and Action Surge** (2026-11-26,
  step 9.3, Decision 22). `Feature.attacks_per_attack_action(character)`
  says how many attacks its owner makes when it takes the Attack action:
  2 on every Extra Attack ("attack twice instead of once"), 3 and 4 on
  the Fighter's Two and Three Extra Attacks; the most any feature gives
  counts. A weapon row's cost and Times come from
  `combat/fight/attack_action.py`'s `attack_action_cost`: the Action and
  every attack while its owner's Action is unspent this turn, else no cost
  and one attack, the rest of an Attack action already begun (the old
  `acted` rule, which already made later attacks free). The GM can still
  change Times; with several targets, Times is each one's. Action Surge
  ("one additional action, except the Magic action") is a row giving its
  owner an "Action Surge" badge for the turn (so it applies, and the card
  says so), and `Feature.gives_actions = ("Action",)`: `use_pick` gives
  the Action back as a use is spent (`give_back_actions`, logged "gets
  another Action this turn"). Surging before acting owes one: the count
  goes to -1, so two Attack actions both cost it, and the turn's reset
  clears it; every reader of `action_uses` takes a count below 0 as
  unspent. A class attribute rather than a `CombatEffect` field, since
  `_described_option`, which copies a row's fields into its picker row,
  is in `effect_options.py`, a long file at its cap. Extensions:
  `character.features` holds only plain grants, so Two Extra Attacks
  (an extension of Extra Attack) wasn't in `_feature_objects`;
  `always_on.features_of` walks the sheet's features with their
  extensions, and R170's always-on modifiers read it too. Not built:
  Haste's extra action, Command's lost turn, the Initiative riders
  (Adventurer's Atlas, Alert). Tests: `tests/combat/fight/test_attack_action.py`.

- **R172. The strikes asked as a hit lands** (2026-11-26, step 9.1,
  Decision 21's order). `HIT` triggers, all ASK: Sneak Attack
  (`attacks=WEAPON`, `once_per_turn`, its Finesse-or-Ranged and
  Advantage-or-ally conditions as a `when`), Divine Smite (`attacks=MELEE`,
  which takes in the Unarmed Strike; Paladin's Smite's free casting takes
  the spell's trigger and is asked first while its use lasts, then the
  spell's own, `_free_castings_first`), Ensnaring Strike (`attacks=WEAPON`,
  and an "Ensnaring Strike" badge beside Restrained whose `AtTurnStart`
  names a new "Ensnaring Strike: damage" row, 1d6 Piercing), Stunning
  Strike (`attacks=MELEE`, `once_per_turn`, "a Monk weapon or an Unarmed
  Strike" as a `when`; a Constitution save or Stunned until the start of
  your next turn, the extension spending Monk's Focus; a "Stunning Strike:
  saved" row for a success: `Speed(multiplier=0.5)` and a `once`
  `AttacksAgainst` Advantage). Two bugs found applying them from the
  pop-up: a fired row's Critical Hit dice were read only for attack rows,
  so a rider's weren't doubled; and a damage type left to choose made the
  row unappliable (Sneak Attack was never dealt, so its once a turn wasn't
  counted either). `_use_trigger` now passes the firing's outcome to
  `_apply_row`, and `picked_effect` uses it: a Critical Hit's dice, and the
  hit's weapon's damage type for one left to choose ("the damage is the
  weapon's type"). `_picked_effect` and `_option_duration` moved, Qt-free,
  to `combat/fight/picked.py` (the refactor plan's step 5.4 direction),
  which took `conditions_mixin.py` under 1,000 lines and off
  `LONG_FILES`. The notes those triggers replace are gone; each keeps
  "picked by hand after a Critical Hit, roll the dice twice". The weapon
  mastery tests now look at mastery rows only. Found verifying: (1) a hit
  counts only for its own attacker's rows: Fire Shield's flames, answering
  an Ogre's Critical Hit on Edmund, were doubled too, so `picked_effect`
  takes the row's owner and ignores a hit someone else made; (2) the
  `effects.py check` rule against a distance in a `when`
  (`_FIELD_IN_WHEN`) now lets "within 5 feet of the target" through, a
  third creature's distance no field says (Sneak Attack's ally); (3) a
  test whose party member now has a strike to ask about opened the real
  pop-up and hung the run (`test_active_effects.py`), so the harness's
  `make_ui` declines every pop-up by default, as Skip does, and a test
  that answers sets its own. Tests: `tests/combat/lasting_effects/test_strike_triggers.py`.

- **R173. Kivi's Unarmed Strike riders** (2026-11-26, step 9.1). Two of
  the party's `[]` features act on his Unarmed Strikes. Tavern Brawler's
  Push ("you can deal damage to the target and also push it 5 feet away
  from you ... only once per turn") is a "Tavern Brawler: Push" row with
  `CombatPush(5)`. Grappler's Punch and Grab ("you can use both the Damage
  and the Grapple option ... only once per turn") is "Punch and Grab", the
  Unarmed Strike's own Grapple row (`unarmed_strike_effects`: its DC from
  the strike's ability, its escape note and Grappled), found through the
  sheet's `weapons`. Both are ASK `HIT` triggers, `attacks=UNARMED`,
  `once_per_turn`, with "part of the Attack action on your turn" as a
  `when`, spending nothing. Grappler's Advantage against a creature it
  grapples stays 9.2's. `test_hit_triggers.py`'s fight leaves the two
  feats off Kivi, so its tests still see Hill's Tumble alone; its list of
  Kivi's triggered rows names them. Tests: `tests/combat/lasting_effects/test_strike_triggers.py`.

- **R174. The Now rows, and two audit corrections** (2026-11-26, step
  9.1). Spiritual Weapon's "on each of your later turns, you can take a
  Bonus Action to move the force up to 20 feet and repeat the attack" is
  a second row, "Spiritual Weapon: attack again" (`action_type` Bonus
  Action, `spends_use=False`: no slot, no new casting; a higher slot's
  extra 1d8 is typed, DI-078). Produce Flame's casting (a Bonus Action)
  puts a "Produce Flame" badge on its caster for 10 minutes with its light
  as a note, and "Produce Flame: hurl" is the attack, a Magic action
  spending no casting; the casting comes first, as a spell's first row is
  what Cast Spell fills in. Freedom of Movement's Swim Speed is
  `Movement(swims=True)`. Elemental Strikes' "move the target up to 10
  feet toward or away from you" is two rows, `CombatPush(10, up_to=True)`
  and the same `toward`, pushed on a failed save. Corrections: the audit
  read Grease's and Moonbeam's notes, but their kept areas already act on
  entering, being moved onto and ending a turn there (arena step 24), so
  9.1's, 9.10's and 9.14's rows for them are done with the map in use;
  and Exhaustion's Speed isn't Now, as its level isn't tracked. Tests:
  `tests/combat/fight/picker/test_now_rows.py`.

- **R175. Auras and Pack Tactics** (2026-11-26, step 9.4). An aura is
  `Feature.aura(character)`, returning Model's `Aura(radius_ft,
  modifiers, owner_too)`. `combat/fight/auras.py`'s `aura_modifiers`
  gives a creature what its allies' auras give it: counted within the
  radius on the battle map, a `when` ("it's within 10 feet of Edmund") off
  it, nothing from an owner Incapacitated or dead ("The aura is inactive
  while you have the Incapacitated condition"), and of one feature's
  auras the best ("only one Aura of Protection at a time"). They ride a
  copy of the creature a roll reads, as the map's cover does: `Fight.covered`
  adds them (the dialog's saves and save rows), `Fight.with_auras` for the
  repeat and Concentration saves and the card's Concentration reminder;
  `modifiers_on` reads `AURAS_KEY`. Aura of Protection's own bonus is on
  its owner's sheet (its `apply()`), so `owner_too=False`: the fight gives
  it to allies only, never twice. Pack Tactics (a stat block trait, by
  name) is in `Fight.range_check`, which every attack roll's `extra`
  already reads, through `RangeCheck.extra`: Advantage with an active ally
  of the attacker within 5 feet of the target, a `when` when an ally is off
  the map, nothing with none. Not built: Aura of Courage (Immunity is
  checked on the creature itself as a condition lands, not on a roll's
  copy). Tests: `tests/combat/fight/test_auras.py`.

- **R176. Evasion, Uncanny Dodge, Regeneration's reminder** (2026-11-27,
  step 9.5). Evasion is a modifier, `Evasion(ability=DEXTERITY,
  unless_conditions=(INCAPACITATED,))`, always on through R170's hook:
  `combat_modifiers` on the Rogue's and Monk's Evasion (whose rows are now
  `[]`), and `TRAIT_MODIFIERS["Evasion"]` for a monster's. `saves.evades`
  says whether it changes a save's damage: a save of its ability against
  an effect with half on a success. `ConditionsMixin._save_damage` keeps
  "the damage is halved" apart from "the save succeeded" (which also keeps
  the effect's conditions off): with Evasion a success takes none and a
  failure half, its conditions still landing, and the log says "Tiger's
  Evasion: half damage" (the damage line itself reads "saved", as halved
  damage always has). Uncanny Dodge is a `HIT_BY` row (`sees=True`, its
  Reaction from its activation) whose `damage_reduction` is the new
  `HALF_DAMAGE`; `settle_answered_hit` returns a `Reduction`, an int that
  also `halves`, and `attacks.apply_reduction` halves each damage type,
  rounded down, before taking any amount off, before Resistance. The trigger
  pop-up offers no box for it (nothing is rolled). Regeneration's healing
  isn't automatic: the GM is reminded as its turn starts, the structured
  `Regeneration` class now setting `at_turn_start` as generated stat blocks
  do; healing it right needs the damage types it took since its last turn.
  The long-function ratchet took Evasion's lines out of
  `_apply_effect_to_targets` into `_save_damage`. Tests:
  `tests/combat/fight/test_damage_outcomes.py` (Uncanny Dodge on the Rogue 17 example
  build, Wraith Grimscar, as no party member has it yet).

- **R177. Badges that end early** (2026-11-27, step 9.6, Decision 23).
  `EndsWhen(events)`, a modifier in the badge's record, names the
  `EndEvent`s that end it: TAKES_DAMAGE, DEALS_DAMAGE, ATTACKS (an attack
  roll), CASTS_SPELL, INCAPACITATED, NO_TEMP_HP. `cascade.end_when(step,
  char, event)` takes off each such badge of char's, logged ("Tiger's
  Invisibility ends: it makes an attack roll"), with what it stands for,
  and it's called where the fight sees each: `deal_damage` (damage taken
  by the target, left without Temporary Hit Points, dealt by the source),
  `resolve_attack_roll` (every attack roll, after it), `use_pick` and Cast
  Spell's `_count_spell_cast` (a cast), `add_condition` (Incapacitated). A
  Speed of 0 event was left out: nothing needs it yet (Dodge has its own
  `loses_dodge`). Sources: Invisibility (attacks, deals damage, casts),
  Sleep (takes damage, its badge beside Incapacitated), Turn Undead (takes
  damage), Armor of Agathys (no Temporary Hit Points), Elemental
  Attunement (Incapacitated); each note that said it is gone. Found: a
  pick that names its own badge beside rules conditions (Invisibility,
  Silence, Ensnaring Strike) never linked the badge to them, so taking
  the badge off left Invisible behind; `give_pick_badge` now links it, as
  Decision 17 meant. Not built: Charm Person's and Suggestion's "you or
  your allies damage it" and Friends' (they need the damage source's
  side), Cunning Action: Hide's Verbal spell, Booming Blade's move (9.14).
  Tests: `tests/combat/fight/test_ends_early.py`.

- **R178. Later steps held by the casting's concentration** (2026-11-27,
  step 9.7). A row of a Concentration spell that spends no use (a later
  step: R174's Spiritual Weapon attack, Ice Knife's explosion) gave its
  badges unheld, so a moved Hunter's Mark outlived the concentration on it.
  `effects_given.hold_given` holds what a pick gave by the concentration it
  belongs to: a kept area's (`hold_with_area`, as before) or, for a later
  step (`is_later_step`), its caster's on the spell (`hold_with_spell`:
  the active spell entry's `applied` and the record's `concentration`), and
  nothing when the caster no longer concentrates on it. Rows: "Hunter's
  Mark: move the mark" and "Hex: move the curse" (a Bonus Action, no slot,
  the casting's badge: "you can take a Bonus Action on a later turn to move
  the mark to a new creature"), and "Witch Bolt: later turn" (1d12
  Lightning, no roll: "deal 1d12 Lightning damage to the target
  automatically"). Hex is newly described: its badge deals 1d6 Necrotic on
  its caster's hits (`ExtraDamageFrom`), with the chosen ability's
  Disadvantage on checks as a note, since the simulator rolls no ability
  checks. The dispatch went to `effects_given.py` to keep
  `conditions_mixin.py` under 1,000 lines. Moving the force, the mark's
  old badge (on a creature at 0 Hit Points) and Moonbeam's move stay the
  GM's or the map's (9.14). Tests: `tests/combat/fight/picker/test_later_steps.py`.

- **R179. Items in the picker: the potions** (2026-11-27, step 9.8,
  Decision 24). `Item` is a `Feature`, so an item's `combat_effects()`
  is the feature's: the 12 potions the model can say got theirs, from the
  repo's own potion texts, each a Bonus Action ("drinking a potion ...
  takes a Bonus Action", 2024) with a note that drinking it uses one up,
  as the fight doesn't track inventory: the 4 Healing potions (their dice
  regained), Invisibility (Invisible for an hour beside a badge that ends
  on an attack roll, a cast or Incapacitated: R177's `EndsWhen`), Speed,
  Greater Speed and Swiftness (`Speed(bonus=...)`, ending if
  Incapacitated), Enlarge (`Size(steps=1)`, Strength Advantage, the 1d4 a
  note), Resistance (a row per non-physical type), Guarding
  (`ArmorClass(2)` until the start of your next turn) and Resolve (a
  reminder badge). `PlayerCombatant` gives a combatant `_item_objects`, the
  items it carries whose `combat_effects` isn't None, so a rope or a torch
  doesn't get a row read from its text; the picker lists them with the
  features (`feature_options`, so a use logs "Kivi uses Potion of
  Healing" and spends its Bonus Action). Kivi carries five potions, so his
  picker golden gained 12 rows. Not built: magic weapons' riders, wondrous
  items' activated effects, scrolls, poisons, and the five potions that
  only the GM can play out. Tests: `tests/combat/fight/picker/test_items.py`.
- **R180. Adjustments as data** (2026-11-28, Phase 10, Decision 26).
  `Feature.adjust_combat_effect` is replaced by `combat_adjustments`, in
  `engine/features/combat_adjustments.py` (the design is Phase 10's section).
  Better than the plan's Q-less hook in four ways: a rider says `PARENT`
  instead of its parent's name; spells match on their school, list, level
  and slot from the `EffectSource` the picker builds; the three phases let
  a change take away or set and stay order-insensitive; the Use/Cast
  buttons' badges get the same changes as the picker's rows (before, Rage
  from its card had no Mindless Rage immunities). `upcast` takes "dice +
  number" (`_UPCAST_DICE_OR_NUMBER`, `with_dice`). Empowered Evocation now
  adds the Intelligence modifier itself, not the casting modifier
  (`add_modifier`), as its text says; Magic Missile's darts get a note,
  not a silent skip. Tests: `tests/combat/fight/picker/test_combat_adjustments.py`; the old
  hook test in `tests/combat/fight/picker/test_feature_combat_effects.py` is rewritten on it.
- **R181. Adjustments, second pass** (2026-11-28, Phase 10, Decision 27).
  Conflicts between SET changes are each change's own
  (`Change.conflicts`, `describe`) instead of `_settle_sets` knowing
  `CostsAction`; every change gets `AdjustContext.before` and decides
  from it, so Elemental Affinity no longer takes a Fire part another
  feature added to Lightning Bolt when that feature's name sorts first;
  `Adjustment(variant=)` and `Adjusted.rows`/`variants`, the picker's
  `_described_spell_options`/`_described_feature_options` returning the
  row and its variants; `ActionType.NO_ACTION`;
  `CombatEffect.concentration: bool | None` with `holds_concentration`;
  the picker's `_casting` is `CombatEffect.over`. Fleet Step described (a
  variant of each Step of the Wind row, no action). Tests:
  `tests/combat/fight/picker/test_combat_adjustments.py` (variants on Wei Stonefist's picker
  rows, conflicts, the order, Concentration).
- **R182. 9.17's bug and wiring rows** (2026-11-29, Phase 9, step 9.17).
  DI-121's suggested fix ("a `spends_use=False` row costs no action") was
  narrower in the end: Uncanny Dodge, Deflect Attacks and Patient Defense:
  Disengage are plain features' `spends_use=False` rows that still cost
  their Reaction or Bonus Action. So only an *extension's* free row stops
  taking its parent's action (`_described_feature_options`: the parent's
  action only for a row that is a use of it); a plain feature's free second
  step says `action_type=NO_ACTION` (R181). DI-122: `EffectOption.type_choices`
  keeps the choices of a roll whose type is left to choose, and
  `_typed_like_the_hit` gives it the hit weapon's type only when that's
  among them; a fired Divine Fury row on a longsword hit is "not used" in
  the pop-up and typed with Edit. Wiring (DI-120, DI-123, DI-124, DI-126,
  DI-037): `extends=` on Quivering Palm, Hand of Harm, Hand of Healing,
  Hand of Ultimate Mercy (Monk's Focus), Vow of Enmity (Channel Divinity),
  Mantle of Inspiration, Inspiring Movement, Tandem Footwork (Bardic
  Inspiration), Land's Aid, Nature's Sanctuary, Wrath of the Sea, Starry
  Form (Wild Shape) and Guarded Mind (Psionic Power). Not planned: that
  made Physician's Touch (`extends=HandOfHarm`) and Twinkling
  Constellations and Full of Stars (`extends=StarryForm`) extensions of an
  extension, which `ExtensionTree` couldn't find by type (it looked among
  plain features only) and the sheet didn't nest. `_find_parent`
  (`engine/character/feature_grants.py`) now falls back to the extensions when no plain
  feature is of the type, and the sheet's cards nest an extension's own
  extensions (`sheets/feature_cards._write_extension_blocks`,
  `FeatureOrder.ordered_descendants` for the per-level pages). Eleven
  example sheets changed only by the wired cards moving under their
  parents ("Extends Monk's Focus"); goldens regenerated. Side effect:
  Starry Form's text-read row is gone (an undescribed extension has no
  row), which closes DI-119. Mantle of Majesty's `extends=BardicInspiration`
  is left: it has uses of its own, so its rows count those. Tests:
  `tests/combat/fight/picker/test_extension_rows.py`. Then described (the `feature-combat-effects`
  agent): Frenzy, Vow of Enmity, Avenging Angel, Quivering Palm, Divine
  Fury, Fanatical Focus, Land's Aid, Hand of Harm, Hand of Healing, Flurry
  of Healing and Harm, Wrath of the Sea, Stormborn, Aquatic Affinity and
  Guarded Mind (`tests/combat/fight/picker/test_subclass_sweep_917.py`). Quivering Palm is five
  rows, not the plan's two: `ends_conditions` on a save row ends only on
  targets that fail, so ending the vibrations is a row with no roll and the
  save a `USES` row after it (now in the skill's rubric). Physician's Touch
  and Power of the Wilds stay `None` (Phase 10's `AddConditions`; 9.4 and a
  no-armor gate). `effects.py` (`check`, `draft`, `add`) was broken
  by ae0f82cf's spell-class API (DI-128) and builds its name index from
  `ClassSpell.all_classes()` now.

- **R183. Gates on who an effect works on and on a target's save**
  (2026-11-29, step 9.10). The plan's sketch was a `creature_types` field
  and a `D20Mode` with a `when` on the save; built instead as one field,
  `CombatEffect.gates: CombatGates | None`
  (`combat_effects/gates.py`), holding `creature_types` (only these
  are affected) and `saves`, a `SaveGate` per sentence that changes the
  save. A gate `gives` Advantage, Disadvantage, `SUCCEEDS`, `FAILS` or
  `NO_SAVE`, and holds when its tests all do: `creature_types`,
  `size_at_least`, `immune_to`, `conditions` (held by the target), `side`
  (`GateSide.USERS`, willing; `GateSide.OTHER`, one its user is fighting),
  and a `when` the GM judges. "Or" is two gates. One field, not five on
  `CombatEffect`, because `_described_option` and `effect_options.py` were
  at their line caps: `EffectOption.gates` is one line, and the row's
  notes moved to a new `combat/fight/row_notes.py` (`effect_notes`, with
  `regain_text` and `plus`), which took `_described_option` under 150
  lines (off `LONG_FUNCTIONS`) and the file's cap down to 2031.
  `NO_SAVE` wasn't planned: "an unwilling creature saves" (Enlarge/Reduce)
  is the opposite of an automatic success, since a willing target takes
  the effect, so `SaveResult.skipped` makes the log say "skips a DC 15
  Constitution save" and nothing answers it as a failure (no reroll, no
  Legendary Resistance). Settled per target in `combat/fight/gates.py`
  (`gated_save`), fed through `SaveAgainst` (`gates`,
  `user_on_party_side`, `gate_label`) so the roll (`roll_save`) and the
  dialog's per-target save row (`save_reminder`) both see it; a mode or
  failure is a source added to `save_plan` (`extra`), an automatic success
  beats a typed total. A test that can't be told (no size, no creature
  type, no user) becomes the gate's `when`, as principle 8 has it; the
  dialog's save row has no user, so a side gate is a note there and
  counted when Apply rolls. A creature's type is its stat block's; a
  player's is Humanoid (every 2024 species), unless a feature has a
  `creature_type` attribute (Ebon Blade's Death Coil: Undead). The Apply
  loop passes over a target of another type (`effects_given.passes_over`,
  logged "Tiger is a Beast: Hold Person affects only a Humanoid"),
  before its healing. Content: Hold Person, Charm Person, Friends, Turn
  Undead, Shatter, Ensnaring Strike, Sleep and Enlarge/Reduce (Enlarge's
  row is now a save too); their notes that said this are gone, and the
  row says each gate itself (`CombatGates.notes`). Picker goldens: only
  those notes and Enlarge's DC 15 CON. Not built: a gate on a repeat save
  (none of these needed one), a giver test ("Charmed by you": Mantle of
  Majesty), gated immunities (Protection from Evil and Good, Freedom of
  Movement), and Sculpt Spells' per-target choice. Tests:
  `tests/combat/fight/test_save_gates.py`.
