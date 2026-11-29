# Open questions (with suggestions)

Part of the [combat effects plan](README.md).

Q4-Q10, Q13, Q18, Q21-Q29, Q31-Q35, Q37, Q46, Q48-Q50, Q53 and Q55 are
**decided as suggested** (Decision 13, 2026-11-11), and Q14, Q16, Q30,
Q36, Q38 and Q39 too (Decision 14), Q58-Q61 (Decision 16), Q62 (Decision 17),
and Q56 and Q65 (Decision 18, built in R149-R155), Q64 and Q67
(Decision 19, built in R156-R160), Q57 (Decision 20, built in
R161-R166), Q68 (Decision 21, built in R170), Q69 (Decision 22, built in
R171), Q70 (Decision 23, built in R177), Q71 (Decision 24, built in R179);
all moved there. Q11 was done as suggested in S.4 (R24-R26): every spell is
a class.

- **Q72. A player's save at another time, rolled at the table** (R184).
  Sleep's second save and Tasha's save on damage are rolled for a
  monster; for a player they're a reminder (the turn column, or a GM-only
  log line on damage), and the GM ends the conditions or gives Unconscious
  by hand. *Suggestion:* a pending save on the card, as a Concentration
  check is (`concentration_checks`, with Made it / Failed buttons), whose
  Failed gives the record's `on_fail` and whose Made it ends the effect.
  *Recommended:* leave it until a party member is a target: Sleep and
  Tasha's are mostly the party's spells, cast on monsters.
- **Q66. Two wielders' Vex on one creature** (R146). One badge per name
  keeps the last wielder's caster, so Edmund's Advantage goes when Thum
  vexes the same Ogre. *Suggestion:* leave it until it comes up at the
  table; else name the badge after the wielder ("Vex (Thum)"), as
  Hunter's Mark would need for two Rangers. *Recommended (2026-11-13):*
  leave it. Two of the party with Vex hitting one creature in the same
  round is rare, and a per-wielder name changes every Vex badge's card.
- **Q63. Dark One's Blessing for someone else's knockout** (R130). "You
  also gain this benefit if someone else reduces an enemy within 10 feet
  of you to 0 Hit Points": the knockout is seen, the 10 feet aren't.
  *Suggestion:* a gate `by_anyone: bool` on a `REDUCES_TO_ZERO` trigger,
  whose rows then fire for every creature's knockout of one of the
  owner's enemies, the owner's own as AUTO and another's as ASK with a
  `when` ("it was within 10 feet of you"). Until then the note says to
  pick it by hand. The two homebrew monsters with "drops to 1 Hit Point
  instead" (CR 1's assassin, CR 2's Harat) are freeform abilities; they
  get a `drops_to` row when they're converted. *Recommended
  (2026-11-13):* leave it until a party has a Fiend Warlock; the gate is
  small then (a `by_anyone` flag read in `outcome_firings`' knockout case).
  *Built 2026-11-18 in the arena plan's step 27 (its Decision 47):*
  `CombatTrigger.others_within_ft=10` on Dark One's Blessing, counted from
  the battle map once it's in use, else asked "if it was within 10 feet of
  you"; its "pick it then" note is gone.
- **Q2** done in 4.1 (R57, R60).
- **Q17** moved to Decisions (10, R39): no.
- **Q19** decided in 3.5 (R52): repeat saves stay as they are.
- **Q20** built in 7.5 (R90), as "17 (15; Shield of Faith +2)". **Should the card show an AC with what adds to it** (Shield of
  Faith's 17, not the stat block's 15)? 3.3 counts it in every attack roll
  and shows it in the dialog's target rows, but the card still shows the
  stat block's AC, as it does under cover. *Suggestion:* yes, "AC 17 (15
  +2)", with cover too, in Phase 5 with the sheet chips; the player view's
  known-AC notes already take the bonus off (R27). *Now step 7.5*, with
  Speed, size, Hit Point maximum and Resistances shown the same way.

Q40-Q45 are **built as suggested** (Decision 12, 6.1-6.3, R66-R73); Q40's
setting is one checkbox, off meaning turn-column buttons (R71, Q48). Q47 is
**built as suggested** in 6.4: riders are read from the text at runtime
(R74).

- **Q40. Pop-up or turn-column button?** The user asked for a pop-up.
  3.5's prompts are buttons, which don't interrupt but are easy to miss.
  *Suggestion:* a modal pop-up for events that happen *during* a roll (a
  hit, damage, a save), since the answer belongs to that moment and to its
  undo step. Buttons stay for turn edges and position. `ask_triggers` can
  switch hit events to buttons for a GM who finds the pop-ups noisy.
- **Q41. How many pop-ups for several hits?** Times 3, Multiattack and
  Flurry of Blows make several hits in a row. *Suggestion:* one pop-up per
  Apply (or per monster button and its Enter), with a checkbox per (target,
  trigger) and no repeats. A trigger that can't fire twice (once per turn,
  or the target is already Prone) is listed once.
- **Q42. A trigger with no uses left.** Hide it, or show it greyed out?
  *Suggestion:* leave it out of the pop-up, and say in the status line
  "Hill's Tumble: no uses left". With every uses-bound trigger spent, there
  is no pop-up. The picker can still use it by hand, with
  `_go_ahead_anyway`.
- **Q43. An attack kind that isn't known.** A typed attack roll or a
  monster button doesn't say whether it was a melee weapon or an Unarmed
  Strike (Stunning Strike needs a Monk weapon or an Unarmed Strike).
  *Suggestion:* as `hit_plan` does: unknown never counts as AUTO. It
  asks, with "if it was a Monk weapon or an Unarmed Strike" in the
  pop-up. The dialog's weapon rows know the kind and pass it in.
- **Q44. Standing triggers: a field on the row, or a feature method?**
  *Suggestion:* `CombatEffect.trigger`. The row is already what a trigger
  applies (R49), already goes through `to_dict` and the picker, and a
  monster's ability gets it the same way. A separate
  `Feature.combat_triggers()` would need a second list and a second
  validator (design goal 2).
- **Q45. Log a declined prompt?** *Suggestion:* a GM-only line ("Kivi
  didn't use Hill's Tumble on Ogre"), so a replayed fight shows it was
  offered, but no state change and no undo point of its own.
- **Q47. Generated monsters' riders: read at runtime, or generated?**
  `monsters.py` can't be hand-edited, so Tree Club's rider can't be
  written as a `combat_effects` row there. *Suggestion:* read it from the
  text in `monster_actions.py` (6.4), which also covers fight logs saved
  before. Teach `generate_monsters.py` to emit structured rows only if the
  reading proves fragile.

- **Q51** built as suggested (R79). **Is the stored AC a base or a total?** A player's `char["ac"]`
  is the sheet's total (armor, shield, Unarmored Defense), and a monster's
  is its stat block's. `ArmorClassBase` (Mage Armor) needs the base it
  replaces. *Suggestion:* treat the stored AC as the base the creature has
  without effects, and let `ArmorClassBase` replace it only when higher
  (13 + DEX on a Wizard with 12 is 15; on a Fighter in plate, nothing).
  The shield bonus the sheet already counts is the edge case: say so in
  Mage Armor's `when`.
- **Q52** decided otherwise (R80): no `when`. **Gates on a stat change the simulator can't see** ("if it isn't
  wearing armor", Rage's "while you aren't wearing Heavy armor").
  *Suggestion:* the same as everywhere (principle 8): a `when` on the
  modifier, counted by default and shown in the card's tooltip, so the
  GM takes the badge off when it doesn't hold.
- **Q54** decided as suggested (R93). **Should a shown stat change go in the log?** *Suggestion:* no
  line of its own: the log already says the badge was given and ended.
  The card's "AC 17 (15 +2 Shield of Faith)" is the reminder.
